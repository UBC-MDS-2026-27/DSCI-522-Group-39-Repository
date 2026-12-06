"""Fit, evaluate, and save the Titanic logistic-regression models."""

from pathlib import Path
import sys

import click
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.clean_validate_split import learn_fill_values, preprocess

SEED = 522
N_SPLITS = 5
CANDIDATES = [
    "Sex_female",
    "Pclass",
    "HasCabin",
    "FareLog",
    "IsAlone",
    "Embarked_C",
    "Age",
    "Parch",
    "FamilySize",
    "SibSp",
    "AgeMissing",
]
OPTIONAL_FEATURES = [
    "Age",
    "FamilySize",
    "Sex_x_Pclass",
    "Title_Master",
    "Title_Miss",
    "Title_Mrs",
]
K = 5
REDUNDANT_AT = 0.70

MODEL_NAMES = {
    "baseline": "Baseline (most frequent outcome)",
    "selected": "Logistic regression (5 selected features)",
    "extended": (
        "Logistic regression (5 selected + optional & sex-by-class interaction)"
    ),
}
FEATURE_LABELS = {
    "Sex_female": "Female",
    "Title_Mrs": "Title: Mrs",
    "Title_Master": "Title: Master",
    "Title_Miss": "Title: Miss",
    "FareLog": "Fare (log)",
    "Embarked_C": "Boarded Cherbourg",
    "IsAlone": "Travelling alone",
    "Sex_x_Pclass": "Female × Class",
    "Age": "Age",
    "Pclass": "Passenger class",
    "FamilySize": "Family size",
    "Parch": "Parents and children aboard",
}


def read_csv(path: Path, label: str) -> pd.DataFrame:
    """Read an input CSV and report malformed files as user-facing errors."""
    try:
        return pd.read_csv(path)
    except (
        OSError,
        UnicodeDecodeError,
        pd.errors.EmptyDataError,
        pd.errors.ParserError,
    ) as error:
        raise click.ClickException(
            f"Could not read {label} CSV at {path}: {error}"
        ) from error


def read_selected_features(path: Path) -> list[str]:
    """Read and validate the five full-development features selected by EDA."""
    try:
        features = [
            line.strip() for line in path.read_text(encoding="utf-8").splitlines()
        ]
    except (OSError, UnicodeDecodeError) as error:
        raise click.ClickException(
            f"Could not read selected features at {path}: {error}"
        ) from error

    if len(features) != K or len(set(features)) != K:
        raise click.ClickException(
            f"Expected exactly {K} unique selected features in {path}."
        )
    invalid = sorted(set(features) - set(CANDIDATES))
    if invalid:
        raise click.ClickException(
            f"Selected features are not valid model candidates: {invalid}"
        )
    return features


def validate_feature_frame(
    frame: pd.DataFrame, label: str, require_target: bool
) -> None:
    """Check that a processed dataset has complete numeric model inputs."""
    required = {"PassengerId", *CANDIDATES, "Title_Master", "Title_Miss", "Title_Mrs"}
    if require_target:
        required.add("Survived")

    missing = sorted(required - set(frame.columns))
    if missing:
        raise click.ClickException(
            f"{label} dataset is missing required columns: {missing}"
        )
    if not require_target and "Survived" in frame.columns:
        raise click.ClickException(
            "Processed Kaggle test data must not contain a Survived target column."
        )
    if frame.empty:
        raise click.ClickException(f"{label} dataset must not be empty.")
    if require_target:
        if not frame["Survived"].isin([0, 1]).all():
            raise click.ClickException(
                f"{label} Survived values must be encoded as 0 or 1."
            )
        if frame["Survived"].nunique() != 2:
            raise click.ClickException(
                f"{label} dataset must contain both survival classes."
            )

    feature_columns = [*CANDIDATES, "Title_Master", "Title_Miss", "Title_Mrs"]
    for column in feature_columns:
        if not pd.api.types.is_numeric_dtype(frame[column]):
            raise click.ClickException(
                f"{label} feature {column!r} must have a numeric data type."
            )
    if not np.isfinite(frame[feature_columns].to_numpy(dtype=float)).all():
        raise click.ClickException(
            f"{label} model features must contain only finite, non-missing values."
        )


