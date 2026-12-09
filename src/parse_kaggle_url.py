from urllib.parse import urlparse


def parse_kaggle_url(input_url):
    """Return the competition name from a Kaggle competition URL.

    Parameters
    ----------
    input_url : str
        HTTPS competition URL on kaggle.com or www.kaggle.com,
        with a path of /competitions/<competition-name>.
        A trailing slash is allowed.

    Returns
    -------
    str
        The competition name, such as "titanic".

    Raises
    ------
    TypeError
        If input_url is not a string.
    ValueError
        If input_url is not a valid HTTPS Kaggle competition URL.

    Examples
    --------
    >>> parse_kaggle_url("https://www.kaggle.com/competitions/titanic")
    'titanic'
    """
    if not isinstance(input_url, str):
        raise TypeError("input_url must be a string.")

    parsed = urlparse(input_url)
    parts = parsed.path.strip("/").split("/")

    if (
        parsed.scheme != "https"
        or parsed.hostname not in {"kaggle.com", "www.kaggle.com"}
        or len(parts) != 2
        or parts[0] != "competitions"
        or not parts[1]
    ):
        raise ValueError(
            "Use a URL such as https://www.kaggle.com/competitions/titanic."
        )

    return parts[1]
