"""Synthetic transport/runner integration checks; not experimental evidence."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from qubit_readout_lab import data
from qubit_readout_lab.experiment import run


class PipelineTests(unittest.TestCase):
    def fixture(self, cache):
        config = {"experiment_id": "synthetic-integration-only", "evidence_kind": "synthetic_test", "seed": 5, "training_cache": {"block_rows": 8, "n_blocks": 2}, "test_cache": {"block_rows": 8, "n_blocks": 2}, "fit_per_class": 3, "selection_per_class": 2, "test_per_class": 3, "acquisition_pairs": 6, "pair_period_ns_nominal": 3.25, "boxcar_starts": [0, 1], "boxcar_ends": [4, 6], "reference_window": [1, 6], "boxcar_shrinkage": .1, "lda_bins": [1, 2], "lda_shrinkage": [.1, 1.0], "bootstrap": {"resamples": 100, "confidence": .95, "seed": 6}}
        rng = np.random.default_rng(12)
        y = np.tile([0, 1], 8)
        plan = data.make_plan(config, y, y)
        catalog, ranges, original = {}, [], {}
        for split in ["train", "test"]:
            values = rng.normal(size=(16, 770, 2)) + 2 * y[:, None, None] - 1
            original[split] = values
            label_path = cache / ("y_" + split + ".npy")
            np.save(label_path, y.astype("<f8"), allow_pickle=False)
            catalog["y_" + split] = {"filename": label_path.name, "bytes": label_path.stat().st_size, "shape": [16], "md5": hashlib.md5(label_path.read_bytes()).hexdigest()}
            catalog["X_" + split] = {"filename": "X_" + split + ".npy", "bytes": 128 + 16 * 1540 * 8, "shape": [16, 1540]}
            for a, b in plan["blocks"][split]:
                path = cache / ("%s_rows_%d_%d.bin" % (split, a, b))
                raw = values[a:b].astype("<f8").tobytes()
                path.write_bytes(raw)
                meta = {"source_url": data.RECORD + "/files/X_" + split + ".npy?download=1", "start": 128 + a * 1540 * 8, "end": 128 + b * 1540 * 8 - 1, "source_bytes": catalog["X_" + split]["bytes"], "sha256": hashlib.sha256(raw).hexdigest()}
                data.write_json(path.with_name(path.name + ".json"), meta)
                ranges.append(dict(meta, source_split=split, row_start=a, row_end_exclusive=b))
        data.write_json(cache / "download-plan.json", plan)
        data.write_json(cache / "source-evidence.json", {"plan_sha256": plan["plan_sha256"], "waveform_ranges": ranges})
        return config, catalog, original

    def test_native_values_survive_adapter_and_provenance_changes_fail(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            config, catalog, original = self.fixture(root)
            with patch.dict(data.CATALOG, catalog, clear=True):
                X, y, ids = data.load_role(config, root, "fit")
                np.testing.assert_array_equal(X, original["train"][ids, :6, :])
                self.assertTrue((X < 0).any())
                label_path = root / catalog["y_train"]["filename"]
                label_path.write_bytes(label_path.read_bytes()[:-1] + b"x")
                with self.assertRaisesRegex(ValueError, "Label bytes"):
                    data.load_role(config, root, "fit")
            plan = json.loads((root / "download-plan.json").read_text())
            plan["roles"]["fit"]["row_ids"][0] += 1
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                data.verify_plan(plan, config)

    def test_end_to_end_freezes_models_before_test_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cache, output = root / "cache", root / "report"
            cache.mkdir()
            config, catalog, original = self.fixture(cache)
            real_load = data.load_role
            calls = []
            def observed_load(c, path, role):
                if role == "test":
                    self.assertTrue((output / "frozen-float-models.json").exists())
                    events = json.loads((output / "events.json").read_text())
                    self.assertEqual(events[-1]["stage"], "models_frozen_before_test_load")
                calls.append(role)
                return real_load(c, path, role)
            with patch.dict(data.CATALOG, catalog, clear=True), patch("qubit_readout_lab.experiment.load_role", side_effect=observed_load):
                result = run(config, cache, output)
                self.assertEqual(calls, ["fit", "selection", "test"])
                self.assertEqual(len(result["comparison"]["metrics_by_model"]), 5)
                self.assertIn("6 I/Q pairs", (output / "report.html").read_text())
                with self.assertRaisesRegex(ValueError, "overwrite"):
                    run(config, cache, output)
            self.assertEqual(result["label_accounting"]["allowance_per_class"], 5)
            self.assertEqual(result["label_accounting"]["calibration_model_fits"], 11)


if __name__ == "__main__":
    unittest.main()
