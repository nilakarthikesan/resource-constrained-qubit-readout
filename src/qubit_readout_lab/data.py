"""Audited, disk-bounded HTTP-range access to the public QICK release.

Waveform subsets have range SHA-256 integrity, not whole-file MD5 validation.
Numeric records are preserved; no unsigned conversion, volts scaling or pickle.
"""

import ast
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import io
import json
from pathlib import Path
import shutil
import struct
import time
from typing import Any, Dict
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import numpy as np


RECORD = "https://zenodo.org/records/14427490"
CATALOG = {
    "X_train": {"filename": "0528_X_train_0_770.npy", "shape": [900000, 1540], "bytes": 11088000128, "md5": "44a2e9d9d28284f257e18578ac6c3af4"},
    "X_test": {"filename": "0528_X_test_0_770.npy", "shape": [100000, 1540], "bytes": 1232000128, "md5": "1616ed987b5bbb279cbe25d23f0e4b09"},
    "y_train": {"filename": "0528_y_train_0_770.npy", "shape": [900000], "bytes": 7200128, "md5": "6e88a8afc3c75d45942f12a1350250eb"},
    "y_test": {"filename": "0528_y_test_0_770.npy", "shape": [100000], "bytes": 800128, "md5": "74f5f7ddd92fa414ef518ee7dba4f1b6"},
}


def canonical_hash(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".part")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    tmp.replace(path)


def parse_npy_header(raw: bytes) -> Dict[str, Any]:
    """Parse a bounded numeric NPY v1 header without executing any payload."""
    if raw[:8] != b"\x93NUMPY\x01\x00" or len(raw) < 10:
        raise ValueError("Expected NPY v1.0 header")
    length = struct.unpack("<H", raw[8:10])[0]
    offset = 10 + length
    if length > 4096 or offset > len(raw):
        raise ValueError("Incomplete or oversized NPY header")
    header = ast.literal_eval(raw[10:offset].decode("latin1").strip())
    if header.get("descr") != "<f8" or header.get("fortran_order") is not False:
        raise ValueError("Expected little-endian float64 C-order data")
    shape = header.get("shape")
    if not isinstance(shape, tuple) or not shape or any(type(n) is not int or n <= 0 for n in shape):
        raise ValueError("Invalid numeric shape")
    return {"shape": list(shape), "dtype": "<f8", "data_offset": offset, "fortran_order": False}


def fetch_range(url, start, end, total_bytes, cache_path, timeout=45, retries=3):
    """Get an exact inclusive range; reject silent full-file or stale responses."""
    if not (0 <= start <= end < total_bytes):
        raise ValueError("Invalid byte range")
    cache_path = Path(cache_path)
    meta_path = cache_path.with_name(cache_path.name + ".json")
    expected = end - start + 1
    identity = {"source_url": url, "start": start, "end": end, "source_bytes": total_bytes}
    if cache_path.exists() and meta_path.exists():
        meta = json.loads(meta_path.read_text())
        raw = cache_path.read_bytes()
        if all(meta.get(k) == v for k, v in identity.items()) and len(raw) == expected and hashlib.sha256(raw).hexdigest() == meta.get("sha256"):
            return meta
        raise ValueError("Cached range failed integrity/identity check: " + str(cache_path))
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    # Unique query makes each byte-range identity explicit to intervening caches.
    request_url = url + ("&" if "?" in url else "?") + "qrl_range=%d-%d" % (start, end)
    last = None
    for attempt in range(retries):
        try:
            req = Request(request_url, headers={"Range": "bytes=%d-%d" % (start, end), "Accept-Encoding": "identity", "User-Agent": "qubit-readout-lab/0.1"})
            with urlopen(req, timeout=timeout) as response:
                content_range = "bytes %d-%d/%d" % (start, end, total_bytes)
                if response.status != 206 or response.headers.get("Content-Range") != content_range:
                    raise ValueError("Server did not honor exact range: status=%s range=%s" % (response.status, response.headers.get("Content-Range")))
                length = response.headers.get("Content-Length")
                if length is not None and int(length) != expected:
                    raise ValueError("Unexpected response length")
                raw = response.read(expected + 1)
                if len(raw) != expected:
                    raise ValueError("Truncated or oversized response")
                meta = dict(identity, received_bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), http_status=response.status, content_range=content_range, etag=response.headers.get("ETag"), retrieved_at_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
            tmp = cache_path.with_name(cache_path.name + ".part")
            tmp.write_bytes(raw)
            tmp.replace(cache_path)
            write_json(meta_path, meta)
            return meta
        except (HTTPError, URLError, TimeoutError, OSError) as exc:
            last = exc
            if attempt + 1 < retries:
                time.sleep(1 + attempt)
    raise RuntimeError("Range download failed: %s" % url) from last


def source_url(key):
    return RECORD + "/files/" + CATALOG[key]["filename"] + "?download=1"


