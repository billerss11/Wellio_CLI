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
- legacy scalar JSON/CSV and generic structured JSON/long CSV/Parquet output

Current LAS verification covers LAS 2.0 with both unwrapped (`WRAP=NO`) and
wrapped (`WRAP=YES`) data. LAS 1.2, LAS 3.0, and LAS writing are deferred.

Current DLIS support preserves native channel dimensions, element limits, and
ordered axes. Scalar and explicitly selected N-dimensional channels can be
sliced on the primary index and exported. DLIS writing is deferred.

Current WITSML support covers offline 1.4.1.1 `logs` XML documents with depth
or time indexes and arbitrary-rank `axisDefinition` arrays. Server
communication, other WITSML data objects, and WITSML 2.x are deferred.

Scalar data from every supported format can be exported as CSV, JSON, or
Parquet. DLIS and WITSML arrays use a shared structured JSON, long CSV, and
nested Parquet transport model. The CLI is a data handoff boundary for humans,
programs, and AI agents; output retains identity, shape, units, dimensions,
coordinates, ordering, and slice provenance. Parquet is binary and requires
an output file. Exhaustive text output has value-count and byte-size stdout
limits; large exports normally use an output file, with an explicit override
available for intentional pipelines.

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
