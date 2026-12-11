"""Tests for src/select_top_features.py."""

import os
import sys

import pandas as pd
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.select_top_features import select_top_features


@pytest.fixture
def corr():
    """Correlation matrix where b is a near-duplicate of a."""
    names = ["y", "a", "b", "c", "d"]
    return pd.DataFrame(
        [
            [1.0, 0.8, 0.7, -0.5, 0.1],
            [0.8, 1.0, 0.9, 0.1, 0.0],
            [0.7, 0.9, 1.0, 0.1, 0.0],
            [-0.5, 0.1, 0.1, 1.0, 0.2],
            [0.1, 0.0, 0.0, 0.2, 1.0],
        ],
        index=names,
        columns=names,
    )


def test_selects_strongest_and_skips_near_duplicate(corr):
    selected, decisions = select_top_features(corr, "y", ["a", "b", "c", "d"])
    assert selected == ["a", "c", "d"]
    b_row = decisions.set_index("Feature").loc["b"]
    assert b_row["Decision"] == "Not selected"
    assert "near-duplicate of a" in b_row["Reason"]


def test_negative_correlation_ranks_by_absolute_value(corr):
    selected, _ = select_top_features(corr, "y", ["c", "d"])
    assert selected == ["c", "d"]


def test_labels_change_display_names_but_not_selected(corr):
    labels = {"a": "Alpha", "b": "Beta"}
    selected, decisions = select_top_features(
        corr, "y", ["a", "b"], labels=labels
    )
    assert selected == ["a"]
    assert list(decisions["Feature"]) == ["Alpha", "Beta"]
    assert "near-duplicate of alpha" in decisions["Reason"].iloc[1]


def test_max_features_limit_is_respected(corr):
    selected, decisions = select_top_features(
        corr, "y", ["a", "c", "d"], max_features=1
    )
    assert selected == ["a"]
    assert list(decisions["Decision"]) == ["Selected", "Not selected", "Not selected"]


def test_threshold_boundary_counts_as_redundant():
    corr = pd.DataFrame(
        [[1.0, 0.9, 0.5], [0.9, 1.0, 0.70], [0.5, 0.70, 1.0]],
        index=["y", "a", "b"],
        columns=["y", "a", "b"],
    )
    selected, _ = select_top_features(corr, "y", ["a", "b"])
    assert selected == ["a"]


def test_single_candidate_is_selected(corr):
    selected, _ = select_top_features(corr, "y", ["a"])
    assert selected == ["a"]


def test_non_dataframe_raises_type_error():
    with pytest.raises(TypeError, match="DataFrame"):
        select_top_features([[1, 0], [0, 1]], "y", ["a"])


def test_unknown_candidate_raises_value_error(corr):
    with pytest.raises(ValueError, match="Not found"):
        select_top_features(corr, "y", ["a", "zzz"])


def test_invalid_max_features_raises_value_error(corr):
    with pytest.raises(ValueError, match="max_features"):
        select_top_features(corr, "y", ["a"], max_features=0)
