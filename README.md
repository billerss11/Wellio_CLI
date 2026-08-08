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

Detect a file format from its extension:

```powershell
wellio detect example.las
```

Supported extensions are `.las`, `.dlis`, `.witsml`, and `.xml`.

## Tests

```powershell
pytest
```

## Current status

The foundation includes the package layout, CLI entry point, common dataset
models, and format detection. Format-specific parsers and exporters will be
added in later milestones.
