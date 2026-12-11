"""Survival rate and group size for each category of a column."""

import pandas as pd


def summarize_survival(data, column, target="Survived", order=None):
    """Compute the survival rate and the size of each group.

    Parameters
    ----------
    data : pandas.DataFrame
        Data that contains ``column`` and ``target``.
    column : str
        Column whose categories define the groups.
    target : str, default "Survived"
        Column with 0/1 values. Its mean in each group is the survival rate.
    order : list, optional
        Categories to keep, in the order wanted. A category that is not in
        the data gets a row of missing values. If None, the groups are
        sorted by category.

    Returns
    -------
    pandas.DataFrame
        One row per category with the columns ``mean`` (survival rate between
        0 and 1) and ``size`` (number of rows in the group).

    Raises
    ------
    TypeError
        If ``data`` is not a DataFrame.
    ValueError
        If ``column`` or ``target`` is not a column of ``data``.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame.")
    if column not in data.columns:
        raise ValueError(f"Column not found in data: {column}")
    if target not in data.columns:
        raise ValueError(f"Column not found in data: {target}")

    summary = data.groupby(column, observed=True)[target].agg(["mean", "size"])
    if order is not None:
        summary = summary.reindex(order)
    return summary