def validate_inputs(
    raw_train: pd.DataFrame,
    processed_train: pd.DataFrame,
    processed_holdout: pd.DataFrame,
    processed_test: pd.DataFrame,
    selected_features: list[str],
    n_splits: int,
) -> None:
    """Validate schemas, row alignment, and sample counts before model fitting."""
    raw_required = {
        "PassengerId",
        "Survived",
        "Pclass",
        "Name",
        "Sex",
        "Age",
        "SibSp",
        "Parch",
        "Fare",
        "Cabin",
        "Embarked",
    }
    missing = sorted(raw_required - set(raw_train.columns))
    if missing:
        raise click.ClickException(
            f"Raw development split is missing required columns: {missing}"
        )
    if raw_train.empty:
        raise click.ClickException("Raw development split must not be empty.")
    if not raw_train["Survived"].isin([0, 1]).all():
        raise click.ClickException(
            "Raw development Survived values must be encoded as 0 or 1."
        )
    if raw_train["Survived"].nunique() != 2:
        raise click.ClickException(
            "Raw development split must contain both survival classes."
        )

    validate_feature_frame(processed_train, "Processed development", True)
    validate_feature_frame(processed_holdout, "Processed holdout", True)
    validate_feature_frame(processed_test, "Processed Kaggle test", False)

    if len(raw_train) != len(processed_train):
        raise click.ClickException(
            "Raw and processed development datasets have different row counts."
        )
    for column in ("PassengerId", "Survived"):
        if not np.array_equal(
            raw_train[column].to_numpy(), processed_train[column].to_numpy()
        ):
            raise click.ClickException(
                f"Raw and processed development rows are not aligned by {column}."
            )

    if raw_train["Survived"].value_counts().min() < n_splits:
        raise click.ClickException(
            f"Each development class must have at least {n_splits} rows "
            "for stratified cross-validation."
        )
    absent = sorted(set(selected_features) - set(processed_train.columns))
    if absent:
        raise click.ClickException(
            f"Processed development data is missing selected features: {absent}"
        )


def add_interaction(frame: pd.DataFrame) -> pd.DataFrame:
    """Add the optional sex-by-class interaction without changing the input."""
    output = frame.copy()
    output["Sex_x_Pclass"] = output["Sex_female"] * output["Pclass"]
    return output


def select_fold_features(fold_train: pd.DataFrame) -> list[str]:
    """Select non-redundant features using only a CV training fold."""
    correlation = fold_train[["Survived", *CANDIDATES]].corr()
    target_correlation = (
        correlation["Survived"]
        .drop("Survived")
        .dropna()
        .abs()
        .sort_values(ascending=False)
    )

    selected = []
    for feature in target_correlation.index:
        if all(
            abs(correlation.loc[feature, previous]) < REDUNDANT_AT
            for previous in selected
        ):
            selected.append(feature)
        if len(selected) == K:
            break

    if len(selected) != K:
        raise click.ClickException(
            f"Could not select {K} non-redundant features in a CV training fold."
        )
    return selected


