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
