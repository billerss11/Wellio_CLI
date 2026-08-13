import hashlib
import json
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

import pyarrow.parquet as pq
import pytest
from dlisio import dlis
from typer.testing import CliRunner

from wellio import (
    LogicalFile,
    WellioError,
    WellLogFile,
    WellLogFormat,
    open_file,
    open_log,
    select_dataframe,
)
from wellio.cli import app
from wellio.exporters import inspection_json
from wellio.parsers.dlis import _sample_axes

cli_module = import_module("wellio.cli.app")
SAMPLE_DIR = Path(__file__).parents[1] / "Files" / "Testing example files"
MULTI_LOGICAL_SAMPLE = (
    SAMPLE_DIR / "Petrobras_America_OCS_G_16997_CH004_MRILQC_25479_25888.dlis"
)
MULTI_FRAME_SAMPLE = (
    SAMPLE_DIR / "GOR-1D_Run-8_Shooting Pass_R8L4Up_S002_HSD-ATPS-PGGT-XHUH.dlis"
)
RUNNER = CliRunner()


@pytest.mark.parametrize(
    ("path", "size", "digest"),
    [
        (
            MULTI_LOGICAL_SAMPLE,
            735_572,
            "8372F319D38A4692EE5EA01CB175E1DE4756275D45C7AF81F02EDAA83EE62993",
        ),
        (
            MULTI_FRAME_SAMPLE,
            106_584,
            "57B3E2CB505E1DD8F597F852C0E6C8FBCBA56BEE02BCD3DA77E9EC5ED1229CBB",
        ),
    ],
)
def test_dlis_fixture_integrity(path: Path, size: int, digest: str) -> None:
    assert path.stat().st_size == size
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest().upper() == digest


def test_maps_physical_file_logical_files_frames_and_channels() -> None:
    with open_file(MULTI_LOGICAL_SAMPLE) as well_file:
        assert well_file.format is WellLogFormat.DLIS
        assert [logical.name for logical in well_file.logical_files] == [
            "DS InSite.1",
            "DS InSite.2",
            "DS InSite.3",
        ]
        assert [len(logical.frames) for logical in well_file.logical_files] == [1, 1, 1]

        dataset = well_file.get_dataset(0, 0)
        assert dataset.name == "50"
        assert dataset.index is not None
        assert dataset.index.mnemonic == "DEPT"
        assert dataset.metadata["index_type"] == "BOREHOLE-DEPTH"
        assert dataset.metadata["direction"] == "INCREASING"
        assert dataset.metadata["spacing"] == 30.0
        assert "FRAMENO" not in [curve.mnemonic for curve in dataset.curves]

        vector = dataset.get_curve("T2W")
        assert vector.sample_shape == (54,)
        assert vector.element_limit == (54,)
        assert vector.sample_axes[0].identifier == "TIME"
        assert vector.origin == 2
        assert vector.copy_number == 0
        assert vector.native is not None


def test_partial_axis_metadata_aligns_to_trailing_sample_dimension() -> None:
    axis = SimpleNamespace(
        name="WAVEFORM",
        axis_id="TIME",
        coordinates=[0.0],
        spacing=24.0,
        origin=1,
        copynumber=0,
        attic={
            "COORDINATES": SimpleNamespace(units="us"),
            "SPACING": SimpleNamespace(units="us"),
        },
    )
    channel = SimpleNamespace(dimension=[6, 512], axis=[axis])

    sample_axes = _sample_axes(channel)

    assert len(sample_axes) == 2
    assert sample_axes[0].native is None
    assert sample_axes[0].metadata["coordinate_source"] == "position"
    assert sample_axes[1].identifier == "TIME"
    assert sample_axes[1].unit == "us"