def prepare_fold_data(
    raw_train: pd.DataFrame, train_indices: np.ndarray, validation_indices: np.ndarray
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Learn imputation values on a CV training fold and apply them to both parts."""
    fold_train_raw = raw_train.iloc[train_indices].copy()
    fold_validation_raw = raw_train.iloc[validation_indices].copy()
    fill_values = learn_fill_values(fold_train_raw)
    fold_train = add_interaction(preprocess(fold_train_raw, fill_values))
    fold_validation = add_interaction(preprocess(fold_validation_raw, fill_values))
    return fold_train, fold_validation


def make_model(seed: int) -> Pipeline:
    """Create the standardized logistic-regression estimator."""
    return Pipeline(
        [
            ("scaler", StandardScaler()),
            (
                "logreg",
                LogisticRegression(C=1.0, max_iter=1000, random_state=seed),
            ),
        ]
    )


def calculate_metrics(
    actual: pd.Series | np.ndarray,
    predicted: np.ndarray,
    probabilities: np.ndarray,
) -> dict[str, float]:
    """Calculate the classification metrics used in the report."""
    return {
        "Accuracy": accuracy_score(actual, predicted),
        "Precision": precision_score(actual, predicted, zero_division=0),
        "Recall": recall_score(actual, predicted, zero_division=0),
        "F1-score": f1_score(actual, predicted, zero_division=0),
        "ROC-AUC": roc_auc_score(actual, probabilities),
    }


def run_cross_validation(
    raw_train: pd.DataFrame, n_splits: int, seed: int
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Run fold-isolated preprocessing, feature selection, and model evaluation."""
    y = raw_train["Survived"].reset_index(drop=True)
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    metrics_by_model = {name: [] for name in MODEL_NAMES}
    feature_counts = {name: [] for name in MODEL_NAMES}
    fold_rows = []
    oof_predictions = np.zeros(len(raw_train), dtype=int)
    oof_probabilities = np.zeros(len(raw_train), dtype=float)

    for fold_number, (train_indices, validation_indices) in enumerate(
        cv.split(raw_train, y), start=1
    ):
        fold_train, fold_validation = prepare_fold_data(
            raw_train, train_indices, validation_indices
        )
        selected = select_fold_features(fold_train)
        model_features = {
            "baseline": [],
            "selected": selected,
            "extended": list(dict.fromkeys([*selected, *OPTIONAL_FEATURES])),
        }

        baseline = DummyClassifier(strategy="most_frequent")
        baseline.fit(
            np.zeros((len(train_indices), 1)),
            fold_train["Survived"],
        )
        baseline_predicted = baseline.predict(np.zeros((len(validation_indices), 1)))
        positive_class_index = list(baseline.classes_).index(1)
        baseline_probabilities = baseline.predict_proba(
            np.zeros((len(validation_indices), 1))
        )[:, positive_class_index]
        baseline_metrics = calculate_metrics(
            fold_validation["Survived"], baseline_predicted, baseline_probabilities
        )
        metrics_by_model["baseline"].append(baseline_metrics)
        feature_counts["baseline"].append(0)
        fold_rows.append(
            {
                "Fold": fold_number,
                "Model": MODEL_NAMES["baseline"],
                "Number of features": 0,
                **baseline_metrics,
            }
        )

        for model_key in ("selected", "extended"):
            columns = model_features[model_key]
            estimator = make_model(seed)
            estimator.fit(fold_train[columns], fold_train["Survived"])
            predicted = estimator.predict(fold_validation[columns])
            probabilities = estimator.predict_proba(fold_validation[columns])[:, 1]
            fold_metrics = calculate_metrics(
                fold_validation["Survived"], predicted, probabilities
            )
            metrics_by_model[model_key].append(fold_metrics)
            feature_counts[model_key].append(len(columns))
            fold_rows.append(
                {
                    "Fold": fold_number,
                    "Model": MODEL_NAMES[model_key],
                    "Number of features": len(columns),
                    **fold_metrics,
                }
            )

            if model_key == "extended":
                oof_predictions[validation_indices] = predicted
                oof_probabilities[validation_indices] = probabilities

    summary_rows = []
    for model_key, name in MODEL_NAMES.items():
        model_metrics = pd.DataFrame(metrics_by_model[model_key])
        summary_rows.append(
            {
                "Model": name,
                "Number of features": float(np.mean(feature_counts[model_key])),
                **{
                    f"CV {metric} mean": model_metrics[metric].mean()
                    for metric in model_metrics.columns
                },
                "CV Accuracy SD": model_metrics["Accuracy"].std(ddof=0),
            }
        )

    oof = pd.DataFrame(
        {
            "PassengerId": raw_train["PassengerId"].to_numpy(),
            "Survived": y.to_numpy(),
            "PredictedSurvived": oof_predictions,
            "PredictedProbability": oof_probabilities,
        }
    )
    return (
        pd.DataFrame(summary_rows),
        pd.DataFrame(fold_rows),
        oof,
    )


def confusion_table(matrix: np.ndarray) -> pd.DataFrame:
    """Label a binary confusion matrix for a readable CSV output."""
    return pd.DataFrame(
        matrix,
        index=["Actual: did not survive", "Actual: survived"],
        columns=["Predicted: did not survive", "Predicted: survived"],
    ).rename_axis("Outcome")


def save_diagnostic_plot(oof: pd.DataFrame, output_path: Path) -> None:
    """Save the out-of-fold confusion matrix and ROC curve."""
    actual = oof["Survived"]
    predicted = oof["PredictedSurvived"]
    probabilities = oof["PredictedProbability"]
    matrix = confusion_matrix(actual, predicted, labels=[0, 1])
    matrix_percent = matrix / matrix.sum(axis=1, keepdims=True) * 100
    annotations = np.array(
        [
            [
                f"{matrix[row, column]}\n({matrix_percent[row, column]:.1f}%)"
                for column in range(2)
            ]
            for row in range(2)
        ]
    )
    false_positive_rate, true_positive_rate, _ = roc_curve(actual, probabilities)
    auc = roc_auc_score(actual, probabilities)

    figure, (matrix_axis, roc_axis) = plt.subplots(1, 2, figsize=(10.2, 4.1))
    sns.heatmap(
        matrix,
        annot=annotations,
        fmt="",
        cmap="Blues",
        cbar=False,
        xticklabels=["Pred: Died", "Pred: Survived"],
        yticklabels=["Actual: Died", "Actual: Survived"],
        annot_kws={"size": 10, "weight": "bold"},
        linewidths=1,
        linecolor="white",
        ax=matrix_axis,
    )
    matrix_axis.set_title("Out-of-fold confusion matrix")
    roc_axis.plot(
        false_positive_rate,
        true_positive_rate,
        color="#0072B2",
        linewidth=2,
        label=f"Logistic regression (AUC = {auc:.3f})",
    )
    roc_axis.plot(
        [0, 1],
        [0, 1],
        linestyle="--",
        color="#888888",
        linewidth=1,
        label="Random baseline (AUC = 0.500)",
    )
    roc_axis.set(
        xlabel="False positive rate",
        ylabel="True positive rate",
        title="Out-of-fold ROC curve",
    )
    roc_axis.legend(loc="lower right", frameon=False, fontsize=9)
    figure.tight_layout()
    figure.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(figure)


def save_coefficient_plot(coefficients: pd.DataFrame, output_path: Path) -> None:
    """Save standardized coefficients from the final extended model."""
    ordered = coefficients.sort_values("Coefficient")
    colors = [
        "#0072B2" if coefficient > 0 else "#D55E00"
        for coefficient in ordered["Coefficient"]
    ]
    figure, axis = plt.subplots(figsize=(7.5, 4.2))
    axis.barh(
        ordered["Label"],
        ordered["Coefficient"],
        color=colors,
        height=0.68,
    )
    axis.axvline(0, color="black", linewidth=0.8)
    axis.set_xlabel("Standardized logistic regression coefficient (log-odds per 1 SD)")
    figure.tight_layout()
    figure.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(figure)


@click.command()
@click.option(
    "--train-path",
    default="data/processed/train_split.csv",
    show_default=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Raw development split used for fold-specific preprocessing and CV.",
)
@click.option(
    "--processed-train-path",
    default="data/processed/train_processed.csv",
    show_default=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Processed development split used to fit the final models.",
)
@click.option(
    "--processed-holdout-path",
    default="data/processed/holdout_processed.csv",
    show_default=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Processed held-out split used for independent evaluation.",
)
@click.option(
    "--processed-test-path",
    default="data/processed/test_processed.csv",
    show_default=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Processed unlabelled Kaggle test set used for final predictions.",
)
@click.option(
    "--selected-features-path",
    default="data/processed/selected_features.txt",
    show_default=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Five predictors selected by the EDA script on all development data.",
)
@click.option(
    "--results-dir",
    default="results",
    show_default=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="Directory for model tables and figures.",
)
@click.option(
    "--predictions-path",
    default="data/processed/test_predictions.csv",
    show_default=True,
    type=click.Path(dir_okay=False, path_type=Path),
    help="Output CSV path for Kaggle test predictions.",
)
@click.option(
    "--model-path",
    default="results/models/extended_logistic_regression.joblib",
    show_default=True,
    type=click.Path(dir_okay=False, path_type=Path),
    help="Output path for the fitted final model and its feature metadata.",
)
@click.option(
    "--n-splits",
    default=N_SPLITS,
    show_default=True,
    type=click.IntRange(min=2),
    help="Number of stratified folds used for cross-validation.",
)
@click.option(
    "--seed",
    default=SEED,
    show_default=True,
    type=int,
    help="Random seed for reproducible cross-validation and model fitting.",
)
def main(
    train_path: Path,
    processed_train_path: Path,
    processed_holdout_path: Path,
    processed_test_path: Path,
    selected_features_path: Path,
    results_dir: Path,
    predictions_path: Path,
    model_path: Path,
    n_splits: int,
    seed: int,
) -> None:
    """Run leak-free cross-validation, held-out evaluation, and Kaggle prediction."""
    raw_train = read_csv(train_path, "raw development")
    processed_train = read_csv(processed_train_path, "processed development")
    processed_holdout = read_csv(processed_holdout_path, "processed holdout")
    processed_test = read_csv(processed_test_path, "processed Kaggle test")
    selected_features = read_selected_features(selected_features_path)
    validate_inputs(
        raw_train,
        processed_train,
        processed_holdout,
        processed_test,
        selected_features,
        n_splits,
    )

    tables_dir = results_dir / "tables"
    figures_dir = results_dir / "figures"
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)
    predictions_path.parent.mkdir(parents=True, exist_ok=True)
    model_path.parent.mkdir(parents=True, exist_ok=True)

    cv_summary, fold_metrics, oof = run_cross_validation(raw_train, n_splits, seed)
    cv_summary.to_csv(tables_dir / "cross_validation_metrics.csv", index=False)
    fold_metrics.to_csv(tables_dir / "cross_validation_fold_metrics.csv", index=False)
    oof.to_csv(tables_dir / "out_of_fold_predictions.csv", index=False)
    confusion_table(
        confusion_matrix(oof["Survived"], oof["PredictedSurvived"], labels=[0, 1])
    ).to_csv(tables_dir / "out_of_fold_confusion_matrix.csv")
    save_diagnostic_plot(oof, figures_dir / "out_of_fold_diagnostics.png")

    final_train = add_interaction(processed_train)
    final_holdout = add_interaction(processed_holdout)
    final_test = add_interaction(processed_test)
    final_features = list(dict.fromkeys([*selected_features, *OPTIONAL_FEATURES]))
    final_model = make_model(seed)
    final_model.fit(final_train[final_features], final_train["Survived"])

    holdout_actual = final_holdout["Survived"]
    holdout_predicted = final_model.predict(final_holdout[final_features])
    holdout_probabilities = final_model.predict_proba(final_holdout[final_features])[
        :, 1
    ]
    heldout_metrics = calculate_metrics(
        holdout_actual, holdout_predicted, holdout_probabilities
    )
    pd.DataFrame(
        {"Metric": heldout_metrics.keys(), "Value": heldout_metrics.values()}
    ).to_csv(tables_dir / "heldout_metrics.csv", index=False)
    heldout_matrix = confusion_matrix(holdout_actual, holdout_predicted, labels=[0, 1])
    confusion_table(heldout_matrix).to_csv(tables_dir / "heldout_confusion_matrix.csv")

    coefficients = pd.DataFrame(
        {
            "Feature": final_features,
            "Label": [
                FEATURE_LABELS.get(feature, feature) for feature in final_features
            ],
            "Coefficient": final_model.named_steps["logreg"].coef_[0],
        }
    )
    coefficients.to_csv(tables_dir / "model_coefficients.csv", index=False)
    save_coefficient_plot(coefficients, figures_dir / "model_coefficients.png")

    test_predictions = final_model.predict(final_test[final_features])
    test_probabilities = final_model.predict_proba(final_test[final_features])[:, 1]
    pd.DataFrame(
        {
            "PassengerId": final_test["PassengerId"],
            "Survived": test_predictions,
            "PredictedProbability": test_probabilities.round(4),
        }
    ).to_csv(predictions_path, index=False)
    joblib.dump(
        {
            "model": final_model,
            "features": final_features,
            "selected_features": selected_features,
            "seed": seed,
        },
        model_path,
    )

    click.echo(f"Model results saved to {results_dir}.")
    click.echo(f"Kaggle predictions saved to {predictions_path}.")
    click.echo(f"Final model saved to {model_path}.")
    click.echo(
        "Held-out accuracy: "
        f"{heldout_metrics['Accuracy']:.3f}; "
        f"F1 score: {heldout_metrics['F1-score']:.3f}"
    )


if __name__ == "__main__":
    main()
