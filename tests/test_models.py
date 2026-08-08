from pathlib import Path

from wellio import Curve, Dataset, WellLogFormat


def test_dataset_preserves_normalized_and_native_data() -> None:
    native = {"source_format": "example"}
    curve = Curve(mnemonic="GR", unit="API", values=[10.0, 20.0])

    dataset = Dataset(
        source=Path("example.las"),
        format=WellLogFormat.LAS,
        curves=[curve],
        metadata={"well": "Demo"},
        native=native,
    )

    assert dataset.curves == [curve]
    assert dataset.metadata["well"] == "Demo"
    assert dataset.native is native
