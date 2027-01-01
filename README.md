# Wellio

Wellio is an offline Python library and command-line tool for oilfield
well-log data. It is being built to read, inspect, and convert LAS, DLIS, and
WITSML files while preserving format-specific information.

## Development setup

`pyproject.toml` is the dependency source of truth and `uv.lock` pins the
resolved packages. For a locked setup:

```powershell
uv sync --frozen --extra dev
```

To update the lock through the required Tsinghua mirror:

```powershell
uv lock --default-index https://pypi.tuna.tsinghua.edu.cn/simple
```

The existing Conda development workflow remains supported:

```powershell
conda activate cx_wellio
python -m pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -e ".[dev]"
```

## Usage

See the [complete CLI reference](docs/CLI.md) for every command, argument,
option, output format, and exit code.

Show the available commands:

```powershell
wellio --help
```

Inspect a LAS file:

```powershell
wellio info example.las
```

The command displays well identity, company and service information,
location, coordinates, index type and range, and curve definitions.

For DLIS, `info` lists every zero-based logical-file and frame index, object
counts, index metadata, channel sample shape, and declared sample axes. It
intentionally does not load frame samples or report row counts:

```powershell
wellio info example.dlis
```

For WITSML 1.4.1.1, `info` lists every log object without merging them:

```powershell
wellio info example.xml
```

Display every parsed metadata section and item:

```powershell
wellio inspect example.las
wellio inspect example.las --format json
wellio inspect example.dlis --logical-file 0 --format json
wellio inspect example.xml --log 0 --format json
```

Describe one curve over an inclusive depth or time interval:

```powershell
wellio curve example.las GR --start 1000 --stop 1200
```

For scalar curves, the default text answer includes the curve unit and
description, selected range, valid and missing point counts, completeness,
and numeric or text statistics. For arrays, it gives a bounded shape, axis,
index, and first/last sample preview. Return scalar values with legacy
CSV/JSON, or scalar and N-dimensional values with the structured formats:

```powershell
wellio curve example.las GR --rows 100:200 --format csv
wellio curve example.dlis GR --logical-file 0 --frame 1 --rows 100:200
wellio curve example.dlis T2W --logical-file 0 --frame 0 --rows 0:2 --format structured-json
wellio curve example.xml GR --log 0 --rows 100:200
```

Extract several curves, or omit `--curve` to include all scalar curves. Array
curves are opt-in so an unattended process cannot emit a huge payload:

```powershell
wellio extract example.las --curve GR --curve RHOB --start 1000 --stop 1200
wellio extract example.las --rows 100:200 --format json --output result.json
wellio extract example.las --format parquet --output result.parquet
wellio extract example.dlis --logical-file 0 --frame 1 --curve GR
wellio extract example.dlis --logical-file 0 --frame 0 --curve T2W --format long-csv
wellio extract example.dlis --curve GR --curve T2W --format parquet --output result.parquet
wellio extract example.xml --log 0 --curve GR
```

The primary index is always the first output column. Parquet is binary and
requires `--output`. Existing output files are protected unless `--force` is
supplied. Exhaustive text output to stdout is limited to 100,000 selected data
values and 256 KiB after rendering. Use a smaller slice, `--output PATH`, or
the explicit `--force-stdout` override when a larger stdout payload is
intentional. Structured JSON uses the versioned `wellio.structured.v1` contract;
machine formats preserve row positions, native sample order, shape,
dimensions, coordinates, units, and missing values for reliable handoff to
Python, JavaScript, or an AI agent.

Use the detect command to identify the file format.

```powershell
wellio detect example.las
```

Wellio reads LAS, DLIS RP66v1, and offline WITSML 1.4.1.1 log documents. It
supports `.las`, `.dlis`, `.witsml`, and `.xml`, as well as ZIP archives containing a
single XML/WITSML log document. See the [CLI reference](docs/CLI.md#current-format-support)
for ZIP detection and missing curve types.

## Python API

```python
from wellio import open_log, select_data

dataset = open_log("example.las")

print(dataset.metadata["well_name"])
print(dataset.index_kind)
print(dataset.index)
print(dataset.curves)

frame = dataset.to_dataframe(["GR", "RHOB"])
print(frame.loc[1000:1200])

selection = select_data(dataset, ["ARRAY"], rows=slice(0, 100))
print(selection.curves[0].curve.sample_shape)
print(selection.curves[0].values)
```

`Dataset.sections` retains every parsed section item in original order,
including duplicate mnemonics and raw text sections. `Dataset.native` retains
the complete `lasio.LASFile`. Normalized curves retain their original
mnemonics, including files where lasio must disambiguate duplicate names.

DLIS files can contain several logical files and frames, so use the
context-managed hierarchy:

```python
from wellio import open_file

with open_file("example.dlis") as well_file:
    print([logical.name for logical in well_file.logical_files])
    dataset = well_file.get_dataset(logical_file=0, frame=1)
    frame = dataset.to_dataframe(["GR"])
```

WITSML XML documents can also contain several independent logs. `open_log()`
accepts a document with one log; use `open_file()` and select its zero-based
`logical_file` when several logs are present. The complete XML tree remains
available through `WellLogFile.native`, and each dataset retains its native
`log` element.

Selectors are zero-based. An omitted selector is accepted only when there is
one possible choice. `open_log()` is the single-dataset API and directs DLIS
and multi-log WITSML callers to `open_file()`. Native `dlisio` objects and lazy
curve data are valid only inside the context. DLIS and WITSML arrays use the
same `select_data()` model and structured JSON, long CSV, and nested Parquet
exporters. Legacy CSV/JSON remain scalar-only.

## Tests

```powershell
pytest
```

## Current status

Wellio reads LAS 2.0, DLIS RP66v1, and offline WITSML 1.4.1.1 log files. LAS verification covers unwrapped
(`WRAP=NO`) and wrapped (`WRAP=YES`) data, including a real 14 MB wrapped
stress fixture. DLIS support includes physical and logical-file hierarchy,
frame datasets, exhaustive metadata inspection, lazy channel access,
primary-index/row slicing, and scalar or N-dimensional export. WITSML support
includes depth/time indexes, multiple logs, native XML metadata, null handling,
sparse blocks, N-dimensional axes, and array export. LAS 1.2, LAS 3.0, WITSML
2.x, and plotting remain future milestones.
