"""Format-independent well-log models."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING

from wellio.models.formats import WellLogFormat

if TYPE_CHECKING:
    import pandas as pd


class IndexKind(StrEnum):
    """Meaning of a dataset's primary index curve."""

    DEPTH = "depth"
    TIME = "time"
    OTHER = "other"


@dataclass(slots=True)
class Curve:
    """A named sequence of well-log values."""

    mnemonic: str
    values: Sequence[object] = field(default_factory=list)
    unit: str | None = None
    description: str | None = None
    original_mnemonic: str | None = None


@dataclass(slots=True)
class MetadataItem:
    """One ordered item from a native metadata section."""

    mnemonic: str
    value: object = None
    unit: str | None = None
    description: str | None = None
    original_mnemonic: str | None = None


@dataclass(slots=True)
class MetadataSection:
    """An ordered metadata section containing items or native text."""

    name: str
    items: list[MetadataItem] = field(default_factory=list)
    text: str | None = None


@dataclass(slots=True)
class Dataset:
    """Normalized well-log data with access to its native representation."""

    source: Path
    format: WellLogFormat
    curves: list[Curve] = field(default_factory=list)
    index: Curve | None = None
    index_kind: IndexKind | None = None
    metadata: dict[str, object] = field(default_factory=dict)
    sections: list[MetadataSection] = field(default_factory=list)
    native: object | None = None

    @property
    def curve_count(self) -> int:
        """Return the number of curves, including the index curve."""

        return len(self.curves)

    @property
    def row_count(self) -> int:
        """Return the number of indexed data rows."""

        if self.index is not None:
            return len(self.index.values)
        if self.curves:
            return len(self.curves[0].values)
        return 0

    def get_curve(self, name: str) -> Curve:
        """Resolve a curve by unique or unambiguous original mnemonic."""

        normalized_name = name.casefold()
        exact_matches = [
            curve
            for curve in self.curves
            if curve.mnemonic.casefold() == normalized_name
        ]
        if len(exact_matches) == 1:
            return exact_matches[0]

        original_matches = [
            curve
            for curve in self.curves
            if (curve.original_mnemonic or curve.mnemonic).casefold() == normalized_name
        ]
        if len(original_matches) == 1:
            return original_matches[0]
        if len(original_matches) > 1:
            choices = ", ".join(curve.mnemonic for curve in original_matches)
            raise ValueError(
                f"Curve name {name!r} is ambiguous; choose one of: {choices}"
            )
        raise ValueError(f"Curve not found: {name}")

    def to_dataframe(self, curves: Sequence[str] | None = None) -> "pd.DataFrame":
        """Return selected curves as a lazily created Pandas DataFrame."""

        import pandas as pd

        selected = (
            self.curves if curves is None else [self.get_curve(name) for name in curves]
        )
        unique_curves: list[Curve] = []
        seen: set[str] = set()
        for curve in selected:
            key = curve.mnemonic.casefold()
            if key not in seen:
                unique_curves.append(curve)
                seen.add(key)

        expected_rows = self.row_count
        for curve in unique_curves:
            if len(curve.values) != expected_rows:
                raise ValueError(
                    f"Curve {curve.mnemonic!r} has {len(curve.values)} rows; "
                    f"expected {expected_rows}"
                )

        data = {
            curve.mnemonic: curve.values
            for curve in unique_curves
            if curve is not self.index
        }
        frame = pd.DataFrame(data)
        if self.index is not None:
            frame.index = pd.Index(self.index.values, name=self.index.mnemonic)
        else:
            frame.index = pd.RangeIndex(expected_rows, name="ROW")
        return frame
