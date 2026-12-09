"""Unit tests for src.extract_title using pytest."""

import pandas as pd
import pytest

from src.extract_title import extract_title


def test_extract_title_standard_titles():
    """Normal case 1: standard Titanic titles are extracted cleanly."""
    names = pd.Series(
        [
            "Braund, Mr. Owen Harris",
            "Cumings, Mrs. John Bradley (Florence Briggs Thayer)",
            "Heikkinen, Miss. Laina",
            "Palsson, Master. Gosta Leonard",
        ]
    )
    expected = pd.Series(["Mr", "Mrs", "Miss", "Master"])
    result = extract_title(names)
    pd.testing.assert_series_equal(result, expected, check_dtype=False)


def test_extract_title_synonyms_and_rare_titles():
    """Normal case 2: synonyms map to Miss/Mrs and uncommon titles map to Rare."""
    names = pd.Series(
        [
            "Sagesser, Mlle. Emma",
            "Reynaldo, Ms. Encarnacion",
            "Aubart, Mme. Leontine Pauline",
            "Minahan, Dr. William Edward",
            "Uruchurtu, Don. Manuel E",
            "Rothes, the Countess. of (Lucy Noel Martha Dyer-Edwards)",
        ]
    )
    expected = pd.Series(["Miss", "Miss", "Mrs", "Rare", "Rare", "Rare"])
    result = extract_title(names)
    pd.testing.assert_series_equal(result, expected, check_dtype=False)


def test_extract_title_missing_pattern_nulls_and_custom_index():
    """Edge case 1: missing patterns and nulls map to Rare while preserving index."""
    names = pd.Series(
        ["Plain Name Without Period", None, "Leading.Dot"],
        index=[10, 20, 30],
    )
    expected = pd.Series(["Rare", "Rare", "Rare"], index=[10, 20, 30])
    result = extract_title(names)
    pd.testing.assert_series_equal(result, expected, check_dtype=False)


def test_extract_title_single_element_series():
    """Edge case 2: a single-element Series returns a single-element Series."""
    names = pd.Series(["Allen, Miss. Elisabeth Walton"], index=[99])
    expected = pd.Series(["Miss"], index=[99])
    result = extract_title(names)
    pd.testing.assert_series_equal(result, expected, check_dtype=False)


def test_extract_title_non_series_raises_type_error():
    """Error case 1: passing a non-Series input raises TypeError."""
    with pytest.raises(TypeError, match="pandas.Series"):
        extract_title(["Braund, Mr. Owen Harris"])


def test_extract_title_empty_series_raises_value_error():
    """Error case 2: passing an empty Series raises ValueError."""
    with pytest.raises(ValueError, match="non-empty"):
        extract_title(pd.Series([], dtype="str"))


def test_extract_title_numeric_series_raises_type_error():
    """Error case 3: passing a numeric Series raises TypeError."""
    with pytest.raises(TypeError, match="string values"):
        extract_title(pd.Series([101, 202, 303]))
