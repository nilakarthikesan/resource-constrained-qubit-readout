# M1 team review

Start with the [baseline report](../reports/m1-20261214-v2/REPORT.md), [HTML version](../reports/m1-20261214-v2/report.html) and [frozen contract](M1_EXPERIMENT.md). M1 is working software plus an offline real-record comparison. It is not a new hardware or physical-qubit result.

## What the result says

On 8,192 held-out shots (4,096 per prepared class), five baselines achieve 95.825–96.008% balanced fidelity. All pointwise paired error-difference intervals versus the selected boxcar include zero. The fixed [100,500) reference is numerically highest, but this comparison does not establish a winner. The window selected using the small selection set is [0,450), not the test-set-best choice; it stays unchanged in the report.

The LDA selection chooses 32 bins and shrinkage 1.0 (isotropic covariance). Its extra coefficients do not show a resolved benefit here. Class-1 preparation-assignment errors are about twice class-0 errors. Do not attribute that asymmetry to a physical mechanism without supporting metadata/review.

## Review responsibilities to accept

| Proposed reviewer | Concrete review question |
|---|---|
| Nila | Are the labels, source IDs, calibration/selection accounting and claim limits correct? Is a future experiment meaningfully different from this baseline? |
| Shaurya | Are bin sums and direct sample weights the same intended statistic? What widths, two-bank state, buffering and target constraints must be fixed before integer export? |
| Jordyn | Are missing/incorrect data, rejected ranges, duplicate records, stale packages and output faults visible? Which failures should block versus flag a run? |
| Chris | Can another contributor regenerate the report with the stated environment/commands? Are source/config/model hashes enough to trace every metric and failure? |
| Samuel | Does this report help a readout engineer make a real choice? Which additional output would change that decision, and what evidence would test demand? |
| Quantum-measurement reviewer, still open | Are the preparation-label interpretation, acquisition boundary and exclusions appropriate? What metadata is needed before physical claims? |

## Decisions before M2

1. Agree the user decision the next artifact should support, and accept task ownership.
2. Choose a declared numeric/resource target; the current coefficient counts are analytic and exclude buffers/configuration/accumulators.
3. Freeze the calibration-size/feature/precision sweep and its practical margins. The exposed M1 TEST IDs cannot be reused as untouched confirmation for designs influenced by this review.
4. Preserve strong baselines. No neural superiority, drift-refresh or physical deployment claim is supported by M1.

Implementation and documentation were produced with AI-agent assistance under the user's direction. Proposed teammates have not been credited with work they have not performed. A pretest numerical amendment and exact reproduction check are recorded in [run history](../reports/RUN_HISTORY.md).
