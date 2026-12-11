"""Compare missing values between a training and a test data set."""

import pandas as pd


def summarize_missingness(train, test):
    """Count missing values in the columns shared by two data sets.

    Only columns that appear in both data sets are compared, and only those
    with at least one missing value in either data set are kept.

    Parameters
    ----------
    train : pandas.DataFrame
        Training data.
    test : pandas.DataFrame
        Test data, for example an unlabelled Kaggle test set.

    Returns
    -------
    pandas.DataFrame
        One row per column with missing values and the columns
        ``Training: missing (n)``, ``Training: missing (%)``,
        ``Test: missing (n)`` and ``Test: missing (%)``. Rows are sorted from
        the highest to the lowest training percentage. Percentages are not
        rounded.

    Raises
    ------
    TypeError
        If ``train`` or ``test`` is not a DataFrame.
    ValueError
        If either data set is empty, or if they share no columns.
    """
    if not isinstance(train, pd.DataFrame) or not isinstance(test, pd.DataFrame):
        raise TypeError("train and test must both be pandas DataFrames.")
    if train.empty or test.empty:
        raise ValueError("train and test must not be empty.")

    common = []
    for col in test.columns:
        if col in train.columns:
            common.append(col)
    if len(common) == 0:
        raise ValueError("train and test share no columns.")

    summary = pd.DataFrame(
        {
            "Training: missing (n)": train[common].isna().sum(),
            "Training: missing (%)": train[common].isna().mean() * 100,
            "Test: missing (n)": test[common].isna().sum(),
            "Test: missing (%)": test[common].isna().mean() * 100,
        }
    )

    # Keep columns that have missing values in the training or the test data.
    train_has_missing = summary["Training: missing (n)"] > 0
    test_has_missing = summary["Test: missing (n)"] > 0
    summary = summary[train_has_missing | test_has_missing]

    return summary.sort_values("Training: missing (%)", ascending=False)
