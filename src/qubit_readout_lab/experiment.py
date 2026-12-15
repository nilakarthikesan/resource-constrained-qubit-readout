"""Frozen M1 comparison: fit/select, save models, then load the test role."""

from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path
import platform
import subprocess
import time

import numpy as np

from .baselines import fit_boxcar, fit_matched_filter, select_lda, select_optimized_boxcar
from .data import canonical_hash, integrity_summary, load_role, verify_plan, write_json
from .metrics import compare_models_to_boxcar


def _stamp():
    return datetime.now(timezone.utc).isoformat()


def _source_revision():
    root = Path(__file__).resolve().parents[2]
    sources = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob("*.py"))}
    try:
        git = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, stderr=subprocess.DEVNULL, text=True).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        git = None
    return {"git_head_at_run": git, "source_sha256": sources, "python": platform.python_version(), "numpy": np.__version__, "platform": platform.platform()}


def _cost(name, model):
    n = len(model.sample_weights)
    config = model.configuration
    if "n_bins" in config:
        r = config["n_bins"]
        coefficients = 2 * r
        additions, multiplications = 2 * (n - r) + (2 * r - 1), 2 * r
        realization = "contiguous-bin sums then weighted reduction"
    elif "start" in config:
        length = config["end"] - config["start"]
        coefficients = 2
        additions, multiplications = 2 * (length - 1) + 1, 2
        realization = "two window sums then I/Q projection"
    else:
        coefficients = 2 * n
        additions, multiplications = 2 * n - 1, 2 * n
        realization = "direct full-temporal weighted reduction"
    return {"evidence": "analytic_algorithm_counts_only", "realization": realization, "learned_real_coefficients_excluding_bias": coefficients, "bias_scalars": 1, "two_bank_float64_coefficient_and_bias_bytes": 2 * (coefficients + 1) * 8, "multiplications_per_shot": multiplications, "additions_per_shot_excluding_bias": additions, "excluded": ["configuration/integrity fields", "bin and score accumulators", "input/output FIFOs", "target mapping and all controller resources"], "hardware_latency_or_area": None}


def _configuration_text(name, model):
    c = model["metadata"]["configuration"]
    if "n_bins" in c:
        return "%d bins; shrinkage %.2g" % (c["n_bins"], c["shrinkage"])
    if "start" in c:
        return "pairs [%d,%d); shrinkage %.2g" % (c["start"], c["end"], c["shrinkage"])
    return "mean difference over [0,%d)" % c["n_time"]


