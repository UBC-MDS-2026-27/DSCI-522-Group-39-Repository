"""Simple tests for the EDA script."""

import runpy
import tempfile
import unittest
from pathlib import Path

import pandas as pd
from click.testing import CliRunner

ROOT = Path(__file__).resolve().parents[1]
main = runpy.run_path(str(ROOT / "scripts" / "eda.py"))["main"]


class EDATests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.temp_path = Path(self.tmp.name)
        self.output_dir = self.temp_path / "results"
        self.selected_path = self.temp_path / "selected_features.txt"
        self.runner = CliRunner()
        self.arguments = [
            "--train-path", str(ROOT / "data" / "processed" / "train_split.csv"),
            "--kaggle-test-path", str(ROOT / "data" / "raw" / "test.csv"),
            "--processed-train-path",
            str(ROOT / "data" / "processed" / "train_processed.csv"),
            "--output-dir", str(self.output_dir),
            "--selected-features-path", str(self.selected_path),
            "--seed", "522",
        ]

    def replace_argument(self, arguments, option, value):
        updated = arguments.copy()
        updated[updated.index(option) + 1] = str(value)
        return updated

    def test_valid_inputs_generate_expected_outputs(self):
        result = self.runner.invoke(main, self.arguments)
        self.assertEqual(result.exit_code, 0, msg=result.output)

        expected_figures = [
            f"figure_{number:02d}_{name}.png"
            for number, name in [
                (1, "target_distribution"),
                (2, "missing_values"),
                (3, "survival_by_missingness"),
                (4, "sex_and_class"),
                (5, "age_analysis"),
                (6, "fare_analysis"),
                (7, "family_analysis"),
                (8, "port_analysis"),
                (9, "title_and_cabin"),
                (10, "correlation_heatmap"),
                (11, "feature_ranking"),
            ]
        ]
        figures_dir = self.output_dir / "figures"
        for figure_name in expected_figures:
            self.assertTrue((figures_dir / figure_name).is_file())

        tables_dir = self.output_dir / "tables"
        for table_name in [
            "training_head.csv",
            "training_summary.csv",
            "missingness_summary.csv",
            "feature_selection.csv",
            "mutual_information_ranking.csv",
            "processed_feature_types.csv",
        ]:
            self.assertTrue((tables_dir / table_name).is_file())

        self.assertTrue(self.selected_path.is_file())
        selected = self.selected_path.read_text(encoding="utf-8").splitlines()
        self.assertGreater(len(selected), 0)
        self.assertTrue(all(feature.strip() for feature in selected))

    def test_missing_required_raw_columns_are_rejected(self):
        train = pd.read_csv(ROOT / "data" / "processed" / "train_split.csv")
        bad_path = self.temp_path / "missing_required_column.csv"
        train.drop(columns=["Name"]).to_csv(bad_path, index=False)

        args = self.replace_argument(
            self.arguments, "--train-path", bad_path
        )
        result = self.runner.invoke(main, args)

        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Raw training data is missing columns", str(result.exception))

    def test_labelled_kaggle_test_data_is_rejected(self):
        kaggle_test = pd.read_csv(ROOT / "data" / "raw" / "test.csv")
        kaggle_test["Survived"] = 0
        bad_path = self.temp_path / "labelled_test.csv"
        kaggle_test.to_csv(bad_path, index=False)

        args = self.replace_argument(
            self.arguments, "--kaggle-test-path", bad_path
        )
        result = self.runner.invoke(main, args)

        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Kaggle test data must be unlabelled", str(result.exception))

    def test_missing_processed_features_are_rejected(self):
        processed = pd.read_csv(
            ROOT / "data" / "processed" / "train_processed.csv"
        )
        bad_path = self.temp_path / "missing_processed_feature.csv"
        processed.drop(columns=["Age"]).to_csv(bad_path, index=False)

        args = self.replace_argument(
            self.arguments, "--processed-train-path", bad_path
        )
        result = self.runner.invoke(main, args)

        self.assertNotEqual(result.exit_code, 0)
        self.assertIn(
            "Processed training data is missing columns",
            str(result.exception),
        )

    def test_empty_training_data_is_rejected(self):
        train = pd.read_csv(ROOT / "data" / "processed" / "train_split.csv")
        bad_path = self.temp_path / "empty_training.csv"
        train.iloc[0:0].to_csv(bad_path, index=False)

        args = self.replace_argument(
            self.arguments, "--train-path", bad_path
        )
        result = self.runner.invoke(main, args)

        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Training input files must not be empty", str(result.exception))


if __name__ == "__main__":
    unittest.main()
