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

Extension matching is case-insensitive. The reading commands currently
support LAS files only; DLIS and WITSML readers are future work.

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

```powershell
wellio info example.las
```

The output is written to the terminal. Parsing failures are written as
`Error: MESSAGE` and return exit code `1`.

### `inspect`

```text
wellio inspect FILE [--format text|json]
```

Options:

| Option | Default | Meaning |
| --- | --- | --- |
| `--format`, `-f` | `text` | Select `text` or `json` output. |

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

```powershell
wellio inspect example.las
wellio inspect example.las --format json
```

### `curve`

```text
wellio curve FILE CURVE_NAME [OPTIONS]
```

`CURVE_NAME` is the curve mnemonic to query.

| Option | Default | Meaning |
| --- | --- | --- |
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
```

### `extract`

```text
wellio extract FILE [OPTIONS]
```

| Option | Default | Meaning |
| --- | --- | --- |
| `--curve`, `-c NAME` | All curves | Include a curve; repeat for multiple curves. |
| `--start VALUE` | No lower bound | Inclusive primary-index start. |
| `--stop VALUE` | No upper bound | Inclusive primary-index stop. |
| `--rows START:STOP` | All rows | Zero-based, half-open row slice. |
| `--format`, `-f` | `csv` | Select `csv` or `json`. |
| `--output`, `-o PATH` | Terminal | Write output to a UTF-8 file. |
| `--force` | Off | Allow replacement of an existing output file. |

The primary index is always the first output column or JSON property. Missing
CSV values are empty; missing JSON values are `null`. JSON output is an array
of row objects.

```powershell
wellio extract example.las --curve GR --curve RHOB
wellio extract example.las --start 1000 --stop 1200 --format json
wellio extract example.las --rows 100:200 --output result.csv
```

## Range and Output Rules

- `--start` and `--stop` are inclusive and accept numeric or timestamp values
  appropriate for the file's primary index.
- `--rows START:STOP` uses Python-style row positions: the start is included
  and the stop is excluded. Either bound may be omitted, such as `:100` or
  `100:`.
- Do not combine `--rows` with `--start` or `--stop`.
- An empty selection is an error.
- `--output` writes to a file instead of standard output.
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
