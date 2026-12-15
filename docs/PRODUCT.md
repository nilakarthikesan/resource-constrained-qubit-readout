# Companion software: readout evaluation and implementation handoff

The companion software for **Resource-Constrained Qubit Readout** is a proposed local-first workbench for selecting a qubit-readout classifier under limited calibration data, memory and decision time. It takes labeled, time-resolved I/Q records, compares defensible alternatives, and prepares a documented handoff to digital readout electronics. M1 now supplies a working CLI pipeline and [real-record baseline report](../reports/m1-20261214-v2/REPORT.md). Product demand, a resolved accuracy improvement and physical hardware performance remain unestablished.

The immediate goal is a trustworthy decision: **which simple readout method should a researcher use for these records and this budget?** A useful answer can be an optimized boxcar. The product does not depend on inventing a new classifier or showing that a complicated method wins.

## Intended user and workflow

The initial user is a superconducting-qubit researcher or readout engineer who has labeled measurement trajectories and needs to choose a digital assignment method. The workbench addresses the gap between trying an algorithm in a notebook and handing its coefficients, assumptions and verification cases to a hardware engineer. Whether enough labs need this workflow, and what they would adopt or pay for, remains unvalidated.

The intended workflow has five steps:

1. Import records through an explicit adapter. Inspect shapes, labels, I/Q ordering, numeric scale, sampling interval, provenance and license. Unsupported or ambiguous conversions require resolution before comparison.
2. Set an acquisition deadline, labeled calibration-shot budget and selection rules. Reserve test records before fitting or choosing any window, threshold or regularization setting.
3. Compare methods on the same calibration draws and held-out shots. Report per-class errors, balanced assignment fidelity, paired differences and uncertainty across calibration draws.
4. Inspect the accuracy and resource tradeoffs, including failure cases. Distinguish analytical storage estimates from synthesis results and measured timing.
5. Export a versioned configuration and report. Bit-accurate coefficients and test vectors are the next development stage; a streaming RTL implementation follows later.

The local-first design keeps imported records and evaluation on the user's machine by default. That is an intended product property, not a claim that a privacy mechanism has already been implemented.

## First useful release

The first adapter targets the public [QICK readout dataset](https://zenodo.org/records/14427490). It contains temporal I/Q records with preparation labels. It does not provide the session metadata needed to establish real chronological drift or calibration-refresh benefits. Dataset integrity, channel mapping and native numeric conventions must be checked before evaluating results.

The release will compare optimized-window boxcar, mean-difference matched filtering, covariance-aware linear discrimination with regularization, and a TPP reference. It will also evaluate a small, declared set of contiguous temporal bins. All methods share the acquisition deadline and permitted calibration labels. Window selection and hyperparameter tuning consume calibration information; test labels cannot select the winner.

Calibration-shot subsampling will ask how performance changes when fewer labeled records are available from this static dataset. It will not represent elapsed device time or a live refresh policy. The release should produce a reproducible report, split identifiers, configuration files and a floating-point reference result. It will not operate a quantum device.

## An illustrative decision

Suppose a researcher asks: “Use at most 1,024 labeled calibration shots, decide using the first 500 I/Q sample pairs, and explore one, two, four or eight contiguous bins.” These are invented example settings, not validated recommendations. The physical deadline must be derived from the verified sample timing, including any initial window delay.

The workbench would reserve the test split, draw calibration subsets, fit each baseline, and show uncertainty alongside its estimated coefficient storage. It might recommend boxcar, a binned linear method or retaining the full allowed trajectory. No outcome or accuracy number is assumed. A later fixed-point stage would test candidate word lengths, rounding, saturation and disagreement with the reference before exporting coefficients. A hardware latency target would remain unverified until the appropriate implementation checks.

## Release criteria and later gates

The first release is useful when another researcher can reproduce its comparison from the manifest, understand every data conversion, identify which labels informed selection, and trace the recommendation to held-out evidence. Failures and inconclusive differences belong in the report. Coefficient memory estimates must declare their included state; they must not be presented as total controller area or power.

The next gate is a bit-accurate software model and export format with explicit signedness, binary points, accumulator widths, rounding, overflow behavior and coefficient versions. Streaming RTL then requires reference agreement, interface tests and synthesis on a declared target. FPGA deployment and physical quantum experiments are separate later milestones.

Real drift and refresh evaluation requires appropriately licensed, ordered repeated raw I/Q captures with configuration and calibration-event metadata. Synthetic perturbations can support stress testing, but cannot validate physical drift, quantum backaction or hardware. Product demand needs its own future user research. Engineering usefulness, measured scientific contribution and commercial demand are separate outcomes, and each needs evidence.
