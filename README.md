# Resource-Constrained Qubit Readout

**Calibration-Shot Budget, Temporal Compression, and Numerical Precision in Superconducting Qubit Readout**

> At fixed acquisition time, how do calibration-shot budget, temporal features, and numerical precision affect superconducting-qubit readout accuracy under memory and processing-latency limits?

This project studies binary prepared-state assignment from dispersive I/Q measurement records. The objective is to characterize the empirical tradeoff between assignment error, labeled calibration data, temporal resolution and digital arithmetic cost. The research artifact is a reproducible evaluation pipeline connected to a proposed streaming readout implementation.

Current evidence, December 14, 2026: M1 supplies an independently written native-float64 QICK pipeline and five baseline comparisons on a fixed subset. The calibration/feature/precision sweep, integer export, RTL and synthesis remain later work. No physical hardware result or scientific novelty is established by this baseline. Repository: [nilakarthikesan/resource-constrained-qubit-readout](https://github.com/nilakarthikesan/resource-constrained-qubit-readout), with [research tasks](https://github.com/nilakarthikesan/resource-constrained-qubit-readout/issues).

**Review now:** [M1 baseline report](reports/m1-20261214-v2/REPORT.md), [standalone HTML](reports/m1-20261214-v2/report.html), and [team review guide](docs/M1_TEAM_REVIEW.md). On the fixed 8,192-shot subset, the five methods reach 95.825–96.008% balanced fidelity; pointwise paired intervals against the selected boxcar all include zero. This is an offline subset baseline, not a resolved superiority, drift, quantization or hardware result. A second run reproduced the models and numerical metrics exactly.

## Review the research

| Read in this order | Contents |
|---|---|
| **[Thesis and research question](THESIS.md)** | Problem formulation, hypotheses, prior work, contribution criteria and evidence limits |
| **[Documentation index](docs/README.md)** | Complete guide to methods, architecture, data, software, team roles and roadmap |
| **[Frozen M1 experiment](docs/M1_EXPERIMENT.md)** | Acquisition boundary, sampling, FIT/SELECTION/TEST partitions and statistical endpoints |
| **[M1 results](reports/m1-20261214-v2/REPORT.md)** | Held-out comparison, class errors, uncertainty and provenance |
| **[Team review guide](docs/M1_TEAM_REVIEW.md)** | Reviewer questions and decisions before the next experiment |

The [machine-readable configuration](configs/m1.json) fixes the exact M1 settings. The [evaluation contract](docs/EVALUATION.md) separates this baseline from later research claims.

## Reproduce M1

Python 3.9+ and NumPy are sufficient; no upstream research notebook is executed. The recorded M1 environment uses Python 3.9.6 / NumPy 1.23.5 (`requirements-lock.txt`). A fresh environment can install the package with `python3 -m pip install -e .`; the commands below also run directly from the source tree.

```sh
PYTHONPATH=src python3 -W error -m unittest discover -s tests -v
PYTHONPATH=src python3 -m qubit_readout_lab prepare --config configs/m1.json --cache data/qick
PYTHONPATH=src python3 -m qubit_readout_lab run --config configs/m1.json --cache data/qick --output reports/m1-review
```

The Python import path `qubit_readout_lab` remains unchanged for compatibility with the frozen M1 source and reproduction commands.

Preparation downloads the two complete label files (~8 MB) and 28 fixed waveform ranges (~252 MB), retaining immutable source row IDs, HTTP range identities and SHA-256 hashes. Full waveform-file MD5s remain unverified. The cache stays outside Git. `run` freezes FIT/SELECTION models before loading TEST and refuses to overwrite a scored output directory. It produces Markdown/HTML reports, aggregate metrics, split/source manifests, a selection audit and frozen **floating-point** models; these are not integer/RTL exports. GitHub displays HTML source; open the local or downloaded HTML file to view the rendered standalone report.

## Subsequent research

M1 compares full/reference/selected boxcar, matched filtering and selected binned shrinkage LDA on the [public QICK/hls4ml I/Q dataset](https://zenodo.org/records/14427490). The selected 32-bin model uses shrinkage 1.0; M1 does not demonstrate an advantage from learned covariance structure. A later study will freeze calibration-size, temporal-feature and numerical-precision sweeps, with a new evaluation partition excluding exposed M1 TEST IDs. A TPP reproduction must resolve its documented decision/solver conventions before comparison.

Later, a streaming SystemVerilog engine consumes the same coefficients and test vectors. Actual controller integration and repeated-session calibration are separate milestones requiring appropriate access/data.

The first artifact is classical digital electronics and software around a quantum measurement. The public data are real recorded signals; replaying them is an offline experiment, not a new physical qubit or hardware validation.

## Contribution criteria

A scientific contribution requires a supported result about how calibration size, temporal features and precision interact against strong prior baselines, with complete label/resource accounting. Existing work already establishes quantized FPGA readout and compact temporal preprocessing. A negative result remains informative if additional complexity is unsupported. The companion software's [product hypothesis](docs/PRODUCT.md), [proposed team roles](docs/TEAM.md), [architecture](docs/ARCHITECTURE.md) and [roadmap](docs/ROADMAP.md) are documented separately.

Raw data, third-party research source archives, employer material, credentials and personal/application documents do not belong in this repository. Dataset and dependency licenses are tracked separately. No project-wide redistribution license has been selected yet.

See [contribution rules](CONTRIBUTING.md). Named team responsibilities are proposed work packages until accepted; no employer or academic partnership is implied.
