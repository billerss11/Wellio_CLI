# DLIS Reading Feature Specification

## Goal

Read RP66v1 DLIS files without flattening their physical-file, logical-file,
frame, channel, and metadata-object hierarchy.

## Requirements

The system must provide:

- a context-managed `open_file(path)` API for LAS and DLIS
- ordered logical files containing frame datasets
- lazy DLIS frame-data loading
- scalar channel queries and CSV/JSON extraction
- exhaustive text and JSON metadata-object inspection
- explicit sample shapes for multidimensional channels
- access to native `dlisio` physical files, logical files, frames, and channels
- clear errors for ambiguous frame selection and unsupported multidimensional export
- unchanged `open_log(path)` behavior for LAS callers

## Acceptance Criteria

A developer can inspect every logical file and select a frame by zero-based
index:

```python
from wellio import open_file

with open_file("example.dlis") as log_file:
    dataset = log_file.get_dataset(logical_file=0, frame=0)
    frame = dataset.to_dataframe(["GR"])
```

A user can run:

```powershell
wellio info example.dlis
wellio inspect example.dlis --format json
wellio curve example.dlis GR --logical-file 0 --frame 0
wellio extract example.dlis -c GR --logical-file 0 --frame 0
```

DLIS writing, LIS, WITSML, and multidimensional tabular export are outside
this feature.
