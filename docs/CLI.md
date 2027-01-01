# Wellio CLI Reference

This document describes the public command-line interface. Run `wellio
--help` or `wellio COMMAND --help` for the same information in the terminal.

## Current Format Support

The `detect` command uses the filename extension. For `.zip`, it also checks the
archive for XML/WITSML members.

| Extension | Reported format |
| --- | --- |
| `.las` | `las` |
| `.dlis` | `dlis` |
| `.witsml` | `witsml` |
| `.xml` | `witsml` |
| `.zip` containing an XML/WITSML member | `witsml` |
| Anything else | `unknown` |

Extension matching is case-insensitive. Reading commands support LAS, DLIS
RP66v1, and offline WITSML 1.4.1.1 `logs` XML files. An `.xml` extension is
only a routing hint; reading still validates the WITSML namespace and version.

A ZIP archive with a `.zip`, `.xml`, or `.witsml` extension must contain exactly one
XML/WITSML file. Wellio reads it directly from the archive. If a curve's
`typeLogData` is missing or blank, Wellio emits a warning, marks the type as
`unknown`, and preserves non-null curve values as text. JSON inspection lists
the affected curves in `missing_type_log_data`.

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
inventory, per-sample shape, and sample-axis declarations. `info` never loads
DLIS curve arrays, so DLIS row counts are shown as `Not loaded`.

For WITSML, the summary lists every zero-based log index, log/well/wellbore
identity, row and curve counts, index metadata and range, and curve data types,
sample shapes, and axes. Separate WITSML logs are never merged.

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
contains its identity, object counts, frame/channel inventory, channel
dimensions/element limits/axes, and every known or vendor-specific object
returned by `dlisio`. Raw object attributes include their units and values.
Dates, NumPy values, binary data, references, and
unknown types are serialized safely. Curve samples are never included or
loaded.

For WITSML, JSON uses `source`, `format`, `version`, `metadata`, and `logs`.
Each log contains identity, row and curve counts, normalized metadata, index
and curve/axis definitions, per-block mnemonic/unit/row summaries, and an
ordered recursive representation of every non-sample XML node. Raw `data` values are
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
| `--format`, `-f` | `text` | Select `text`, `csv`, `json`, `structured-json`, or `long-csv`. |
| `--output`, `-o PATH` | Terminal | Write output to a UTF-8 file. |
| `--force` | Off | Allow replacement of an existing output file. |
| `--force-stdout` | Off | Explicitly allow output above the stdout safety limits. |

For scalar curves, text output reports the selected index range, identity,
point counts, completeness, first/last values, and scalar statistics. For an
array curve, text output reports identity, dtype, sample shape, selected data
shape, axes and coordinate sources, plus at most 12 flattened values from the
first and last selected samples. It does not calculate generic statistics
across sample axes.

Legacy `csv` and `json` preserve their scalar contract and reject arrays.
`structured-json` and `long-csv` accept scalar or array curves.

```powershell
wellio curve example.las GR --start 1000 --stop 1200
wellio curve example.las GR --rows 100:200 --format csv
wellio curve example.las GR --format json --output gr.json
wellio curve example.dlis GR --logical-file 0 --frame 1 --rows 0:100
wellio curve example.dlis T2W --logical-file 0 --frame 0 --rows 0:2 --format structured-json
wellio curve example.xml GR --log 0 --start 1000 --stop 1200
```

### `extract`

```text
wellio extract FILE [OPTIONS]
```

| Option | Default | Meaning |
| --- | --- | --- |
| `--curve`, `-c NAME` | All scalar curves | Include a curve; repeat for multiple curves. Arrays must be named explicitly. |
| `--logical-file`, `--log INTEGER` | Automatic | Zero-based DLIS logical-file or WITSML log index. |
| `--frame INTEGER` | Automatic | Zero-based DLIS frame index. |
| `--start VALUE` | No lower bound | Inclusive primary-index start. |
| `--stop VALUE` | No upper bound | Inclusive primary-index stop. |
| `--rows START:STOP` | All rows | Zero-based, half-open row slice. |
| `--format`, `-f` | `csv` | Select `csv`, `json`, `parquet`, `structured-json`, or `long-csv`. |
| `--output`, `-o PATH` | Terminal | Write output to a file; required for Parquet. |
| `--force` | Off | Allow replacement of an existing output file. |
| `--force-stdout` | Off | Explicitly allow output above the stdout safety limits. |

Legacy CSV/JSON are unchanged for scalar data: the primary index is first,
missing CSV values are empty, and JSON is an array of row objects using
`null`. They reject explicitly selected arrays and direct the caller to an
N-dimensional format. Parquet requires `--output` because it is binary.

Structured JSON uses schema identifier `wellio.structured.v1`. It contains
source/dataset identity, original source-row positions, primary-index metadata
and values, a deterministic dimension registry, and ordered curves with
metadata, dtype, dimension references, shape, and nested native-order values.
Dimension IDs are `frame_index` and `<curve mnemonic>.axis<N>`. Missing and
non-finite values become JSON `null`; recorded sentinels are unchanged.

Long CSV emits one row per scalar element. Its stable leading fields are
`row_position,index_name,index_value,index_unit,curve,original_mnemonic,curve_unit,curve_description,data_type,sample_shape,rank`,
followed by axis ID/name/unit/position/coordinate groups and `value`. A wholly
missing sample still emits every expected position with an empty value.

Array Parquet fields are nested lists with versioned shape/dimension metadata.
Samples without list-level nulls use Arrow fixed-size lists. The current
Arrow/Parquet bridge cannot round-trip null fixed-size lists, so an affected
curve uses nullable nested lists while retaining exact shape in field metadata.
Scalar-only Parquet continues through the legacy tabular path.

```powershell
wellio extract example.las --curve GR --curve RHOB
wellio extract example.las --start 1000 --stop 1200 --format json
wellio extract example.las --rows 100:200 --output result.csv
wellio extract example.las --format parquet --output result.parquet
wellio extract example.dlis --logical-file 0 --frame 1 --curve GR
wellio extract example.dlis --logical-file 0 --frame 0 --curve T2W --format long-csv
wellio extract example.dlis --curve GR --curve T2W --format parquet --output result.parquet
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
- DLIS and WITSML arrays are visible with shape/axis metadata in `info` and
  `inspect`. They must be selected explicitly for export.
- `--start`, `--stop`, and `--rows` slice the primary row dimension before
  serialization. Complete internal samples are retained; sample-axis slicing
  is not supported in this milestone.
- Values retain native/C dimension order. Wellio does not add curve-name
  semantics, unit conversion, sentinel interpretation, or related-channel
  stacking.
- `--output` writes to a file instead of standard output.
- Parquet is binary and requires `--output PATH`.
- Exhaustive CSV, JSON, structured JSON, and long CSV output is checked before
  serialization. Standard output is refused when the selection contains more
  than 100,000 index/curve values. N-dimensional samples count every scalar
  element, not merely one value per frame row.
- Text output is also refused when the final UTF-8 payload exceeds 256 KiB.
  This second limit covers verbose metadata and unusually large string values.
- These stdout limits apply equally to an interactive terminal and a pipe so
  accidental output cannot overwhelm a human terminal, another process, or an
  AI agent. Use `--rows`, `--start`, or `--stop` to reduce the payload; use
  `--output PATH` for normal large exports; or use `--force-stdout` when a
  large stdout stream is deliberate.
- `--force-stdout` does not overwrite files. File replacement still requires
  the separate `--force` option.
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
