from pathlib import Path

import pandas as pd
import pytest

from wellio import open_log, parse_row_slice, select_dataframe, summarize_curve

SAMPLE_DIR = Path(__file__).parents[1] / "Files" / "Testing example files"
DEPTH_SAMPLE = (
    SAMPLE_DIR / "WOODSIDE_VNA-H5ST1_VISION-SCOPE-SERVICE_1200-4227m_DrilledData.las"
)
NUMERIC_TIME_SAMPLE = SAMPLE_DIR / "AC772_001_ST00BP00_FTEX_R2D3_32.las"
TIMESTAMP_SAMPLE = SAMPLE_DIR / "Woodside_Larsen-1_Drilling_Mechanics_Run6.las"


def test_to_dataframe_uses_primary_index_and_selected_curves() -> None:
    dataset = open_log(DEPTH_SAMPLE)

    frame = dataset.to_dataframe(["ROP5", "GR:1"])

    assert frame.index.name == "DEPT"
    assert frame.columns.tolist() == ["ROP5", "GR:1"]
    assert len(frame) == dataset.row_count


def test_curve_resolution_rejects_ambiguous_original_mnemonic() -> None:
    dataset = open_log(DEPTH_SAMPLE)

    assert dataset.get_curve("rop5").mnemonic == "ROP5"
    with pytest.raises(ValueError, match="ambiguous.*GR:1, GR:2, GR:3"):
        dataset.get_curve("GR")


def test_selects_inclusive_depth_and_numeric_time_ranges() -> None:
    depth_dataset = open_log(DEPTH_SAMPLE)
    depth = select_dataframe(depth_dataset, ["ROP5"], start="1200", stop="1201")
    assert depth.index[0] == 1200
    assert depth.index[-1] == 1201
    assert len(depth) == 11

    time_dataset = open_log(NUMERIC_TIME_SAMPLE)
    time = select_dataframe(time_dataset, ["CHT"], start="5", stop="6")
    assert time.index[0] == 5
    assert time.index[-1] == 6
    assert len(time) == 5


def test_selects_timestamp_range_without_changing_original_index() -> None:
    dataset = open_log(TIMESTAMP_SAMPLE)

    frame = select_dataframe(
        dataset,
        ["DEPTH"],
        start="2010-01-18 08:10",
        stop="2010-01-18 08:11",
    )

    assert frame.index[0] == "08:10:00/18-Jan-2010"
    assert frame.index[-1] == "08:11:00/18-Jan-2010"
    assert len(frame) == 7


def test_row_slice_is_half_open_and_incompatible_with_index_bounds() -> None:
    dataset = open_log(DEPTH_SAMPLE)
    rows = parse_row_slice("10:20")

    frame = select_dataframe(dataset, ["ROP5"], rows=rows)

    assert len(frame) == 10
    assert frame.index[0] == dataset.index.values[10]
    with pytest.raises(ValueError, match="cannot be combined"):
        select_dataframe(dataset, ["ROP5"], start="1200", rows=rows)


@pytest.mark.parametrize("value", ["10", "1:2:3", "a:2", "-1:2", "3:2"])
def test_rejects_invalid_row_slices(value: str) -> None:
    with pytest.raises(ValueError):
        parse_row_slice(value)


def test_numeric_and_text_curve_summaries() -> None:
    depth_dataset = open_log(DEPTH_SAMPLE)
    numeric, _ = summarize_curve(depth_dataset, "ROP5", rows=slice(0, 20))
    assert numeric.is_numeric
    assert numeric.total_points == 20
    assert numeric.valid_points > 0
    assert numeric.valid_points + numeric.missing_points == 20
    assert numeric.minimum is not None
    assert numeric.maximum is not None
    assert numeric.mean is not None

    time_dataset = open_log(TIMESTAMP_SAMPLE)
    text, _ = summarize_curve(time_dataset, "TIME", rows=slice(0, 2))
    assert not text.is_numeric
    assert text.unique_values == 2
    assert text.first_value == "07:30:00/18-Jan-2010"


def test_rejects_empty_range() -> None:
    dataset = open_log(DEPTH_SAMPLE)

    with pytest.raises(ValueError, match="no data rows"):
        select_dataframe(dataset, ["ROP5"], start="1", stop="2")


def test_dataframe_preserves_missing_samples() -> None:
    dataset = open_log(DEPTH_SAMPLE)
    frame = dataset.to_dataframe(["GR:1"])

    assert pd.isna(frame["GR:1"].iloc[0])