def test_numeric_selection_reports_ambiguity_and_valid_indexes() -> None:
    with open_file(MULTI_LOGICAL_SAMPLE) as well_file:
        with pytest.raises(ValueError, match=r"3 logical files.*0 to 2"):
            well_file.get_dataset()
        with pytest.raises(ValueError, match=r"index 3.*0 to 2"):
            well_file.get_dataset(3, 0)

    with open_file(MULTI_FRAME_SAMPLE) as well_file:
        assert [frame.name for frame in well_file.logical_files[0].frames] == [
            "60B",
            "10B",
        ]
        with pytest.raises(ValueError, match=r"2 frames.*0 to 1"):
            well_file.get_dataset()
        assert well_file.get_dataset(frame=1).name == "10B"


def test_scalar_extraction_and_index_slicing_cache_frame_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_curves = dlis.Frame.curves
    calls = 0

    def counted_curves(frame: dlis.Frame, strict: bool = True):
        nonlocal calls
        calls += 1
        return original_curves(frame, strict=strict)

    monkeypatch.setattr(dlis.Frame, "curves", counted_curves)
    with open_file(MULTI_FRAME_SAMPLE) as well_file:
        dataset = well_file.get_dataset(frame=1)
        first = dataset.index.values[0]
        second = dataset.index.values[1]
        selected = select_dataframe(
            dataset,
            ["CCL"],
            start=str(min(first, second)),
            stop=str(max(first, second)),
        )
        assert len(selected) == 2
        assert selected.columns.tolist() == ["CCL"]
        assert len(dataset.get_curve("CCL").values) == 2768
        assert calls == 1


