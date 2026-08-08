# LAS Reading Implementation Plan

## Dependencies

- Add `lasio` as the mature LAS parsing dependency.
- Keep `lasio` inside the LAS adapter; core models and the CLI must not parse
  LAS syntax directly.

## Model Changes

- Add `original_mnemonic` to `Curve`.
- Add `IndexKind` with depth, time, and other values.
- Add `Dataset.index` and `Dataset.index_kind`.
- Keep all native curves in file order, including the index curve.

## Core Loading

- Add `open_log(path)`.
- Detect the file format and dispatch LAS files to the LAS adapter.
- Return clear errors for missing files and unsupported adapters.

## LAS Adapter

- Read with `lasio` while preserving mnemonic case.
- Reuse the native curve arrays without copying them into Python lists.
- Normalize common metadata from the Well and Parameter sections.
- Preserve the native `LASFile` for complete format-specific access.

## CLI

- Add `wellio info FILE`.
- Display metadata, index details, counts, and curve definitions.

## Validation

- Test depth, numeric-time, and timestamp-string indexes.
- Test duplicate original mnemonics and null metadata.
- Parse all five provided files.
- Run pytest, Ruff, installation, and CLI checks.
