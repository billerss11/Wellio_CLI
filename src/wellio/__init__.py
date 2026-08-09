"""Public API for Wellio."""

from wellio.core import (
    CurveSummary,
    FormatDetector,
    detect_format,
    open_log,
    parse_row_slice,
    select_dataframe,
    summarize_curve,
)
from wellio.models import (
    Curve,
    Dataset,
    IndexKind,
    MetadataItem,
    MetadataSection,
    WellLogFormat,
)

__all__ = [
    "Curve",
    "CurveSummary",
    "Dataset",
    "FormatDetector",
    "IndexKind",
    "MetadataItem",
    "MetadataSection",
    "WellLogFormat",
    "detect_format",
    "open_log",
    "parse_row_slice",
    "select_dataframe",
    "summarize_curve",
]

__version__ = "0.1.0"