def test_multidimensional_channel_is_rejected_before_loading(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_if_loaded(*args, **kwargs):
        raise AssertionError("Frame.curves() must not be called")

    monkeypatch.setattr(dlis.Frame, "curves", fail_if_loaded)
    with open_file(MULTI_LOGICAL_SAMPLE) as well_file:
        dataset = well_file.get_dataset(0, 0)
        with pytest.raises(ValueError, match=r"T2W shape=\(54,\)"):
            dataset.to_dataframe(["T2W"])


def test_exhaustive_inspection_is_valid_deterministic_and_includes_unknowns() -> None:
    with open_file(MULTI_LOGICAL_SAMPLE) as well_file:
        rendered = inspection_json(well_file, logical_file=0)
        assert rendered == inspection_json(well_file, logical_file=0)
        payload = json.loads(rendered)

    logical = payload["logical_files"][0]
    assert logical["object_counts"]["280-FRAMESTEP-INFO"] == 1
    assert any(item["type"] == "280-FRAMESTEP-INFO" for item in logical["objects"])
    assert logical["frames"][0]["row_count"] is None
    t2w = next(
        channel
        for channel in logical["frames"][0]["channels"]
        if channel["mnemonic"] == "T2W"
    )
    assert t2w["element_limit"] == [54]
    assert t2w["sample_axes"][0]["identifier"] == "TIME"
    assert "base64" in rendered


def test_info_and_inspect_do_not_load_frame_curves(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_if_loaded(*args, **kwargs):
        raise AssertionError("Frame.curves() must not be called")

    monkeypatch.setattr(dlis.Frame, "curves", fail_if_loaded)
    info = RUNNER.invoke(app, ["info", str(MULTI_LOGICAL_SAMPLE)])
    inspected = RUNNER.invoke(
        app,
        [
            "inspect",
            str(MULTI_LOGICAL_SAMPLE),
            "--logical-file",
            "0",
            "--format",
            "json",
        ],
    )

    assert info.exit_code == 0
    assert "Rows: Not loaded" in info.output
    assert "sample_shape=(54,)" in info.output
    assert "axis[0]: name=T2W; id=TIME; size=54" in info.output
    assert inspected.exit_code == 0
    assert json.loads(inspected.output)["logical_files"][0]["index"] == 0


def test_cli_scalar_curve_and_vector_error() -> None:
    scalar = RUNNER.invoke(
        app,
        [
            "curve",
            str(MULTI_FRAME_SAMPLE),
            "CCL",
            "--frame",
            "1",
            "--rows",
            "0:2",
            "--format",
            "json",
        ],
    )
    vector = RUNNER.invoke(
        app,
        [
            "extract",
            str(MULTI_LOGICAL_SAMPLE),
            "--logical-file",
            "0",
            "--frame",
            "0",
            "--curve",
            "T2W",
        ],
    )

    assert scalar.exit_code == 0
    assert len(json.loads(scalar.output)) == 2
    assert vector.exit_code == 1
    assert "T2W shape=(54,)" in vector.output


def test_cli_array_preview_structured_json_and_mixed_parquet(tmp_path: Path) -> None:
    selector = [
        str(MULTI_LOGICAL_SAMPLE),
        "--logical-file",
        "0",
        "--frame",
        "0",
        "--rows",
        "0:2",
    ]
    preview = RUNNER.invoke(app, ["curve", selector[0], "T2W", *selector[1:]])
    structured = RUNNER.invoke(
        app,
        [
            "curve",
            selector[0],
            "T2W",
            *selector[1:],
            "--format",
            "structured-json",
        ],
    )
    output = tmp_path / "mixed.parquet"
    parquet = RUNNER.invoke(
        app,
        [
            "extract",
            selector[0],
            *selector[1:],
            "--curve",
            "TENS",
            "--curve",
            "T2W",
            "--format",
            "parquet",
            "--output",
            str(output),
        ],
    )

    assert preview.exit_code == 0
    assert "Selected data shape: (2, 54)" in preview.output
    assert structured.exit_code == 0
    assert json.loads(structured.output)["curves"][0]["shape"] == [2, 54]
    assert parquet.exit_code == 0
    table = pq.read_table(output)
    assert table.column_names == ["DEPT", "TENS", "T2W"]
    assert table.schema.field("T2W").type.list_size == 54


def test_cli_array_stdout_guard_counts_every_sample_element(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(cli_module, "MAX_STDOUT_DATA_VALUES", 100)
    command = [
        "curve",
        str(MULTI_LOGICAL_SAMPLE),
        "T2W",
        "--logical-file",
        "0",
        "--frame",
        "0",
        "--rows",
        "0:2",
        "--format",
        "structured-json",
    ]

    blocked = RUNNER.invoke(app, command)
    forced = RUNNER.invoke(app, [*command, "--force-stdout"])

    assert blocked.exit_code == 1
    assert "Refusing to write 110 data values" in blocked.output
    assert forced.exit_code == 0
    assert json.loads(forced.output)["curves"][0]["shape"] == [2, 54]


def test_invalid_empty_and_closed_dlis_resources(tmp_path: Path) -> None:
    invalid = tmp_path / "invalid.dlis"
    invalid.write_bytes(b"not a DLIS file")
    with pytest.raises(WellioError, match="Could not read DLIS"):
        open_file(invalid)

    empty = WellLogFile(
        source=Path("empty.dlis"),
        format=WellLogFormat.DLIS,
        logical_files=[LogicalFile(name="empty")],
    )
    with pytest.raises(ValueError, match="No frames"):
        empty.get_dataset()

    with open_file(MULTI_FRAME_SAMPLE) as well_file:
        dataset = well_file.get_dataset(frame=1)
        assert dataset.row_count == 2768
    with pytest.raises(WellioError, match="closed"):
        well_file.get_dataset(frame=1)
    with pytest.raises(WellioError, match="closed"):
        len(dataset.get_curve("CCL").values)
    with pytest.raises(WellioError, match="closed"):
        inspection_json(well_file)


def test_open_log_directs_dlis_callers_to_open_file() -> None:
    with pytest.raises(ValueError, match=r"with open_file"):
        open_log(MULTI_FRAME_SAMPLE)


def test_dlis_cli_help_lists_selection_options() -> None:
    curve_help = RUNNER.invoke(app, ["curve", "--help"])
    inspect_help = RUNNER.invoke(app, ["inspect", "--help"])

    assert curve_help.exit_code == 0
    assert "--logical-file" in curve_help.output
    assert "--frame" in curve_help.output
    assert "ured-json|long-csv" in curve_help.output
    assert inspect_help.exit_code == 0
    assert "--logical-file" in inspect_help.output
