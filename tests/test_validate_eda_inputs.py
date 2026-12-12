"""Tests for src/validate_eda_inputs.py."""

import os
import sys

import pandas as pd
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.validate_eda_inputs import validate_eda_inputs

RAW = ["Survived", "Age"]
FEATURES = ["Age", "Fare"]


@pytest.fixture
def frames():
    train = pd.DataFrame({"Survived": [0, 1], "Age": [20, 30]})
    test = pd.DataFrame({"Age": [25, 35]})
    processed = pd.DataFrame({"Survived": [0, 1], "Age": [1, 2], "Fare": [3, 4]})
    return train, test, processed


def test_valid_inputs_return_none(frames):
    assert validate_eda_inputs(*frames, RAW, FEATURES) is None


def test_extra_columns_are_allowed(frames):
    train, test, processed = frames
    train["Extra"] = 1
    assert validate_eda_inputs(train, test, processed, RAW, FEATURES) is None


def test_custom_target_name(frames):
    train, test, processed = frames
    train = train.rename(columns={"Survived": "Alive"})
    processed = processed.rename(columns={"Survived": "Alive"})
    assert (
        validate_eda_inputs(
            train, test, processed, ["Alive", "Age"], FEATURES, target="Alive"
        )
        is None
    )


def test_empty_training_data_is_rejected(frames):
    _, test, processed = frames
    empty = pd.DataFrame(columns=["Survived", "Age"])
    with pytest.raises(ValueError, match="must not be empty"):
        validate_eda_inputs(empty, test, processed, RAW, FEATURES)


def test_missing_raw_column_is_rejected(frames):
    train, test, processed = frames
    with pytest.raises(ValueError, match="Raw training data is missing columns"):
        validate_eda_inputs(train.drop(columns=["Age"]), test, processed, RAW, FEATURES)


def test_labelled_test_data_is_rejected(frames):
    train, test, processed = frames
    test["Survived"] = 0
    with pytest.raises(ValueError, match="must be unlabelled"):
        validate_eda_inputs(train, test, processed, RAW, FEATURES)


def test_missing_processed_feature_is_rejected(frames):
    train, test, processed = frames
    with pytest.raises(ValueError, match="Processed training data is missing"):
        validate_eda_inputs(
            train, test, processed.drop(columns=["Fare"]), RAW, FEATURES
        )


def test_non_dataframe_raises_type_error(frames):
    train, test, _ = frames
    with pytest.raises(TypeError, match="DataFrames"):
        validate_eda_inputs(train, test, "not a frame", RAW, FEATURES)
