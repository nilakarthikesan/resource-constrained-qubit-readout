"""Meaningful assignment-count and paired-uncertainty checks; no dataset access."""

import json
import unittest

import numpy as np

from qubit_readout_lab.metrics import (
    binary_metrics,
    compare_models_to_boxcar,
    paired_bootstrap_difference,
)


class BinaryMetricsTests(unittest.TestCase):
    def test_balanced_error_does_not_follow_asymmetric_prevalence(self):
        labels = np.array([0] * 8 + [1] * 2)
        predictions = np.array([0] * 7 + [1, 0, 1])
        report = binary_metrics(labels, predictions)
        self.assertEqual(report["confusion_matrix"], [[7, 1], [1, 1]])
        self.assertEqual(report["per_class"]["0"]["error_rate"], 1 / 8)
        self.assertEqual(report["per_class"]["1"]["error_rate"], 1 / 2)
        self.assertEqual(report["balanced_error"], 0.3125)
        self.assertEqual(report["balanced_fidelity"], 0.6875)
        self.assertNotEqual(report["balanced_error"], float(np.mean(labels != predictions)))
        json.dumps(report, allow_nan=False)

    def test_perfect_predictions_have_nonzero_wilson_upper_bound(self):
        labels = [0] * 10 + [1] * 10
        report = binary_metrics(labels, labels)
        self.assertEqual(report["balanced_error"], 0.0)
        self.assertEqual(report["balanced_fidelity"], 1.0)
        for state in ("0", "1"):
            interval = report["per_class"][state]["error_interval"]
            self.assertAlmostEqual(interval["low"], 0.0, places=14)
            self.assertAlmostEqual(interval["high"], 0.2775327998628892)

    def test_wilson_interval_with_all_errors(self):
        labels = np.array([0] * 10 + [1] * 10)
        report = binary_metrics(labels, 1 - labels)
        interval = report["per_class"]["0"]["error_interval"]
        self.assertAlmostEqual(interval["low"], 1.0 - 0.2775327998628892)
        self.assertAlmostEqual(interval["high"], 1.0)
        self.assertEqual(report["balanced_error"], 1.0)

    def test_rejects_malformed_labels_and_prediction_alignment(self):
        malformed = ([], [0, 0], [1, 1], [0, 2], [0, 0.5, 1], [0, np.nan, 1],
                     [0, np.inf, 1], [[0, 1]], ["0", "1"], [0j, 1 + 0j])
        for labels in malformed:
            with self.subTest(labels=labels), self.assertRaises(ValueError):
                binary_metrics(labels, labels)
        for predictions in ([0], [0, 2], [[0, 1]], [0, np.nan]):
            with self.subTest(predictions=predictions), self.assertRaises(ValueError):
                binary_metrics([0, 1], predictions)

    def test_rejects_invalid_confidence(self):
        for confidence in (0, 1, -0.1, np.nan, np.inf, True, "0.95"):
            with self.subTest(confidence=confidence), self.assertRaises(ValueError):
                binary_metrics([0, 1], [0, 1], confidence=confidence)

    def test_confidence_just_below_one_stays_finite(self):
        report = binary_metrics([0, 1], [0, 1], confidence=float(np.nextafter(1.0, 0.0)))
        interval = report["per_class"]["0"]["error_interval"]
        self.assertTrue(np.isfinite(interval["low"]))
        self.assertTrue(np.isfinite(interval["high"]))


