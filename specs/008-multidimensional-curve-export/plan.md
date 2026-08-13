# Generic N-Dimensional Curve Export Implementation Plan

## Core and Parsers

- Add `SampleAxis`, `DataSelection`, and selected-curve models.
- Make `select_data()` the common N-dimensional selection API and share its
  row-position calculation with `select_dataframe()`.
- Preserve DLIS dimensions, element limits, axis objects, coordinates, and
  spacing without mnemonic-based interpretation.
- Parse and validate every WITSML axis definition, expand declared numeric
  coordinate increments, and reshape samples in C order with order 1 slowest.
- Keep missing axis metadata valid through positional dimensions; surface
  contradictory metadata as a curve-specific export error.

## Serialization and Display

- Serialize selected data using `wellio.structured.v1` with a deterministic
  dimension registry and legal JSON values.
- Emit reconstructable long CSV with dynamic axis column groups.
- Build mixed scalar/array Arrow tables directly and represent array samples
  with nested fixed-size lists.
- Add bounded array text previews with shape, index range, axes, and at most 12
  flattened values from the first and last selected samples.

## CLI and Documentation

- Add `structured-json` and `long-csv` to `curve` and `extract`.
- Route Parquet containing arrays through the nested Arrow serializer while
  retaining the existing scalar-only Parquet path.
- Preserve selectors, overwrite protection, scalar defaults, and legacy
  scalar CSV/JSON output.
- Apply a format-neutral pre-serialization value budget and an exact rendered
  byte budget to stdout, with `--force-stdout` as an explicit override and no
  limit on file output.
- Update help, CLI documentation, README, project status, and backlog.

## Validation

- Cover the real DLIS `T2W` channel, synthetic rank-2/rank-3 curves, WITSML
  axes and nulls, mixed extraction, round trips, deterministic ordering, and
  legacy compatibility.
- Verify that DLIS `info` and `inspect` do not load frame samples.
- Run `pytest -q`, `ruff check .`, and lock-file validation.
