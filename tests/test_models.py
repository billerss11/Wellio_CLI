from pathlib import Path

from wellio import Curve, Dataset, IndexKind, WellLogFormat


def test_dataset_preserves_normalized_and_native_data() -> None:
    native = {"source_format": "example"}
    curve = Curve(mnemonic="GR", unit="API", values=[10.0, 20.0])

    dataset = Dataset(
        source=Path("example.las"),
        format=WellLogFormat.LAS,
        curves=[curve],
        index=curve,
        index_kind=IndexKind.DEPTH,
        metadata={"well": "Demo"},
        native=native,
    )

    assert dataset.curves == [curve]
    assert dataset.index is curve
    assert dataset.index_kind is IndexKind.DEPTH
    assert dataset.curve_count == 1
    assert dataset.row_count == 2
    assert dataset.metadata["well"] == "Demo"
    assert dataset.native is native
