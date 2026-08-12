# Wellio CLI Reference

This document describes the public command-line interface. Run `wellio
--help` or `wellio COMMAND --help` for the same information in the terminal.

## Current Format Support

The `detect` command recognizes these filename extensions without reading the
file:

| Extension | Reported format |
| --- | --- |
| `.las` | `las` |
| `.dlis` | `dlis` |
| `.witsml` | `witsml` |
| `.xml` | `witsml` |
| Anything else | `unknown` |

Extension matching is case-insensitive. Reading commands support LAS, DLIS
RP66v1, and offline WITSML 1.4.1.1 `logs` XML files. An `.xml` extension is
only a routing hint; reading still validates the WITSML namespace and version.

## Invocation

After installing the project, use either form:

```powershell
wellio COMMAND [ARGUMENTS] [OPTIONS]
python -m wellio COMMAND [ARGUMENTS] [OPTIONS]
```

Running `wellio --help` lists all commands. Running `wellio COMMAND --help`
shows the exact arguments and options for one command.

## Commands

| Command | Purpose |
| --- | --- |
| `detect` | Detect a format from the file extension. |
| `info` | Show a concise summary of a well-log file. |
| `inspect` | Show all parsed metadata and native sections. |
| `curve` | Summarize or export one curve. |
| `extract` | Export selected or all curves. |

### `detect`

```text
wellio detect FILE
```

`FILE` must exist, be readable, and not be a directory. The command prints
one lowercase value followed by a newline: `las`, `dlis`, `witsml`, or
`unknown`.

```powershell
wellio detect example.las
```

```text
las
```

Detection uses the extension only. It does not validate or parse the file.

### `info`

```text
wellio info FILE
```

Parses `FILE` and prints a readable summary containing:

- source path and format
- normalized well and location metadata
- primary index name, type, unit, and range
- row and curve counts
- every curve mnemonic, unit, and description

For DLIS, the summary instead lists every logical file and frame with its
zero-based index, object counts, index type/direction/spacing/unit, channel
inventory, and per-sample shape. `info` never loads DLIS curve arrays, so DLIS
row counts are shown as `Not loaded`.

For WITSML, the summary lists every zero-based log index, log/well/wellbore
identity, row and curve counts, index metadata and range, and curve data types
and sample shapes. Separate WITSML logs are never merged.

```powershell
wellio info example.las
wellio info example.xml
```

The output is written to the terminal. Parsing failures are written as
`Error: MESSAGE` and return exit code `1`.

### `inspect`

```text
wellio inspect FILE [--format text|json] [--logical-file INTEGER|--log INTEGER]
```

Options:

| Option | Default | Meaning |
| --- | --- | --- |
| `--format`, `-f` | `text` | Select `text` or `json` output. |
| `--logical-file`, `--log INTEGER` | All | Inspect one zero-based DLIS logical file or WITSML log. |

Text output includes normalized metadata followed by every parsed native
section and item in source order.

JSON output contains these top-level fields:

- `source`
- `format`
- `row_count`
- `curve_count`
- `index`
- `normalized_metadata`
- `sections`

For DLIS, JSON uses `source`, `format`, and `logical_files`. Each logical file
contains its identity, object counts, frame/channel inventory, and every known
or vendor-specific object returned by `dlisio`. Raw object attributes include
their units and values. Dates, NumPy values, binary data, references, and
unknown types are serialized safely. Curve samples are never included or
loaded.

For WITSML, JSON uses `source`, `format`, `version`, `metadata`, and `logs`.
Each log contains identity, row and curve counts, normalized metadata, index
and curve definitions, per-block mnemonic/unit/row summaries, and an ordered
recursive representation of every non-sample XML node. Raw `data` values are
not included in inspection output but remain available in the native XML tree.

```powershell
wellio inspect example.las
wellio inspect example.las --format json
wellio inspect example.xml --log 0 --format json
```

### `curve`

```text
wellio curve FILE CURVE_NAME [OPTIONS]
```

`CURVE_NAME` is the curve mnemonic to query.

