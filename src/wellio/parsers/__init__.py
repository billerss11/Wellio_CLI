"""Format-specific parser adapters."""

from wellio.parsers.dlis import read_dlis
from wellio.parsers.las import read_las

__all__ = ["read_dlis", "read_las"]
