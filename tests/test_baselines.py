"""Behavioral controls for independent linear readout baselines (NumPy only)."""

import json
import unittest

import numpy as np

from qubit_readout_lab.baselines import (
    LinearReadout,
    fit_boxcar,
    fit_lda,
    fit_matched_filter,
    select_lda,
    select_optimized_boxcar,
)


def balanced_error(model, X, y):
    predicted = model.predict(X)
    return np.mean([np.mean(predicted[y == c] != c) for c in (0, 1)])


class TestBaselineControls(unittest.TestCase):
    def test_isotropic_covariance_limit_matches_mean_difference(self):
        # Symmetric residuals give exactly isotropic within-class covariance.
        # This analytic limiting control does not depend on a lucky random draw.
        dimension, n_time = 8, 4
        residuals = np.concatenate([np.eye(dimension), -np.eye(dimension)])
        delta = np.linspace(-0.6, 1.0, dimension)
        X = np.concatenate([residuals - delta / 2, residuals + delta / 2])
        y = np.repeat([0, 1], len(residuals))
        X = X.reshape(-1, n_time, 2)
        matched = fit_matched_filter(X, y)
        lda = fit_lda(X, y, n_bins=None, shrinkage=0.1)
        ratio = lda.sample_weights[0, 0] / matched.sample_weights[0, 0]
        self.assertGreater(ratio, 0)
        np.testing.assert_allclose(lda.sample_weights, ratio * matched.sample_weights, atol=1e-12)
        np.testing.assert_array_equal(lda.predict(X), matched.predict(X))

    def test_white_gaussian_control_has_similar_heldout_accuracy(self):
        rng = np.random.default_rng(43)
        y_fit = np.tile([0, 1], 2000)
        y_test = np.tile([0, 1], 1500)
        delta = np.array([[0.8, -0.3], [0.6, 0.0], [0.4, 0.2], [0.2, 0.1]])
        X_fit = rng.normal(size=(len(y_fit), 4, 2)) + y_fit[:, None, None] * delta
        X_test = rng.normal(size=(len(y_test), 4, 2)) + y_test[:, None, None] * delta
        mf = fit_matched_filter(X_fit, y_fit)
        lda = fit_lda(X_fit, y_fit, n_bins=None, shrinkage=0.1)
        self.assertLess(abs(balanced_error(mf, X_test, y_test) - balanced_error(lda, X_test, y_test)), 0.02)
        self.assertLess(balanced_error(mf, X_test, y_test), 0.35)

    def test_large_offset_500_sample_fits_keep_midpoint_score_symmetry(self):
        # A full-length synthetic arithmetic control: large common offsets make
        # the fitted intercept substantial, while paired dyadic residuals keep
        # the true fitted means exact. No experimental/test dataset is read.
        rng = np.random.default_rng(63)
        residuals = rng.integers(-4, 5, size=(8, 500, 2)) / 16.0
        residuals = np.concatenate([residuals, -residuals])
        mu0 = np.broadcast_to([1e6, 2e6], (500, 2)).copy()
        mu0 += np.arange(500)[:, None] / 4.0
        mu1 = mu0 + [0.25, 0.125]
        X_fit = np.concatenate([mu0 + residuals, mu1 + residuals])
        y_fit = np.repeat([0, 1], len(residuals))
        means = np.stack([mu0, mu1])
        midpoint = ((mu0 + mu1) / 2.0)[None, :, :]
        models = [
            fit_matched_filter(X_fit, y_fit),
            fit_boxcar(X_fit, y_fit),
            fit_lda(X_fit, y_fit, n_bins=32, shrinkage=0.1),
            fit_lda(X_fit, y_fit, n_bins=None, shrinkage=0.1),
        ]
        for model in models:
            with self.subTest(method=model.metadata["method"], features=model.metadata["fit"]["n_features"]):
                scores = model.decision_function(means)
                self.assertTrue(np.all(np.isfinite(scores)))
                self.assertTrue(np.isfinite(model.bias))
                self.assertGreater(abs(model.bias), 1e6)
                self.assertLess(scores[0], 0)
                self.assertGreater(scores[1], 0)
                # Allow cancellation error relative to the large intercept.
                np.testing.assert_allclose(scores[0], -scores[1], rtol=1e-6, atol=1e-3)
                self.assertLess(abs(model.decision_function(midpoint)[0]), 1e-3)
                np.testing.assert_array_equal(model.predict(means), [0, 1])

    def test_covariance_direction_rejects_correlated_common_mode_noise(self):
        # The state displacement is along I; large shared I/Q noise makes a
        # mean-difference filter unreliable. Covariance discrimination can
        # subtract Q to remove that nuisance, leaving the small orthogonal noise.
        fit_noise = np.array([[a + b, a - b] for a in (-5.0, 5.0) for b in (-0.05, 0.05)])
        test_noise = np.array([[a + b, a - b] for a in (-4.0, 4.0) for b in (-0.04, 0.04)])
        y = np.repeat([0, 1], 4)
        X_fit = np.concatenate([fit_noise, fit_noise + [1.0, 0.0]])[:, None, :]
        X_test = np.concatenate([test_noise, test_noise + [1.0, 0.0]])[:, None, :]
        matched = fit_matched_filter(X_fit, y)
        lda = fit_lda(X_fit, y, n_bins=1, shrinkage=0.01)
        self.assertEqual(balanced_error(matched, X_test, y), 0.5)
        self.assertEqual(balanced_error(lda, X_test, y), 0.0)
        self.assertLess(lda.sample_weights[0, 1], 0)

    def test_bin_sum_and_direct_sample_scores_are_equivalent(self):
        rng = np.random.default_rng(27)
        X_fit = rng.normal(size=(60, 11, 2))
        y = np.tile([0, 1], 30)
        X_fit[y == 1, :, 0] += 0.3
        model = fit_lda(X_fit, y, n_bins=4, shrinkage=0.1)
        X_test = rng.normal(size=(17, 11, 2))
        edges = model.configuration["bin_edges"]
        binned_score = np.full(len(X_test), model.bias)
        for lo, hi in zip(edges[:-1], edges[1:]):
            np.testing.assert_array_equal(model.sample_weights[lo:hi], np.broadcast_to(model.sample_weights[lo], (hi - lo, 2)))
            binned_score += X_test[:, lo:hi].sum(axis=1) @ model.sample_weights[lo]
        np.testing.assert_allclose(model.decision_function(X_test), binned_score, atol=1e-12)
        self.assertEqual(edges, [0, 2, 5, 8, 11])

    def test_boxcar_is_a_uniform_temporal_sum_inside_fixed_window(self):
        rng = np.random.default_rng(9)
        X_fit = rng.normal(size=(40, 7, 2))
        y = np.tile([0, 1], 20)
        X_fit[y == 1, 2:5, 0] += 1.0
        model = fit_boxcar(X_fit, y, start=2, end=5)
        np.testing.assert_array_equal(model.sample_weights[:2], 0)
        np.testing.assert_array_equal(model.sample_weights[5:], 0)
        expected = X_fit[:, 2:5].sum(axis=1) @ model.sample_weights[2] + model.bias
        np.testing.assert_allclose(model.decision_function(X_fit), expected, atol=1e-12)