def download_labels(cache, split):
    key = "y_" + split
    info = CATALOG[key]
    path = Path(cache) / info["filename"]
    meta = fetch_range(source_url(key), 0, info["bytes"] - 1, info["bytes"], path)
    raw = path.read_bytes()
    if hashlib.md5(raw).hexdigest() != info["md5"]:
        raise ValueError("Published whole-label-file MD5 mismatch")
    if parse_npy_header(raw[:128])["shape"] != info["shape"]:
        raise ValueError("Label header disagrees with catalog")
    y = np.load(io.BytesIO(raw), allow_pickle=False)
    if y.shape != tuple(info["shape"]) or not np.isin(y, [0.0, 1.0]).all():
        raise ValueError("Expected finite binary preparation labels")
    return y.astype(np.int8), dict(meta, whole_file_md5_verified=True, published_md5=info["md5"])


def make_plan(config, y_train, y_test):
    """Freeze source blocks and stratified role IDs before fetching waveforms."""
    rng = np.random.default_rng(config["seed"])
    plan = {"config_sha256": canonical_hash(config), "source_record": RECORD, "license": "CC-BY-4.0", "blocks": {}, "roles": {}}
    pools = {}
    for split, y in [("train", y_train), ("test", y_test)]:
        c = config["training_cache" if split == "train" else "test_cache"]
        size, count = c["block_rows"], c["n_blocks"]
        available = len(y) // size
        if count > available:
            raise ValueError("Not enough complete source blocks")
        numbers = np.sort(rng.choice(available, size=count, replace=False))
        blocks = [[int(n * size), int((n + 1) * size)] for n in numbers]
        plan["blocks"][split] = blocks
        pools[split] = np.concatenate([np.arange(a, b, dtype=np.int64) for a, b in blocks])
    draws = np.random.default_rng(config["seed"] + 1)
    fit, selection, test = [], [], []
    for label in [0, 1]:
        train_ids = pools["train"][y_train[pools["train"]] == label]
        need = config["fit_per_class"] + config["selection_per_class"]
        if len(train_ids) < need:
            raise ValueError("Frozen source pool has insufficient calibration labels; halt, do not adapt selection")
        chosen = draws.choice(train_ids, size=need, replace=False)
        fit.extend(chosen[:config["fit_per_class"]].tolist())
        selection.extend(chosen[config["fit_per_class"]:].tolist())
        test_ids = pools["test"][y_test[pools["test"]] == label]
        if len(test_ids) < config["test_per_class"]:
            raise ValueError("Frozen source pool has insufficient evaluation labels; halt")
        test.extend(draws.choice(test_ids, size=config["test_per_class"], replace=False).tolist())
    plan["roles"] = {"fit": {"source_split": "train", "row_ids": sorted(fit)}, "selection": {"source_split": "train", "row_ids": sorted(selection)}, "test": {"source_split": "test", "row_ids": sorted(test)}}
    plan["plan_sha256"] = canonical_hash(plan)
    return plan


def verify_plan(plan, config):
    content = {k: v for k, v in plan.items() if k != "plan_sha256"}
    if canonical_hash(content) != plan.get("plan_sha256") or plan.get("config_sha256") != canonical_hash(config):
        raise ValueError("Frozen source plan/configuration hash mismatch")
    fit = set(plan["roles"]["fit"]["row_ids"])
    selection = set(plan["roles"]["selection"]["row_ids"])
    if fit & selection:
        raise ValueError("FIT/SELECTION source IDs overlap")


def prepare(config, cache, workers=3):
    cache = Path(cache)
    cache.mkdir(parents=True, exist_ok=True)
    estimate = sum(config[k]["block_rows"] * config[k]["n_blocks"] * 1540 * 8 for k in ["training_cache", "test_cache"])
    if shutil.disk_usage(cache).free < estimate + 256_000_000:
        raise ValueError("Insufficient disk headroom for bounded cache")
    labels, label_meta = {}, {}
    for split in ["train", "test"]:
        labels[split], label_meta[split] = download_labels(cache, split)
    plan = make_plan(config, labels["train"], labels["test"])
    plan_path = cache / "download-plan.json"
    if plan_path.exists() and json.loads(plan_path.read_text()) != plan:
        raise ValueError("Existing download plan differs; choose a new cache directory")
    write_json(plan_path, plan)  # Written BEFORE any waveform range request.
    evidence = {"plan_sha256": plan["plan_sha256"], "labels": label_meta, "headers": {}, "waveform_ranges": [], "whole_waveform_md5_verified": False}
    jobs = []
    for split in ["train", "test"]:
        key, info = "X_" + split, CATALOG["X_" + split]
        header_path = cache / (info["filename"] + ".header")
        evidence["headers"][split] = fetch_range(source_url(key), 0, 127, info["bytes"], header_path)
        header = parse_npy_header(header_path.read_bytes())
        if header["shape"] != info["shape"] or header["data_offset"] != 128:
            raise ValueError("Waveform header changed; stop before conversion")
        for a, b in plan["blocks"][split]:
            path = cache / ("%s_rows_%d_%d.bin" % (split, a, b))
            jobs.append((split, a, b, path, source_url(key), 128 + a * 1540 * 8, 128 + b * 1540 * 8 - 1, info["bytes"]))
    def fetch_job(job):
        split, a, b, path, url, start, end, total = job
        result = fetch_range(url, start, end, total, path)
        return dict(result, source_split=split, row_start=a, row_end_exclusive=b, cache_file=path.name)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        pending = [pool.submit(fetch_job, j) for j in jobs]
        for future in as_completed(pending):
            item = future.result()
            evidence["waveform_ranges"].append(item)
            print("cached %s rows [%d,%d)" % (item["source_split"], item["row_start"], item["row_end_exclusive"]), flush=True)
    evidence["waveform_ranges"].sort(key=lambda r: (r["source_split"], r["row_start"]))
    evidence["cached_waveform_bytes"] = sum(r["received_bytes"] for r in evidence["waveform_ranges"])
    evidence["source_catalog"] = CATALOG
    write_json(cache / "source-evidence.json", evidence)
    return plan, evidence


