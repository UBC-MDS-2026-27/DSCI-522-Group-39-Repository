"""Tests for src/summarize_missingness.py."""

import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.summarize_missingness import summarize_missingness


@pytest.fixture
def train():
    return pd.DataFrame(
        {"age": [1, np.nan, 3, np.nan], "cabin": [np.nan] * 4, "fare": [1, 2, 3, 4]}
    )


@pytest.fixture
def test_df():
    return pd.DataFrame(
        {
            "age": [1, 2, np.nan, 4],
            "cabin": [np.nan, 1, 1, 1],
            "fare": [1, 2, 3, 4],
            "extra": [np.nan] * 4,
        }
    )


def test_counts_and_percentages_are_correct(train, test_df):
    result = summarize_missingness(train, test_df)
    assert result.loc["age", "Training: missing (n)"] == 2
    assert result.loc["age", "Training: missing (%)"] == 50.0
    assert result.loc["age", "Test: missing (n)"] == 1
    assert result.loc["age", "Test: missing (%)"] == 25.0


def test_sorted_by_training_percentage_and_ignores_unshared_columns(train, test_df):
    result = summarize_missingness(train, test_df)
    assert list(result.index) == ["cabin", "age"]
    assert "extra" not in result.index


def test_no_missing_values_returns_empty_table():
    clean = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    result = summarize_missingness(clean, clean)
    assert result.empty
    assert "Training: missing (n)" in result.columns


def test_column_missing_only_in_test_is_kept():
    train = pd.DataFrame({"a": [1, 2]})
    test = pd.DataFrame({"a": [np.nan, 2]})
    result = summarize_missingness(train, test)
    assert list(result.index) == ["a"]


def test_non_dataframe_raises_type_error(train):
    with pytest.raises(TypeError, match="DataFrames"):
        summarize_missingness(train, [1, 2, 3])


def test_no_shared_columns_raises_value_error():
    with pytest.raises(ValueError, match="share no columns"):
        summarize_missingness(pd.DataFrame({"a": [1]}), pd.DataFrame({"b": [1]}))


def test_empty_data_raises_value_error(train):
    with pytest.raises(ValueError, match="empty"):
        summarize_missingness(train, pd.DataFrame())
