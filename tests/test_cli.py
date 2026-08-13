import json
from importlib import import_module
from pathlib import Path

import pandas as pd
import pytest
from typer.testing import CliRunner

from wellio.cli import app

cli_module = import_module("wellio.cli.app")
runner = CliRunner()


@pytest.fixture
def small_las(tmp_path: Path) -> Path:
    path = tmp_path / "small.las"
    path.write_text(
        """~Version Information
VERS. 2.0 : CWLS LAS version
WRAP. NO  : One line per depth step
~Well Information
STRT.M 1000     : Start
STOP.M 1002     : Stop
STEP.M 1        : Step
NULL. -999.25   : Null value
WELL. Demo Well : Well name
COMP. Demo Co   : Company
~Parameter Information
RUN. 1          : Run number
~Curve Information
DEPT.M   : Depth
GR.API   : Gamma ray
RHOB.G/C3 : Bulk density
~Other Information
Preserve this raw note.
~ASCII
1000 50 2.40
1001 -999.25 2.50
1002 70 2.60
""",
        encoding="ascii",
    )
    return path


def test_help() -> None:
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "Inspect and convert oilfield well-log files" in result.output

    for command in ("curve", "extract"):
        command_help = runner.invoke(app, [command, "--help"])
        assert command_help.exit_code == 0
        assert "--force-stdout" in command_help.output


def test_detect_command(tmp_path) -> None:
    log_file = tmp_path / "example.las"
    log_file.write_text("", encoding="utf-8")

    result = runner.invoke(app, ["detect", str(log_file)])

    assert result.exit_code == 0
    assert result.output.strip() == "las"


def test_info_command() -> None:
    sample = (
        Path(__file__).parents[1]
        / "Files"
        / "Testing example files"
        / "AC772_001_ST00BP00_FTEX_R2D3_32.las"
    )

    result = runner.invoke(app, ["info", str(sample)])

    assert result.exit_code == 0
    assert "Well: OCS-G 35153 001 ST00BP00" in result.output
    assert "Service company: Baker Hughes" in result.output
    assert "Index: TIME:1" in result.output
    assert "Index type: time" in result.output
    assert "Rows: 2513" in result.output
    assert "Curves: 18" in result.output
    assert "- TIME:1 [S]: System time since record start" in result.output


def test_inspect_json_contains_all_sections_and_raw_text(small_las: Path) -> None:
    result = runner.invoke(app, ["inspect", str(small_las), "--format", "json"])

    assert result.exit_code == 0
    payload = json.loads(result.output)
    assert [section["name"] for section in payload["sections"]] == [
        "Version",
        "Well",
        "Curves",
        "Parameter",
        "Other",
    ]
    other = next(
        section for section in payload["sections"] if section["name"] == "Other"
    )
    assert "Preserve this raw note." in other["text"]
    curves = next(
        section for section in payload["sections"] if section["name"] == "Curves"
    )
    assert curves["items"][1]["description"] == "Gamma ray"


def test_curve_command_answers_for_depth_interval(small_las: Path) -> None:
    result = runner.invoke(
        app,
        ["curve", str(small_las), "GR", "--start", "1000", "--stop", "1002"],
    )

    assert result.exit_code == 0
    assert "Index type: depth" in result.output
    assert "Description: Gamma ray" in result.output
    assert "Points: 3" in result.output
    assert "Valid: 2" in result.output
    assert "Missing: 1" in result.output
    assert "Mean: 60" in result.output


def test_curve_csv_returns_index_and_selected_values(small_las: Path) -> None:
    result = runner.invoke(
        app,
        ["curve", str(small_las), "GR", "--rows", "0:2", "--format", "csv"],
    )

    assert result.exit_code == 0
    assert result.output.splitlines() == ["DEPT,GR", "1000.0,50.0", "1001.0,"]


def test_extract_json_selects_curves_and_uses_null(small_las: Path) -> None:
    result = runner.invoke(
        app,
        [
            "extract",
            str(small_las),
            "--curve",
            "GR",
            "--curve",
            "RHOB",
            "--format",
            "json",
        ],
    )

    assert result.exit_code == 0
    rows = json.loads(result.output)
    assert list(rows[0]) == ["DEPT", "GR", "RHOB"]
    assert rows[1]["GR"] is None
    assert rows[2]["RHOB"] == 2.6