class TestSelectionIntegrity(unittest.TestCase):
    def setUp(self):
        self.y = np.repeat([0, 1], 4)
        self.X = np.zeros((8, 4, 2))
        self.X[self.y == 1, :, 0] = 2.0

    def test_boxcar_selection_uses_validation_but_keeps_fit_threshold(self):
        X_val = self.X.copy()
        X_val[:, 0, :] = 1000.0  # This candidate loses state information.
        model = select_optimized_boxcar(self.X, self.y, X_val, self.y, window_grid=[(0, 1), (2, 3)])
        reference = fit_boxcar(self.X, self.y, 2, 3)
        self.assertEqual(model.configuration["start"], 2)
        np.testing.assert_array_equal(model.sample_weights, reference.sample_weights)
        self.assertEqual(model.bias, reference.bias)
        self.assertEqual(model.metadata["fit"]["n_shots"], 8)
        self.assertFalse(model.metadata["selection"]["refit_on_validation"])
        self.assertFalse(model.metadata["selection"]["threshold_tuned_on_validation"])
        self.assertEqual(len(model.metadata["selection"]["candidates"]), 2)

    def test_changing_validation_labels_does_not_change_single_candidate_fit(self):
        kwargs = {"window_grid": [(0, 2)]}
        first = select_optimized_boxcar(self.X, self.y, self.X, self.y, **kwargs)
        second = select_optimized_boxcar(self.X, self.y, self.X, 1 - self.y, **kwargs)
        np.testing.assert_array_equal(first.sample_weights, second.sample_weights)
        self.assertEqual(first.bias, second.bias)
        self.assertEqual(first.metadata["selection"]["candidates"][0]["balanced_error"], 0.0)
        self.assertEqual(second.metadata["selection"]["candidates"][0]["balanced_error"], 1.0)

    def test_boxcar_exact_ties_choose_shorter_then_earlier(self):
        model = select_optimized_boxcar(self.X, self.y, self.X, self.y, window_grid=[(1, 4), (2, 3), (0, 1), (0, 4)])
        self.assertEqual((model.configuration["start"], model.configuration["end"]), (0, 1))

    def test_lda_exact_ties_choose_fewer_bins_then_greater_shrinkage(self):
        model = select_lda(self.X, self.y, self.X, self.y, n_bins_candidates=[4, 2, 1], shrinkage_candidates=[0.01, 1.0, 0.1])
        self.assertEqual(model.configuration["n_bins"], 1)
        self.assertEqual(model.configuration["shrinkage"], 1.0)
        reference = fit_lda(self.X, self.y, 1, 1.0)
        np.testing.assert_array_equal(model.sample_weights, reference.sample_weights)
        self.assertEqual(model.bias, reference.bias)
        self.assertEqual(len(model.metadata["selection"]["candidates"]), 9)
        json.dumps(model.metadata, allow_nan=False)

    def test_lda_final_tie_preserves_supplied_candidate_order(self):
        first = select_lda(self.X, self.y, self.X, self.y, n_bins_candidates=[None, 4], shrinkage_candidates=[0.1])
        second = select_lda(self.X, self.y, self.X, self.y, n_bins_candidates=[4, None], shrinkage_candidates=[0.1])
        self.assertEqual(first.configuration["feature_mode"], "full_sample")
        self.assertEqual(second.configuration["feature_mode"], "contiguous_bin_sums")

    def test_rank_deficient_and_zero_covariance_fits_are_finite(self):
        X = np.repeat(self.X, 2, axis=1)
        for shrinkage in (0, 0.01, 0.1, 0.5, 1):
            model = fit_lda(X, self.y, n_bins=None, shrinkage=shrinkage)
            self.assertTrue(np.all(np.isfinite(model.decision_function(X))))
            np.testing.assert_array_equal(model.predict(X), self.y)
        identical = fit_lda(np.zeros_like(X), self.y, n_bins=2)
        np.testing.assert_array_equal(identical.predict(X), np.ones(len(X), dtype=int))
        self.assertTrue(identical.metadata["fit"]["zero_covariance_identity_fallback"])

    def test_nonzero_rank_deficient_covariance_uses_finite_regularization(self):
        noise = np.tile(np.array([-1.0, -0.5, 0.5, 1.0]), 2)
        X = self.X + noise[:, None, None]
        model = fit_lda(X, self.y, n_bins=4, shrinkage=0.0)
        self.assertFalse(model.metadata["fit"]["zero_covariance_identity_fallback"])
        self.assertGreater(model.metadata["fit"]["relative_diagonal_floor"], 0)
        self.assertTrue(np.all(np.isfinite(model.decision_function(X))))
        np.testing.assert_array_equal(model.predict(X), self.y)

    def test_default_grid_handles_short_records(self):
        model = select_lda(self.X, self.y, self.X, self.y)
        self.assertEqual(len(model.metadata["selection"]["candidates"]), 12)
        boxcar = select_optimized_boxcar(self.X, self.y, self.X, self.y)
        self.assertEqual(len(boxcar.metadata["selection"]["candidates"]), 10)


