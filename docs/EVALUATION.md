# Evaluation contract

M1 implementation is authorized. Its frozen settings are specified in [M1_EXPERIMENT.md](M1_EXPERIMENT.md). This document separates that initial artifact from the later joint research study; it does not report measured outcomes.

## M1: fixed floating-point subset comparison

Use the official QICK train/test files with immutable source row IDs. Preserve native signed float64 values, interpreting each row as 770 interleaved I/Q pairs using the pinned notebook convention. All primary methods use only pairs [0,500). The nominal 3.25 ns pair period is a paper approximation, not independently verified capture timing.

Select source blocks before waveform inspection using data seed 20261214. Verify full label-file MD5s and acquired waveform-range SHA-256 hashes. Full waveform checksums remain unverified. The result is a subset benchmark, not an exact full-paper reproduction. Check finite values, labels, counts and duplicates; unknown session independence and temporal dependence remain limitations.

Each class contributes 768 FIT and 256 SELECTION labels, totaling 1,024 calibration labels per class. All fitted means, covariance matrices, weights and midpoint thresholds use FIT only. SELECTION chooses among the declared candidates using balanced error and deterministic simpler tie breaks. Do not refit afterward. The untouched test set contains 4,096 examples per class.

Compare full [0,500), reference [100,500) and optimized-window boxcar, mean-difference matched filtering, and binned pooled shrinkage LDA. Boxcar uses a two-dimensional I/Q sum with shrinkage 0.1. The reference window matches the published indices, not every published classifier convention. The optimized window has 30 candidates. LDA has eight candidates: bins {8,32} × shrinkage {0.01,0.1,0.5,1}. Exact scores, window grids and selection rules are in the M1 contract.

Primary endpoint is balanced assignment error against preparation labels, accompanied by per-class errors and confusion counts. Report paired stratified bootstrap differences relative to selected optimized boxcar using seed 20261215 and 10,000 resamples, with 95% conditional iid intervals. Report per-class Wilson intervals. These intervals cannot establish across-session generalization or account for unknown temporal correlations. No test-driven configuration changes are permitted. Log amendments and regenerate the frozen configuration hash; disclose test exposure.

M1 has no required winning model, quantization, RTL, neural comparison or joint-tradeoff conclusion. Analytical coefficient storage and host computation can be reported with their scope; they are not mapped hardware savings or physical latency measurements.

## M2 and later: joint precision/resource/calibration study

After M1, freeze a new protocol for calibration-budget learning curves, numerical widths and temporal features. Count FIT and selection labels, one-time development labels, preprocessing, configuration storage and update costs. Include strong linear/TPP conventions without counting equivalent binary affine formulations as separate innovations. A compact published neural baseline is required before architectural-superiority claims.

The planning practical margin is 0.5 percentage-point balanced-error degradation with at least 25% lower coefficient/configuration storage or 20% fewer calibration labels. These are proposed M2 criteria, to freeze before its final scoring. A nonsignificant difference alone does not establish equivalence. Keep negative or unresolved findings.

Separate acquisition duration, last-sample-to-output latency and external feedback delay. Label resource evidence as analytic, bit-model, RTL simulation, synthesis or physical measurement. Reduced coefficient bits do not automatically remove a DSP, save a cycle or reduce total controller power. Hardware comparisons require the same target, toolchain, clock and throughput constraints.

Real drift/refresh evaluation needs licensed temporal I/Q with trustworthy order, elapsed time, configuration histories and calibration events. Static subsampling does not measure refresh. Synthetic perturbations, offline replay, synthesis and physical deployment each establish different evidence. None alone proves closed-loop quantum behavior.