def load_role(config, cache, role):
    """Load one declared role; the runner delays test loading until model freeze."""
    cache = Path(cache)
    plan = json.loads((cache / "download-plan.json").read_text())
    verify_plan(plan, config)
    evidence = json.loads((cache / "source-evidence.json").read_text())
    if evidence["plan_sha256"] != plan["plan_sha256"]:
        raise ValueError("Source evidence does not match frozen source plan")
    declared = plan["roles"][role]
    split = declared["source_split"]
    ids = np.asarray(declared["row_ids"], dtype=np.int64)
    pairs = config["acquisition_pairs"]
    if not 1 <= pairs <= 770:
        raise ValueError("Acquisition pair limit invalid")
    X = np.empty((len(ids), pairs, 2), dtype=np.float64)
    assigned = np.zeros(len(ids), dtype=bool)
    for a, b in plan["blocks"][split]:
        target = np.flatnonzero((ids >= a) & (ids < b))
        if len(target):
            path = cache / ("%s_rows_%d_%d.bin" % (split, a, b))
            meta = json.loads(path.with_name(path.name + ".json").read_text())
            source_info = CATALOG["X_" + split]
            identity = {"source_url": source_url("X_" + split), "start": 128 + a * 1540 * 8, "end": 128 + b * 1540 * 8 - 1, "source_bytes": source_info["bytes"]}
            if any(meta.get(k) != v for k, v in identity.items()):
                raise ValueError("Cached range has the wrong source/row identity")
            declared_ranges = [r for r in evidence["waveform_ranges"] if r["source_split"] == split and r["row_start"] == a and r["row_end_exclusive"] == b]
            if len(declared_ranges) != 1 or meta["sha256"] != declared_ranges[0]["sha256"]:
                raise ValueError("Cached range metadata disagrees with source evidence")
            # Verify every reused byte before analysis; metadata-only checks are insufficient.
            if hashlib.sha256(path.read_bytes()).hexdigest() != meta["sha256"]:
                raise ValueError("Range hash changed after download")
            values = np.memmap(path, dtype="<f8", mode="r", shape=(b - a, 770, 2))
            X[target] = values[ids[target] - a, :pairs, :]
            assigned[target] = True
    label_info = CATALOG["y_" + split]
    label_path = cache / label_info["filename"]
    if hashlib.md5(label_path.read_bytes()).hexdigest() != label_info["md5"]:
        raise ValueError("Label bytes changed after download")
    y_all = np.load(label_path, allow_pickle=False)
    y = y_all[ids].astype(np.int8)
    if not assigned.all() or not np.isfinite(X).all():
        raise ValueError("Incomplete or nonfinite selected records")
    return X, y, ids


def record_hashes(X):
    """Exact selected-acquisition duplicates, invariant to signed-zero spelling."""
    return [hashlib.sha256(np.where(row == 0.0, 0.0, row).astype("<f8").tobytes()).hexdigest() for row in X]


def integrity_summary(roles):
    summaries, seen, overlaps = {}, {}, []
    for role, (X, y, ids) in roles.items():
        hashes = record_hashes(X)
        summaries[role] = {"shots": len(y), "class_counts": {str(c): int(np.sum(y == c)) for c in [0, 1]}, "shape": list(X.shape), "min": float(X.min()), "max": float(X.max()), "finite": bool(np.isfinite(X).all()), "integer_valued": bool(np.equal(X, np.rint(X)).all()), "unique_records": len(set(hashes)), "source_row_ids_sha256": canonical_hash(ids.tolist())}
        for h, source_id in zip(hashes, ids):
            if h in seen:
                overlaps.append({"previous_role": seen[h][0], "previous_source_row": seen[h][1], "role": role, "source_row": int(source_id)})
            else:
                seen[h] = (role, int(source_id))
    return {"roles": summaries, "exact_duplicate_acquisition_records": overlaps, "session_independence": "unknown", "duplicate_scope": "exact numeric equality over the selected first acquisition_pairs I/Q pairs; no near-duplicate or session-independence guarantee"}
