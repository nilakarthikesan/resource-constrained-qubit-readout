import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from qubit_readout_lab.data import fetch_range, integrity_summary, make_plan, parse_npy_header


class Response(io.BytesIO):
    def __init__(self, content, status=206, content_range="bytes 2-5/10"):
        super().__init__(content)
        self.status = status
        self.headers = {"Content-Range": content_range, "Content-Length": str(len(content))}


class DataTests(unittest.TestCase):
    def test_numeric_header_and_unsafe_dtype_rejection(self):
        f = io.BytesIO()
        np.save(f, np.ones((3, 1540), dtype="<f8"), allow_pickle=False)
        parsed = parse_npy_header(f.getvalue()[:128])
        self.assertEqual(parsed["shape"], [3, 1540])
        self.assertEqual(parsed["data_offset"], 128)
        for bad in [b"garbage", f.getvalue()[:20], f.getvalue()[:128].replace(b"<f8", b"|O8")]:
            with self.assertRaises(ValueError):
                parse_npy_header(bad)

    def test_range_identity_cache_and_tamper_rejection(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "block"
            with patch("qubit_readout_lab.data.urlopen", return_value=Response(b"2345")) as get:
                meta = fetch_range("https://example.org/data", 2, 5, 10, p)
                self.assertEqual(meta["received_bytes"], 4)
                again = fetch_range("https://example.org/data", 2, 5, 10, p)
                self.assertEqual(meta, again)
                self.assertEqual(get.call_count, 1)
            p.write_bytes(b"xxxx")
            with self.assertRaisesRegex(ValueError, "integrity"):
                fetch_range("https://example.org/data", 2, 5, 10, p)

    def test_range_rejects_200_wrong_range_and_truncation(self):
        for response in [Response(b"2345", 200), Response(b"2345", 206, "bytes 0-3/10"), Response(b"234")]:
            with tempfile.TemporaryDirectory() as td:
                with patch("qubit_readout_lab.data.urlopen", return_value=response):
                    with self.assertRaises(ValueError):
                        fetch_range("https://example.org/data", 2, 5, 10, Path(td) / "x")

    def test_frozen_plan_is_disjoint_stratified_and_deterministic(self):
        config = {"seed": 7, "training_cache": {"block_rows": 8, "n_blocks": 8}, "test_cache": {"block_rows": 8, "n_blocks": 8}, "fit_per_class": 8, "selection_per_class": 4, "test_per_class": 6}
        y = np.tile([0, 1], 100)
        plan = make_plan(config, y, y)
        self.assertEqual(plan, make_plan(config, y, y))
        fit, selection = plan["roles"]["fit"]["row_ids"], plan["roles"]["selection"]["row_ids"]
        self.assertFalse(set(fit) & set(selection))
        self.assertEqual(np.bincount(y[fit]).tolist(), [8, 8])
        self.assertEqual(np.bincount(y[selection]).tolist(), [4, 4])
        self.assertEqual(len(plan["roles"]["test"]["row_ids"]), 12)
        with self.assertRaisesRegex(ValueError, "insufficient"):
            make_plan(config, np.zeros(200, dtype=int), y)

    def test_duplicates_detected_without_conflating_split_row_numbers(self):
        X = np.arange(12.0).reshape(2, 3, 2)
        roles = {"fit": (X, np.array([0, 1]), np.array([1, 2])), "test": (X[:1].copy(), np.array([0]), np.array([1]))}
        summary = integrity_summary(roles)
        self.assertEqual(len(summary["exact_duplicate_acquisition_records"]), 1)
        self.assertEqual(summary["exact_duplicate_acquisition_records"][0]["previous_role"], "fit")


if __name__ == "__main__":
    unittest.main()
