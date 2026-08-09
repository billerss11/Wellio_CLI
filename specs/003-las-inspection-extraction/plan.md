# LAS Inspection and Extraction Implementation Plan

## Common Model

- Add ordered metadata section and item models.
- Populate them from every native LAS section without mnemonic-keyed maps.
- Add lazy DataFrame conversion with unambiguous curve resolution.

## Reusable Services

- Select curves by unique or original mnemonic.
- Filter inclusively by numeric or timestamp index.
- Support nonnegative, half-open row slices.
- Calculate numeric and text curve summaries.
- Serialize complete inspection and selected data.

## CLI

- Keep `wellio info` unchanged.
- Add `wellio inspect`, `wellio curve`, and `wellio extract`.
- Write to stdout by default and protect existing output files.

## Validation

- Compare normalized sections directly with all five native LAS fixtures.
- Test depth, numeric-time, timestamp-time, row, and error paths.
- Test text, CSV, and JSON output plus missing data and duplicate mnemonics.
- Run pytest, Ruff, installation, and CLI smoke checks.
