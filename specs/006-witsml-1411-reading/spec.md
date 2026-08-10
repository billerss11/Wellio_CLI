# WITSML 1.4.1.1 Reading Feature Specification

## Goal

Read offline WITSML 1.4.1.1 log XML without merging separate log objects or
discarding native XML metadata.

## Requirements

The system must provide:

- secure parsing of WITSML 1.4.1.1 `logs` documents
- depth- and time-indexed log datasets
- ordered access to every `log` object in one XML document
- scalar curve queries and CSV/JSON extraction
- metadata inspection without including raw sample rows
- explicit sample shapes for array curves
- access to the complete native XML tree and native log/curve elements
- clear errors for unsupported XML, malformed rows, and ambiguous log selection
- unchanged LAS and DLIS behavior

## Acceptance Criteria

A developer can read a single log directly or select one log from a multi-log
document:

```python
from wellio import open_file, open_log

dataset = open_log("single-log.xml")

with open_file("multiple-logs.xml") as well_file:
    dataset = well_file.get_dataset(logical_file=1)
```

A user can run:

```powershell
wellio info example.xml
wellio inspect example.xml --format json
wellio curve example.xml GR --log 0
wellio extract example.xml --log 0 --curve GR
```

WITSML servers, SOAP, ETP, writing, trajectories, WITSML 2.x, unit conversion,
interpolation, and cross-file merging are outside this feature.
