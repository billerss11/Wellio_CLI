# Tasks

- [x] Add core sample-axis and selected-data models
- [x] Normalize DLIS and WITSML array metadata and values
- [x] Implement shared primary-index and row selection
- [x] Implement structured JSON serialization
- [x] Implement reconstructable long CSV serialization
- [x] Implement nested fixed-size-list Parquet serialization
- [x] Add bounded array text previews and discovery output
- [x] Wire new CLI formats while preserving legacy scalar behavior
- [x] Guard exhaustive stdout output by selected-value and rendered-byte limits
- [x] Add multidimensional and compatibility tests
- [x] Update CLI, README, project, and backlog documentation
- [x] Run the complete validation suite and record evidence

## Completion Evidence

- `pytest -q`: 91 passed
- `ruff check .`: all checks passed
- `uv lock --check`: lock is current
- Real DLIS `T2W`: native shape `(1636, 54)`, selected values equal direct
  `dlisio` output, and preview/structured JSON/long CSV/Parquet verified
- Additional local DLIS verification: `TMOW42` rank-2 waveform `(6, 512)` and
  `PESI_DYNAMIC` image vector `(16,)` round-trip through structured JSON,
  long CSV, and mixed nested Parquet with values equal to direct `dlisio`
