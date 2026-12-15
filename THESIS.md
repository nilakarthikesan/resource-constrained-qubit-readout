# Calibration-Shot Budget, Temporal Compression, and Numerical Precision in Superconducting Qubit Readout

Research prospectus for **Resource-Constrained Qubit Readout**, December 14, 2026. The frozen first experiment is specified in [M1_EXPERIMENT.md](docs/M1_EXPERIMENT.md), with [results and uncertainty](reports/m1-20261214-v2/REPORT.md). The broader hypotheses below remain to be tested; this document is not a published paper or a claim of a completed thesis.

## Abstract and technical question

Superconducting-qubit dispersive readout requires a digital decision from noisy time-resolved I/Q records. Temporal processing and arithmetic precision consume controller resources, while estimation of decision weights depends on a finite set of labeled calibration shots. This project asks how those constraints interact in binary prepared-state assignment.

> At fixed acquisition time, how do calibration-shot budget, temporal features, and numerical precision affect superconducting-qubit readout accuracy under memory and processing-latency limits?

Let X be an N-by-2 I/Q record and c its preparation label. For calibration budget B, a temporal representation with r retained features and numerical formats b, estimate balanced assignment error E_bal(B,r,b), holding acquisition time fixed and imposing declared storage S_max and post-acquisition latency L_max. The empirical objective is to identify when additional features or bits change held-out error, and whether that boundary shifts with B. It is not a fundamental quantum lower bound.

M1 supplies the native-float64 baseline at one fixed calibration allowance. Subsequent experiments must separately establish the precision/calibration interaction and mapped digital cost; chronological drift and physical feedback performance need different data and experiments.

## In plain terms

A superconducting-qubit measurement produces a short, noisy waveform rather than a clean 0 or 1. Digital electronics summarize that waveform and decide which state was prepared. More complicated processing can need more labeled examples, memory and arithmetic. A small controller cannot spend those resources without limits.

We want to learn when a simple readout decision is enough, and when keeping more waveform detail is worth its calibration and digital cost.

**Thesis statement:** At a fixed measurement duration, the available calibration examples may constrain how much temporal detail and numerical precision are useful. We will measure and explain that boundary, testing when compact digital readout matches a larger design and whether strong simple baselines already achieve the useful frontier.

This does not assume that our classifier will be more accurate than published systems. The measurable result is the set of feasible tradeoffs on the tested data and implementation target.

## The first research question

On one public superconducting-qubit I/Q dataset, at a fixed acquisition deadline:

> How do the number of retained temporal features and the numerical word lengths change the labeled calibration shots needed to meet an assignment-error target under a declared storage, throughput and processing-latency budget?

Here a calibration shot is a labeled example used to fit or select a classifier. In the first experiment, changing that budget means subsampling recorded calibration examples. It does not mean experimentally recalibrating a device over time.

### Testable hypotheses

1. With scarce calibration shots, fewer temporal features and covariance shrinkage can generalize better than a poorly estimated full temporal covariance model. Simple baselines may already match them.
2. Precision has a useful plateau: beyond some word length, additional bits produce little assignment benefit. The plateau may depend on feature count and calibration budget.
3. The affordable feature/precision configuration may change with calibration-set size even when acquisition time and controller ceilings stay fixed. If the useful configuration and precision plateau do not change within uncertainty, that interaction is not supported in this regime.

Compression as regularization and fixed-point arithmetic are known ideas. Merely observing these effects is not a novelty claim. A research contribution requires strong comparisons, a resolved effect or boundary, complete accounting and an explanation specific to the tested readout regime. The first study characterizes interactions; it does not claim that a larger search beats independent design choices. Any later design-selection algorithm needs a specified sequential/independent comparator with matched search, selection-label and compute budgets.

## Exactly what we would build

**A reproducible readout-design workbench with a hardware handoff.**

The software ingests labeled temporal I/Q, freezes train/validation/test identities, fits reference classifiers and compares configurations. Its report shows both class errors and uncertainty against calibration shots, coefficient memory, arithmetic cost and processing latency. It exports versioned integer coefficients, numerical formats and test vectors.

A bit-accurate integer model defines what those coefficients mean. A later streaming SystemVerilog block implements the same score with explicit framing, overflow behavior and atomic coefficient updates. Target-specific synthesis follows a validated reference; real FPGA/qubit deployment follows appropriate access and integration work.

The authorized M1 milestone is one public data adapter and a floating-point subset report at a fixed deadline and calibration budget. It compares full-window, fixed-reference-window and optimized-window boxcar, mean-difference matched filtering, and selected binned shrinkage LDA. It freezes source rows, FIT/SELECTION/test identities and statistical endpoints before final scoring. M1 does not implement quantization, integer export, RTL or a neural model, and cannot conclude the joint research thesis. Those belong to later milestones.

## What would be beyond prior work?

