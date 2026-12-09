"""Tests for reusable classification metric calculations."""

import numpy as np
import pandas as pd
import pytest

from src.calculate_metrics import calculate_metrics


def test_perfect_predictions_return_perfect_metrics():
    metrics = calculate_metrics(
        pd.Series([0, 0, 1, 1]),
        np.array([0, 0, 1, 1]),
        np.array([0.1, 0.2, 0.8, 0.9]),
    )

    assert metrics == {
        "Accuracy": 1.0,
        "Precision": 1.0,
        "Recall": 1.0,
        "F1-score": 1.0,
        "ROC-AUC": 1.0,
    }


def test_imperfect_predictions_return_expected_metrics():
    metrics = calculate_metrics(
        np.array([0, 1, 0, 1]),
        np.array([0, 0, 1, 1]),
        np.array([0.1, 0.4, 0.6, 0.9]),
    )

    assert metrics["Accuracy"] == pytest.approx(0.5)
    assert metrics["Precision"] == pytest.approx(0.5)
    assert metrics["Recall"] == pytest.approx(0.5)
    assert metrics["F1-score"] == pytest.approx(0.5)
    assert metrics["ROC-AUC"] == pytest.approx(0.75)


def test_no_positive_predictions_return_zero_precision_recall_and_f1():
    metrics = calculate_metrics(
        np.array([0, 1, 0, 1]),
        np.array([0, 0, 0, 0]),
        np.array([0.1, 0.2, 0.3, 0.4]),
    )

    assert metrics["Precision"] == 0.0
    assert metrics["Recall"] == 0.0
    assert metrics["F1-score"] == 0.0


def test_mismatched_input_lengths_raise_clear_error():
    with pytest.raises(ValueError, match="must have equal lengths"):
        calculate_metrics(
            np.array([0, 1]),
            np.array([0]),
            np.array([0.1, 0.9]),
        )
