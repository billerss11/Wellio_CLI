import csv
import json
from io import StringIO
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from wellio import (
    Curve,
    Dataset,
    IndexKind,
    SampleAxis,
    WellLogFormat,
    open_file,
    select_data,
    select_dataframe,
)
from wellio.exporters import (
    array_preview,
    long_csv,
    selection_parquet,
    structured_json,
)

SAMPLE_DIR = Path(__file__).parents[1] / "Files" / "Testing example files"
DLIS_SAMPLE = (
    SAMPLE_DIR / "Petrobras_America_OCS_G_16997_CH004_MRILQC_25479_25888.dlis"
)


def _synthetic_dataset() -> Dataset:
    index = Curve("DEPTH", [1000.0, 1001.0, 1002.0], unit="m")
    scalar = Curve("GR", [50.0, float("nan"), 70.0], unit="gAPI")
    rank_two = Curve(
        "IMAGE",
        [
            ((1.0, 2.0, 3.0), (4.0, 5.0, 6.0)),
            None,
            ((7.0, 8.0, 9.0), (10.0, 11.0, 12.0)),
        ],
        unit="mV",
        sample_shape=(2, 3),
        sample_axes=(
            SampleAxis(name="sector"),
            SampleAxis(name="frequency", unit="Hz", coordinates=(10, 20, 30)),
        ),
    )
    rank_three = Curve(
        "CUBE",
        [
            np.arange(8).reshape(2, 2, 2),
            np.arange(8, 16).reshape(2, 2, 2),
            np.arange(16, 24).reshape(2, 2, 2),
        ],
        sample_shape=(2, 2, 2),
    )
    return Dataset(
        source=Path("synthetic.dlis"),
        format=WellLogFormat.DLIS,
        name="frame-1",
        curves=[index, scalar, rank_two, rank_three],
        index=index,
        index_kind=IndexKind.DEPTH,
        metadata={"logical_file_index": 0, "frame_index": 1},
    )


def test_structured_json_is_deterministic_dimension_aware_and_json_safe() -> None:
    dataset = _synthetic_dataset()
    selection = select_data(dataset, ["GR", "IMAGE", "CUBE"], rows=slice(1, 3))

    rendered = structured_json(selection)
    assert rendered == structured_json(selection)
    assert "NaN" not in rendered
    payload = json.loads(rendered)

    assert payload["schema"] == "wellio.structured.v1"
    assert payload["row_positions"] == [1, 2]
    assert payload["primary_index"]["values"] == [1001.0, 1002.0]
    assert [curve["mnemonic"] for curve in payload["curves"]] == [
        "GR",
        "IMAGE",
        "CUBE",
    ]
    assert payload["curves"][0]["values"] == [None, 70.0]
    assert payload["curves"][1]["shape"] == [2, 2, 3]
    assert payload["curves"][1]["values"][0] is None
    assert payload["curves"][2]["shape"] == [2, 2, 2, 2]
    dimensions = {item["id"]: item for item in payload["dimensions"]}
    assert dimensions["IMAGE.axis0"]["coordinate_source"] == "position"
    assert dimensions["IMAGE.axis1"]["coordinates"] == [10, 20, 30]
    assert dimensions["CUBE.axis2"]["coordinate_source"] == "position"


def test_long_csv_reconstructs_shapes_and_expands_whole_missing_samples() -> None:
    selection = select_data(
        _synthetic_dataset(), ["GR", "IMAGE"], rows=slice(0, 2)
    )
    rows = list(csv.DictReader(StringIO(long_csv(selection))))

    scalar_rows = [row for row in rows if row["curve"] == "GR"]
    image_rows = [row for row in rows if row["curve"] == "IMAGE"]
    assert len(scalar_rows) == 2
    assert len(image_rows) == 12
    assert scalar_rows[0]["sample_shape"] == "[]"
    assert image_rows[0]["sample_shape"] == "[2,3]"
    assert image_rows[0]["axis_1_coordinate"] == "10"
    missing = [row for row in image_rows if row["row_position"] == "1"]
    assert len(missing) == 6
    assert {row["value"] for row in missing} == {""}
    assert [float(row["value"]) for row in image_rows[:6]] == [
        1.0,
        2.0,
        3.0,
        4.0,
        5.0,
        6.0,
    ]


def test_parquet_preserves_mixed_values_shape_and_metadata() -> None:
    selection = select_data(
        _synthetic_dataset(), ["GR", "IMAGE", "CUBE"], rows=slice(0, 2)
    )
    table = pq.read_table(pa.BufferReader(selection_parquet(selection)))

    assert table.column_names == ["DEPTH", "GR", "IMAGE", "CUBE"]
    assert pa.types.is_list(table.schema.field("IMAGE").type)
    assert pa.types.is_fixed_size_list(table.schema.field("CUBE").type)
    assert table["IMAGE"].to_pylist()[1] is None
    assert table["IMAGE"].to_pylist()[0][1][1] == 5.0
    assert table["CUBE"].to_pylist()[1][1][1][1] == 15
    assert table.schema.metadata[b"wellio"]
    metadata = json.loads(table.schema.field("CUBE").metadata[b"wellio"])
    assert metadata["sample_shape"] == [2, 2, 2]
    assert metadata["parquet_shape_encoding"] == "fixed-size-list"


def test_array_axis_errors_are_curve_specific_and_inspection_safe() -> None:
    dataset = _synthetic_dataset()
    curve = dataset.get_curve("IMAGE")
    curve.sample_axes[0].metadata["validation_errors"] = ["duplicate axis order"]
    selection = select_data(dataset, ["IMAGE"], rows=slice(0, 1))

    with pytest.raises(ValueError, match="Curve 'IMAGE'.*duplicate axis order"):
        structured_json(selection)


def test_real_dlis_t2w_metadata_values_slicing_and_exports() -> None:
    with open_file(DLIS_SAMPLE) as well_file:
        dataset = well_file.get_dataset(0, 0)
        curve = dataset.get_curve("T2W")
        selection = select_data(dataset, ["T2W"], rows=slice(0, 2))

        assert curve.sample_shape == (54,)
        assert curve.element_limit == (54,)
        assert len(curve.sample_axes) == 1
        assert curve.sample_axes[0].identifier == "TIME"
        assert curve.sample_axes[0].unit == "s"
        assert curve.sample_axes[0].spacing == pytest.approx(0.0943301842)
        assert np.asarray(selection.curves[0].values).shape == (2, 54)
        np.testing.assert_array_equal(
            selection.curves[0].values,
            dataset.native.curves(strict=False)[curve.mnemonic][:2],
        )

        payload = json.loads(structured_json(selection))
        assert payload["curves"][0]["shape"] == [2, 54]
        assert payload["dimensions"][1]["coordinate_source"] == "derived"
        assert len(payload["dimensions"][1]["coordinates"]) == 54
        assert len(long_csv(selection).splitlines()) == 109
        preview = array_preview(selection)
        assert "Selected data shape: (2, 54)" in preview
        assert preview.count(",") < 35

        table = pq.read_table(pa.BufferReader(selection_parquet(selection)))
        assert table.column_names == ["DEPT", "T2W"]
        assert pa.types.is_fixed_size_list(table.schema.field("T2W").type)
        assert table.schema.field("T2W").type.list_size == 54
        np.testing.assert_allclose(
            table["T2W"].to_pylist()[0],
            np.asarray(selection.curves[0].values)[0],
        )


def test_legacy_dataframe_default_excludes_arrays() -> None:
    frame = select_dataframe(_synthetic_dataset(), rows=slice(0, 1))

    assert frame.columns.tolist() == ["GR"]
