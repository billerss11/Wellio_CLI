# Parquet Export Implementation Plan

## Serialization

- Add PyArrow as the Parquet engine.
- Serialize the selected DataFrame after resetting its primary index into the
  first regular column.

## CLI

- Add `parquet` to the `extract --format` choices.
- Require an output path for binary Parquet data.
- Reuse existing output-directory, overwrite, and `--force` checks.

## Validation

- Verify columns, values, missing values, row selection, output requirements,
  and unchanged CSV/JSON behavior with focused tests.
- Update the CLI reference, README, project status, and backlog.
