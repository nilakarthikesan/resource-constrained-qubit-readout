# Qubit Readout Lab

A proposed research tool for choosing and exporting compact digital qubit-readout classifiers under calibration and controller budgets.

**Research question:** At a fixed acquisition time, how do temporal compression and numerical precision change the calibration examples needed to reach a chosen assignment accuracy?

**Product goal:** A quantum-control engineer supplies labeled I/Q records and a resource budget; the tool compares credible classifiers, shows the accuracy/cost tradeoff, and exports an auditable coefficient package for a streaming digital engine.

Status: thesis and project specification, December 14, 2026. No benchmark, implementation, synthesis or hardware result yet. Product demand and scientific novelty are unvalidated. The private [GitHub repository](https://github.com/nilakarthikesan/qubit-readout-lab) has [eight unassigned kickoff tasks](https://github.com/nilakarthikesan/qubit-readout-lab/issues).

## Start here

1. [Thesis and research direction](THESIS.md)
2. [Product and first-user workflow](docs/PRODUCT.md)
3. [Proposed team responsibilities](docs/TEAM.md)
4. [Milestones and initial task backlog](docs/ROADMAP.md)
5. [Public data and prior work](docs/DATA_AND_PRIOR_WORK.md)
6. [Evaluation contract](docs/EVALUATION.md)
7. [Proposed software/hardware boundary](docs/ARCHITECTURE.md)

## First build

The first version is a local benchmark and report, followed by coefficient export and a bit-accurate model. It uses the [public QICK/hls4ml I/Q dataset](https://zenodo.org/records/14427490). It compares optimized-window boxcar, matched filtering, regularized covariance-aware linear discrimination and a documented TPP reproduction, on the same held-out shots. We vary calibration-set size, a small number of contiguous temporal bins and numerical precision.

Later, a streaming SystemVerilog engine consumes the same coefficients and test vectors. Actual controller integration and repeated-session calibration are separate milestones requiring appropriate access/data.

The first artifact is classical digital electronics and software around a quantum measurement. The public data are real recorded signals; replaying them is an offline experiment, not a new physical qubit or hardware validation.

## What is potentially ours

The product contribution is a dependable path from a lab's labeled records and constraints to a reproducible design decision and numerical handoff. The research contribution would be a supported, narrowly scoped result about how calibration size, feature count and precision interact. Existing work already establishes quantized FPGA readout and compact temporal preprocessing. We will report a negative result if strong simple baselines suffice.

Raw data, third-party research source archives, employer material, credentials and personal/application documents do not belong in this repository. Dataset and dependency licenses are tracked separately. No project-wide redistribution license has been selected yet.

See [contribution rules](CONTRIBUTING.md). Named team responsibilities are proposed work packages until accepted; no employer or academic partnership is implied.
