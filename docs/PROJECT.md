# Wellio Project Definition

## Purpose

Wellio is an offline tool and Python library for working with oil and gas
well-log data files.

The primary goal is to provide a reliable way to:

- inspect well-log files
- understand file structure
- extract curve/channel data
- preserve important metadata
- convert data into usable formats

Supported formats:

- LAS
- DLIS
- WITSML

## Product Vision

Wellio should become a foundation for future applications:

- command-line tools
- desktop well-log viewers
- automated QC workflows
- data conversion pipelines

The parsing engine must not be tied to the CLI.

## V1 Scope

Included:

- file format detection
- LAS reading
- DLIS reading
- WITSML log reading
- metadata inspection
- curve/channel listing
- data export
- JSON/CSV/Parquet output

Current LAS verification covers LAS 2.0 with both unwrapped (`WRAP=NO`) and
wrapped (`WRAP=YES`) data. LAS 1.2, LAS 3.0, and LAS writing are deferred.

Current DLIS export is limited to scalar channels. Multidimensional channel
export and DLIS writing are deferred.

Current WITSML support covers offline 1.4.1.1 `logs` XML documents with depth
or time indexes. Server communication, other WITSML data objects, and WITSML
2.x are deferred.

Scalar data from every supported format can be exported as CSV, JSON, or
Parquet. Parquet is a binary format and requires an output file.

Not included:

- petrophysical interpretation
- curve editing
- DLIS writing
- WITSML server communication
- ETP
- database management
- GUI

## User Experience

Basic usage:

    wellio info example.dlis

The user should not need to know the internal format.

The application should detect:

- LAS
- DLIS
- WITSML

automatically.

## Design Principles

- Python-first engineering stack
- offline operation
- preserve native information
- avoid unnecessary abstraction
- build reusable components
