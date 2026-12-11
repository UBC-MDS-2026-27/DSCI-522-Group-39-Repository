"""Check that the EDA input files have the expected columns."""

import pandas as pd


def validate_eda_inputs(
    train, kaggle_test, processed, raw_required, processed_required, target="Survived"
):
    """Stop with an error if an EDA input file is not as expected.

    Parameters
    ----------
    train : pandas.DataFrame
        Raw labelled training data.
    kaggle_test : pandas.DataFrame
        Raw test data. It must not contain the target column.
    processed : pandas.DataFrame
        Processed training data with the modelling features.
    raw_required : list of str
        Columns that ``train`` must contain.
    processed_required : list of str
        Feature columns that ``processed`` must contain. The target column
        is also required.
    target : str, default "Survived"
        Name of the target column.

    Returns
    -------
    None
        The function only checks the data. It returns nothing if all checks
        pass.

    Raises
    ------
    TypeError
        If ``train``, ``kaggle_test`` or ``processed`` is not a DataFrame.
    ValueError
        If required columns are missing, if the test data has the target
        column, or if the training data is empty.
    """
    for data in [train, kaggle_test, processed]:
        if not isinstance(data, pd.DataFrame):
            raise TypeError("train, kaggle_test and processed must be DataFrames.")

    missing = []
    for col in raw_required:
        if col not in train.columns:
            missing.append(col)
    if len(missing) > 0:
        raise ValueError(f"Raw training data is missing columns: {sorted(missing)}")

    if target in kaggle_test.columns:
        raise ValueError(f"Kaggle test data must be unlabelled (no {target} column).")

    missing = []
    for col in [target] + list(processed_required):
        if col not in processed.columns:
            missing.append(col)
    if len(missing) > 0:
        raise ValueError(
            f"Processed training data is missing columns: {sorted(missing)}"
        )

    if train.empty or processed.empty:
        raise ValueError("Training input files must not be empty.")