def render_reports(result, output):
    output = Path(output)
    config = result["config"]
    pairs = config["acquisition_pairs"]
    nominal_us = pairs * config["pair_period_ns_nominal"] / 1000
    accounting = result["label_accounting"]
    counts_text = "%d FIT + %d SELECTION preparation labels per class (%d total allowance). TEST contains %d shots per class (%d total). All decisions use at most the first %d I/Q pairs; %.3f µs is only a nominal paper-clock conversion." % (accounting["fit_per_class"], accounting["selection_per_class"], 2 * accounting["allowance_per_class"], accounting["test_per_class"], 2 * accounting["test_per_class"], pairs, nominal_us)
    n_windows = len(result["frozen_models"]["optimized_boxcar"]["metadata"]["selection"]["candidates"])
    n_lda = len(result["frozen_models"]["shrinkage_lda"]["metadata"]["selection"]["candidates"])
    rows = []
    for name, model in result["frozen_models"].items():
        m = result["comparison"]["metrics_by_model"][name]
        delta = result["comparison"]["comparisons_to_boxcar"][name]
        interval = delta["interval"]
        cost = result["analytic_cost"][name]
        rows.append([name, _configuration_text(name, model), "%.3f%%" % (100 * m["balanced_fidelity"]), "%.3f%%" % (100 * m["per_class"]["0"]["error_rate"]), "%.3f%%" % (100 * m["per_class"]["1"]["error_rate"]), "%+.3f [%+.3f, %+.3f]" % (100 * delta["estimate"], 100 * interval["low"], 100 * interval["high"]), str(cost["learned_real_coefficients_excluding_bias"])])
    head = ["Method", "Selected configuration", "Balanced fidelity", "Error: prepared 0", "Error: prepared 1", "Error difference vs optimized boxcar, pp [95% CI]", "Real coefficients (no bias)"]
    intro = [
        "# QICK subset baseline report — M1",
        "",
        "Offline replay of real experimental records. No hardware validation, drift result, quantization result or exact full-paper reproduction.",
        "",
        "**Experiment:** `%s` · config SHA-256 `%s`." % (result["experiment_id"], result["config_sha256"]),
        "",
        counts_text + " Values remain native signed float64.",
        "",
        "Boxcar directions and all thresholds are FIT-only. Optimized windows and LDA bin/shrinkage settings use SELECTION only, with no refit. Models were written and hashed before TEST loading. %d boxcar windows and %d LDA configurations were considered. Models with fixed configurations do not use the selection labels but receive the same allowance; actual consumption is reported separately." % (n_windows, n_lda),
        "",
    ]
    md = intro + ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    md += ["| " + " | ".join(row) + " |" for row in rows]
    md += [
        "",
        "Negative error differences favor the named method. Intervals are pointwise, paired, class-stratified iid bootstrap intervals, conditional on this subset and fixed fitted models. They exclude calibration-fit/selection variability and unknown within-capture temporal correlations; they are not simultaneous evidence of a winning model or across-session generalization.",
        "",
        "## Integrity and provenance",
        "",
        "The two complete label files passed the published MD5 checks. The waveform cache consists of exact HTTP-206 ranges with recorded byte lengths and SHA-256 hashes. The full waveform-file MD5s are **not** verified. Row IDs and source ranges are in `split-manifest.json` and `source-evidence.json`; source values are excluded from Git. Exact duplicates over the selected acquisition window were checked across FIT/SELECTION/TEST.",
        "",
        "Data: [Botao Du, QICK/hls4ml dataset v1](https://zenodo.org/records/14427490), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This report and the floating-point coefficient exports derive from selected records; transformations are I/Q reshaping, acquisition cropping and independently implemented statistical fitting. [Method source](https://arxiv.org/html/2501.14663v1).",
        "",
        "## Interpretation for the team",
        "",
        "This milestone checks that the pipeline, held-out comparison and model handoff are concrete and reproducible. It does not test the full calibration × precision research thesis, establish a product adoption result, or compare against a reproduced neural architecture. Review the source contract, selected windows, class asymmetry and analytic cost before authorizing the next sweep. Do not retune configurations using this test report.",
        "",
        "The coefficient counts describe a possible arithmetic realization, not the storage of the expanded sample-weight arrays used by this reference implementation. Two-bank float64 coefficient storage excludes configuration, accumulators and buffers. No DSP/LUT/BRAM, power or hardware latency result is available.",
        "",
        "## Reproduce",
        "",
        "```sh",
        "PYTHONPATH=src python3 -m qubit_readout_lab prepare --config configs/m1.json --cache data/qick",
        "PYTHONPATH=src python3 -m qubit_readout_lab run --config configs/m1.json --cache data/qick --output reports/m1-reproduced",
        "```",
        "",
        "The second command refuses to overwrite an existing scored report. Predictions and numerical metrics should reproduce under the recorded environment and source hashes; timestamps and wall times will differ. `metrics.json` contains all machine-readable metrics, class intervals, cost assumptions, source/environment hashes and stage events.",
    ]
    (output / "REPORT.md").write_text("\n".join(md) + "\n")
    table = "<table><thead><tr>" + "".join("<th>" + html.escape(h) + "</th>" for h in head) + "</tr></thead><tbody>"
    table += "".join("<tr>" + "".join("<td>" + html.escape(v) + "</td>" for v in row) + "</tr>" for row in rows) + "</tbody></table>"
    page = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>QICK subset baseline — M1</title><style>body{font:16px/1.6 system-ui,sans-serif;background:#f5f6f8;color:#182735;margin:0}main{max-width:1200px;margin:auto;padding:40px 24px}h1{line-height:1.2}p{max-width:90ch}.notice{background:#fff2cd;border-left:4px solid #ab7400;padding:16px}.table{overflow-x:auto;background:white;padding:16px;border-radius:8px}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:12px;border-bottom:1px solid #dce1e5;text-align:left}th{background:#ecf1f6}code{overflow-wrap:anywhere}a{color:#175a9d}</style><main><h1>QICK subset baseline</h1><p>M1 · Real-record offline comparison · native float64</p><p class="notice">Offline data replay only. No measured drift, physical hardware validation, quantization result or exact full-paper reproduction.</p><p>Same acquisition deadline: first <strong>500 I/Q pairs</strong> (nominally 1.625 µs). Calibration allowance: <strong>768 fit + 256 selection shots per prepared class</strong>. Held-out evaluation: <strong>4,096 shots per class</strong>. Models were frozen before test loading.</p><div class="table">""" + table + """</div><p>Negative paired error differences favor the named method. Intervals assume iid shots within each prepared class and are conditional on this fixed capture subset and fitted models. Unknown temporal dependence and calibration/selection variability are not covered; no winning model or across-session result is claimed.</p><h2>What the team can review</h2><p>Inspect the selected window, class-specific errors, and cost of extra coefficients. The table is a baseline comparison for a bounded subset; the precision/calibration sweep and hardware engine are later milestones. Coefficient counts are analytic and exclude buffers, accumulators and configuration.</p><p>Both complete label files passed published MD5s. Exact waveform ranges have local SHA-256 records; full waveform MD5s remain unverified. Source row IDs, split manifest, frozen float models, and full metrics are included beside this report.</p><p>Source: <a href="https://zenodo.org/records/14427490">Botao Du, QICK/hls4ml dataset v1</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Modified by native-value reshaping/cropping and independent statistical fitting.</p><p><a href="REPORT.md">Detailed report and reproduction commands</a> · <a href="metrics.json">Metrics and provenance</a> · <a href="model-selection.json">Selection audit</a></p></main></html>"""
    page = page.replace("Same acquisition deadline: first <strong>500 I/Q pairs</strong> (nominally 1.625 µs). Calibration allowance: <strong>768 fit + 256 selection shots per prepared class</strong>. Held-out evaluation: <strong>4,096 shots per class</strong>.", html.escape(counts_text))
    (output / "report.html").write_text(page)


def run(config, cache, output):
    output, cache = Path(output), Path(cache)
    if output.exists() and any(output.iterdir()):
        raise ValueError("Output is not empty; use a new path rather than overwrite a scored report")
    output.mkdir(parents=True, exist_ok=True)
    events = [{"stage": "started", "at_utc": _stamp()}]
    plan = json.loads((cache / "download-plan.json").read_text())
    evidence = json.loads((cache / "source-evidence.json").read_text())
    verify_plan(plan, config)
    write_json(output / "config.json", config)
    write_json(output / "split-manifest.json", plan)
    write_json(output / "source-evidence.json", evidence)
    fit = load_role(config, cache, "fit")
    selection = load_role(config, cache, "selection")
    preliminary_integrity = integrity_summary({"fit": fit, "selection": selection})
    if preliminary_integrity["exact_duplicate_acquisition_records"]:
        write_json(output / "integrity-failure.json", preliminary_integrity)
        raise ValueError("Duplicate FIT/SELECTION records; stop without scoring")
    X, y, _ = fit
    V, vy, _ = selection
    windows = [(a, b) for a in config["boxcar_starts"] for b in config["boxcar_ends"] if a < b]
    models, timing = {}, {}
    def fit_one(name, function):
        start = time.perf_counter()
        models[name] = function()
        timing[name] = time.perf_counter() - start
    fit_one("full_boxcar", lambda: fit_boxcar(X, y, 0, config["acquisition_pairs"], config["boxcar_shrinkage"]))
    fit_one("reference_boxcar", lambda: fit_boxcar(X, y, *config["reference_window"], shrinkage=config["boxcar_shrinkage"]))
    fit_one("optimized_boxcar", lambda: select_optimized_boxcar(X, y, V, vy, window_grid=windows, shrinkage=config["boxcar_shrinkage"]))
    fit_one("matched_filter", lambda: fit_matched_filter(X, y))
    fit_one("shrinkage_lda", lambda: select_lda(X, y, V, vy, n_bins_candidates=config["lda_bins"], shrinkage_candidates=config["lda_shrinkage"]))
    frozen = {name: {"sample_weights": model.sample_weights.tolist(), "bias": model.bias, "metadata": model.metadata} for name, model in models.items()}
    model_hash = canonical_hash(frozen)
    write_json(output / "frozen-float-models.json", {"models_sha256": model_hash, "models": frozen, "numeric_type": "float64; not an integer hardware package", "data_attribution": "Botao Du, Zenodo 14427490 v1, CC BY 4.0; derived by reshaping/cropping and independent fitting"})
    write_json(output / "model-selection.json", {name: model.metadata.get("selection", {"selection_used": False}) for name, model in models.items()})
    events.append({"stage": "models_frozen_before_test_load", "at_utc": _stamp(), "models_sha256": model_hash})
    write_json(output / "events.json", events)
    # TEST records and their value distributions are unavailable to fit/selection above.
    test = load_role(config, cache, "test")
    events.append({"stage": "test_loaded", "at_utc": _stamp()})
    integrity = integrity_summary({"fit": fit, "selection": selection, "test": test})
    write_json(output / "data-integrity.json", integrity)
    if integrity["exact_duplicate_acquisition_records"]:
        raise ValueError("Exact duplicate acquisition records; report blocked without selection changes")
    T, ty, _ = test
    predictions = {name: model.predict(T) for name, model in models.items()}
    b = config["bootstrap"]
    comparison = compare_models_to_boxcar(ty, predictions, n_resamples=b["resamples"], confidence=b["confidence"], seed=b["seed"])
    events.append({"stage": "scored", "at_utc": _stamp()})
    result = {"schema_version": 1, "experiment_id": config["experiment_id"], "evidence_kind": config["evidence_kind"], "config": config, "config_sha256": canonical_hash(config), "models_sha256": model_hash, "source_plan_sha256": plan["plan_sha256"], "source_evidence_sha256": canonical_hash(evidence), "environment": _source_revision(), "comparison": comparison, "frozen_models": frozen, "analytic_cost": {name: _cost(name, model) for name, model in models.items()}, "fit_and_selection_wall_seconds": timing, "wall_time_scope": "host instrumentation only; not hardware latency or an optimized software benchmark", "label_accounting": {"allowance_per_class": config["fit_per_class"] + config["selection_per_class"], "fit_per_class": config["fit_per_class"], "selection_per_class": config["selection_per_class"], "fixed_models_actual_used_per_class": config["fit_per_class"], "selected_models_actual_used_per_class": config["fit_per_class"] + config["selection_per_class"], "test_per_class": config["test_per_class"], "full_label_arrays_used_for_stratification_only": True, "calibration_model_fits": 3 + len(windows) + len(config["lda_bins"]) * len(config["lda_shrinkage"])}, "events": events, "limitations": ["one capture subset; unknown session independence", "conditional iid intervals exclude temporal and calibration-fit variability", "full waveform checksums and native hardware encoding unresolved", "no test-based retuning", "no quantization, RTL, neural architecture or hardware comparison"]}
    write_json(output / "metrics.json", result)
    write_json(output / "events.json", events)
    render_reports(result, output)
    return result
