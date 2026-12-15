# Qubit Readout Lab

A proposed research tool for choosing and exporting compact digital qubit-readout classifiers under calibration and controller budgets.

**Research question:** At a fixed acquisition time, how do temporal compression and numerical precision change the calibration examples needed to reach a chosen assignment accuracy?

**Product goal:** A quantum-control engineer supplies labeled I/Q records and a resource budget; the tool compares credible classifiers, shows the accuracy/cost tradeoff, and exports an auditable coefficient package for a streaming digital engine.

Status: M1 implementation, December 14, 2026. The native-value QICK pipeline, five baseline comparisons and uncertainty/reporting code are implemented. No synthesis or hardware result exists. Product demand and scientific novelty remain unvalidated. The private [GitHub repository](https://github.com/nilakarthikesan/qubit-readout-lab) has [eight kickoff tasks](https://github.com/nilakarthikesan/qubit-readout-lab/issues).

**Review now:** [M1 baseline report](reports/m1-20261214-v2/REPORT.md), [standalone HTML](reports/m1-20261214-v2/report.html), and [team review guide](docs/M1_TEAM_REVIEW.md). On the fixed 8,192-shot subset, the five methods reach 95.825–96.008% balanced fidelity; pointwise paired intervals against the selected boxcar all include zero. This is an offline subset baseline, not a resolved superiority, drift, quantization or hardware result. A second run reproduced the models and numerical metrics exactly.

## Start here

1. [Thesis and research direction](THESIS.md)
2. [Product and first-user workflow](docs/PRODUCT.md)
3. [Proposed team responsibilities](docs/TEAM.md)
4. [Milestones and initial task backlog](docs/ROADMAP.md)
5. [Public data and prior work](docs/DATA_AND_PRIOR_WORK.md)
6. [Evaluation contract](docs/EVALUATION.md)
7. [Proposed software/hardware boundary](docs/ARCHITECTURE.md)
8. [Frozen M1 experiment](docs/M1_EXPERIMENT.md) and [machine-readable configuration](configs/m1.json)
9. [Where Lean/formal verification fits](docs/FORMAL_VERIFICATION.md)

## Run M1

Python 3.9+ and NumPy are sufficient; no upstream research notebook is executed. The recorded M1 environment uses Python 3.9.6 / NumPy 1.23.5 (`requirements-lock.txt`). A fresh environment can install the package with `python3 -m pip install -e .`; the commands below also run directly from the source tree.

```sh
PYTHONPATH=src python3 -W error -m unittest discover -s tests -v
PYTHONPATH=src python3 -m qubit_readout_lab prepare --config configs/m1.json --cache data/qick
PYTHONPATH=src python3 -m qubit_readout_lab run --config configs/m1.json --cache data/qick --output reports/m1-review
```

Preparation downloads the two complete label files (~8 MB) and 28 fixed waveform ranges (~252 MB), retaining immutable source row IDs, HTTP range identities and SHA-256 hashes. Full waveform-file MD5s remain unverified. The cache stays outside Git. `run` freezes FIT/SELECTION models before loading TEST and refuses to overwrite a scored output directory. It produces Markdown/HTML reports, aggregate metrics, split/source manifests, a selection audit and frozen **floating-point** models; these are not integer/RTL exports.

## First build

The first version is a local benchmark and report, followed by coefficient export and a bit-accurate model. It uses the [public QICK/hls4ml I/Q dataset](https://zenodo.org/records/14427490). It compares optimized-window boxcar, matched filtering, regularized covariance-aware linear discrimination and a documented TPP reproduction, on the same held-out shots. We vary calibration-set size, a small number of contiguous temporal bins and numerical precision.

Later, a streaming SystemVerilog engine consumes the same coefficients and test vectors. Actual controller integration and repeated-session calibration are separate milestones requiring appropriate access/data.

The first artifact is classical digital electronics and software around a quantum measurement. The public data are real recorded signals; replaying them is an offline experiment, not a new physical qubit or hardware validation.

## What is potentially ours

The product contribution is a dependable path from a lab's labeled records and constraints to a reproducible design decision and numerical handoff. The research contribution would be a supported, narrowly scoped result about how calibration size, feature count and precision interact. Existing work already establishes quantized FPGA readout and compact temporal preprocessing. We will report a negative result if strong simple baselines suffice.

Raw data, third-party research source archives, employer material, credentials and personal/application documents do not belong in this repository. Dataset and dependency licenses are tracked separately. No project-wide redistribution license has been selected yet.

See [contribution rules](CONTRIBUTING.md). Named team responsibilities are proposed work packages until accepted; no employer or academic partnership is implied.
