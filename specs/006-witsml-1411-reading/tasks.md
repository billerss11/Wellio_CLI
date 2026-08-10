# Tasks

- [x] Add `defusedxml` and update the dependency lock
- [x] Implement WITSML 1.4.1.1 parsing and normalization
- [x] Integrate WITSML with `open_file` and `open_log`
- [x] Add WITSML text and JSON inspection
- [x] Add WITSML CLI summaries and `--log` selectors
- [x] Add an attributed reference fixture and focused tests
- [x] Update project, CLI, architecture, backlog, and decision documentation
- [x] Run all validation checks

## Completion Evidence

- `pytest -q`: 76 passed
- `pytest -q tests/test_witsml.py`: 12 passed
- `ruff check .`: all checks passed
- `uv lock --check`: lock is current
