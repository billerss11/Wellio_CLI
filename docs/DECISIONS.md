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
