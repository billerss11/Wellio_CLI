"""Format-independent well-log models."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

from wellio.models.formats import WellLogFormat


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
class Dataset:
    """Normalized well-log data with access to its native representation."""

    source: Path
    format: WellLogFormat
    curves: list[Curve] = field(default_factory=list)
    index: Curve | None = None
    index_kind: IndexKind | None = None
    metadata: dict[str, object] = field(default_factory=dict)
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
