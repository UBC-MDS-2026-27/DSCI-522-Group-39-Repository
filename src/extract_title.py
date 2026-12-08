"""Extract and normalize passenger titles from Titanic passenger names."""

import pandas as pd

COMMON_TITLES = ("Mr", "Mrs", "Miss", "Master")
TITLE_SYNONYMS = {"Mlle": "Miss", "Ms": "Miss", "Mme": "Mrs"}


def extract_title(names: pd.Series) -> pd.Series:
    """Extract normalized passenger titles from a Series of passenger names.

    Pulls the alphabetic title preceding a period (e.g., ``Mr.``, ``Mrs.``,
    ``Miss.``, ``Master.``), maps French and variant synonyms (``Mlle`` and
    ``Ms`` to ``Miss``, ``Mme`` to ``Mrs``), and groups all other or missing
    titles under ``"Rare"``.

    Parameters
    ----------
    names : pandas.Series
        A non-empty string-valued Series containing passenger names (for
        example, ``"Braund, Mr. Owen Harris"``).

    Returns
    -------
    pandas.Series
        A Series of normalized titles aligned to the index of ``names``, with
        values in ``{"Mr", "Mrs", "Miss", "Master", "Rare"}``.

    Raises
    ------
    TypeError
        If ``names`` is not a ``pandas.Series`` or does not have a string or
        object dtype.
    ValueError
        If ``names`` is empty.

    Examples
    --------
    >>> import pandas as pd
    >>> s = pd.Series(["Braund, Mr. Owen Harris", "Aubart, Mme. Leontine"])
    >>> extract_title(s).tolist()
    ['Mr', 'Mrs']
    """
    if not isinstance(names, pd.Series):
        raise TypeError(
            f"Expected 'names' to be a pandas.Series, got {type(names).__name__}."
        )

    if names.empty:
        raise ValueError("Expected 'names' to be a non-empty pandas.Series.")

    if not (pd.api.types.is_string_dtype(names) or pd.api.types.is_object_dtype(names)):
        raise TypeError(
            f"Expected 'names' to contain string values, got dtype '{names.dtype}'."
        )

    titles = names.str.extract(r" ([A-Za-z]+)\.", expand=False)
    titles = titles.replace(TITLE_SYNONYMS)
    return titles.where(titles.isin(COMMON_TITLES), "Rare")
