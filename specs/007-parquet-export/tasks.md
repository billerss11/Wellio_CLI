# Tasks

- [x] Add PyArrow and update the dependency lock
- [x] Add reusable Parquet serialization
- [x] Add Parquet CLI extraction and binary file output
- [x] Add focused tests
- [x] Update project, CLI, README, and backlog documentation
- [x] Run validation checks

## Completion Evidence

- `pytest -q`: 78 passed
- `pytest -q tests/test_cli.py`: 11 passed
- `ruff check .`: all checks passed
- `uv lock --check`: lock is current
