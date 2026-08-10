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
counts, index metadata, and channel sample shape. It intentionally does not
load frame samples or report row counts:

```powershell
wellio info example.dlis
```

Display every parsed metadata section and item:

```powershell
wellio inspect example.las
wellio inspect example.las --format json
wellio inspect example.dlis --logical-file 0 --format json
```

Describe one curve over an inclusive depth or time interval:

```powershell
wellio curve example.las GR --start 1000 --stop 1200
```

The default text answer includes the curve unit and description, selected
range, valid and missing point counts, completeness, and numeric or text
statistics. Return the selected values as CSV or JSON with `--format`:

```powershell
wellio curve example.las GR --rows 100:200 --format csv
wellio curve example.dlis GR --logical-file 0 --frame 1 --rows 100:200
```

Extract several curves, or omit `--curve` to include all curves:

```powershell
wellio extract example.las --curve GR --curve RHOB --start 1000 --stop 1200
wellio extract example.las --rows 100:200 --format json --output result.json
wellio extract example.dlis --logical-file 0 --frame 1 --curve GR
```

The primary index is always the first output column. Existing output files are
protected unless `--force` is supplied.

Detect a file format from its extension without reading it:

```powershell
wellio detect example.las
```

Supported extensions are `.las`, `.dlis`, `.witsml`, and `.xml`. LAS and DLIS
RP66v1 reading are implemented. WITSML reading remains future work.

## Python API

```python
from wellio import open_log

dataset = open_log("example.las")

print(dataset.metadata["well_name"])
print(dataset.index_kind)
print(dataset.index)
print(dataset.curves)

frame = dataset.to_dataframe(["GR", "RHOB"])
print(frame.loc[1000:1200])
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

Selectors are zero-based. An omitted selector is accepted only when there is
one possible choice. `open_log()` remains the LAS-compatible single-dataset
API and directs DLIS callers to `open_file()`. Native `dlisio` objects and lazy
curve data are valid only inside the context. Scalar DLIS channels use the
same slicing and CSV/JSON paths as LAS; multidimensional channels are listed
but cannot yet be exported.

## Tests

```powershell
pytest
```

## Current status

Wellio reads LAS 2.0 and DLIS RP66v1 files. LAS verification covers unwrapped
(`WRAP=NO`) and wrapped (`WRAP=YES`) data, including a real 14 MB wrapped
stress fixture. DLIS support includes physical and logical-file hierarchy,
frame datasets, exhaustive metadata inspection, lazy scalar channel access,
slicing, and CSV/JSON extraction. LAS 1.2, LAS 3.0, WITSML, multidimensional
DLIS export, Parquet, and plotting remain future milestones.
