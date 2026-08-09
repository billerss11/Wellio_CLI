# Wellio

Wellio is an offline Python library and command-line tool for oilfield
well-log data. It is being built to read, inspect, and convert LAS, DLIS, and
WITSML files while preserving format-specific information.

## Development setup

Create or activate the project environment, then install Wellio in editable
mode with its development tools:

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

Display every parsed metadata section and item:

```powershell
wellio inspect example.las
wellio inspect example.las --format json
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
```

Extract several curves, or omit `--curve` to include all curves:

```powershell
wellio extract example.las --curve GR --curve RHOB --start 1000 --stop 1200
wellio extract example.las --rows 100:200 --format json --output result.json
```

The primary index is always the first output column. Existing output files are
protected unless `--force` is supplied.

Detect a file format from its extension without reading it:

```powershell
wellio detect example.las
```

Supported extensions are `.las`, `.dlis`, `.witsml`, and `.xml`.
LAS is currently the only implemented reader.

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

## Tests

```powershell
pytest
```

## Current status

Wellio reads and completely inspects the `lasio`-parsed content of LAS 2.0
files with depth, numeric-time, and timestamp-string indexes. It supports
single-curve summaries, curve selection, range and row slicing, and CSV/JSON
extraction. Verified examples use unwrapped (`WRAP=NO`) data. LAS 1.2, LAS 3.0,
wrapped LAS data, DLIS, WITSML, Parquet, and plotting remain future milestones.
