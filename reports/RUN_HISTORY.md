# M1 run history

The hypothesis, data plan, role IDs and model-selection grids were frozen before test scoring. Source implementation commit: `5d7000b`.

## Attempt 1 — stopped before test exposure

Output directory: `m1-20261214/`. The pipeline loaded FIT and SELECTION only. With warnings treated as errors, the matched-filter bias calculation (`direction @ (mu0 + mu1)`) raised a NumPy `RuntimeWarning: divide by zero encountered in matmul`. No model bundle was frozen, no TEST records were loaded, and no metrics were scored. The directory retains the original configuration, source evidence and split manifest.

Correction: use an algebraically equivalent explicit vector contraction for bias calculations, matching the existing covariance contraction, and add a full-record large-offset midpoint control. No settings, source IDs, hypotheses or selection criteria change. Do not suppress numeric warnings. The rerun uses a new output directory; report its source hashes and commit.

## Attempt 2 — completed

Source commit: `b5dde01`. Output: [m1-20261214-v2](m1-20261214-v2/REPORT.md). All 38 tests passed with warnings treated as errors before this run. Models were serialized and hashed before TEST loading; the exact split/configuration remained unchanged. No duplicate selected acquisition records were found. The five baselines achieved 95.825–96.008% balanced fidelity; all paired pointwise intervals against the selected boxcar include zero.

A same-configuration rerun from the cache reproduced model/config/source-plan hashes, every comparison/interval and analytic cost exactly, with only timestamps/wall times excluded. See [reproducibility check](m1-20261214-v2/reproducibility.json). No fitting or selection settings changed after seeing TEST outcomes. Future confirmatory designs must exclude exposed M1 TEST IDs.
