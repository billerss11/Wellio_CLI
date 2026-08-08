"""Format-independent well-log models."""

from dataclasses import dataclass, field
from pathlib import Path

from wellio.models.formats import WellLogFormat


@dataclass(slots=True)
class Curve:
    """A named sequence of well-log values."""

    mnemonic: str
    values: list[object] = field(default_factory=list)
    unit: str | None = None
    description: str | None = None


@dataclass(slots=True)
class Dataset:
    """Normalized well-log data with access to its native representation."""

    source: Path
    format: WellLogFormat
    curves: list[Curve] = field(default_factory=list)
    metadata: dict[str, object] = field(default_factory=dict)
    native: object | None = None
