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
```

`Dataset.native` retains the complete `lasio.LASFile`, including native LAS
sections and parameters. Normalized curves retain their original mnemonics,
including files where lasio must disambiguate duplicate names.

## Tests

```powershell
pytest
```

## Current status

Wellio reads LAS 2.0 files with depth, numeric-time, and timestamp-string
indexes. Verified examples use unwrapped (`WRAP=NO`) data. LAS 1.2, LAS 3.0,
wrapped LAS data, DLIS, WITSML, and exporters remain future milestones.
