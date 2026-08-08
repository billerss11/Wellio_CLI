from pathlib import Path

from typer.testing import CliRunner

from wellio.cli import app

runner = CliRunner()


def test_help() -> None:
    result = runner.invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "Inspect and convert oilfield well-log files" in result.output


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
