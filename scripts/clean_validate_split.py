"""Validate, split, clean, and preprocess the raw Titanic passenger datasets.

This script implements Step 2 of the Milestone 3 pipeline:
1. Validates the raw training and test CSV files against items 1-8 of the
   DSCI 522 data validation checklist using pointblank.
2. Performs a reproducible stratified train/holdout split on the labelled
   training data.
3. Runs target-distribution and correlation validation checks (items 9-11)
   strictly on the training split to prevent test-data leakage.
4. Learns missing-value imputation statistics from the training split only,
   transforms the training, holdout, and Kaggle test datasets, and writes
   processed CSV datasets and summary tables for downstream scripts.
"""

from pathlib import Path

import click
import numpy as np
import pandas as pd
import pointblank as pb
from sklearn.model_selection import train_test_split

TRAIN_COLUMNS = [
    "PassengerId",
    "Survived",
    "Pclass",
    "Name",
    "Sex",
    "Age",
    "SibSp",
    "Parch",
    "Ticket",
    "Fare",
    "Cabin",
    "Embarked",
]
TEST_COLUMNS = [col for col in TRAIN_COLUMNS if col != "Survived"]

INT_COLUMNS_TRAIN = ["PassengerId", "Survived", "Pclass", "SibSp", "Parch"]
INT_COLUMNS_TEST = ["PassengerId", "Pclass", "SibSp", "Parch"]
FLOAT_OR_NUM_COLUMNS = ["Age", "Fare"]
STRING_COLUMNS = ["Name", "Sex", "Ticket", "Cabin", "Embarked"]

TITLES = ["Master", "Miss", "Mr", "Mrs", "Rare"]
FEATURES = [
    "Pclass",
    "Sex_female",
    "Age",
    "SibSp",
    "Parch",
    "Fare",
    "FareLog",
    "FamilySize",
    "IsAlone",
    "HasCabin",
    "AgeMissing",
    "Embarked_C",
    "Embarked_Q",
    "Embarked_S",
] + [f"Title_{t}" for t in TITLES]


def load_csv_checked(path: Path) -> pd.DataFrame:
    """Checklist Item 1: Verify CSV file format and readability before loading."""
    if not path.exists() or not path.is_file():
        raise click.ClickException(f"Expected CSV file not found: {path}")

    if path.suffix.lower() != ".csv":
        raise click.ClickException(
            f"Invalid data file format for {path}: expected a .csv file."
        )

    if path.stat().st_size == 0:
        raise click.ClickException(f"Input CSV file is empty: {path}")

    try:
        df = pd.read_csv(path)
    except (
        pd.errors.ParserError,
        pd.errors.EmptyDataError,
        UnicodeDecodeError,
        OSError,
    ) as error:
        raise click.ClickException(
            f"Failed to parse CSV file {path}: {error}"
        ) from error

    if df.empty:
        raise click.ClickException(f"Input CSV file contains zero rows: {path}")

    return df


def _check_expected_dtypes(df: pd.DataFrame, is_train: bool) -> list[bool]:
    """Checklist Item 5: Check expected integer, numeric, and string dtypes."""
    int_cols = INT_COLUMNS_TRAIN if is_train else INT_COLUMNS_TEST

    for col in int_cols:
        if col not in df.columns or not pd.api.types.is_integer_dtype(df[col]):
            return [False]

    for col in FLOAT_OR_NUM_COLUMNS:
        if (
            col not in df.columns
            or not pd.api.types.is_numeric_dtype(df[col])
            or pd.api.types.is_bool_dtype(df[col])
        ):
            return [False]

    for col in STRING_COLUMNS:
        if col not in df.columns or not (
            pd.api.types.is_string_dtype(df[col])
            or pd.api.types.is_object_dtype(df[col])
        ):
            return [False]

    return [True]


def _check_category_diversity(df: pd.DataFrame, is_train: bool) -> list[bool]:
    """Checklist Item 8 helper: Ensure categorical columns do not collapse to 1 level."""
    cat_cols = ["Sex", "Pclass", "Embarked"]
    if is_train:
        cat_cols.append("Survived")

    for col in cat_cols:
        if col not in df.columns or df[col].dropna().nunique() < 2:
            return [False]

    return [True]


