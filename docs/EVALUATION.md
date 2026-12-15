# Evaluation contract

Proposed specification; no experiments have run.

## Inputs and holdouts

Use immutable source files and shot IDs. The public release has a 900,000-row training array and 100,000-row test array, each row containing 1,540 real entries, interpreted as 770 interleaved I/Q pairs subject to adapter verification. Preserve numeric values; negative sample prefixes were observed even though paper interface wording refers to unsigned fields. Do not silently cast the data to unsigned.

Create development/validation partitions inside the released training set. Keep the released test set sealed until configurations and endpoints are fixed. Check duplicates, missing/invalid values, label mapping and class counts. Report the split's unknown session independence; a row index or file name is not a timestamp. Fit all normalization, windows, covariance/shrinkage and thresholds from allowed calibration/development records.

Calibration-set sizes mean examples **per prepared state**; all methods use the same selected IDs. Charge labels used for selection/validation as well as fitting. Report one-time development labels separately from per-configuration operational calibration. Learning curves on subsampled calibration data do not measure device refresh.

## Baselines and small sweep

Required: full-window diagnostic boxcar; optimized-start/length boxcar; mean-difference matched filter; pooled-covariance regularized linear discriminator with shrinkage/diagonal fallback; original TPP with exact decision/bias/solver conventions; quantized variants. Test whether binary linear formulations are equivalent rather than counting duplicate classifiers as independent gains.

An optimized boxcar must use the same label budget and holdout rules as other models. A frozen FIR plus uniform sum is a useful negative control because its effective weights can collapse to a scaled boxcar with edge corrections. Model reconstruction quality is not the assignment endpoint.

First establish floating-point baselines at one fixed duration/calibration budget. Then sweep coefficient widths {8,12,16} and bin counts {8,32,N}, clipped to N. Each bin retains I and Q; use sums so no runtime division is hidden. Next vary calibration shots {64,256,1024} per state if data support it. Preserve native input precision initially and use conservative full-width accumulators; input/accumulator reduction is a separate ablation. Freeze concrete values before final scoring.

Before claiming superiority over published readout architectures, add a compact published neural baseline on the same shots and target. QICK's documented ternary network is a candidate. LUNA's unavailable implementation and ambiguous subset/settings prevent an exact-reproduction promise; any independently implemented approximation must be labeled.

## Endpoints and fair cost

Primary endpoint: balanced error = mean of the two conditional assignment-error rates. Also report both class errors, class counts, confusion matrix and paired differences. Prepared-state commands are not assumed perfect quantum-state ground truth.

Use paired resampling on shared test shots, respecting known blocks/sessions. With only one capture and unknown correlations, report conditional uncertainty and its limits. Overlapping splits are not independent experimental sessions. Equivalence requires a confidence bound within the predeclared margin; a nonsignificant difference is insufficient.

Show the frontier of error versus calibration labels, total live storage and processing cost. Include preprocessing, two coefficient banks, bias/configuration/CRC fields, FIFOs and accumulators. Track host fit time/memory, transfer bytes, saturation/overflow and integer/float disagreement. Reduced bits do not necessarily save a physical DSP or clock cycle.

Separate acquisition time, last-sample-to-output latency and any external feedback delay. Never compare post-acquisition latency with another system's total measurement time. Hardware comparisons require the same target/toolchain/clock/throughput constraints. Mark every resource entry `analytic`, `bit-model`, `RTL-simulation`, `synthesis` or `physical-measurement`.

## Reproduction and decision gates

No downloaded research code is approved for execution by the repository's existence. Inspect dependencies and licenses before use; independently implement published mathematics where code permissions are unresolved. The deposited TPP analytic wrapper fits statistics before its split and its absolute-score map differs from the paper's common map. Explicit train-only fitting and separately named legacy conventions are required; this observation does not establish flaws in every published result.

Planning thresholds: at most 0.5 percentage-point error degradation with at least 25% lower coefficient/configuration storage or 20% fewer calibration labels. Confirm these choices before scoring. Require confidence bounds, equal budgets and a changed feasible joint frontier. If strong baselines dominate, retain the negative result. Scientific novelty remains a separate literature/evidence assessment.

Real drift/refresh evaluation stays blocked without licensed temporal I/Q, trustworthy order and elapsed time, control/configuration histories and calibration events. Injected perturbations and model-generated trajectories must carry their own evidence labels. Offline replay cannot establish closed-loop physical behavior.
