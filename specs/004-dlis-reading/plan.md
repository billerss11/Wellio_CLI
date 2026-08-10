# DLIS Reading Implementation Plan

## Dependencies

- Add `dlisio` as the RP66v1 reader.
- Keep direct dependency ranges in `pyproject.toml` and commit `uv.lock`.

## Common Model and Loading

- Add context-managed physical-file and logical-file models.
- Keep one `Dataset` per DLIS frame.
- Preserve native objects and load frame arrays only on first data access.
- Keep `open_log` as the LAS compatibility API.

## Inspection and CLI

- List DLIS logical files, frames, indexes, channels, and sample shapes.
- Serialize every known and vendor-specific metadata object without curve data.
- Select logical files and frames by zero-based indexes.
- Reject multidimensional channel export with a clear error.

## Validation

- Verify multi-logical-file, multi-frame, scalar, multidimensional, and unknown
  vendor-object behavior against committed fixtures.
- Run pytest, Ruff, lock verification, and CLI smoke checks.
