"""Public API for Wellio."""

from wellio.core import FormatDetector, detect_format
from wellio.models import Curve, Dataset, WellLogFormat

__all__ = [
    "Curve",
    "Dataset",
    "FormatDetector",
    "WellLogFormat",
    "detect_format",
]

__version__ = "0.1.0"
