# Parquet Export Feature Specification

## Goal

Export selected scalar well-log data to Parquet through the existing common
tabular extraction path.

## Requirements

The system must provide:

- Parquet output for LAS, DLIS, and WITSML datasets
- the primary index as the first Parquet column
- the existing curve, index-range, row-range, logical-file, and frame selectors
- clear rejection of terminal output because Parquet is binary
- the existing overwrite protection and `--force` behavior
- unchanged CSV, JSON, parser, and multidimensional-curve behavior

## Acceptance Criteria

A user can run:

```powershell
wellio extract example.las --curve GR --format parquet --output result.parquet
wellio extract example.dlis --logical-file 0 --frame 1 --format parquet --output result.parquet
wellio extract example.xml --log 0 --format parquet --output result.parquet
```

Parquet output without `--output` fails with a clear error. Multidimensional
DLIS and WITSML curve export remains outside this feature.
