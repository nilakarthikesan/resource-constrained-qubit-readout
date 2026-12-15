# M1 run history

The hypothesis, data plan, role IDs and model-selection grids were frozen before test scoring. Source implementation commit: `5d7000b`.

## Attempt 1 — stopped before test exposure

Output directory: `m1-20261214/`. The pipeline loaded FIT and SELECTION only. With warnings treated as errors, the matched-filter bias calculation (`direction @ (mu0 + mu1)`) raised a NumPy `RuntimeWarning: divide by zero encountered in matmul`. No model bundle was frozen, no TEST records were loaded, and no metrics were scored. The directory retains the original configuration, source evidence and split manifest.

Correction: use an algebraically equivalent explicit vector contraction for bias calculations, matching the existing covariance contraction, and add a full-record large-offset midpoint control. No settings, source IDs, hypotheses or selection criteria change. Do not suppress numeric warnings. The rerun uses a new output directory; report its source hashes and commit.
