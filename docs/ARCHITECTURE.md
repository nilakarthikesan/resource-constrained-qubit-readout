# Proposed artifact and interfaces

The first native-float data/fit/select/report slice is implemented in `src/qubit_readout_lab/`; see [M1 results](../reports/m1-20261214-v2/REPORT.md). The integer package, bit-accurate engine, RTL and firmware below remain proposed interfaces.

```mermaid
flowchart LR
  A[Licensed labeled I/Q records] --> B[Provenance and split manifest]
  B --> C[Fit and select on calibration/validation]
  C --> D[Sealed paired evaluation]
  D --> E[Accuracy and resource report]
  C --> F[Versioned integer coefficient package]
  F --> G[Bit-accurate streaming reference]
  G --> H[Later SystemVerilog engine and testbench]
  H --> I[Later target-specific synthesis]
```

The MVP begins with CLI/API and a static human-readable report. A GUI is justified only after a real workflow is confirmed. Upstream RF/ADC/DDC processing is outside the first block; document the precise data boundary before latency or resource comparisons.

## Data and experiment contract

- Source: DOI/version, exact file hashes, license/attribution, native shape/dtype, axis order, scale/signedness/rate and known missing metadata.
- Shot table: immutable ID/source row, preparation label, quality flags; session/time/configuration/calibration IDs nullable when unknown, required before a drift claim.
- Experiment: source/split hashes, method revision, seeds, acquisition duration, N, bins, numeric formats, calibration/development labels, target constraints and preregistered endpoints.
- Results: per-class/paired error and uncertainty, calibration ledger, integer/float disagreement, overflow, storage/operations and evidence-tagged latency/resources.

Never fill missing physical metadata with plausible values. An integrated-I/Q cloud is a different data type and cannot support a temporal-feature study.

## Binary scoring contract

For each contiguous bin j, accumulate I and Q. Compute

`score = bias + sum_j(wI[j] * I_sum[j] + wQ[j] * Q_sum[j])`.

Emit state 1 when score >= 0, state 0 otherwise. One sample per bin gives the full temporal linear classifier. The integer coefficient package contains model/data/split IDs, N, bin endpoints, sampling/scale contract, signed widths/fractional bits, weights/bias, rounding/saturation/tie rules, payload length and integrity check. A package for the wrong scale, feature map or acquisition configuration is rejected.

The float fit, integer export and integer replay are separate stages. Replay models every narrowing/shift, not just a float dot product rounded once. Start with exact bin sums and full products; declare bias alignment and prove accumulator bounds. Narrowing uses a frozen rounding rule and emits saturation/overflow flags. Native input mapping must be resolved before this stage.

## Later streaming engine

Proposed ports: clock/reset; input valid/ready, signed I/Q, start/end-of-shot and shot ID; output valid/ready, signed score, label, shot/model IDs and fault flags; inactive-bank configuration writes/finalize/commit; status counters and abort.

An accepted SOP reserves a result slot and latches the model. Hold payload stable under stalls. Process exactly N accepted pairs. Early/late framing, ID changes and abort produce one invalid result and drain to the next SOP; invalid shots remain in fault/exclusion reporting. An unexpected SOP first invalidates the old partial shot, then is accepted when a new slot is available. Idle cycles alone are not missing samples. Reset behavior is explicit.

Write/verify the inactive coefficient bank, then switch only between shots after the previous arithmetic reads drain. Never mix models within one shot or overwrite a bank referenced by a live shot. Track requested and activated model times. A ready/valid interface does not make a non-stallable ADC safe: live integration needs a charged FIFO and proved no-loss rate/burst bound.

For a signed B_x-bit input and bin length at most n_max, conservative bin width is B_x + ceil(log2(n_max)); full product width adds B_w, and score reduction needs headroom for 2r terms plus aligned bias. Validate extrema rather than treating a formula as verification.

## Acceptance evidence

First verify float baselines and split integrity. Then verify coefficient export against integer replay. Later compare RTL score/label/model-ID/flags exactly against golden vectors, including stalls, reset, extrema and atomic updates. Synthesis names the target, tool/version and constraints. Physical FPGA timing and qubit-connected validation are distinct later evidence, not implied by simulation or synthesis.
