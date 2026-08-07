# Architecture Decisions

## ADR-001 Python Core

Decision:

The main parsing engine is Python.

Reason:

Python has mature libraries for:

- LAS
- DLIS
- scientific data processing

---

## ADR-002 CLI Is Not The Core

Decision:

The CLI is only one user interface.

Reason:

The same core should support future GUI and API usage.

---

## ADR-003 Preserve Native Data

Decision:

Normalization must not destroy format-specific information.

Reason:

DLIS and WITSML contain structures that cannot be represented only as
depth and curve arrays.

---

## ADR-004 Automatic Detection

Decision:

Users normally provide only a file path.

Example:

    wellio info file.dlis

The software determines the format.

---

## ADR-005 Read First

Decision:

Initial versions focus on reading.

Reason:

Reading is the primary engineering workflow. Writing complex formats
such as DLIS introduces unnecessary complexity.
