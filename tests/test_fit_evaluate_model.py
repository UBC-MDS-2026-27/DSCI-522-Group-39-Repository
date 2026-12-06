"""Focused tests for the Titanic model training and evaluation workflow."""

import tempfile
import unittest
from pathlib import Path

import joblib
import pandas as pd
from click.testing import CliRunner

from scripts.fit_evaluate_model import main

ROOT = Path(__file__).resolve().parents[1]


class FitEvaluateModelTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.temp_path = Path(self.temporary_directory.name)
        self.runner = CliRunner()

    def cli_args(self, run_dir: Path) -> list[str]:
        return [
            "--train-path",
            str(ROOT / "data" / "processed" / "train_split.csv"),
            "--processed-train-path",
            str(ROOT / "data" / "processed" / "train_processed.csv"),
            "--processed-holdout-path",
            str(ROOT / "data" / "processed" / "holdout_processed.csv"),
            "--processed-test-path",
            str(ROOT / "data" / "processed" / "test_processed.csv"),
            "--selected-features-path",
            str(ROOT / "data" / "processed" / "selected_features.txt"),
            "--results-dir",
            str(run_dir / "results"),
            "--predictions-path",
            str(run_dir / "test_predictions.csv"),
            "--model-path",
            str(run_dir / "models" / "model.joblib"),
            "--seed",
            "522",
        ]

    def test_outputs_are_complete_distinct_and_reproducible(self):
        run_dirs = [self.temp_path / "run-a", self.temp_path / "run-b"]
        for run_dir in run_dirs:
            result = self.runner.invoke(main, self.cli_args(run_dir))
            self.assertEqual(result.exit_code, 0, msg=result.output)

        run_a, run_b = run_dirs
        tables_dir = run_a / "results" / "tables"
        cv = pd.read_csv(tables_dir / "cross_validation_metrics.csv")
        fold_metrics = pd.read_csv(tables_dir / "cross_validation_fold_metrics.csv")
        heldout_metrics = pd.read_csv(tables_dir / "heldout_metrics.csv")
        heldout_matrix = pd.read_csv(
            tables_dir / "heldout_confusion_matrix.csv", index_col=0
        )
        oof = pd.read_csv(tables_dir / "out_of_fold_predictions.csv")
        predictions = pd.read_csv(run_a / "test_predictions.csv")
        processed_holdout = pd.read_csv(
            ROOT / "data" / "processed" / "holdout_processed.csv"
        )
        processed_test = pd.read_csv(
            ROOT / "data" / "processed" / "test_processed.csv"
        )

        self.assertEqual(len(cv), 3)
        self.assertEqual(
            list(cv.columns),
            [
                "Model",
                "Number of features",
                "CV Accuracy mean",
                "CV Precision mean",
                "CV Recall mean",
                "CV F1-score mean",
                "CV ROC-AUC mean",
                "CV Accuracy SD",
            ],
        )
        self.assertEqual(len(fold_metrics), 15)
        self.assertEqual(
            list(fold_metrics.columns),
            [
                "Fold",
                "Model",
                "Number of features",
                "Accuracy",
                "Precision",
                "Recall",
                "F1-score",
                "ROC-AUC",
            ],
        )
        self.assertEqual(len(oof), 623)
        self.assertEqual(
            list(oof.columns),
            [
                "PassengerId",
                "Survived",
                "PredictedSurvived",
                "PredictedProbability",
            ],
        )
        self.assertEqual(int(heldout_matrix.to_numpy().sum()), len(processed_holdout))
        self.assertListEqual(
            heldout_matrix.index.tolist(),
            ["Actual: did not survive", "Actual: survived"],
        )
        self.assertListEqual(
            heldout_matrix.columns.tolist(),
            ["Predicted: did not survive", "Predicted: survived"],
        )
        self.assertEqual(len(heldout_metrics), 5)
        self.assertCountEqual(
            heldout_metrics["Metric"],
            ["Accuracy", "Precision", "Recall", "F1-score", "ROC-AUC"],
        )
        self.assertEqual(len(predictions), len(processed_test))
        self.assertEqual(
            list(predictions.columns),
            ["PassengerId", "Survived", "PredictedProbability"],
        )
        self.assertListEqual(
            predictions["PassengerId"].tolist(),
            processed_test["PassengerId"].tolist(),
        )
        self.assertTrue(
            set(processed_holdout["PassengerId"]).isdisjoint(
                predictions["PassengerId"]
            )
        )
        self.assertTrue(predictions["Survived"].isin([0, 1]).all())
        self.assertTrue(predictions["PredictedProbability"].between(0, 1).all())
        self.assertTrue((run_a / "models" / "model.joblib").is_file())
        self.assertTrue(
            (run_a / "results" / "figures" / "out_of_fold_diagnostics.png").is_file()
        )
        self.assertTrue(
            (run_a / "results" / "figures" / "model_coefficients.png").is_file()
        )
        artifact = joblib.load(run_a / "models" / "model.joblib")
        self.assertIn("model", artifact)
        self.assertEqual(artifact["model"].n_features_in_, len(artifact["features"]))

        reproducible_csvs = [
            "tables/cross_validation_metrics.csv",
            "tables/cross_validation_fold_metrics.csv",
            "tables/out_of_fold_predictions.csv",
            "tables/out_of_fold_confusion_matrix.csv",
            "tables/heldout_metrics.csv",
            "tables/heldout_confusion_matrix.csv",
            "tables/model_coefficients.csv",
        ]
        for relative_path in reproducible_csvs:
            with self.subTest(output=relative_path):
                pd.testing.assert_frame_equal(
                    pd.read_csv(run_a / "results" / relative_path),
                    pd.read_csv(run_b / "results" / relative_path),
                )
        pd.testing.assert_frame_equal(
            pd.read_csv(run_a / "test_predictions.csv"),
            pd.read_csv(run_b / "test_predictions.csv"),
        )

    def test_missing_input_fails_clearly(self):
        args = self.cli_args(self.temp_path / "run")
        args[args.index("--processed-test-path") + 1] = str(
            self.temp_path / "missing_test.csv"
        )
        result = self.runner.invoke(main, args)

        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("does not exist", result.output)

    def test_misaligned_processed_training_rows_fail_clearly(self):
        processed_train = pd.read_csv(
            ROOT / "data" / "processed" / "train_processed.csv"
        )
        processed_train.loc[0, "PassengerId"] += 10000
        bad_path = self.temp_path / "misaligned_train.csv"
        processed_train.to_csv(bad_path, index=False)

        args = self.cli_args(self.temp_path / "run")
        args[args.index("--processed-train-path") + 1] = str(bad_path)
        result = self.runner.invoke(main, args)

        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("not aligned by PassengerId", result.output)

    def test_labeled_kaggle_input_fails_clearly(self):
        processed_test = pd.read_csv(ROOT / "data" / "processed" / "test_processed.csv")
        processed_test["Survived"] = 0
        bad_path = self.temp_path / "labeled_test.csv"
        processed_test.to_csv(bad_path, index=False)

        args = self.cli_args(self.temp_path / "run")
        args[args.index("--processed-test-path") + 1] = str(bad_path)
        result = self.runner.invoke(main, args)

        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("must not contain a Survived target column", result.output)


if __name__ == "__main__":
    unittest.main()
