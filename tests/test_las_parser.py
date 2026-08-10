from pathlib import Path

import pytest

from wellio import IndexKind, WellLogFormat, open_log
from wellio.exporters import inspection_payload

SAMPLE_DIR = Path(__file__).parents[1] / "Files" / "Testing example files"
WRAPPED_STRESS_SAMPLE = SAMPLE_DIR / "stress" / "Marlin_B4_WRAPPED.las"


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


def test_reads_medium_wrapped_las_without_reordering_index() -> None:
    dataset = open_log(WRAPPED_STRESS_SAMPLE)

    assert dataset.metadata["las_version"] == 2.0
    assert dataset.metadata["wrap"] == "YES"
    assert dataset.row_count == 37_810
    assert dataset.curve_count == 24
    assert dataset.index_kind is IndexKind.DEPTH
    assert dataset.index is dataset.curves[0]
    assert dataset.index.mnemonic == "DEPTH"
    assert dataset.index.values[0] == pytest.approx(170.0)
    assert dataset.index.values[-1] == pytest.approx(3950.9)
    assert dataset.index.values is dataset.native.curves[0].data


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
    dataset = open_log(SAMPLE_DIR / "Woodside_Larsen-1_Drilling_Mechanics_Run6.las")

    assert dataset.index_kind is IndexKind.TIME
    assert dataset.index is not None
    assert dataset.index.values[0] == "07:30:00/18-Jan-2010"
    assert dataset.index.values[-1] == "22:00:00/20-Jan-2010"


@pytest.mark.parametrize("path", sorted(SAMPLE_DIR.glob("*.las")))
def test_preserves_every_native_section_item(path: Path) -> None:
    dataset = open_log(path)

    assert [section.name for section in dataset.sections] == list(
        dataset.native.sections
    )
    for section, (native_name, native_section) in zip(
        dataset.sections,
        dataset.native.sections.items(),
        strict=True,
    ):
        assert section.name == native_name
        if isinstance(native_section, str):
            assert section.text == native_section
            assert section.items == []
            continue

        assert section.text is None
        assert len(section.items) == len(native_section)
        for item, native_item in zip(section.items, native_section, strict=True):
            assert item.mnemonic == str(native_item.mnemonic)
            native_original = getattr(native_item, "original_mnemonic", None)
            assert item.original_mnemonic == (
                str(native_original) if native_original is not None else None
            )
            assert item.value == native_item.value
            assert item.unit == str(native_item.unit)
            assert item.description == str(native_item.descr)


def test_section_model_preserves_duplicate_mnemonics_and_other_text() -> None:
    duplicate_dataset = open_log(
        SAMPLE_DIR
        / "WOODSIDE_VNA-H5ST1_VISION-SCOPE-SERVICE_1200-4227m_DrilledData.las"
    )
    curves = next(
        section for section in duplicate_dataset.sections if section.name == "Curves"
    )
    assert [
        item.mnemonic for item in curves.items if item.original_mnemonic == "GR"
    ] == ["GR:1", "GR:2", "GR:3"]

    other_dataset = open_log(SAMPLE_DIR / "AC772_001_ST00BP00_FTEX_R2D3_32.las")
    other = next(
        section for section in other_dataset.sections if section.name == "Other"
    )
    assert other.text == other_dataset.native.sections["Other"]
    assert len(other.text) == 752


@pytest.mark.parametrize("path", sorted(SAMPLE_DIR.glob("*.las")))
def test_inspection_payload_contains_every_section_item_once(path: Path) -> None:
    dataset = open_log(path)

    payload_sections = inspection_payload(dataset)["sections"]

    assert isinstance(payload_sections, list)
    assert [section["name"] for section in payload_sections] == [
        section.name for section in dataset.sections
    ]
    for payload_section, section in zip(
        payload_sections, dataset.sections, strict=True
    ):
        if section.text is not None:
            assert payload_section == {
                "name": section.name,
                "kind": "text",
                "text": section.text,
            }
            continue
        payload_items = payload_section["items"]
        assert len(payload_items) == len(section.items)
        assert [item["mnemonic"] for item in payload_items] == [
            item.mnemonic for item in section.items
        ]


def test_open_log_directs_dlis_to_context_managed_api(tmp_path: Path) -> None:
    dlis_file = tmp_path / "example.dlis"
    dlis_file.write_bytes(b"")

    with pytest.raises(ValueError, match="with open_file"):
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
