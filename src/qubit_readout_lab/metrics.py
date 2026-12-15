"""Binary prepared-state assignment metrics and conditional uncertainty.

Inputs are fixed predictions on the same shots. Wilson and bootstrap intervals
assume iid shots within each prepared class. They do not measure variation across
calibration fits, sessions, devices, or model-selection procedures. Prepared
labels are not asserted to be perfect quantum-state ground truth.
"""

from numbers import Integral, Real
from statistics import NormalDist
from typing import Any, Dict, Mapping

import numpy as np


UNCERTAINTY_SCOPE = (
    "Conditional on the supplied capture and fixed predictions; assumes iid "
    "shots within each prepared class. Excludes calibration-fit and selection "
    "variability; does not establish across-session or across-device generalization."
)


def _binary_vector(values: Any, name: str) -> np.ndarray:
    array = np.asarray(values)
    if array.ndim != 1 or array.size == 0:
        raise ValueError("{} must be a nonempty one-dimensional array".format(name))
    if array.dtype.kind not in "biuf":
        raise ValueError("{} must contain numeric binary labels 0 and 1".format(name))
    if not np.all(np.isfinite(array)) or not np.all((array == 0) | (array == 1)):
        raise ValueError("{} must contain only finite binary labels 0 and 1".format(name))
    return array.astype(np.int8, copy=False)


def _labels(y_true: Any) -> np.ndarray:
    labels = _binary_vector(y_true, "y_true")
    if np.unique(labels).size != 2:
        raise ValueError("y_true must include both prepared classes for balanced error")
    return labels


def _predictions(values: Any, labels: np.ndarray, name: str) -> np.ndarray:
    predictions = _binary_vector(values, name)
    if predictions.shape != labels.shape:
        raise ValueError("{} must have the same length as y_true".format(name))
    return predictions


def _confidence(confidence: float) -> float:
    if (
        isinstance(confidence, (bool, np.bool_))
        or not isinstance(confidence, Real)
        or not np.isfinite(confidence)
        or not 0.0 < confidence < 1.0
    ):
        raise ValueError("confidence must be a finite number strictly between 0 and 1")
    return float(confidence)


def _wilson(errors: int, n: int, confidence: float) -> Dict[str, Any]:
    # Wilson score interval for a binomial proportion; valid also at 0/n and n/n.
    # Lower-tail form avoids rounding (1 + confidence) / 2 to exactly 1.
    z = -NormalDist().inv_cdf((1.0 - confidence) / 2.0)
    proportion = errors / n
    z_squared = z * z
    denominator = 1.0 + z_squared / n
    center = (proportion + z_squared / (2.0 * n)) / denominator
    half_width = (
        z
        * np.sqrt(proportion * (1.0 - proportion) / n + z_squared / (4.0 * n * n))
        / denominator
    )
    return {
        "method": "wilson_score",
        "confidence": confidence,
        "low": max(0.0, float(center - half_width)),
        "high": min(1.0, float(center + half_width)),
    }


def binary_metrics(y_true: Any, y_pred: Any, confidence: float = 0.95) -> Dict[str, Any]:
    """Return confusion counts, conditional class errors, balanced error/fidelity.

    The confusion matrix has prepared-label rows and predicted-label columns:
    ``[[TN, FP], [FN, TP]]``. Wilson intervals are provided for each class error,
    not for balanced error. All returned values are JSON serializable.
    """
    labels = _labels(y_true)
    predictions = _predictions(y_pred, labels, "y_pred")
    confidence = _confidence(confidence)
    matrix = np.bincount(2 * labels + predictions, minlength=4).reshape(2, 2)
    per_class = {}
    for state in (0, 1):
        n = int(matrix[state].sum())
        errors = int(matrix[state, 1 - state])
        rate = errors / n
        per_class[str(state)] = {
            "n": n,
            "errors": errors,
            "error_rate": rate,
            "fidelity": 1.0 - rate,
            "error_interval": _wilson(errors, n, confidence),
        }
    balanced_error = (per_class["0"]["error_rate"] + per_class["1"]["error_rate"]) / 2.0
    return {
        "n_shots": int(labels.size),
        "confusion_matrix": matrix.tolist(),
        "confusion_axes": {"rows": "prepared_label", "columns": "predicted_label"},
        "per_class": per_class,
        "balanced_error": balanced_error,
        "balanced_fidelity": 1.0 - balanced_error,
        "uncertainty_scope": UNCERTAINTY_SCOPE,
    }