def validate_raw_dataset(df: pd.DataFrame, name: str, is_train: bool) -> None:
    """Validate raw Titanic data for Checklist Items 2 through 8 using pointblank."""
    expected_cols = TRAIN_COLUMNS if is_train else TEST_COLUMNS
    zero_null_cols = (
        [
            "PassengerId",
            "Survived",
            "Pclass",
            "Name",
            "Sex",
            "SibSp",
            "Parch",
            "Ticket",
            "Fare",
        ]
        if is_train
        else [
            "PassengerId",
            "Pclass",
            "Name",
            "Sex",
            "SibSp",
            "Parch",
            "Ticket",
            "Embarked",
        ]
    )

    validator = (
        pb.Validate(
            data=df,
            tbl_name=name,
            thresholds=pb.Thresholds(error=1),
        )
        # Item 2: Correct column names (presence and exact column set)
        .col_exists(columns=expected_cols, brief="All expected columns exist")
        .specially(
            expr=lambda d: [list(d.columns) == expected_cols],
            brief="Column names match expected schema exactly",
        )
        # Item 3: No completely empty observations
        .specially(
            expr=lambda d: [not d.isna().all(axis=1).any()],
            brief="No completely empty rows",
        )
        # Item 4: Missingness not beyond expected thresholds
        .col_vals_not_null(
            columns=zero_null_cols,
            brief="Zero missing values in required columns",
        )
        .col_vals_not_null(
            columns="Age",
            thresholds=pb.Thresholds(error=0.25),
            brief="Age missingness <= 25%",
        )
        .col_vals_not_null(
            columns="Cabin",
            thresholds=pb.Thresholds(error=0.85),
            brief="Cabin missingness <= 85%",
        )
        # Item 5: Correct data types in each column
        .specially(
            expr=lambda d: _check_expected_dtypes(d, is_train=is_train),
            brief="All columns match expected data types",
        )
        # Item 6: No duplicate observations
        .rows_distinct(brief="No fully duplicate rows")
        .rows_distinct(
            columns_subset=["PassengerId"],
            brief="PassengerId is unique across rows",
        )
        # Item 7: No outlier or anomalous numeric values
        .col_vals_ge(
            columns="PassengerId",
            value=1,
            brief="PassengerId >= 1",
        )
        .col_vals_between(
            columns="Age",
            left=0,
            right=100,
            na_pass=True,
            brief="Age within [0, 100]",
        )
        .col_vals_between(
            columns="SibSp",
            left=0,
            right=20,
            brief="SibSp within [0, 20]",
        )
        .col_vals_between(
            columns="Parch",
            left=0,
            right=20,
            brief="Parch within [0, 20]",
        )
        .col_vals_between(
            columns="Fare",
            left=0,
            right=1000,
            na_pass=True,
            brief="Fare within [0, 1000]",
        )
        # Item 8: Correct category levels (no mismatches or single-value collapse)
        .col_vals_in_set(
            columns="Sex",
            set=["male", "female"],
            brief="Sex levels are male or female",
        )
        .col_vals_in_set(
            columns="Pclass",
            set=[1, 2, 3],
            brief="Pclass levels are 1, 2, or 3",
        )
        .col_vals_in_set(
            columns="Embarked",
            set=["C", "Q", "S", None],
            brief="Embarked levels are C, Q, S, or missing",
        )
        .specially(
            expr=lambda d: _check_category_diversity(d, is_train=is_train),
            brief="Categorical columns have at least two distinct values",
        )
    )

    if is_train:
        validator = validator.col_vals_not_null(
            columns="Embarked",
            thresholds=pb.Thresholds(error=0.02),
            brief="Embarked missingness <= 2% in training data",
        ).col_vals_in_set(
            columns="Survived",
            set=[0, 1],
            brief="Survived levels are 0 or 1",
        )
    else:
        validator = validator.col_vals_not_null(
            columns="Fare",
            thresholds=pb.Thresholds(error=0.02),
            brief="Fare missingness <= 2% in test data",
        )

    result = validator.interrogate()
    try:
        result.assert_below_threshold(level="error")
    except AssertionError as error:
        raise click.ClickException(
            f"Raw data validation failed for {name}: {error}"
        ) from error


def _check_target_distribution(df: pd.DataFrame) -> list[bool]:
    """Checklist Item 9: Target classes must each represent 25% to 75% of rows."""
    shares = df["Survived"].value_counts(normalize=True)
    if set(shares.index) != {0, 1}:
        return [False]
    return [bool((shares >= 0.25).all() and (shares <= 0.75).all())]


def _check_target_feature_correlations(df: pd.DataFrame) -> list[bool]:
    """Checklist Item 10: No anomalous feature-target correlation (|r| >= 0.90)."""
    numeric = df[["Pclass", "Age", "SibSp", "Parch", "Fare"]].copy()
    numeric["Sex_female"] = (df["Sex"] == "female").astype(int)
    corrs = numeric.corrwith(df["Survived"]).abs().dropna()
    return [bool(not corrs.empty and (corrs < 0.90).all())]


