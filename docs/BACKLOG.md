# Wellio Backlog

This file tracks work that is not part of an active feature specification.
Keep entries short. When significant work starts, move it into a numbered
feature directory under `specs/`.

## Next

No next milestone selected.

## Later

- [x] LAS 2.0 reading (`WRAP=NO` and `WRAP=YES`), complete inspection, curve
  queries, and CSV/JSON extraction
- [x] DLIS RP66v1 reading, exhaustive inspection, and scalar extraction
- [x] Offline WITSML 1.4.1.1 log reading, inspection, and scalar extraction
- [x] Scalar LAS, DLIS, and WITSML Parquet export
- [ ] LAS 1.2 and LAS 3.0 verification
- [ ] LAS writing
- [x] Generic N-dimensional DLIS/WITSML display and structured
  JSON/long CSV/Parquet export
- [ ] DLIS writing and LIS reading
- [ ] WITSML 2.1 and non-log WITSML data objects

## Open Questions

None recorded.

## Technical Debt

- Stream structured JSON and long CSV directly to output files so very large
  exports do not require constructing the complete serialized payload in
  memory. The stdout guard prevents accidental terminal output but does not
  change file-export memory use.
- Investigate whether future `dlisio` APIs can decode selected frame rows.
  Current DLIS primary-index and row slicing avoids serializing unselected rows
  but still decodes and caches the complete native frame once.
- Revisit nullable fixed-size-list Parquet encoding when Apache Arrow/Parquet
  can round-trip null list components. Wellio currently uses nullable nested
  lists for affected curves and records fixed shape in field metadata.
