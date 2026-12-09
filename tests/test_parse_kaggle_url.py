import pytest

from src.parse_kaggle_url import parse_kaggle_url


def test_parse_titanic_url():
    url = "https://www.kaggle.com/competitions/titanic"
    assert parse_kaggle_url(url) == "titanic"


def test_parse_another_competition_without_www():
    url = (
        "https://kaggle.com/competitions/" "house-prices-advanced-regression-techniques"
    )
    assert parse_kaggle_url(url) == "house-prices-advanced-regression-techniques"


def test_parse_url_with_trailing_slash():
    url = "https://www.kaggle.com/competitions/titanic/"
    assert parse_kaggle_url(url) == "titanic"


@pytest.mark.parametrize(
    "input_url",
    [
        "",
        "http://www.kaggle.com/competitions/titanic",
        "https://example.com/competitions/titanic",
        "https://www.kaggle.com/datasets/titanic",
        "https://www.kaggle.com/competitions",
        "https://www.kaggle.com/competitions/titanic/data",
    ],
)
def test_reject_invalid_url(input_url):
    with pytest.raises(ValueError):
        parse_kaggle_url(input_url)


@pytest.mark.parametrize("input_url", [None, 123])
def test_reject_non_string_input(input_url):
    with pytest.raises(TypeError):
        parse_kaggle_url(input_url)
