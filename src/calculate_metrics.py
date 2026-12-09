"""Reusable classification metrics for the Titanic modeling workflow."""

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def calculate_metrics(
    actual: pd.Series | np.ndarray,
    predicted: np.ndarray,
    probabilities: np.ndarray,
) -> dict[str, float]:
    """Calculate accuracy, precision, recall, F1-score, and ROC-AUC.

    Args:
        actual: True binary class labels, encoded as 0 or 1.
        predicted: Predicted binary class labels, encoded as 0 or 1.
        probabilities: Predicted probabilities for the positive class.

    Returns:
        A mapping of the five metric names to their calculated values.

    Raises:
        ValueError: If the input arrays do not have equal lengths.
    """
    if len({len(actual), len(predicted), len(probabilities)}) != 1:
        raise ValueError(
            "actual, predicted, and probabilities must have equal lengths."
        )

    return {
        "Accuracy": accuracy_score(actual, predicted),
        "Precision": precision_score(actual, predicted, zero_division=0),
        "Recall": recall_score(actual, predicted, zero_division=0),
        "F1-score": f1_score(actual, predicted, zero_division=0),
        "ROC-AUC": roc_auc_score(actual, probabilities),
    }
