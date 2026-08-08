from pathlib import Path

import pytest

from wellio import WellLogFormat, detect_format


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("example.las", WellLogFormat.LAS),
        ("example.DLIS", WellLogFormat.DLIS),
        ("example.witsml", WellLogFormat.WITSML),
        ("example.xml", WellLogFormat.WITSML),
        ("example.txt", WellLogFormat.UNKNOWN),
        (Path("file-without-extension"), WellLogFormat.UNKNOWN),
    ],
)
def test_detect_format(path: str | Path, expected: WellLogFormat) -> None:
    assert detect_format(path) is expected
