"""Tests for src/summarize_survival.py."""

import os
import sys

import pandas as pd
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.summarize_survival import summarize_survival


@pytest.fixture
def data():
    return pd.DataFrame(
        {
            "Sex": ["female", "female", "male", "male", "male"],
            "Survived": [1, 1, 0, 0, 1],
        }
    )


def test_rate_and_size_per_group(data):
    result = summarize_survival(data, "Sex")
    assert result.loc["female", "mean"] == 1.0
    assert result.loc["female", "size"] == 2
    assert result.loc["male", "mean"] == pytest.approx(1 / 3)
    assert result.loc["male", "size"] == 3


def test_order_argument_reorders_rows(data):
    result = summarize_survival(data, "Sex", order=["male", "female"])
    assert list(result.index) == ["male", "female"]


def test_custom_target_column(data):
    data = data.rename(columns={"Survived": "Alive"})
    result = summarize_survival(data, "Sex", target="Alive")
    assert result.loc["female", "mean"] == 1.0


def test_category_absent_from_data_gives_missing_row(data):
    result = summarize_survival(data, "Sex", order=["female", "other"])
    assert pd.isna(result.loc["other", "mean"])


def test_empty_data_gives_empty_summary():
    empty = pd.DataFrame({"Sex": [], "Survived": []})
    assert summarize_survival(empty, "Sex").empty


def test_non_dataframe_raises_type_error():
    with pytest.raises(TypeError, match="DataFrame"):
        summarize_survival({"Sex": ["m"]}, "Sex")


def test_unknown_column_raises_value_error(data):
    with pytest.raises(ValueError, match="not found"):
        summarize_survival(data, "Pclass")