| Option | Default | Meaning |
| --- | --- | --- |
| `--logical-file`, `--log INTEGER` | Automatic | Zero-based DLIS logical-file or WITSML log index. |
| `--frame INTEGER` | Automatic | Zero-based DLIS frame index. |
| `--start VALUE` | No lower bound | Inclusive primary-index start. |
| `--stop VALUE` | No upper bound | Inclusive primary-index stop. |
| `--rows START:STOP` | All rows | Zero-based, half-open row slice. |
| `--format`, `-f` | `text` | Select `text`, `csv`, or `json`. |
| `--output`, `-o PATH` | Terminal | Write output to a UTF-8 file. |
| `--force` | Off | Allow replacement of an existing output file. |

Text output reports the selected index range, curve identity, point counts,
completeness, first and last values, and numeric statistics or the unique
value count. CSV and JSON output return the selected index and curve values.

```powershell
wellio curve example.las GR --start 1000 --stop 1200
wellio curve example.las GR --rows 100:200 --format csv
wellio curve example.las GR --format json --output gr.json
wellio curve example.dlis GR --logical-file 0 --frame 1 --rows 0:100
wellio curve example.xml GR --log 0 --start 1000 --stop 1200
```

### `extract`

```text
wellio extract FILE [OPTIONS]
```

| Option | Default | Meaning |
| --- | --- | --- |
| `--curve`, `-c NAME` | All curves | Include a curve; repeat for multiple curves. |
| `--logical-file`, `--log INTEGER` | Automatic | Zero-based DLIS logical-file or WITSML log index. |
| `--frame INTEGER` | Automatic | Zero-based DLIS frame index. |
| `--start VALUE` | No lower bound | Inclusive primary-index start. |
| `--stop VALUE` | No upper bound | Inclusive primary-index stop. |
| `--rows START:STOP` | All rows | Zero-based, half-open row slice. |
| `--format`, `-f` | `csv` | Select `csv`, `json`, or `parquet`. |
| `--output`, `-o PATH` | Terminal | Write output to a file; required for Parquet. |
| `--force` | Off | Allow replacement of an existing output file. |

The primary index is always the first output column or JSON property. Missing
CSV values are empty; missing JSON values are `null`. JSON output is an array
of row objects. Parquet output requires `--output` because it is binary.

```powershell
wellio extract example.las --curve GR --curve RHOB
wellio extract example.las --start 1000 --stop 1200 --format json
wellio extract example.las --rows 100:200 --output result.csv
wellio extract example.las --format parquet --output result.parquet
wellio extract example.dlis --logical-file 0 --frame 1 --curve GR
wellio extract example.xml --log 0 --curve GR
```

## Range and Output Rules

- `--start` and `--stop` are inclusive and accept numeric or timestamp values
  appropriate for the file's primary index.
- `--rows START:STOP` uses Python-style row positions: the start is included
  and the stop is excluded. Either bound may be omitted, such as `:100` or
  `100:`.
- Do not combine `--rows` with `--start` or `--stop`.
- An empty selection is an error.
- DLIS selectors are zero-based. Omitted selectors work only when exactly one
  logical file or frame is available; errors list the valid indexes.
- WITSML log selectors are zero-based. Omit the selector when the document has
  one log; use `--log INDEX` when it contains several logs.
- Scalar DLIS channels use the normal query and export paths. Multidimensional
  channels are visible in `info` and `inspect`, but `curve` and `extract`
  reject them and report the channel and sample shape.
- Scalar WITSML curves use the same query and export paths. WITSML array curves
  are visible in `info` and `inspect` but are rejected by tabular export.
- `--output` writes to a file instead of standard output.
- Parquet is binary and requires `--output PATH`.
- Existing files are protected unless `--force` is supplied.
- The output directory must already exist.

## Exit Codes

| Code | Meaning |
| --- | --- |
| `0` | Command completed successfully. |
| `1` | The file could not be parsed, queried, or written. |
| `2` | Command usage was invalid, such as a missing argument or bad option. |

Application errors use the form `Error: MESSAGE`. Use the command's `--help`
option if an argument or option is rejected.
