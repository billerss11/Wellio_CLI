# LAS Inspection and Extraction Feature Specification

## Goal

Make every public semantic value parsed by `lasio` accessible through Wellio,
and let users answer what a curve contains over a selected depth, time, or row
interval without requiring a GUI.

## Requirements

The system must provide:

- ordered LAS sections with every item, duplicate, and raw text section
- complete text and JSON inspection
- automatic depth, numeric-time, and timestamp-time range selection
- a human-readable single-curve summary
- CSV and JSON output for one or many selected curves
- row slicing as a fallback for unusual indexes
- lazy Pandas conversion rather than mandatory conversion during file loading

The normalized model must retain the native `lasio.LASFile`.

## Acceptance Criteria

A user can run:

```powershell
wellio inspect example.las --format json
wellio curve example.las GR --start 1000 --stop 1200
wellio extract example.las -c GR -c RHOB --rows 100:200
```

Inspection exposes every item in `lasio.sections` exactly once. Curve queries
show identity, units, description, selected interval, completeness, and
appropriate numeric or text statistics. Extraction includes the primary index
and preserves missing samples.

Byte-for-byte reconstruction, plotting, LAS writing, correlation analysis, and
Parquet output are outside this feature.
