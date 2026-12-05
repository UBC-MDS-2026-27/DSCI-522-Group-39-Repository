"""Download Titanic raw CSV files while preserving existing files."""

import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlparse
from zipfile import BadZipFile, ZipFile

import click


def download_missing_files(competition, output_dir, missing_files):
    """Download the Kaggle archive and save only missing CSV files."""
    kaggle_executable = shutil.which("kaggle")

    if kaggle_executable is None:
        raise click.ClickException(
            "Kaggle CLI was not found. Check the project Docker environment."
        )

    click.echo(f"Downloading missing files for {competition}...")

    try:
        with TemporaryDirectory() as temporary_directory:
            # Use the Kaggle download command from the original report.
            subprocess.run(
                [
                    kaggle_executable,
                    "competitions",
                    "download",
                    "-c",
                    competition,
                    "-p",
                    str(temporary_directory),
                ],
                check=True,
            )

            archive_path = Path(temporary_directory) / f"{competition}.zip"
            required_files = ("train.csv", "test.csv")

            # Read both required files before writing anything to output_dir.
            with ZipFile(archive_path, "r") as archive:
                contents = {
                    filename: archive.read(filename) for filename in required_files
                }

            if any(not contents[filename] for filename in required_files):
                raise click.ClickException(
                    "The downloaded archive contains an empty required file."
                )

            # Write only missing files. The "x" mode prevents overwriting.
            for filename in missing_files:
                destination = output_dir / filename

                with destination.open("xb") as output_file:
                    output_file.write(contents[filename])

                click.echo(f"Saved {destination}")

        # TemporaryDirectory automatically removes the downloaded ZIP.

    except subprocess.CalledProcessError as error:
        raise click.ClickException(
            "Kaggle download failed. Check authentication, competition access "
            "and your internet connection."
        ) from error

    except (OSError, BadZipFile, KeyError) as error:
        raise click.ClickException(
            f"Could not obtain the required raw files: {error}"
        ) from error


@click.command()
@click.option(
    "--input-url",
    required=True,
    help="Kaggle competition URL, for example "
    "https://www.kaggle.com/competitions/titanic.",
)
@click.option(
    "--output-dir",
    required=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="Directory where train.csv and test.csv should be available.",
)
def main(input_url, output_dir):
    """Download missing raw files or reuse files already present."""
    parsed = urlparse(input_url)
    parts = parsed.path.strip("/").split("/")

    # Obtain the competition name from the supplied Kaggle URL.
    if (
        parsed.scheme != "https"
        or parsed.hostname not in {"kaggle.com", "www.kaggle.com"}
        or len(parts) != 2
        or parts[0] != "competitions"
        or not parts[1]
    ):
        raise click.BadParameter(
            "Use a URL such as https://www.kaggle.com/competitions/titanic.",
            param_hint="--input-url",
        )

    competition = parts[1]
    required_files = ("train.csv", "test.csv")

    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        missing_files = []

        for filename in required_files:
            path = output_dir / filename

            if path.exists():
                if not path.is_file() or path.stat().st_size == 0:
                    raise click.ClickException(
                        f"{path} is not a non-empty file. "
                        "Inspect it before continuing."
                    )
            else:
                missing_files.append(filename)

    except OSError as error:
        raise click.ClickException(
            f"Could not prepare the output directory: {error}"
        ) from error

    # Existing files can be reused without checking Kaggle credentials.
    if not missing_files:
        click.echo("Both raw files already exist. Skipping download.")
        return

    download_missing_files(competition, output_dir, missing_files)
    click.echo("Both raw files are available.")


if __name__ == "__main__":
    main()