class TestInputContract(unittest.TestCase):
    def setUp(self):
        self.X = np.zeros((4, 3, 2), dtype=np.float64)
        self.y = np.array([0, 0, 1, 1])

    def test_invalid_records_and_labels_are_rejected(self):
        invalid_X = [self.X[:, :, 0], self.X[:, :, :1], self.X[:0], self.X[:, :0], self.X.astype(complex), np.full_like(self.X, np.nan)]
        for X in invalid_X:
            with self.subTest(shape=X.shape, dtype=str(X.dtype)), self.assertRaises(ValueError):
                fit_matched_filter(X, self.y)
        invalid_y = [self.y[:, None], self.y[:3], [0, 0, 0, 0], [0, 1, 2, 1], [0, 1, np.nan, 1], ["0", "0", "1", "1"]]
        for y in invalid_y:
            with self.subTest(y=str(y)), self.assertRaises(ValueError):
                fit_matched_filter(self.X, y)

    def test_invalid_windows_bins_and_shrinkage_are_rejected(self):
        for start, end in [(-1, 2), (1, 1), (0, 4), (0.5, 2), (False, 2)]:
            with self.subTest(window=(start, end)), self.assertRaises(ValueError):
                fit_boxcar(self.X, self.y, start, end)
        for count in [0, 4, 1.5, True]:
            with self.subTest(n_bins=count), self.assertRaises(ValueError):
                fit_lda(self.X, self.y, count)
        for shrinkage in [-0.1, 1.1, np.nan]:
            with self.subTest(shrinkage=shrinkage), self.assertRaises(ValueError):
                fit_lda(self.X, self.y, 2, shrinkage)

    def test_selection_and_prediction_enforce_matching_acquisition_lengths(self):
        model = fit_matched_filter(self.X, self.y)
        with self.assertRaises(ValueError):
            model.predict(np.zeros((4, 4, 2)))
        with self.assertRaises(ValueError):
            select_lda(self.X, self.y, np.zeros((4, 4, 2)), self.y)
        with self.assertRaises(ValueError):
            select_optimized_boxcar(self.X, self.y, self.X, self.y, window_grid=[])
        with self.assertRaises(ValueError):
            select_lda(self.X, self.y, self.X, self.y, n_bins_candidates=[])

    def test_model_arrays_are_float64_and_do_not_alias_inputs(self):
        weights = np.ones((3, 2), dtype=np.float32)
        model = LinearReadout(weights, -1.0)
        weights[:] = 0
        self.assertEqual(model.sample_weights.dtype, np.dtype("float64"))
        np.testing.assert_array_equal(model.sample_weights, 1)
        with self.assertRaises(ValueError):
            model.sample_weights[0, 0] = 1


if __name__ == "__main__":
    unittest.main()
