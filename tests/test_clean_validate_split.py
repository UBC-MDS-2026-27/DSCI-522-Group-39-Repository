"""Tests for scripts/clean_validate_split.py and all 11 data validation checks."""

import runpy
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import click
from click.testing import CliRunner

ROOT = Path(__file__).resolve().parents[1]
MODULE = runpy.run_path(str(ROOT / "scripts" / "clean_validate_split.py"))
main = MODULE["main"]
load_csv_checked = MODULE["load_csv_checked"]


class CleanValidateSplitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.tmp_path = Path(self.tmp.name)
        self.raw_dir = self.tmp_path / "raw"
        self.out_dir = self.tmp_path / "processed"
        self.results_dir = self.tmp_path / "results"
        self.raw_dir.mkdir(parents=True, exist_ok=True)

        self.train_df = pd.read_csv(ROOT / "data" / "raw" / "train.csv")
        self.test_df = pd.read_csv(ROOT / "data" / "raw" / "test.csv")
        self.train_df.to_csv(self.raw_dir / "train.csv", index=False)
        self.test_df.to_csv(self.raw_dir / "test.csv", index=False)

        self.runner = CliRunner()
        self.base_args = [
            "--raw-dir",
            str(self.raw_dir),
            "--out-dir",
            str(self.out_dir),
            "--results-dir",
            str(self.results_dir),
            "--test-size",
            "0.30",
            "--seed",
            "522",
        ]

    def run_cli(self):
        return self.runner.invoke(main, self.base_args)

    def assert_raw_validation_fails(self, result):
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Raw data validation failed for raw_train", result.output)

    def assert_training_validation_fails(self, result):
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Training split validation failed", result.output)

    def test_valid_data_succeeds_and_writes_expected_outputs(self):
        result = self.run_cli()
        self.assertEqual(result.exit_code, 0, msg=result.output)

        train_split = pd.read_csv(self.out_dir / "train_split.csv")
        holdout_split = pd.read_csv(self.out_dir / "holdout_split.csv")
        train_proc = pd.read_csv(self.out_dir / "train_processed.csv")
        holdout_proc = pd.read_csv(self.out_dir / "holdout_processed.csv")
        test_proc = pd.read_csv(self.out_dir / "test_processed.csv")

        self.assertEqual(len(train_split), 623)
        self.assertEqual(len(holdout_split), 268)
        self.assertEqual(train_proc.shape, (623, 21))
        self.assertEqual(holdout_proc.shape, (268, 21))
        self.assertEqual(test_proc.shape, (418, 20))
        self.assertEqual(train_proc.isna().sum().sum(), 0)
        self.assertEqual(holdout_proc.isna().sum().sum(), 0)
        self.assertEqual(test_proc.isna().sum().sum(), 0)

        for table_name in [
            "imputation_age_by_title.csv",
            "imputation_fare_by_class.csv",
            "imputation_embarked_mode.csv",
        ]:
            self.assertTrue((self.results_dir / "tables" / table_name).exists())

        for removed_table in [
            "train_head.csv",
            "train_describe.csv",
            "missing_summary.csv",
            "processed_dtypes.csv",
        ]:
            self.assertFalse((self.results_dir / "tables" / removed_table).exists())

    def test_item01_empty_file_fails(self):
        (self.raw_dir / "train.csv").write_text("")
        result = self.run_cli()
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Input CSV file is empty", result.output)

    def test_item01_unsupported_file_extension_fails(self):
        unsupported = self.raw_dir / "train.txt"
        unsupported.write_text("Survived\n1\n")

        with self.assertRaisesRegex(click.ClickException, "expected a .csv file"):
            load_csv_checked(unsupported)

    def test_item02_wrong_column_names_fails(self):
        bad = self.train_df.rename(columns={"Pclass": "TicketClass"})
        bad.to_csv(self.raw_dir / "train.csv", index=False)
        result = self.run_cli()
        self.assert_raw_validation_fails(result)

    def test_item03_empty_observation_fails(self):
        empty_row = pd.DataFrame([{col: np.nan for col in self.train_df.columns}])
        bad = pd.concat([self.train_df, empty_row], ignore_index=True)
        bad.to_csv(self.raw_dir / "train.csv", index=False)
        result = self.run_cli()
        self.assert_raw_validation_fails(result)

    def test_item04_excessive_missingness_fails(self):
        bad = self.train_df.copy()
        bad.loc[:300, "Age"] = np.nan  # > 25% missing Age
        bad.to_csv(self.raw_dir / "train.csv", index=False)
        result = self.run_cli()
        self.assert_raw_validation_fails(result)

    def test_item05_wrong_data_type_fails(self):
        bad = self.train_df.copy()
        bad["Age"] = bad["Age"].astype(object)
        bad.loc[0, "Age"] = "twenty-two"
        bad.to_csv(self.raw_dir / "train.csv", index=False)
        result = self.run_cli()
        self.assert_raw_validation_fails(result)

    def test_item06_duplicate_observations_fails(self):
        bad = pd.concat([self.train_df, self.train_df.iloc[[0]]], ignore_index=True)
        bad.to_csv(self.raw_dir / "train.csv", index=False)
        result = self.run_cli()
        self.assert_raw_validation_fails(result)

    def test_item07_outlier_value_fails(self):
        bad = self.train_df.copy()
        bad.loc[0, "Age"] = 180.0
        bad.to_csv(self.raw_dir / "train.csv", index=False)
        result = self.run_cli()
        self.assert_raw_validation_fails(result)

    def test_item08_invalid_category_level_fails(self):
        bad = self.train_df.copy()
        bad.loc[0, "Sex"] = "unknown"
        bad.to_csv(self.raw_dir / "train.csv", index=False)
        result = self.run_cli()
        self.assert_raw_validation_fails(result)

    def test_item09_skewed_target_distribution_fails(self):
        bad = self.train_df.copy()
        bad["Survived"] = 0
        bad.loc[:20, "Survived"] = 1  # ~2.4% survivors, below 25% threshold
        bad.to_csv(self.raw_dir / "train.csv", index=False)
        result = self.run_cli()
        self.assert_training_validation_fails(result)

    def test_item10_anomalous_target_feature_correlation_fails(self):
        bad = self.train_df.copy()
        bad["Fare"] = bad["Survived"] * 100.0  # r = 1.0 with Survived
        bad.to_csv(self.raw_dir / "train.csv", index=False)
        result = self.run_cli()
        self.assert_training_validation_fails(result)

    def test_item11_anomalous_feature_feature_correlation_fails(self):
        bad = self.train_df.copy()
        bad["Fare"] = bad["Pclass"] * 50.0  # r = 1.0 between Fare and Pclass
        bad.to_csv(self.raw_dir / "train.csv", index=False)
        result = self.run_cli()
        self.assert_training_validation_fails(result)


if __name__ == "__main__":
    unittest.main()
