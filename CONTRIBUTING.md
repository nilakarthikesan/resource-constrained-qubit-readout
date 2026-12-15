# Working together

This repository starts with a product-oriented research specification. Agree the thesis, input contract and evidence boundary before algorithm/RTL implementation.

- Claim tasks only after agreeing scope and availability. Proposed team names are not confirmed commitments. Record actual contributions in changes and results; affiliation does not imply employer sponsorship or resources.
- Keep one bounded question per experiment. Freeze manifests and test holdouts before scoring. Fit only with permitted records, preserve unsuccessful configurations and report negative results.
- Label synthetic, offline measured-data replay, bit-model, RTL simulation, synthesis and physical measurements separately. Never call replay hardware validation.
- Use independently written implementations where source-code reuse rights are unresolved. Cite algorithms/data and preserve applicable licenses and change notices. Do not commit raw datasets, vendor tool products, private resumes/messages or employer/IP material.
- Review numerical changes with the digital owner and statistical/data changes with the evaluation owner. Physics assumptions require qualified measurement review; no reviewer is appointed yet.
- Keep credentials and `.env` files outside commits. No paid hardware/cloud allocation, external contacts or teammate invitations follow automatically from a task description.

Run `PYTHONPATH=src python3 -W error -m unittest discover -s tests -v` before changing data, statistics or numerical models. Tests include analytic controls, range/cache integrity, paired uncertainty and a synthetic end-to-end check that models are frozen before test loading. Synthetic checks are software tests, not hardware evidence. See README for the real-data pipeline. The project-wide license and eventual release policy remain open decisions; this repository is private.
