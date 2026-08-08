# LAS Reading Feature Specification

## Goal

Read LAS files through the reusable Wellio core and expose useful well,
index, curve, and header information without depending on the CLI or a UI.

## Verified Scope

This milestone verifies LAS 2.0 files with `WRAP=NO` using the example files
under `Files/Testing example files`.

It covers:

- depth-indexed LAS data
- numeric time-indexed LAS data
- timestamp-string-indexed LAS data
- duplicate curve mnemonics
- missing curve values
- well and location metadata from Well and Parameter sections

LAS 1.2, LAS 3.0, and wrapped data are not claimed as verified until matching
test files are added.

## Requirements

The system must provide:

- `wellio.open_log(path)` as the format-independent loading entry point
- a LAS parser adapter backed by `lasio`
- an explicit index curve and depth/time/other index classification
- curve mnemonic, original mnemonic, unit, description, and values
- normalized common metadata for well identity, location, companies, and date
- access to the native `lasio.LASFile` and its complete sections
- `wellio info FILE` for human-readable inspection
- clear errors for missing files and formats that are not implemented

## Metadata

When present, normalize:

- well name
- API and UWI
- company and operator
- service company
- field and location
- county, state/province, and country
- latitude and longitude
- log date
- datum

Missing or LAS-null metadata becomes `None`. Original header items remain
available through the native LAS object.

## Acceptance Criteria

A developer can run:

```python
from wellio import open_log

dataset = open_log("example.las")
print(dataset.index_kind)
print(dataset.curves)
print(dataset.metadata)
```

A user can run:

```powershell
wellio info example.las
```

The command displays normalized well metadata, index information, row and
curve counts, and curve names, units, and descriptions.