class PairedBootstrapTests(unittest.TestCase):
    def test_identical_imperfect_predictions_have_exact_zero_interval(self):
        labels = [0, 0, 0, 1, 1]
        predictions = [0, 1, 0, 0, 1]
        report = paired_bootstrap_difference(labels, predictions, predictions, n_resamples=1000)
        self.assertEqual(report["estimate"], 0.0)
        self.assertEqual(report["interval"]["low"], 0.0)
        self.assertEqual(report["interval"]["high"], 0.0)
        self.assertEqual(report["paired_error_counts"]["0"]["both_error"], 1)

    def test_sign_is_candidate_minus_reference_and_deterministic(self):
        labels = np.array([0] * 7 + [1] * 3)
        candidate = labels.copy()
        reference = 1 - labels
        report = paired_bootstrap_difference(labels, candidate, reference, n_resamples=1000, seed=42)
        self.assertEqual(report["estimate"], -1.0)
        self.assertEqual(report["interval"]["low"], -1.0)
        self.assertEqual(report["interval"]["high"], -1.0)
        reversed_report = paired_bootstrap_difference(labels, reference, candidate, n_resamples=1000, seed=42)
        self.assertEqual(reversed_report["estimate"], 1.0)

    def test_nontrivial_bootstrap_is_reproducible_and_respects_class_weights(self):
        labels = [0] * 8 + [1] * 2
        candidate = [0] * 7 + [1, 0, 1]
        reference = [0] * 6 + [1, 1, 1, 1]
        first = paired_bootstrap_difference(labels, candidate, reference, n_resamples=3000, seed=21)
        second = paired_bootstrap_difference(labels, candidate, reference, n_resamples=3000, seed=21)
        self.assertEqual(first, second)
        self.assertEqual(first["estimate"], 0.1875)
        self.assertLess(first["interval"]["low"], first["interval"]["high"])
        json.dumps(first, allow_nan=False)

    def test_category_pairing_changes_uncertainty_at_same_marginal_error(self):
        labels = np.array([0] * 20 + [1] * 20)
        candidate = labels.copy()
        reference = labels.copy()
        candidate[[0, 1, 20, 21]] = 1 - candidate[[0, 1, 20, 21]]
        reference[[2, 3, 22, 23]] = 1 - reference[[2, 3, 22, 23]]
        unshared = paired_bootstrap_difference(labels, candidate, reference, n_resamples=2000)
        shared = paired_bootstrap_difference(labels, candidate, candidate, n_resamples=2000)
        self.assertEqual(unshared["estimate"], shared["estimate"])
        self.assertLess(unshared["interval"]["low"], 0.0)
        self.assertGreater(unshared["interval"]["high"], 0.0)
        self.assertEqual(shared["interval"]["low"], shared["interval"]["high"])

    def test_rejects_invalid_bootstrap_parameters(self):
        for options in ({"n_resamples": 1}, {"n_resamples": 2.5}, {"n_resamples": True},
                        {"seed": -1}, {"seed": None}, {"seed": True}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                paired_bootstrap_difference([0, 1], [0, 1], [1, 0], **options)
        with self.assertRaises(ValueError):
            paired_bootstrap_difference([0, 1], [0, 1], [0])


class ModelReportTests(unittest.TestCase):
    def test_shared_boxcar_comparisons_are_json_serializable_and_order_independent(self):
        labels = [0, 0, 1, 1]
        models = {"optimized_boxcar": [0, 1, 0, 1], "candidate": labels}
        report = compare_models_to_boxcar(labels, models, n_resamples=1000, seed=7)
        reordered = compare_models_to_boxcar(labels, dict(reversed(list(models.items()))), n_resamples=1000, seed=7)
        self.assertEqual(report, reordered)
        self.assertEqual(report["reference_model"], "optimized_boxcar")
        self.assertEqual(report["comparisons_to_boxcar"]["candidate"]["estimate"], -0.5)
        self.assertEqual(report["comparisons_to_boxcar"]["optimized_boxcar"]["interval"]["high"], 0.0)
        self.assertIn("across-session", report["uncertainty_scope"])
        json.dumps(report, allow_nan=False)

    def test_rejects_missing_reference_and_invalid_models(self):
        for models in ({}, {"candidate": [0, 1]}, {"": [0, 1], "optimized_boxcar": [0, 1]},
                       {"optimized_boxcar": [0]}, {"optimized_boxcar": [0, 1], "bad": [0, 2]}):
            with self.subTest(models=models), self.assertRaises(ValueError):
                compare_models_to_boxcar([0, 1], models)


if __name__ == "__main__":
    unittest.main()
