# Architecture Decisions

Use this file only for decisions that affect the product direction,
architecture, data model, or major dependencies and would be costly to
reverse. Routine implementation choices do not need an entry.

Use this format for new decisions:

```markdown
## ADR-NNN Short Title

- Date: YYYY-MM-DD
- Status: Proposed | Accepted | Superseded | Rejected

Context:

What prompted the decision.

Decision:

What was decided.

Reason:

Why this option was chosen.

Consequences:

The important trade-offs or follow-up effects.
```

## ADR-001 Python Core

Date: Not recorded

Status: Accepted

Context:

Wellio needs to parse scientific and oilfield data formats using reliable,
maintained libraries.

Decision:

The main parsing engine is Python.

Reason:

Python has mature libraries for:

- LAS
- DLIS
- scientific data processing

Consequences:

The core library and its format adapters are implemented and distributed as
Python packages.

---

## ADR-002 CLI Is Not The Core

Date: Not recorded

Status: Accepted

Context:

Wellio may later support GUI and API interfaces in addition to the CLI.

Decision:

The CLI is only one user interface.

Reason:

The same core should support future GUI and API usage.

Consequences:

Parsing and business logic must remain in the core library rather than the
CLI layer.

---

## ADR-003 Preserve Native Data

Date: Not recorded

Status: Accepted

Context:

Normalizing all formats into one model can discard format-specific
structures.

Decision:

Normalization must not destroy format-specific information.

Reason:

DLIS and WITSML contain structures that cannot be represented only as
depth and curve arrays.

Consequences:

Normalized datasets must retain access to their native source
representation.

---

## ADR-004 Automatic Detection

Date: Not recorded

Status: Accepted

Context:

Users should not need to select a parser before opening a well-log file.

Decision:

Users normally provide only a file path.

Example:

    wellio info file.dlis

The software determines the format.

Reason:

Automatic detection keeps the public interface simple and consistent across
supported formats.

Consequences:

Format detection is a core responsibility and must be reusable by every
interface.

---

## ADR-005 Read First

Date: Not recorded

Status: Accepted

Context:

Reading well-log data provides the immediate value, while writing formats
such as DLIS is substantially more complex.

Decision:

Initial versions focus on reading.

Reason:

Reading is the primary engineering workflow. Writing complex formats
such as DLIS introduces unnecessary complexity.

Consequences:

Format writing is outside the initial scope unless a future specification
explicitly adds it.

---

## ADR-006 Hierarchical Files and Frame Datasets

Date: 2026-08-10

Status: Accepted

Context:

A physical DLIS file can contain multiple logical files, and each logical file
can contain multiple independently indexed frames. The existing `Dataset`
model represents one indexed table and cannot safely represent that hierarchy.
DLIS curve data also depends on an open `dlisio` physical file.

Decision:

Add a context-managed `WellLogFile` containing ordered `LogicalFile` objects,
with each frame represented by one existing `Dataset`. `open_file` is the
hierarchical API. `open_log` remains the LAS compatibility API.

Reason:

This mirrors the native format without flattening or silently selecting data,
and it allows large DLIS frame arrays to remain lazy.

Consequences:

DLIS callers use `with open_file(path)`. Native DLIS objects and unloaded curve
values are valid only while that context is open. CLI commands own the context
for their full operation.

---

## ADR-007 WITSML 1.4.1.1 Offline Logs First

Date: 2026-08-10

Status: Accepted

Context:

WITSML 1.4.1.1 log XML is common in existing archives, while WITSML 2.x uses a
substantially different ChannelSet and bulk-data model. Wellio's first WITSML
milestone is offline file reading rather than server communication.

Decision:

Implement secure offline reading for WITSML 1.4.1.1 `logs` documents. Keep
each native `log` separate in the existing `WellLogFile` hierarchy and retain
the complete XML tree. Do not bundle full XSD validation or server APIs.

Reason:

This delivers useful access to legacy log archives without combining two
different WITSML data models or adding SOAP/ETP scope.

Consequences:

`open_log` supports one-log WITSML documents and `open_file` exposes multiple
logs by zero-based index. WITSML 2.x, server communication, writing, and
non-log objects require future specifications.

---

## ADR-008 N-Dimensional Data Is A Transport Contract

Date: 2026-08-13

Status: Accepted

Context:

DLIS and WITSML curves can contain arbitrary-rank samples. Wellio must hand
those values to humans, programs, and AI agents without assuming a particular
plotting library or domain interpretation.

Decision:

Use one format-neutral selection model with source row positions, primary
index values, ordered curves, authoritative sample shape, and native axis
declarations. Public machine transports are versioned structured JSON,
reconstructable long CSV, and nested Parquet. Arrays are explicitly selected;
omitted curve selection remains scalar-only.

Reason:

Shape, order, coordinates, units, source identity, and missingness are the
facts a downstream consumer needs. Plot-specific or mnemonic-specific schemas
would lose generality and risk silently changing meaning.

Consequences:

Primary-index slicing is shared by scalar and array paths. Sample-axis slicing,
vendor interpretation, unit conversion, sentinel guessing, and plotting stay
outside the core contract. Arrow fixed-size lists are used when list values are
present. Apache Arrow cannot currently round-trip null fixed-size-list
components through Parquet, so affected fields use nullable nested lists and
store fixed shape in versioned field metadata until upstream support exists.
Exhaustive stdout is limited to 100,000 selected index/curve values before
serialization and 256 KiB after UTF-8 rendering. File output is not limited,
and `--force-stdout` makes intentional large pipelines explicit.