| Prior work already demonstrates | Our proposed contribution to investigate |
|---|---|
| [TPP](https://arxiv.org/html/2310.18519v3): learned covariance-sensitive temporal linear processing | A controlled finite-calibration/precision/feature comparison and consistent numerical export, not invention of temporal linear readout |
| [QICK/hls4ml](https://arxiv.org/html/2501.14663v1): quantized neural readout integrated with QICK | A common evaluation and handoff workflow with explicit calibration accounting, not the first FPGA readout classifier |
| [LUNA v2](https://arxiv.org/html/2512.07808v2): compact integrators, low-bit networks and architecture/resource search | Evidence about calibration sample efficiency and numerical interactions against these architectural references, not invention of temporal compression |
| [On-FPGA calibration](https://arxiv.org/html/2602.11912v1): fast calibration and long-running refresh | Eventually budget-matched readout-policy evaluation, only with suitable ordered data; not invention of FPGA recalibration |
| [Boxcar Limit v3](https://arxiv.org/html/2610.00783v3): fixed-point checks, strong baselines, implementation costs and template-shot savings | A reproducible joint study if a distinct resolved regime survives those controls; not a claim that denoising automatically improves assignment |

We have not established that the complete proposed study is new. The initial artifact can be valuable engineering even if it does not support a publishable new algorithm or scientific effect. Product usefulness is tested by whether a lab can make and reproduce a better-supported design decision; it does not require inventing a classifier.

## Scope and evidence limits

Start with binary prepared-state assignment, one readout channel, one acquisition deadline, contiguous I/Q bin sums and linear decision rules. M1 uses the first 500 released sample pairs in native float64 and a fixed 1,024 calibration labels per class: 768 FIT and 256 SELECTION. Its reference window is pairs [100,500), retaining 400 pairs; acquisition still reaches pair 500. The paper's approximate 3.25 ns pair interval gives a nominal 1.625 μs deadline. Keep pair counts authoritative. The complete frozen settings are in [M1_EXPERIMENT.md](docs/M1_EXPERIMENT.md).

A later TPP reproduction must document code/paper decision and solver differences. Binary affine TPP and covariance-aware LDA may be equivalent under matched conventions and must not be counted as separate innovations. A compact published neural comparison is required before claiming architectural superiority.

The [public release](https://zenodo.org/records/14427490) contains 770 interleaved I/Q pairs per row, supported by its headers and the pinned preprocessing notebook. Native signed float64 values can be preserved for offline comparison; conversion to an unsigned hardware encoding or physical voltage remains unresolved. M1 verifies complete label-file MD5s and individual waveform-range SHA-256 hashes. It cannot verify complete waveform-file MD5s from a subset. No verified chronological session/calibration metadata accompanies the four arrays. The release supports a static-data subset study, not evidence that refresh helps under measured drift. Synthetic gain/phase perturbations remain synthetic.

No claim about QND measurement, physical backaction, active-reset benefit, universal optimality, other devices, quantum computational advantage or physical hardware performance follows from offline replay. Preparation labels may include preparation error. Synthesis is an implementation estimate; hardware validation requires actual measured deployment.

## What would count as success or failure?

M1 succeeds by producing an auditable subset comparison without leakage; it does not require a model to beat boxcar. Selection cannot change after test outcomes are inspected. Necessary amendments must be logged and produce a new frozen configuration hash, with any resulting test exposure disclosed.

For M2, the planning practical margin is no more than 0.5 percentage-point balanced-error degradation for a material saving in coefficient/configuration storage or calibration shots. Proposed saving thresholds are 25% storage or 20% calibration labels. These are project choices to freeze for M2 before scoring, not M1 pass/fail thresholds or established standards.

Require paired comparisons on untouched test shots and confidence bounds that resolve the chosen margin. Charge window/threshold selection, feature preprocessing, both coefficient banks, calibration/validation labels and update costs. Keep an analytic resource estimate distinct from a mapped or measured resource saving. Statistical uncertainty from one capture does not establish across-session generalization.

If optimized boxcar or well-regularized linear baselines dominate, the research result may be that added complexity is unnecessary in this regime. If uncertainty is too wide or data provenance is inadequate, report that limitation. A useful workbench and a negative result are acceptable outcomes; invented novelty is not.

## Longer research and product direction

After the static benchmark and digital handoff work, test portability on another licensed dataset and seek qualified quantum-measurement review. With agreed access to ordered repeated captures, extend the question to fixed versus periodic calibration under equal labeled-shot and downtime budgets. Only after that should a causal refresh trigger be tested.

The intended product becomes a lab-facing design and deployment aid: evaluate a lab's own records, select an affordable configuration, export it reliably, then eventually monitor when its assumptions stop holding. Customer demand, willingness to adopt and physical integration feasibility remain hypotheses for product discovery. The thesis and artifact specification precede the now-authorized M1 implementation.