def _check_feature_feature_correlations(df: pd.DataFrame) -> list[bool]:
    """Checklist Item 11: No anomalous feature-feature correlation (|r| >= 0.90)."""
    numeric = df[["Pclass", "Age", "SibSp", "Parch", "Fare"]].copy()
    numeric["Sex_female"] = (df["Sex"] == "female").astype(int)
    corr_matrix = numeric.corr().abs()
    off_diag = corr_matrix.where(~np.eye(len(corr_matrix), dtype=bool))
    max_corr = off_diag.max().max()
    return [bool(pd.notna(max_corr) and max_corr < 0.90)]


def validate_training_split(train_split: pd.DataFrame) -> None:
    """Validate Checklist Items 9-11 strictly on the training split (no leakage)."""
    result = (
        pb.Validate(
            data=train_split,
            tbl_name="train_split",
            thresholds=pb.Thresholds(error=1),
        )
        # Item 9: Target/response variable follows expected distribution
        .specially(
            expr=_check_target_distribution,
            brief="Target Survived class shares within [25%, 75%]",
        )
        # Item 10: No anomalous correlations between target and features
        .specially(
            expr=_check_target_feature_correlations,
            brief="All feature-target correlations satisfy |r| < 0.90",
        )
        # Item 11: No anomalous correlations between features
        .specially(
            expr=_check_feature_feature_correlations,
            brief="All feature-feature correlations satisfy |r| < 0.90",
        ).interrogate()
    )
    try:
        result.assert_below_threshold(level="error")
    except AssertionError as error:
        raise click.ClickException(
            f"Training split validation failed (items 9-11): {error}"
        ) from error


def extract_title(names: pd.Series) -> pd.Series:
    """Extract normalized passenger titles from Name and group rare titles."""
    titles = names.str.extract(r" ([A-Za-z]+)\.", expand=False)
    titles = titles.replace({"Mlle": "Miss", "Ms": "Miss", "Mme": "Mrs"})
    return titles.where(titles.isin(["Mr", "Mrs", "Miss", "Master"]), "Rare")


