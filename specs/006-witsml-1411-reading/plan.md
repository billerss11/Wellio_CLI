# WITSML 1.4.1.1 Reading Implementation Plan

## Parsing and Model

- Parse XML with `defusedxml` and require the WITSML 1series namespace and
  version 1.4.1.1.
- Map each `log` to one common `Dataset` while preserving the native XML tree.
- Parse declared scalar types, null tokens, delimiters, sparse data blocks,
  and array shapes without transforming units or index order.

## Loading, Inspection, and CLI

- Route `.xml` and `.witsml` files through the WITSML adapter.
- Support `open_log` for one-log documents and `open_file` for all logs.
- Add WITSML hierarchy summaries, exhaustive metadata inspection without raw
  samples, and a `--log` CLI selector alias.

## Validation

- Use one attributed Apache-2.0 reference fixture plus compact generated edge
  cases.
- Verify depth/time logs, multiple logs, nulls, delimiters, sparse blocks,
  arrays, malformed input, CLI output, and existing format regressions.