def paired_bootstrap_difference(
    y_true: Any,
    candidate_pred: Any,
    reference_pred: Any,
    n_resamples: int = 10000,
    confidence: float = 0.95,
    seed: int = 0,
) -> Dict[str, Any]:
    """Estimate candidate-minus-reference balanced error using paired shots.

    Negative differences favor the candidate. Within each prepared class, draw
    counts from the four joint candidate/reference error categories. This is
    exactly the iid paired stratified bootstrap for this statistic, with memory
    proportional to the number of resamples rather than shots times resamples.
    The interval is an unadjusted, pointwise percentile interval; it is not a
    simultaneous confidence band for a search across many configurations.
    """
    labels = _labels(y_true)
    candidate = _predictions(candidate_pred, labels, "candidate_pred")
    reference = _predictions(reference_pred, labels, "reference_pred")
    confidence = _confidence(confidence)
    if isinstance(n_resamples, (bool, np.bool_)) or not isinstance(n_resamples, Integral) or n_resamples < 2:
        raise ValueError("n_resamples must be an integer of at least 2")
    if isinstance(seed, (bool, np.bool_)) or not isinstance(seed, Integral) or seed < 0:
        raise ValueError("seed must be a nonnegative integer")
    rng = np.random.default_rng(int(seed))
    bootstrap_difference = np.zeros(int(n_resamples), dtype=np.float64)
    observed_difference = 0.0
    category_counts = {}
    for state in (0, 1):
        selected = labels == state
        candidate_errors = candidate[selected] != state
        reference_errors = reference[selected] != state
        # 00, 01, 10, 11: the candidate error is the high bit.
        categories = 2 * candidate_errors.astype(np.int8) + reference_errors.astype(np.int8)
        counts = np.bincount(categories, minlength=4)
        n = int(counts.sum())
        draws = rng.multinomial(n, counts / n, size=int(n_resamples))
        bootstrap_difference += 0.5 * (draws[:, 2] - draws[:, 1]) / n
        observed_difference += 0.5 * (int(counts[2]) - int(counts[1])) / n
        category_counts[str(state)] = {
            "neither_error": int(counts[0]),
            "reference_error_only": int(counts[1]),
            "candidate_error_only": int(counts[2]),
            "both_error": int(counts[3]),
        }
    tail = (1.0 - confidence) / 2.0
    low, high = np.quantile(bootstrap_difference, [tail, 1.0 - tail])
    return {
        "metric": "balanced_error_candidate_minus_reference",
        "estimate": float(observed_difference),
        "interval": {
            "method": "paired_class_stratified_bootstrap_percentile",
            "confidence": confidence,
            "low": float(low),
            "high": float(high),
            "coverage": "pointwise_unadjusted",
        },
        "n_resamples": int(n_resamples),
        "seed": int(seed),
        "paired_error_counts": category_counts,
        "uncertainty_scope": UNCERTAINTY_SCOPE,
    }


def compare_models_to_boxcar(
    y_true: Any,
    predictions_by_model: Mapping[str, Any],
    boxcar_name: str = "optimized_boxcar",
    n_resamples: int = 10000,
    confidence: float = 0.95,
    seed: int = 0,
) -> Dict[str, Any]:
    """Build a JSON report with pointwise paired comparisons to a fixed boxcar.

    All predictions must already be frozen on the same ordered test shots. This
    helper performs no selection or fitting; the caller is responsible for
    choosing the boxcar window and all models without these evaluation labels.
    The reference self-comparison is included and has an exactly zero interval.
    """
    if not isinstance(predictions_by_model, Mapping) or not predictions_by_model:
        raise ValueError("predictions_by_model must be a nonempty mapping")
    if any(not isinstance(name, str) or not name for name in predictions_by_model):
        raise ValueError("model names must be nonempty strings")
    if not isinstance(boxcar_name, str) or boxcar_name not in predictions_by_model:
        raise ValueError("boxcar_name must identify a prediction array in predictions_by_model")
    labels = _labels(y_true)
    predictions = {
        name: _predictions(values, labels, "predictions_by_model[{}]".format(name))
        for name, values in predictions_by_model.items()
    }
    metrics = {}
    comparisons = {}
    # Reusing the seed makes each result independent of dictionary ordering.
    for name in sorted(predictions):
        metrics[name] = binary_metrics(labels, predictions[name], confidence=confidence)
        comparisons[name] = paired_bootstrap_difference(
            labels,
            predictions[name],
            predictions[boxcar_name],
            n_resamples=n_resamples,
            confidence=confidence,
            seed=seed,
        )
    return {
        "reference_model": boxcar_name,
        "metrics_by_model": metrics,
        "comparisons_to_boxcar": comparisons,
        "uncertainty_scope": UNCERTAINTY_SCOPE,
        "comparison_scope": (
            "Pointwise unadjusted intervals for fixed comparisons; not a "
            "multiple-comparison-corrected search or evidence of the best model."
        ),
    }
