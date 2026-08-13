# Generic N-Dimensional Curve Display and Export

## Goal

Provide a format-neutral transport path for arbitrary N-dimensional curve
samples from DLIS and WITSML without embedding plotting, vendor, or
petrophysical assumptions in the public data contract.

## Requirements

The system must provide:

- array shape and sample-axis discovery through `info` and `inspect`
- bounded text previews through `curve`
- primary depth, time, or row slicing before serialization
- `structured-json` and `long-csv` output for `curve` and `extract`
- nested fixed-size-list Parquet output for explicitly selected array curves
- mixed scalar and array extraction with arbitrary sample rank
- deterministic dimensions, coordinates, ordering, and missing-value handling
- preservation of native axis declarations and native/C value order
- bounded machine-readable stdout with explicit value-count and byte-size
  limits, plus an intentional override for pipelines

`extract` without `--curve` continues to select scalar curves only. Existing
`json` and `csv` behavior remains unchanged for scalar data and rejects array
curves with guidance to use a multidimensional format. Sample-axis slicing is
outside this feature.

## Data Contract

The core exposes format-neutral sample-axis and selected-data models. A
selection preserves source row positions, primary-index values, ordered curve
metadata, and values shaped as `(selected rows, *sample_shape)`.

Structured JSON uses schema identifier `wellio.structured.v1`, deterministic
dimension identifiers, nested native-order values, and JSON `null` for missing
or non-finite values. Long CSV emits one row per scalar element and enough axis
columns to reconstruct every selected sample exactly. Parquet keeps the primary
index first, scalar curves primitive, and array curves as nested fixed-size
lists with versioned metadata.

## Boundaries

- No plotting dependency or plotting command
- No curve-name interpretation or related-channel stacking
- No unit conversion, sentinel guessing, or vendor-specific processing
- No maximum supported sample rank
- No multidimensional LAS changes in this milestone

## Acceptance Criteria

DLIS and WITSML array curves can be discovered, previewed, sliced on the
primary index, and exported to structured JSON, long CSV, and nested Parquet.
Values, shapes, dimensions, coordinates, missing values, and ordering round
trip without semantic reinterpretation. Existing scalar CSV, JSON, and Parquet
behavior remains compatible, and omitted curve selection remains scalar-only.
Large exhaustive text selections are rejected before serialization when sent
to stdout, while file output and explicit stdout overrides remain available.
