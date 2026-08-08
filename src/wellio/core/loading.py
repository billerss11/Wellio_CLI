"""Format-independent well-log loading."""

from pathlib import Path

from wellio.core.detection import detect_format
from wellio.models import Dataset, WellLogFormat
from wellio.parsers import read_las


def open_log(path: str | Path) -> Dataset:
    """Open a supported well-log file and return a common dataset."""

    source = Path(path)
    if not source.exists():
        raise FileNotFoundError(f"Well-log file does not exist: {source}")
    if not source.is_file():
        raise IsADirectoryError(f"Well-log path is not a file: {source}")

    file_format = detect_format(source)
    if file_format is WellLogFormat.LAS:
        return read_las(source)
    if file_format is WellLogFormat.UNKNOWN:
        raise ValueError(f"Unsupported well-log format: {source.suffix or '(none)'}")
    raise ValueError(
        f"Reading {file_format.value.upper()} files is not implemented yet"
    )
