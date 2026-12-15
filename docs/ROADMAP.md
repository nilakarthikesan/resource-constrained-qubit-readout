# Milestones and initial backlog

Proposed sequence, not calendar or participation commitments. Start with a small technical core and bounded review tasks. GitHub issues are unassigned until people accept ownership; names below describe proposed leads, not accepted assignments.

## M0 — thesis, product and contracts

Deliverables: this thesis, intended-user workflow, evidence boundaries, evaluation contract, team map and initial issues. Exit: agree which design decision the first report must support; choose the fixed acquisition/sample contract and a practical error/resource margin before test scoring. Current state: documents drafted; team/scope review pending.

## M1 — trusted data and floating-point baseline report

Deliverables: immutable data manifest and independently written adapter; integrity/label/duplicate report; sealed split IDs; optimized boxcar and regularized covariance-aware linear baseline; paired error report at one fixed calibration budget. Expand matched-filter/TPP reproduction only with exact conventions and train-only fitting. Exit: no unexplained data conversion or leakage; useful limiting controls reproduce. No 12 GB download until disk/allocation and partial-subset plan are decided.

## M2 — bounded joint study and integer handoff

Deliverables: small bin-count × coefficient-width × calibration-size surface; uncertainty and full storage/operation accounting; versioned coefficient package and golden vectors; bit-accurate integer replay. Exit: numerical differences/overflow explained, test configuration frozen, strong baselines evaluated. Include compact neural comparison before claims of architectural superiority. Report negative results honestly.

## M3 — streaming digital artifact

Deliverables: synthesizable scoring block, framing/update testbench, exact reference comparison, target-specific synthesis and timing/resource report. Exit: accepted no-loss throughput/buffering contract and fault behavior. This is predeployment engineering evidence; measured FPGA/qubit behavior remains pending.

## M4 — product pilot and broader science, gated

After workflow validation and agreed access: another licensed dataset; a qualified measurement reviewer; a small pilot with a lab's own records; actual controller adapter. Real drift/refresh needs ordered repeated captures with control/calibration history. No one has committed access or participation. Interview plans may be prepared now; contacting/inviting people requires a concrete next instruction.

## Initial delegable tasks

| ID | Task / proposed lead | Concrete done condition | Dependency |
|---|---|---|---|
| [T01](https://github.com/nilakarthikesan/qubit-readout-lab/issues/1) | Freeze thesis and experiment — Nila | One page fixes labels, T_acq/N, calibration counts, holdouts, margins and claim boundary; reviewer signs off on scope | None |
| [T02](https://github.com/nilakarthikesan/qubit-readout-lab/issues/2) | Product workflow — Samuel with Nila | A first-user job story, decision inputs/outputs, adoption test and draft interview questions; no customer claims | None |
| [T03](https://github.com/nilakarthikesan/qubit-readout-lab/issues/3) | Public-data contract — Nila | Exact DOI/hashes/shape/rate/scale mapping; integrity and signedness questions either resolved or blocking | T01 |
| [T04](https://github.com/nilakarthikesan/qubit-readout-lab/issues/4) | Reference baselines — Nila; Chris builds run/report workflow | Same-shot optimized boxcar and regularized linear report with no test leakage | T03 |
| [T05](https://github.com/nilakarthikesan/qubit-readout-lab/issues/5) | Digital feasibility/interface — Shaurya | Review data rate, word lengths, MAC/bin schedule, two-bank memory, target choices and last-sample latency; no RTL yet | T01/T03 for final numbers |
| [T06](https://github.com/nilakarthikesan/qubit-readout-lab/issues/6) | Reliability and acceptance — Jordyn with Chris/Shaurya | Failure register and checks for missing/stalled/saturated samples, reset, stale/partial updates, output faults | Draft in parallel with T05 |
| [T07](https://github.com/nilakarthikesan/qubit-readout-lab/issues/7) | Reproducible experiment runner — Chris with Nila | Manifest-driven runs, environment provenance, isolated outputs and a report another contributor can regenerate | T01/T03 |
| [T08](https://github.com/nilakarthikesan/qubit-readout-lab/issues/8) | Quantum-method review checklist — Nila | Questions about initial/prepared labels, sampling boundary, physics assumptions and valid claims; reviewer role still open | None |

Only T01/T02/T05-draft/T06-draft/T08 are appropriate kickoff work before implementing the data and algorithm path. T04 and T07 are scoped future tasks, not implemented deliverables. The team should accept small tasks and record actual contributions before adding schedules or additional features.
