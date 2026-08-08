from pathlib import Path

import pytest

from wellio import IndexKind, WellLogFormat, open_log

SAMPLE_DIR = Path(__file__).parents[1] / "Files" / "Testing example files"


@pytest.mark.parametrize(
    ("filename", "index_kind", "index_mnemonic", "rows", "curves"),
    [
        (
            "AC772_001_ST00BP00_FTEX_R2D3_32.las",
            IndexKind.TIME,
            "TIME:1",
            2513,
            18,
        ),
        (
            "AC772_001_ST00BP00_FTEX_R2D3_38.las",
            IndexKind.TIME,
            "TIME:1",
            2749,
            18,
        ),
        (
            "AC772_001_ST00BP00_FTEX_R2D3_58.las",
            IndexKind.TIME,
            "TIME:1",
            2465,
            18,
        ),
        (
            "Woodside_Larsen-1_Drilling_Mechanics_Run6.las",
            IndexKind.TIME,
            "TIME",
            22501,
            30,
        ),
        (
            "WOODSIDE_VNA-H5ST1_VISION-SCOPE-SERVICE_1200-4227m_DrilledData.las",
            IndexKind.DEPTH,
            "DEPT",
            30270,
            38,
        ),
    ],
)
def test_all_provided_las_files(
    filename: str,
    index_kind: IndexKind,
    index_mnemonic: str,
    rows: int,
    curves: int,
) -> None:
    dataset = open_log(SAMPLE_DIR / filename)

    assert dataset.format is WellLogFormat.LAS
    assert dataset.index is dataset.curves[0]
    assert dataset.index_kind is index_kind
    assert dataset.index.mnemonic == index_mnemonic
    assert dataset.row_count == rows
    assert dataset.curve_count == curves
    assert dataset.curves[0].values is dataset.native.curves[0].data


def test_normalizes_metadata_from_well_and_parameter_sections() -> None:
    dataset = open_log(SAMPLE_DIR / "AC772_001_ST00BP00_FTEX_R2D3_32.las")

    assert dataset.metadata["well_name"] == "OCS-G 35153 001 ST00BP00"
    assert dataset.metadata["company"] == "SHELL EXPLORATION AND PRODUCTION CO."
    assert dataset.metadata["operator"] == dataset.metadata["company"]
    assert dataset.metadata["service_company"] == "Baker Hughes"
    assert dataset.metadata["api"] == "608054007900"
    assert dataset.metadata["uwi"] == "608054007900"
    assert dataset.metadata["latitude"] == "26*11'12.983\"N"
    assert dataset.metadata["longitude"] == "94*45'42.113\"W"
    assert dataset.metadata["datum"] == "M.S.L."
    assert dataset.metadata["las_version"] == 2.0
    assert dataset.metadata["wrap"] == "NO"


def test_preserves_duplicate_curve_mnemonics() -> None:
    dataset = open_log(
        SAMPLE_DIR
        / "WOODSIDE_VNA-H5ST1_VISION-SCOPE-SERVICE_1200-4227m_DrilledData.las"
    )

    gamma_ray_curves = [
        curve for curve in dataset.curves if curve.original_mnemonic == "GR"
    ]

    assert [curve.mnemonic for curve in gamma_ray_curves] == ["GR:1", "GR:2", "GR:3"]
    assert dataset.metadata["county"] is None
    assert "\N{DEGREE SIGN}" in str(dataset.metadata["latitude"])


def test_preserves_timestamp_string_index() -> None:
    dataset = open_log(
        SAMPLE_DIR / "Woodside_Larsen-1_Drilling_Mechanics_Run6.las"
    )

    assert dataset.index_kind is IndexKind.TIME
    assert dataset.index is not None
    assert dataset.index.values[0] == "07:30:00/18-Jan-2010"
    assert dataset.index.values[-1] == "22:00:00/20-Jan-2010"


def test_open_log_rejects_unimplemented_format(tmp_path: Path) -> None:
    dlis_file = tmp_path / "example.dlis"
    dlis_file.write_bytes(b"")

    with pytest.raises(ValueError, match="DLIS.*not implemented"):
        open_log(dlis_file)


def test_metadata_uses_populated_parameter_when_well_value_is_blank(
    tmp_path: Path,
) -> None:
    las_file = tmp_path / "metadata-fallback.las"
    las_file.write_text(
        """~Version Information
VERS. 2.0 : CWLS LAS version
WRAP. NO  : One line per depth step
~Well Information
STRT.M 0       : Start
STOP.M 1       : Stop
STEP.M 1       : Step
NULL. -999.25  : Null value
WELL. Demo     : Well name
LATI.          : Latitude
~Parameter Information
LATI. 10*30'00\"N : Latitude
~Curve Information
DEPT.M : Depth
GR.API : Gamma ray
~ASCII
0 50
1 60
""",
        encoding="ascii",
    )

    dataset = open_log(las_file)

    assert dataset.metadata["latitude"] == "10*30'00\"N"


def test_open_log_rejects_missing_file(tmp_path: Path) -> None:
    missing = tmp_path / "missing.las"

    with pytest.raises(FileNotFoundError, match="does not exist"):
        open_log(missing)
