# Data and prior-work boundary

Audit begun with read-only source inspection, December 14, 2026; updated after the authorized M1 native-value pipeline. Independently written baseline code has now run on the documented subset. No downloaded upstream research code has been executed.

## Primary public data

[Botao Du, QICK/hls4ml dataset, Zenodo v1](https://zenodo.org/records/14427490), published December 12, 2024; CC BY 4.0. Cite the creator/record, link the license and disclose modifications in any derivative artifact.

| File | Shape verified from a 256-byte range read | Published whole-file MD5 |
|---|---|---|
| 0528_X_train_0_770.npy | (900000,1540) float64 | 44a2e9d9d28284f257e18578ac6c3af4 |
| 0528_X_test_0_770.npy | (100000,1540) float64 | 1616ed987b5bbb279cbe25d23f0e4b09 |
| 0528_y_train_0_770.npy | (900000,) float64 | 6e88a8afc3c75d45942f12a1350250eb |
| 0528_y_test_0_770.npy | (100000,) float64 | 74f5f7ddd92fa414ef518ee7dba4f1b6 |

Total listed bytes: 12,328,000,512. M1 downloaded and verified both complete label files against these MD5s, plus 28 exact waveform ranges totaling 252,313,600 bytes; the full waveform-file MD5s remain unverified. The 10,240 role records are finite, integer-valued native float64 with no exact duplicate first-500-pair records across roles. Selected values span −4,526 to +4,596. These observations do not identify physical volts or ADC packing. The format/primary workflow support 770 interleaved I/Q pairs per feature row. Original raw-file-to-release mapping remains unproved. The older data README describes different shapes/timing; preserve native numeric values and keep signedness/packing/scale conversion gated before integer export. See [integrity evidence](../reports/m1-20261214-v2/data-integrity.json).

There are no timestamp/session/calibration sidecars among the four release files. A historical notebook concatenates raw files and splits a row prefix, but does not preserve sufficient source mapping to establish chronology for this release. Filenames and row order alone do not demonstrate longitudinal drift. This dataset enables a proposed **static capture** benchmark and calibration-shot subsampling; not measured refresh-policy evaluation.

## Prior work and reuse

| Source | Established overlap and present reuse limits |
|---|---|
| [TPP v3](https://arxiv.org/html/2310.18519v3), [source v0.2](https://doi.org/10.5281/zenodo.10976215) | Linear temporal/covariance processing and experimental/simulated readout. Source archive metadata CC BY 4.0; raw data are external and inaccessible in the initial audit. Source/demo convention and split risks require resolution. No physical trajectory generator is included. |
| [QICK/hls4ml v1](https://arxiv.org/html/2501.14663v1), [pinned repository](https://github.com/fastmachinelearning/ml-quantum-readout/tree/2c7efadb21c1aa2bab2e5fc12ff403cb28af5d25) | Quantized NN readout, window search and QICK integration. Published 32 ns is post-acquisition processing/store latency. No repository-wide software license was identified at this commit; data license is separate. |
| [LUNA v2](https://arxiv.org/html/2512.07808v2) | Window integrators, low-bit LUT networks and hardware-aware search on the QICK data. Code location remains blinded in v2; subset identities and some shift settings are unresolved. Article availability is not a software release. |
| [Millisecond-scale calibration v1](https://arxiv.org/html/2602.11912v1) | Fast on-FPGA primitives and long-running recalibration. Integrated-I/Q analysis is not a publicly verified raw-trajectory session archive. |
| [Boxcar Limit v3](https://arxiv.org/html/2610.00783v3) | FIR kernel collapse, fixed-point twin, optimized boxcar, covariance-aware headroom, resources and offline template/sequential analyses. It already covers substantial proposed machinery; chronological precision/feature/refresh benefit is not established by the inspected text. |

The QICK, LUNA, calibration and Boxcar article versions link CC BY 4.0; published TPP is also CC BY 4.0. Article rights do not automatically license external code/data. LogicNets' Apache-2.0 license covers that upstream component, not an absent LUNA release. Inspect dependency-specific terms before copying or distribution. Prefer independent implementations of published mathematics when code permission is unresolved.

The original audit's tiny source archives and header snapshots are retained outside this repository. This repo starts with our specifications and direct primary links, without vendored research code, raw data or private evidence. No broad claim of novelty follows from the bounded literature inspection.
