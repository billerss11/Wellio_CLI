"""Public API for Wellio."""

from wellio.core import FormatDetector, detect_format, open_log
from wellio.models import Curve, Dataset, IndexKind, WellLogFormat

__all__ = [
    "Curve",
    "Dataset",
    "FormatDetector",
    "IndexKind",
    "WellLogFormat",
    "detect_format",
    "open_log",
]

__version__ = "0.1.0"
