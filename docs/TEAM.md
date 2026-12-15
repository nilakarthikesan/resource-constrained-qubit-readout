# Proposed team and working agreement

This document describes a possible collaboration on **qubit readout under memory, latency and calibration limits**. Participation, responsibilities and availability require each person's agreement. The intended first artifact is a reproducible benchmark and classical digital readout engine around superconducting qubits. No employer sponsorship, equipment, proprietary information or work time is assumed.

## Backgrounds and proposed contributions

| Person | Relevant background | Proposed contribution |
|---|---|---|
| **Nila Karthikesan** | Software infrastructure, controlled research evaluation, GTSfM visualization/workshop work, security research and grasp-data validity work. Quantum-measurement expertise remains a training need. | Own the research question, reference models, data provenance, evaluation protocol and integration. |
| **[Shaurya Agarwal](https://www.linkedin.com/in/-shaurya-agarwal)** | RTL, SystemVerilog/UVM, synthesis, verification and physical-design experience. His current Apple chip-design role is user-confirmed. | Translate a validated algorithm into a bit-accurate arithmetic specification, streaming architecture and verification plan. |
| **[Jordyn Cobbs](https://www.linkedin.com/in/jordyn-cobbs)** | Nila confirmed that “Jordy” refers to this profile. Historical Ford product-development and failure-mode work; current Apple engineering-program background. Her specific Apple product/team remit is unverified. | Review reliability, system interfaces, acceptance criteria and engineering handoffs. |
| **[Chris Witherspoon](https://www.linkedin.com/in/cwither)** | IBM AI analytics/automation consulting and aerospace/systems experience, including requirements, subsystem interfaces and verification planning. | Organize experiment automation, requirements traceability and integration checks. |
| **[Samuel Kwame Amoh-Martin](https://www.linkedin.com/in/samuel-kwame-amoh-martin-a5638a236)** | Information Science and prior product-management experience. IBM employment is supported; Nila reports a current product perspective. Exact current title and remit remain open. | Define the intended user, calibration-cost accounting, workflow requirements and adoption hypothesis. |

Nila and Shaurya form the **proposed technical core** because the first dependency is a trustworthy reference connected to implementable digital arithmetic. Jordyn, Chris and Samuel have bounded supporting work packages with concrete outputs. This structure can change when people accept tasks and demonstrate where their expertise is most useful. Employer names do not establish quantum expertise or access to quantum hardware.

## First bounded deliverables

**Nila:** produce an experiment specification defining the prepared-state assignment task, acquisition duration, calibration-shot budget, data splits and metrics. Include optimized-window boxcar, matched filtering, covariance-aware linear discrimination and TPP. Record dataset permissions and missing session metadata. Acceptance means a reviewer can identify which observations are training data, what the classifier may see online and which claims the available data support.

**Shaurya:** review that specification and produce a resource and arithmetic worksheet. Define sample representation, coefficient storage, accumulator bounds, rounding, saturation, throughput and post-acquisition latency. Sketch a streaming interface and atomic coefficient-update behavior. Acceptance means the software reference can generate unambiguous expected outputs for the future engine and that resource estimates state their target and assumptions.

**Jordyn:** create a short failure-mode register covering missing or misordered samples, input saturation, stale calibration, reset, interrupted updates and inconsistent record lengths. Connect each failure to detection, handling and an acceptance check. Acceptance means integration reviewers can tell whether a record should be processed, flagged or rejected without inventing behavior during implementation.

**Chris:** convert the experiment and interface requirements into a run manifest and requirements-to-check matrix. Specify reproducible configuration capture, artifact naming, result provenance and regression reporting. Acceptance means another contributor can trace a reported metric back to its dataset, split, model and arithmetic configuration. Initial work is a specification; implementation follows the agreed experiment scope.

**Samuel:** draft a one-page product hypothesis for quantum-control engineers choosing a readout implementation under controller constraints. Describe inputs, outputs, the existing decision workflow and the evidence that would make the tool useful. Separate calibration shots, elapsed downtime and engineering effort. Acceptance means the hypothesis can be tested without claiming customer demand. Interviews or outreach require a separately authorized next step.

## Task ownership, review and credit

Before work begins, each task should have an explicitly accepting owner, a bounded artifact, dependencies and an agreed acceptance check. Proposed responsibilities do not assign work automatically. Availability and milestones should be recorded only after contributors supply them; this document sets no deadlines.

Nila reviews data and evaluation changes; Shaurya reviews arithmetic and interface changes. Cross-review should connect the two: accuracy reports must identify their actual numerical implementation, and digital estimates must identify the tested classifier. Jordyn and Chris review failure handling and reproducibility; Samuel reviews whether outputs answer the intended user's decision. Record unresolved objections rather than treating review as automatic approval.

A **qualified quantum-measurement reviewer** is still needed to assess physical modeling, trajectory generation, label interpretation and experimental claims. No named academic has agreed to participate. Until that review and suitable data exist, simulation results remain simulation results, and synthesis estimates remain estimates.

Keep a contribution log linking decisions, code, datasets, reviews and writing to their actual contributors. Agree on credit before public release and revise it as contributions develop. Source reuse requires attribution and license compliance. Publication authorship, project leadership and public affiliation descriptions should reflect completed contributions and explicit agreement.
