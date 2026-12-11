"""Pick top features by correlation with the target, skipping redundant ones."""

import pandas as pd


def select_top_features(
    corr,
    target,
    candidates,
    max_features=5,
    redundancy_threshold=0.70,
    labels=None,
):
    """Select the features most correlated with a target.

    Candidates are ranked by absolute correlation with the target. Going down
    the ranking, a feature is selected unless it is almost a copy of a
    feature that was already selected (absolute correlation at or above
    ``redundancy_threshold``), or ``max_features`` features are already chosen.

    Parameters
    ----------
    corr : pandas.DataFrame
        Correlation matrix that has the target and every candidate as both
        row and column labels.
    target : str
        Name of the target column in ``corr``.
    candidates : list of str
        Feature names to consider.
    max_features : int, default 5
        Maximum number of features to select. Must be at least 1.
    redundancy_threshold : float, default 0.70
        Correlation between two features at or above which the second one
        counts as a near-duplicate. Must be between 0 and 1.
    labels : dict, optional
        Maps feature names to nicer display names for the output table.
        Names that are not in the dict are shown unchanged.

    Returns
    -------
    selected : list of str
        Names of the selected features, strongest correlation first.
    decisions : pandas.DataFrame
        One row per candidate, in ranking order, with the columns
        ``Feature``, ``Correlation with target``, ``Decision`` and ``Reason``.

    Raises
    ------
    TypeError
        If ``corr`` is not a DataFrame.
    ValueError
        If ``candidates`` is empty, if the target or a candidate is not in
        ``corr``, or if ``max_features`` or ``redundancy_threshold`` is out
        of range.
    """
    if not isinstance(corr, pd.DataFrame):
        raise TypeError("corr must be a pandas DataFrame.")
    if len(candidates) == 0:
        raise ValueError("candidates must not be empty.")
    if max_features < 1:
        raise ValueError("max_features must be at least 1.")
    if redundancy_threshold < 0 or redundancy_threshold > 1:
        raise ValueError("redundancy_threshold must be between 0 and 1.")
    for name in [target] + list(candidates):
        if name not in corr.index:
            raise ValueError(f"Not found in the correlation matrix: {name}")

    if labels is None:
        labels = {}

    target_corr = corr.loc[candidates, target]
    ranked = target_corr.abs().sort_values(ascending=False).index

    selected = []
    rows = []
    for feature in ranked:
        # Find the first already-selected feature that is almost the same.
        twin = None
        for chosen in selected:
            if abs(corr.loc[feature, chosen]) >= redundancy_threshold:
                twin = chosen
                break

        if len(selected) >= max_features:
            decision = "Not selected"
            reason = f"top {max_features} already chosen"
        elif twin is not None:
            twin_name = labels.get(twin, twin).lower()
            twin_corr = corr.loc[feature, twin]
            decision = "Not selected"
            reason = f"near-duplicate of {twin_name} (r = {twin_corr:.2f})"
        else:
            selected.append(feature)
            decision = "Selected"
            reason = "high correlation, not redundant"

        display_name = labels.get(feature, feature)
        rows.append([display_name, round(target_corr[feature], 3), decision, reason])

    columns = ["Feature", "Correlation with target", "Decision", "Reason"]
    decisions = pd.DataFrame(rows, columns=columns)
    return selected, decisions
