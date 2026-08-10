# LAS Wrapped-Data Hardening Specification

## Goal

Verify that Wellio reliably reads a real, medium-sized LAS 2.0 file with
`WRAP=YES`, while preserving its declared metadata, index order, curves, and
native `lasio` representation.

## Verified Fixture

The repository fixture is:

`Files/Testing example files/stress/Marlin_B4_WRAPPED.las`

It is a 14,029,780-byte LAS 2.0 file with:

- `WRAP=YES`
- 37,810 rows
- 24 curves
- a `DEPTH` index from 170.0 to 3950.9
- SHA-256 `BA1D281FC93900B5CE12982B604D2B75FE568C324C65CD370E211BEFA336BEA7`

The fixture came from an existing public NOPIMS data archive on the
development machine. It is kept in a separate `stress` directory so the
existing exhaustive fixture tests do not parse the same large file multiple
times.

## Requirements

- `wellio.open_log(path)` reads the wrapped file without caller configuration.
- The normalized `wrap` metadata remains `YES`.
- Row count, curve count, index mnemonic, and index endpoints match the parsed
  native LAS data.
- Wellio preserves the original stored index order.
- The normalized index curve continues to reuse the native `lasio` data array.
- The stress test has no fixed timing limit because storage and machine speeds
  vary.

## Out of Scope

- LAS 1.2 and LAS 3.0 verification
- performance benchmarking
- automatic sorting, resampling, interpolation, or repair
- LAS writing

## Acceptance Criteria

The focused wrapped-file test passes in the existing `cx_wellio` environment,
and the complete test suite and Ruff checks remain clean.