def test_extract_parquet_writes_selected_rows(
    small_las: Path, tmp_path: Path
) -> None:
    output = tmp_path / "result.parquet"
    result = runner.invoke(
        app,
        [
            "extract",
            str(small_las),
            "--curve",
            "GR",
            "--rows",
            "0:2",
            "--format",
            "parquet",
            "--output",
            str(output),
        ],
    )

    assert result.exit_code == 0
    frame = pd.read_parquet(output)
    assert frame.columns.tolist() == ["DEPT", "GR"]
    assert frame["DEPT"].tolist() == [1000.0, 1001.0]
    assert frame["GR"].iloc[0] == 50.0
    assert pd.isna(frame["GR"].iloc[1])


def test_extract_parquet_requires_output_path(small_las: Path) -> None:
    result = runner.invoke(
        app,
        ["extract", str(small_las), "--format", "parquet"],
    )

    assert result.exit_code == 1
    assert "Parquet output requires --output PATH" in result.output


def test_extract_defaults_to_all_curves(small_las: Path) -> None:
    result = runner.invoke(app, ["extract", str(small_las), "--rows", "0:1"])

    assert result.exit_code == 0
    assert result.output.splitlines() == ["DEPT,GR,RHOB", "1000.0,50.0,2.4"]


def test_extract_refuses_overwrite_without_force(
    small_las: Path, tmp_path: Path
) -> None:
    output = tmp_path / "result.csv"
    first = runner.invoke(
        app,
        ["extract", str(small_las), "--rows", "0:1", "--output", str(output)],
    )
    second = runner.invoke(
        app,
        ["extract", str(small_las), "--rows", "0:1", "--output", str(output)],
    )
    forced = runner.invoke(
        app,
        [
            "extract",
            str(small_las),
            "--rows",
            "1:2",
            "--output",
            str(output),
            "--force",
        ],
    )

    assert first.exit_code == 0
    assert second.exit_code == 1
    assert "already exists" in second.output
    assert forced.exit_code == 0
    assert "1001.0" in output.read_text(encoding="utf-8")


def test_extract_refuses_oversized_stdout_before_serialization(
    small_las: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cli_module, "MAX_STDOUT_DATA_VALUES", 2)

    def fail_if_serialized(frame: pd.DataFrame) -> str:
        raise AssertionError(f"serialized {len(frame)} rows")

    monkeypatch.setattr(cli_module, "dataframe_csv", fail_if_serialized)
    result = runner.invoke(app, ["extract", str(small_las), "--rows", "0:2"])

    assert result.exit_code == 1
    assert "Refusing to write 6 data values" in result.output
    assert "--output PATH" in result.output
    assert "--force-stdout" in result.output


def test_stdout_byte_guard_and_explicit_override(
    small_las: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cli_module, "MAX_STDOUT_BYTES", 1)
    command = ["extract", str(small_las), "--rows", "0:1"]

    blocked = runner.invoke(app, command)
    forced = runner.invoke(app, [*command, "--force-stdout"])

    assert blocked.exit_code == 1
    assert "bytes to standard output" in blocked.output
    assert forced.exit_code == 0
    assert forced.output.splitlines() == ["DEPT,GR,RHOB", "1000.0,50.0,2.4"]


def test_output_file_bypasses_stdout_safety_limits(
    small_las: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cli_module, "MAX_STDOUT_DATA_VALUES", 0)
    monkeypatch.setattr(cli_module, "MAX_STDOUT_BYTES", 0)
    output = tmp_path / "result.csv"

    result = runner.invoke(
        app,
        ["extract", str(small_las), "--rows", "0:1", "--output", str(output)],
    )

    assert result.exit_code == 0
    assert output.read_text(encoding="utf-8").splitlines() == [
        "DEPT,GR,RHOB",
        "1000.0,50.0,2.4",
    ]
