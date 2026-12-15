# M1: frozen QICK subset baseline experiment

The user authorized implementation of this contract on December 14, 2026. M1 builds a reproducible floating-point data pipeline and baseline report. It does not test the full precision/resource/calibration thesis. Record the frozen configuration hash before final scoring; measured results belong in generated artifacts.

## Data and acquisition boundary

Source: [Du, QICK dataset v1](https://zenodo.org/records/14427490). The official training array has 900,000 rows and the official test array 100,000 rows. Each row has 1,540 little-endian float64 entries, interpreted as 770 interleaved I/Q pairs. Labels are 0 = prepared ground, 1 = prepared excited, supported by the [pinned notebook](https://github.com/fastmachinelearning/ml-quantum-readout/blob/2c7efadb21c1aa2bab2e5fc12ff403cb28af5d25/final/train.ipynb). Preserve native signed values; do not cast to unsigned or infer physical volts.

Every primary method is limited to pairs **[0,500)**. The fixed reference uses **[100,500)**: 400 retained pairs after a 100-pair offset. The deadline is 500 pairs from record start, not 500 pairs after the offset. The [paper](https://arxiv.org/html/2501.14663v1) gives approximately 3.25 ns per interface cycle, yielding nominal deadline 1.625 μs. Counts govern the experiment; exact capture timing and hardware encoding remain unresolved.

Download complete label files and inspect array headers, verify complete label-file MD5s, and acquire waveform subsets by HTTP ranges. Require status 206, exact Content-Range, expected total source length and exact received length. Record range SHA-256, source file, row IDs and cache mapping. A range checksum does not verify the published full-waveform-file MD5. Do not download the full 12.3 GB waveform release for M1.

## Frozen sampling and partitions

Data seed: **20261214**. Sample source blocks uniformly without replacement before inspecting waveforms:

| Official split | Eligible full blocks | Selected blocks | Rows per block | Cached rows |
|---|---:|---:|---:|---:|
| Train | floor(900000/512) = 1757 | 16 | 512 | 8192 |
| Test | floor(100000/1024) = 97 | 12 | 1024 | 12288 |

Block j contains source rows [j×block_size,(j+1)×block_size). Trailing partial blocks are excluded. Use NumPy default_rng with seed 20261214 for block draws, train then test; sort blocks for caching. A separate default_rng seeded 20261215 selects role rows, class 0 then class 1, drawing train roles then test rows for each class. Record RNG/library versions and all selected IDs; manifests determine exact replay. Sampling blocks is not evidence that they are independent sessions.

From the cached official train pool, freeze **1,024 rows per class**: 768 FIT and 256 SELECTION. From the cached official test pool, freeze **4,096 rows per class**. Halt if either pool lacks the required class count; do not draw replacement blocks or select favorable records after inspection. Check labels, finite values, class counts and duplicate records; do not silently repair or reshuffle failures.

FIT supplies every learned mean, covariance, weight and threshold. SELECTION supplies only model/window selection. No refit follows selection. Remaining cached records are unused. The test set cannot influence settings, thresholds, exclusions or model choice.

## Baselines and selection

For feature vector z, use equal priors and midpoint score `w·(z−(μ0+μ1)/2)`, with class means from FIT. Predict label 1 for score ≥ 0. Mean-difference matched filtering uses `w=μ1−μ0`. No test-derived normalization is permitted.

For covariance-aware methods, form pooled within-class FIT covariance S using denominator nFIT−2. For dimension d, let scale=trace(S)/d and solve `[(1−α)S+(α+1e−12)scale·I]w=μ1−μ0`. If scale is at or below float64's smallest positive normal value, use identity covariance instead. Record this numerical floor/fallback; it is not a new classifier.

| Reported method | Features and candidates |
|---|---|
| Full boxcar | I/Q sums over [0,500) |
| Fixed reference boxcar | I/Q sums over [100,500) |
| Optimized boxcar | Starts {0,50,100,150,200}; ends {250,300,350,400,450,500}: 30 half-open windows |
| Mean-difference matched filter | All 1,000 I/Q entries from [0,500) |
| Selected binned shrinkage LDA | Contiguous bins {8,32} × shrinkage {0.01,0.1,0.5,1}: eight candidates |

Every boxcar uses two-dimensional pooled shrinkage LDA on its I/Q sums, with shrinkage 0.1 and a FIT midpoint threshold. Bin features are I/Q sums, with boundaries floor(k×500/B) for k=0…B; record the edges. Select the boxcar window and LDA candidate by lowest SELECTION balanced error. Ties prefer the simpler candidate: shorter boxcar then earlier start/end; fewer LDA bins then greater shrinkage, followed by fixed candidate order. All five reported methods share FIT/SELECTION/test identities. Thresholds are not fitted on SELECTION.

## Report and interpretation

Report test class counts, confusion matrices, both class error rates and balanced error. For each method, compute paired balanced-error differences against selected optimized boxcar; positive means worse. Use 10,000 stratified bootstrap resamples with seed **20261215**, resampling shared shot indices within each prepared class, and report 95% conditional iid intervals. Give per-class Wilson intervals. Unknown temporal dependence may invalidate iid coverage; no interval establishes across-session robustness.

Include provenance, split/configuration hashes, candidate selection outcomes and checks. Any necessary plan amendment must be logged, regenerate the frozen configuration hash and disclose prior test exposure. Test-driven tuning is prohibited. M1 has no accuracy-win requirement or 0.5 percentage-point pass/fail margin; that practical margin belongs to a separately frozen M2 study. Quantization, integer export, RTL, neural comparison, physical deployment and real drift/refresh claims are outside M1.

## After M1 scoring

The exposed M1 TEST IDs become a review/development set for any subsequent design changes. They cannot serve again as untouched confirmatory evidence for a method tuned after this report. Before M2, freeze a new evaluation manifest excluding these IDs (and check duplicates), or obtain another appropriate dataset. Merely changing the random seed does not make reused outcomes unseen.