def add_simple_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add deterministic features that require no statistics learned from data."""
    out = df.copy()
    out["Title"] = extract_title(out["Name"])
    out["FamilySize"] = out["SibSp"] + out["Parch"] + 1
    out["IsAlone"] = (out["FamilySize"] == 1).astype(int)
    out["HasCabin"] = out["Cabin"].notna().astype(int)
    out["AgeMissing"] = out["Age"].isna().astype(int)
    return out


def learn_fill_values(df: pd.DataFrame) -> dict:
    """Learn missing-value imputation statistics strictly from training data."""
    train_feat = add_simple_features(df)
    return {
        "age_by_title": train_feat.groupby("Title")["Age"].median(),
        "age_overall": train_feat["Age"].median(),
        "embarked_mode": train_feat["Embarked"].mode()[0],
        "fare_by_class": train_feat.groupby("Pclass")["Fare"].median(),
        "fare_overall": train_feat["Fare"].median(),
    }


def preprocess(df: pd.DataFrame, fill_values: dict) -> pd.DataFrame:
    """Impute missing values, engineer features, and encode categorical columns."""
    out = add_simple_features(df)
    out["Age"] = (
        out["Age"]
        .fillna(out["Title"].map(fill_values["age_by_title"]))
        .fillna(fill_values["age_overall"])
    )
    out["Embarked"] = out["Embarked"].fillna(fill_values["embarked_mode"])
    out["Fare"] = (
        out["Fare"]
        .fillna(out["Pclass"].map(fill_values["fare_by_class"]))
        .fillna(fill_values["fare_overall"])
    )
    out["FareLog"] = np.log1p(out["Fare"])
    out["Sex_female"] = (out["Sex"] == "female").astype(int)
    for port in ["C", "Q", "S"]:
        out[f"Embarked_{port}"] = (out["Embarked"] == port).astype(int)
    for title in TITLES:
        out[f"Title_{title}"] = (out["Title"] == title).astype(int)
    return out


@click.command()
@click.option(
    "--raw-dir",
    default="data/raw",
    show_default=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="Directory containing raw train.csv and test.csv from download_data.py.",
)
@click.option(
    "--out-dir",
    default="data/processed",
    show_default=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="Directory where split and processed CSV datasets will be written.",
)
@click.option(
    "--results-dir",
    default="results",
    show_default=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="Directory where preprocessing summary tables (results/tables/) are saved.",
)
@click.option(
    "--test-size",
    default=0.30,
    show_default=True,
    type=float,
    help="Fraction of labelled training observations reserved for the holdout set.",
)
@click.option(
    "--seed",
    default=522,
    show_default=True,
    type=int,
    help="Random seed for reproducible stratified train/holdout splitting.",
)
def main(
    raw_dir: Path,
    out_dir: Path,
    results_dir: Path,
    test_size: float,
    seed: int,
) -> None:
    """Validate raw Titanic CSVs, split 70/30, and write cleaned datasets and tables."""
    if not (0.0 < test_size < 1.0):
        raise click.BadParameter(
            "Must be strictly between 0 and 1.", param_hint="--test-size"
        )

    # Checklist Item 1: File format and CSV readability checks
    raw_train = load_csv_checked(raw_dir / "train.csv")
    raw_test = load_csv_checked(raw_dir / "test.csv")

    # Checklist Items 2-8: Raw schema, missingness, dtypes, duplicates, ranges, levels
    validate_raw_dataset(raw_train, name="raw_train", is_train=True)
    validate_raw_dataset(raw_test, name="raw_test", is_train=False)

    # Stratified train/holdout split BEFORE training-only checks and imputation
    train_split, holdout_split = train_test_split(
        raw_train,
        test_size=test_size,
        stratify=raw_train["Survived"],
        random_state=seed,
    )

    # Checklist Items 9-11: Target distribution and correlation checks on train only
    validate_training_split(train_split)

    # Learn imputation statistics from the training split only and preprocess
    fill_values = learn_fill_values(train_split)
    train_proc = preprocess(train_split, fill_values)
    holdout_proc = preprocess(holdout_split, fill_values)
    test_proc = preprocess(raw_test, fill_values)

    for split_name, df_proc in [
        ("train_processed", train_proc),
        ("holdout_processed", holdout_proc),
        ("test_processed", test_proc),
    ]:
        if df_proc[FEATURES].isna().sum().sum() != 0:
            raise click.ClickException(
                f"Missing values remain in {split_name} after preprocessing."
            )

    # Save un-imputed splits (for raw EDA & fold-specific CV) and processed datasets
    out_dir.mkdir(parents=True, exist_ok=True)
    tables_dir = results_dir / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)

    train_split.to_csv(out_dir / "train_split.csv", index=False)
    holdout_split.to_csv(out_dir / "holdout_split.csv", index=False)

    keep_cols = ["PassengerId"] + FEATURES
    train_proc[keep_cols + ["Survived"]].to_csv(
        out_dir / "train_processed.csv", index=False
    )
    holdout_proc[keep_cols + ["Survived"]].to_csv(
        out_dir / "holdout_processed.csv", index=False
    )
    test_proc[keep_cols].to_csv(out_dir / "test_processed.csv", index=False)

    # Save preprocessing summary tables (Tables 2-5 in the report)
    train_split.head().to_csv(tables_dir / "train_head.csv", index=False)
    train_split.describe().T.round(2).rename_axis("Feature").reset_index().to_csv(
        tables_dir / "train_describe.csv", index=False
    )

    cols = list(raw_test.columns)
    missing_summary = pd.DataFrame(
        {
            "Column": cols,
            "Training: missing (n)": train_split[cols].isna().sum().values,
            "Training: missing (%)": (
                train_split[cols].isna().mean().values * 100
            ).round(1),
            "Test: missing (n)": raw_test[cols].isna().sum().values,
            "Test: missing (%)": (raw_test[cols].isna().mean().values * 100).round(1),
        }
    )
    missing_summary = missing_summary[
        (missing_summary["Training: missing (n)"] > 0)
        | (missing_summary["Test: missing (n)"] > 0)
    ].sort_values("Training: missing (%)", ascending=False)
    missing_summary.to_csv(tables_dir / "missing_summary.csv", index=False)

    fill_values["age_by_title"].rename("Median age (years)").reset_index().to_csv(
        tables_dir / "imputation_age_by_title.csv", index=False
    )
    fill_values["fare_by_class"].rename("Median fare (pounds)").reset_index().to_csv(
        tables_dir / "imputation_fare_by_class.csv", index=False
    )
    pd.DataFrame({"Most common port": [fill_values["embarked_mode"]]}).to_csv(
        tables_dir / "imputation_embarked_mode.csv", index=False
    )
    train_proc[FEATURES].dtypes.astype(str).value_counts().rename_axis(
        "Data type"
    ).reset_index(name="Number of columns").to_csv(
        tables_dir / "processed_dtypes.csv", index=False
    )

    click.echo(
        f"Validation passed (all 11 checks). Saved splits ({len(train_split)} train, "
        f"{len(holdout_split)} holdout), processed datasets, and summary tables to "
        f"{out_dir} and {tables_dir}."
    )


if __name__ == "__main__":
    main()
