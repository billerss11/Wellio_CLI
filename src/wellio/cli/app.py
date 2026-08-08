"""Wellio command-line application."""

from pathlib import Path
from typing import Annotated

import typer

from wellio.core import detect_format, open_log
from wellio.models import Dataset

app = typer.Typer(
    help="Inspect and convert oilfield well-log files.",
    no_args_is_help=True,
)


@app.callback()
def main() -> None:
    """Run the Wellio command-line interface."""


@app.command()
def detect(
    file: Annotated[
        Path,
        typer.Argument(
            exists=True,
            dir_okay=False,
            readable=True,
            help="Well-log file to inspect.",
        ),
    ],
) -> None:
    """Detect the well-log format of FILE."""

    typer.echo(detect_format(file).value)


@app.command()
def info(
    file: Annotated[
        Path,
        typer.Argument(
            exists=True,
            dir_okay=False,
            readable=True,
            help="Well-log file to inspect.",
        ),
    ],
) -> None:
    """Display well, index, and curve information for FILE."""

    try:
        dataset = open_log(file)
    except Exception as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    _display_dataset_info(dataset)


def _display_dataset_info(dataset: Dataset) -> None:
    """Write a readable dataset summary to the terminal."""

    metadata_rows = (
        ("LAS version", "las_version"),
        ("Well", "well_name"),
        ("API", "api"),
        ("UWI", "uwi"),
        ("Company", "company"),
        ("Operator", "operator"),
        ("Service company", "service_company"),
        ("Field", "field"),
        ("Location", "location"),
        ("County", "county"),
        ("State / Province", "state_province"),
        ("Country", "country"),
        ("Latitude", "latitude"),
        ("Longitude", "longitude"),
        ("Log date", "date"),
        ("Datum", "datum"),
    )

    typer.echo(f"File: {dataset.source}")
    typer.echo(f"Format: {dataset.format.value.upper()}")
    for label, key in metadata_rows:
        typer.echo(f"{label}: {_display_value(dataset.metadata.get(key))}")

    if dataset.index is not None:
        index_kind = dataset.index_kind.value if dataset.index_kind else "unknown"
        typer.echo(f"Index: {dataset.index.mnemonic}")
        typer.echo(f"Index type: {index_kind}")
        typer.echo(f"Index unit: {_display_value(dataset.index.unit)}")
        typer.echo(f"Index range: {_index_range(dataset)}")
    else:
        typer.echo("Index: Not available")

    typer.echo(f"Rows: {dataset.row_count}")
    typer.echo(f"Curves: {dataset.curve_count}")
    typer.echo("\nCurve definitions:")
    for curve in dataset.curves:
        unit = _display_value(curve.unit)
        description = _display_value(curve.description)
        typer.echo(f"- {curve.mnemonic} [{unit}]: {description}")


def _index_range(dataset: Dataset) -> str:
    """Format the first and last index values without assuming numeric data."""

    if dataset.index is None or len(dataset.index.values) == 0:
        return "Not available"
    first = dataset.index.values[0]
    last = dataset.index.values[-1]
    return f"{first} to {last}"


def _display_value(value: object) -> str:
    """Format optional metadata for terminal output."""

    if value is None or (isinstance(value, str) and not value.strip()):
        return "Not available"
    return str(value)
