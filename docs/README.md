# Research documentation

**Resource-Constrained Qubit Readout** studies how calibration-shot budget, temporal representation and numerical precision affect superconducting-qubit assignment under controller constraints.

## Team review sequence

1. Read the [thesis](../THESIS.md): research question, hypotheses, prior overlap and contribution criteria.
2. Inspect the [frozen M1 experiment](M1_EXPERIMENT.md) and [configuration](../configs/m1.json): exactly which records, budgets and methods were used.
3. Review the [results](../reports/m1-20261214-v2/REPORT.md): five baselines, class errors and paired uncertainty on 8,192 held-out shots.
4. Use the [team review guide](M1_TEAM_REVIEW.md) to record questions and agree the next experiment.

## Documentation map

| Document | What it answers |
|---|---|
| [Thesis](../THESIS.md) | What is the scientific question, and what evidence would support a contribution? |
| [Data and prior work](DATA_AND_PRIOR_WORK.md) | Which public data/code are available and licensed? What provenance and metadata remain unresolved? |
| [Evaluation contract](EVALUATION.md) | How are labels, holdouts, selection, uncertainty and resource comparisons handled? |
| [Frozen M1 protocol](M1_EXPERIMENT.md) | What exact acquisition boundary, sampling plan and baseline grid produced M1? |
| [Architecture](ARCHITECTURE.md) | What software exists, and what integer/streaming interfaces remain proposed? |
| [Run instructions](../README.md#reproduce-m1) | How can another contributor run the checks and reproduce the report? |
| [Product hypothesis](PRODUCT.md) | Which engineering decision could the companion software support? |
| [Proposed team roles](TEAM.md) | Which backgrounds support each work package, and what participation remains unconfirmed? |
| [Team review guide](M1_TEAM_REVIEW.md) | What should each reviewer examine before the next milestone? |
| [Roadmap](ROADMAP.md) | Which milestones and tasks are complete or pending? |
| [Formal verification](FORMAL_VERIFICATION.md) | Where could Lean help after the arithmetic/interface contract is stable? |
| [Contribution rules](../CONTRIBUTING.md) | How are review, credit, source reuse and data handling managed? |

## Result and provenance files

| Artifact | Purpose |
|---|---|
| [M1 report](../reports/m1-20261214-v2/REPORT.md) | Primary human-readable results and limitations |
| [Standalone HTML](../reports/m1-20261214-v2/report.html) | Local/downloadable rendered report; GitHub shows its source |
| [Metrics](../reports/m1-20261214-v2/metrics.json) | Confusions, class intervals, paired comparisons, analytic costs and source/environment hashes |
| [Selection audit](../reports/m1-20261214-v2/model-selection.json) | Every calibration-selection candidate and the selected configuration |
| [Data integrity](../reports/m1-20261214-v2/data-integrity.json) | Counts, finite-value checks and exact-duplicate checks |
| [Source evidence](../reports/m1-20261214-v2/source-evidence.json) | Label checksums and byte-range identities/hashes |
| [Split manifest](../reports/m1-20261214-v2/split-manifest.json) | Immutable source row IDs for FIT, SELECTION and TEST |
| [Frozen float models](../reports/m1-20261214-v2/frozen-float-models.json) | Weights and metadata saved before TEST loading; not an integer hardware package |
| [Reproduction check](../reports/m1-20261214-v2/reproducibility.json) | Exact equality of models and numerical results in a second run |
| [Run history](../reports/RUN_HISTORY.md) | Pretest numerical correction and successful source commits |

M1 is an offline subset result. It does not establish measured drift, hardware validation, a precision sweep, or a new state-of-the-art classifier. The unchanged M1 artifacts retain their original identifiers and source hashes for reproducibility.
