"""Train-only linear readout baselines for records shaped [shot, time, I/Q].

Every model is exported as a direct sample-weighted score, even when fitted on
contiguous-bin sums. Labels are prepared-state labels 0/1. A score of zero is
assigned to class 1. Fitting uses equal priors and the midpoint of fitted class
means; validation selects configurations and never adjusts their thresholds.

This module contains independent NumPy implementations, not downloaded TPP code.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, Optional, Sequence, Tuple

import numpy as np


def _records(X: Any, n_time: Optional[int] = None) -> np.ndarray:
    raw = np.asarray(X)
    if raw.ndim != 3 or raw.shape[0] < 1 or raw.shape[1] < 1 or raw.shape[2] != 2:
        raise ValueError("X must have nonempty shape [n_shots, n_time, 2]")
    if raw.dtype.kind not in "fiu":
        raise ValueError("X must contain real numeric samples")
    result = np.asarray(raw, dtype=np.float64)
    if not np.all(np.isfinite(result)):
        raise ValueError("X must contain only finite samples")
    if n_time is not None and result.shape[1] != n_time:
        raise ValueError("X acquisition length does not match the fitted model")
    return result


def _labels(y: Any, n: int) -> np.ndarray:
    result = np.asarray(y)
    if result.ndim != 1 or result.shape[0] != n:
        raise ValueError("y must have shape [n_shots]")
    if result.dtype.kind not in "biuf" or not np.all(np.isin(result, [0, 1])):
        raise ValueError("y must contain binary labels 0 and 1")
    result = result.astype(np.int64)
    if not np.all(np.bincount(result, minlength=2) > 0):
        raise ValueError("both label classes must be present")
    return result


def _fit_data(X: Any, y: Any) -> Tuple[np.ndarray, np.ndarray]:
    records = _records(X)
    return records, _labels(y, len(records))


def _integer(value: Any, name: str) -> int:
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)):
        raise ValueError(name + " must be an integer")
    return int(value)


def _window(start: int, end: Optional[int], n_time: int) -> Tuple[int, int]:
    start = _integer(start, "start")
    end = n_time if end is None else _integer(end, "end")
    if not 0 <= start < end <= n_time:
        raise ValueError("window must satisfy 0 <= start < end <= n_time")
    return start, end


def _shrinkage(value: float) -> float:
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ValueError("shrinkage must be a finite number in [0, 1]") from None
    if not np.isfinite(value) or not 0 <= value <= 1:
        raise ValueError("shrinkage must be a finite number in [0, 1]")
    return value


def _counts(y: np.ndarray) -> list:
    return np.bincount(y, minlength=2).astype(int).tolist()


@dataclass
class LinearReadout:
    """Frozen score ``sum(X * sample_weights) + bias`` with fit provenance.

    ``sample_weights`` is a read-only float64 array of shape [n_time, 2].
    ``metadata`` is JSON-compatible and records fit/selection provenance.
    """

    sample_weights: np.ndarray
    bias: float
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        weights = np.asarray(self.sample_weights)
        if weights.ndim != 2 or weights.shape[0] < 1 or weights.shape[1] != 2:
            raise ValueError("sample_weights must have shape [n_time, 2]")
        if weights.dtype.kind not in "fiu" or not np.all(np.isfinite(weights)):
            raise ValueError("sample_weights must be finite and real")
        self.sample_weights = np.array(weights, dtype=np.float64, copy=True)
        self.sample_weights.setflags(write=False)
        self.bias = float(self.bias)
        if not np.isfinite(self.bias):
            raise ValueError("bias must be finite")

    @property
    def configuration(self) -> Dict[str, Any]:
        return self.metadata.get("configuration", {})

    def decision_function(self, X: Any) -> np.ndarray:
        records = _records(X, n_time=len(self.sample_weights))
        return np.einsum("ntq,tq->n", records, self.sample_weights) + self.bias

    def predict(self, X: Any) -> np.ndarray:
        return (self.decision_function(X) >= 0).astype(np.int64)


def _class_means(features: np.ndarray, y: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    return features[y == 0].mean(axis=0), features[y == 1].mean(axis=0)


def _pooled_direction(
    features: np.ndarray, y: np.ndarray, shrinkage: float
) -> Tuple[np.ndarray, float, Dict[str, Any]]:
    """Pooled within-class covariance shrunk toward trace(Sigma)/d * I.

    A relative diagonal floor makes rank-deficient fits well-defined. If every
    fitted residual is zero, the covariance is replaced by identity: the means
    still determine the midpoint classifier, without enormous arbitrary scores.
    """
    shrinkage = _shrinkage(shrinkage)
    mu0, mu1 = _class_means(features, y)
    residuals = features - np.where(y[:, None] == 0, mu0, mu1)
    # Explicit contraction also avoids platform-BLAS floating-status warnings
    # observed for otherwise finite small matrices on the development host.
    covariance = np.einsum("ni,nj->ij", residuals, residuals) / max(len(y) - 2, 1)
    scale = float(np.trace(covariance) / features.shape[1])
    degenerate = scale <= np.finfo(np.float64).tiny
    if degenerate:
        regularized = np.eye(features.shape[1], dtype=np.float64)
        floor = 0.0
    else:
        floor = scale * 1e-12
        regularized = (1.0 - shrinkage) * covariance
        regularized += (shrinkage * scale + floor) * np.eye(features.shape[1])
    direction = np.linalg.solve(regularized, mu1 - mu0)
    bias = -0.5 * float(np.einsum("i,i->", direction, mu0 + mu1))
    return direction, bias, {
        "covariance_estimator": "pooled_within_class_unbiased_when_n_gt_2",
        "shrinkage_target": "trace_covariance_over_dimension_times_identity",
        "shrinkage": shrinkage,
        "covariance_scale": scale,
        "relative_diagonal_floor": floor,
        "zero_covariance_identity_fallback": bool(degenerate),
    }


def _metadata(method: str, configuration: dict, y: np.ndarray, n_features: int) -> dict:
    return {
        "method": method,
        "configuration": configuration,
        "fit": {
            "n_shots": int(len(y)),
            "class_counts": _counts(y),
            "n_features": int(n_features),
            "statistics_source": "fit_only",
            "threshold": "equal_prior_midpoint_of_fitted_class_means",
            "decision_tie_class": 1,
        },
    }


def fit_boxcar(
    X_fit: Any,
    y_fit: Any,
    start: int = 0,
    end: Optional[int] = None,
    shrinkage: float = 0.1,
) -> LinearReadout:
    """Sum one fixed window, then discriminate its two I/Q sums using pooled LDA.

    The temporal weights are uniform within the window. Its two-dimensional
    I/Q direction and midpoint threshold use fit shots only.
    """
    X, y = _fit_data(X_fit, y_fit)
    start, end = _window(start, end, X.shape[1])
    features = X[:, start:end, :].sum(axis=1)
    direction, bias, covariance = _pooled_direction(features, y, shrinkage)
    weights = np.zeros((X.shape[1], 2), dtype=np.float64)
    weights[start:end] = direction
    config = {"start": start, "end": end, "n_time": int(X.shape[1]), "shrinkage": float(shrinkage)}
    meta = _metadata("boxcar", config, y, 2)
    meta["fit"].update(covariance)
    return LinearReadout(weights, bias, meta)


def fit_matched_filter(X_fit: Any, y_fit: Any) -> LinearReadout:
    """Mean-difference temporal filter, optimal for shared isotropic white noise."""
    X, y = _fit_data(X_fit, y_fit)
    mu0, mu1 = _class_means(X.reshape(len(X), -1), y)
    direction = mu1 - mu0
    bias = -0.5 * float(np.einsum("i,i->", direction, mu0 + mu1))
    meta = _metadata("matched_filter", {"n_time": int(X.shape[1])}, y, direction.size)
    return LinearReadout(direction.reshape(X.shape[1], 2), bias, meta)


def fit_lda(
    X_fit: Any,
    y_fit: Any,
    n_bins: Optional[int] = 32,
    shrinkage: float = 0.1,
) -> LinearReadout:
    """Pooled-covariance discrimination on contiguous I/Q bin sums.

    ``n_bins=None`` retains every sample (full covariance mode). Integer bin
    counts must be between 1 and the acquisition length. No test or validation
    statistics enter covariance estimation. Default selection limits dimension
    to 64; explicit full-sample mode can cost quadratic memory/cubic solve time.
    """
    X, y = _fit_data(X_fit, y_fit)
    full_sample = n_bins is None
    n_bins = X.shape[1] if full_sample else _integer(n_bins, "n_bins")
    if not 1 <= n_bins <= X.shape[1]:
        raise ValueError("n_bins must be between 1 and n_time, or None for full samples")
    edges = np.linspace(0, X.shape[1], n_bins + 1, dtype=int)
    binned = np.stack([X[:, lo:hi, :].sum(axis=1) for lo, hi in zip(edges[:-1], edges[1:])], axis=1)
    direction, bias, covariance = _pooled_direction(binned.reshape(len(X), -1), y, shrinkage)
    bin_weights = direction.reshape(n_bins, 2)
    sample_weights = np.empty((X.shape[1], 2), dtype=np.float64)
    for index, (lo, hi) in enumerate(zip(edges[:-1], edges[1:])):
        sample_weights[lo:hi] = bin_weights[index]
    config = {
        "n_time": int(X.shape[1]),
        "n_bins": int(n_bins),
        "bin_edges": edges.tolist(),
        "feature_mode": "full_sample" if full_sample else "contiguous_bin_sums",
        "shrinkage": float(shrinkage),
    }
    meta = _metadata("pooled_covariance_lda", config, y, 2 * n_bins)
    meta["fit"].update(covariance)
    return LinearReadout(sample_weights, bias, meta)


def _validation(X: Any, y: Any, n_time: int) -> Tuple[np.ndarray, np.ndarray]:
    records = _records(X, n_time=n_time)
    return records, _labels(y, len(records))


def _metric(model: LinearReadout, X: np.ndarray, y: np.ndarray) -> dict:
    predicted = model.predict(X)
    confusion = np.zeros((2, 2), dtype=np.int64)
    np.add.at(confusion, (y, predicted), 1)
    class_error = [float(np.mean(predicted[y == c] != c)) for c in (0, 1)]
    return {"balanced_error": float(np.mean(class_error)), "class_error": class_error, "confusion_counts": confusion.tolist()}


def _selected(model: LinearReadout, rows: list, chosen: int, y: np.ndarray, tie_break: list) -> LinearReadout:
    model.metadata["selection"] = {
        "statistics_source": "validation_only",
        "metric": "balanced_error",
        "n_shots": int(len(y)),
        "class_counts": _counts(y),
        "candidates": rows,
        "chosen_index": int(chosen),
        "tie_break": tie_break,
        "refit_on_validation": False,
        "threshold_tuned_on_validation": False,
    }
    return model


def select_optimized_boxcar(
    X_fit: Any,
    y_fit: Any,
    X_val: Any,
    y_val: Any,
    window_grid: Optional[Iterable[Tuple[int, int]]] = None,
    grid_points: int = 9,
    shrinkage: float = 0.1,
) -> LinearReadout:
    """Choose a window using calibration validation balanced error only.

    With no explicit grid, use all start/end pairs from evenly spaced sample
    boundaries. Exact ties favor shorter windows, then earlier starts. Each
    candidate's direction and threshold are fitted exclusively on X_fit/y_fit.
    """
    X, y = _fit_data(X_fit, y_fit)
    V, labels = _validation(X_val, y_val, X.shape[1])
    shrinkage = _shrinkage(shrinkage)
    if window_grid is None:
        grid_points = _integer(grid_points, "grid_points")
        if grid_points < 2:
            raise ValueError("grid_points must be at least 2")
        boundaries = np.unique(np.linspace(0, X.shape[1], min(grid_points, X.shape[1] + 1), dtype=int))
        windows = [(int(a), int(b)) for a in boundaries for b in boundaries if a < b]
    else:
        windows = [_window(a, b, X.shape[1]) for a, b in window_grid]
    windows = sorted(set(windows), key=lambda pair: (pair[1] - pair[0], pair[0], pair[1]))
    if not windows:
        raise ValueError("window_grid must contain at least one valid window")
    models, rows = [], []
    for start, end in windows:
        model = fit_boxcar(X, y, start, end, shrinkage)
        rows.append({"configuration": dict(model.configuration), **_metric(model, V, labels)})
        models.append(model)
    chosen = min(range(len(rows)), key=lambda i: (rows[i]["balanced_error"], windows[i][1] - windows[i][0], windows[i][0], windows[i][1]))
    model = models[chosen]
    model.metadata["method"] = "optimized_window_boxcar"
    return _selected(model, rows, chosen, labels, ["balanced_error", "shorter_window", "earlier_start", "earlier_end"])


def select_lda(
    X_fit: Any,
    y_fit: Any,
    X_val: Any,
    y_val: Any,
    n_bins_candidates: Sequence[Optional[int]] = (1, 2, 4, 8, 16, 32),
    shrinkage_candidates: Sequence[float] = (0.01, 0.1, 0.5, 1.0),
) -> LinearReadout:
    """Select bin count/shrinkage on validation without refitting selected weights.

    Integer candidates above n_time are omitted, allowing the default grid on
    short records. ``None`` explicitly requests full-sample covariance. Ties
    favor fewer bins, then greater shrinkage, then supplied candidate order.
    """
    X, y = _fit_data(X_fit, y_fit)
    V, labels = _validation(X_val, y_val, X.shape[1])
    bins = []
    for count in n_bins_candidates:
        if count is None:
            bins.append(None)
        else:
            count = _integer(count, "n_bins candidate")
            if count < 1:
                raise ValueError("n_bins candidates must be positive")
            if count <= X.shape[1]:
                bins.append(count)
    bins = list(dict.fromkeys(bins))
    shrinkages = list(dict.fromkeys(_shrinkage(value) for value in shrinkage_candidates))
    if not bins or not shrinkages:
        raise ValueError("candidate grids must include a valid bin count and shrinkage")
    models, rows, keys = [], [], []
    for count in bins:
        for shrinkage in shrinkages:
            model = fit_lda(X, y, count, shrinkage)
            metric = _metric(model, V, labels)
            models.append(model)
            rows.append({"configuration": dict(model.configuration), **metric})
            keys.append((metric["balanced_error"], model.configuration["n_bins"], -shrinkage, len(rows) - 1))
    chosen = min(range(len(rows)), key=lambda i: keys[i])
    return _selected(models[chosen], rows, chosen, labels, ["balanced_error", "fewer_bins", "greater_shrinkage", "candidate_order"])


# A descriptive fit alias for callers that treat validation selection as fitting.
fit_optimized_boxcar = select_optimized_boxcar
