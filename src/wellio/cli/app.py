"""Wellio command-line application."""

from pathlib import Path
from typing import Annotated

import typer

from wellio.core import detect_format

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
