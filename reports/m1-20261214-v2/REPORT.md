# QICK subset baseline report — M1

Offline replay of real experimental records. No hardware validation, drift result, quantization result or exact full-paper reproduction.

**Experiment:** `qick-m1-native-float-v1` · config SHA-256 `44dd1086f87ca795feb8b0d10f0d1be679ce7fd153d4eaa3e5df553ad3e1efbb`.

768 FIT + 256 SELECTION preparation labels per class (2048 total allowance). TEST contains 4096 shots per class (8192 total). All decisions use at most the first 500 I/Q pairs; 1.625 µs is only a nominal paper-clock conversion. Values remain native signed float64.

Boxcar directions and all thresholds are FIT-only. Optimized windows and LDA bin/shrinkage settings use SELECTION only, with no refit. Models were written and hashed before TEST loading. 30 boxcar windows and 8 LDA configurations were considered. Models with fixed configurations do not use the selection labels but receive the same allowance; actual consumption is reported separately.

| Method | Selected configuration | Balanced fidelity | Error: prepared 0 | Error: prepared 1 | Error difference vs optimized boxcar, pp [95% CI] | Real coefficients (no bias) |
|---|---|---|---|---|---|---|
| full_boxcar | pairs [0,500); shrinkage 0.1 | 95.923% | 2.661% | 5.493% | -0.098 [-0.244, +0.049] | 2 |
| reference_boxcar | pairs [100,500); shrinkage 0.1 | 96.008% | 2.441% | 5.542% | -0.183 [-0.378, +0.024] | 2 |
| optimized_boxcar | pairs [0,450); shrinkage 0.1 | 95.825% | 2.905% | 5.444% | +0.000 [+0.000, +0.000] | 2 |
| matched_filter | mean difference over [0,500) | 95.850% | 2.588% | 5.713% | -0.024 [-0.220, +0.171] | 1000 |
| shrinkage_lda | 32 bins; shrinkage 1 | 95.959% | 2.441% | 5.640% | -0.134 [-0.330, +0.061] | 64 |

Negative error differences favor the named method. Intervals are pointwise, paired, class-stratified iid bootstrap intervals, conditional on this subset and fixed fitted models. They exclude calibration-fit/selection variability and unknown within-capture temporal correlations; they are not simultaneous evidence of a winning model or across-session generalization.

## Integrity and provenance

The two complete label files passed the published MD5 checks. The waveform cache consists of exact HTTP-206 ranges with recorded byte lengths and SHA-256 hashes. The full waveform-file MD5s are **not** verified. Row IDs and source ranges are in `split-manifest.json` and `source-evidence.json`; source values are excluded from Git. Exact duplicates over the selected acquisition window were checked across FIT/SELECTION/TEST.

Data: [Botao Du, QICK/hls4ml dataset v1](https://zenodo.org/records/14427490), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This report and the floating-point coefficient exports derive from selected records; transformations are I/Q reshaping, acquisition cropping and independently implemented statistical fitting. [Method source](https://arxiv.org/html/2501.14663v1).

## Interpretation for the team

This milestone checks that the pipeline, held-out comparison and model handoff are concrete and reproducible. It does not test the full calibration × precision research thesis, establish a product adoption result, or compare against a reproduced neural architecture. Review the source contract, selected windows, class asymmetry and analytic cost before authorizing the next sweep. Do not retune configurations using this test report.

The coefficient counts describe a possible arithmetic realization, not the storage of the expanded sample-weight arrays used by this reference implementation. Two-bank float64 coefficient storage excludes configuration, accumulators and buffers. No DSP/LUT/BRAM, power or hardware latency result is available.

## Reproduce

```sh
PYTHONPATH=src python3 -m qubit_readout_lab prepare --config configs/m1.json --cache data/qick
PYTHONPATH=src python3 -m qubit_readout_lab run --config configs/m1.json --cache data/qick --output reports/m1-reproduced
```

The second command refuses to overwrite an existing scored report. Predictions and numerical metrics should reproduce under the recorded environment and source hashes; timestamps and wall times will differ. `metrics.json` contains all machine-readable metrics, class intervals, cost assumptions, source/environment hashes and stage events.
