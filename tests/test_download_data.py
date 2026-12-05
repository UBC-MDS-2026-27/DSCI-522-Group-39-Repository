"""Test the downloader using temporary files and simulated Kaggle responses."""

import runpy
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from click.testing import CliRunner

ROOT = Path(__file__).resolve().parents[1]
main = runpy.run_path(str(ROOT / "scripts" / "download_data.py"))["main"]


class DownloadChecks(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.output = Path(self.temporary_directory.name) / "raw"
        self.runner = CliRunner()

        self.arguments = [
            "--input-url",
            "https://www.kaggle.com/competitions/titanic",
            "--output-dir",
            str(self.output),
        ]

        self.contents = {
            "train.csv": b"PassengerId,Survived\n1,1\n",
            "test.csv": b"PassengerId\n2\n",
        }

    def fake_download(self, command, check):
        """Create a small ZIP instead of contacting Kaggle."""
        self.assertEqual(
            command[:6],
            ["/fake/kaggle", "competitions", "download", "-c", "titanic", "-p"],
        )
        self.assertTrue(check)

        directory = Path(command[command.index("-p") + 1])

        with ZipFile(directory / "titanic.zip", "w") as archive:
            for filename, content in self.contents.items():
                archive.writestr(filename, content)

    def invoke_simulated_download(self):
        with patch("shutil.which", return_value="/fake/kaggle"):
            with patch("subprocess.run", side_effect=self.fake_download):
                return self.runner.invoke(main, self.arguments)

    def test_existing_files_skip_kaggle(self):
        self.output.mkdir()

        for filename, content in self.contents.items():
            (self.output / filename).write_bytes(content)

        with patch("shutil.which") as lookup:
            result = self.runner.invoke(main, self.arguments)

        self.assertEqual(result.exit_code, 0, result.output)
        lookup.assert_not_called()

        for filename, content in self.contents.items():
            self.assertEqual((self.output / filename).read_bytes(), content)

    def test_fresh_download_writes_both_files(self):
        result = self.invoke_simulated_download()

        self.assertEqual(result.exit_code, 0, result.output)

        for filename, content in self.contents.items():
            self.assertEqual((self.output / filename).read_bytes(), content)

    def test_partial_data_preserve_existing_file(self):
        self.output.mkdir()
        original = b"PassengerId,Survived\n99,0\n"
        (self.output / "train.csv").write_bytes(original)

        result = self.invoke_simulated_download()

        self.assertEqual(result.exit_code, 0, result.output)
        self.assertEqual((self.output / "train.csv").read_bytes(), original)
        self.assertEqual(
            (self.output / "test.csv").read_bytes(),
            self.contents["test.csv"],
        )

    def test_missing_kaggle_reports_error(self):
        with patch("shutil.which", return_value=None):
            result = self.runner.invoke(main, self.arguments)

        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Kaggle CLI was not found", result.output)

    def test_failed_download_reports_error(self):
        failure = subprocess.CalledProcessError(1, ["kaggle"])

        with patch("shutil.which", return_value="/fake/kaggle"):
            with patch("subprocess.run", side_effect=failure):
                result = self.runner.invoke(main, self.arguments)

        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Kaggle download failed", result.output)
        self.assertFalse((self.output / "train.csv").exists())
        self.assertFalse((self.output / "test.csv").exists())

    def test_missing_archive_member_reports_error(self):
        del self.contents["test.csv"]

        result = self.invoke_simulated_download()

        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Could not obtain", result.output)
        self.assertFalse((self.output / "train.csv").exists())
        self.assertFalse((self.output / "test.csv").exists())


if __name__ == "__main__":
    unittest.main()
