"""Well-log format detection."""

from pathlib import Path
from zipfile import ZipFile, is_zipfile

from wellio.models import WellLogFormat


class FormatDetector:
    """Detect a supported well-log format from a file path."""

    _FORMATS_BY_SUFFIX = {
        ".las": WellLogFormat.LAS,
        ".dlis": WellLogFormat.DLIS,
        ".witsml": WellLogFormat.WITSML,
        ".xml": WellLogFormat.WITSML,
    }

    def detect(self, path: str | Path) -> WellLogFormat:
        """Detect by suffix, inspecting ZIP member names for WITSML."""

        source = Path(path)
        suffix = source.suffix.lower()
        if suffix == ".zip" and is_zipfile(source):
            with ZipFile(source) as archive:
                if any(
                    not member.is_dir()
                    and Path(member.filename).suffix.lower() in {".xml", ".witsml"}
                    for member in archive.infolist()
                ):
                    return WellLogFormat.WITSML
        return self._FORMATS_BY_SUFFIX.get(suffix, WellLogFormat.UNKNOWN)


_default_detector = FormatDetector()


def detect_format(path: str | Path) -> WellLogFormat:
    """Detect a well-log format using the default detector."""

    return _default_detector.detect(path)
