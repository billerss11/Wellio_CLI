# AGENTS.md

## Project

Wellio is an offline Python library and CLI for reading, inspecting,
and converting oilfield well-log data formats:

- LAS
- DLIS
- WITSML

The project should remain suitable for future GUI integration.

## Core Rules

- Keep changes small, readable, and maintainable.
- Do not overengineer.
- Prefer existing mature libraries over implementing file formats manually.
- Keep the core library independent from CLI, GUI, and API layers.
- Format-specific parsing logic must stay inside parser/adaptor modules.
- Do not remove native format information during normalization.
- Add tests for changed behavior.
- Use type hints for public APIs.
- Remove unused code and dependencies.

## Architecture Rules

The main dependency direction is:

CLI / GUI / API
        |
        v
  wellio-core
        |
        v
 LAS / DLIS / WITSML adapters

Never allow parsers to depend on UI layers.

## Development Workflow

For a new feature:

1. Read the relevant specification.
2. Review the implementation plan.
3. Complete tasks incrementally.
4. Run tests.
5. Update documentation if behavior changes.

## Project Tracking Rules

- `docs/PROJECT.md` is the source of truth for product goals, V1 scope, and
  exclusions.
- A significant feature that changes public behavior, the data model, or the
  architecture gets a numbered directory under `specs/` containing
  `spec.md`, `plan.md`, and `tasks.md`.
- Small fixes, refactors, configuration changes, and documentation-only work
  do not need a feature specification unless they have broad impact.
- Record important decisions that would be costly to reverse in
  `docs/DECISIONS.md`. Do not record routine implementation choices.
- Record deferred work, unresolved questions, and known technical debt in
  `docs/BACKLOG.md`.
- Work is complete when the implementation is finished, relevant tests pass,
  affected documentation is updated, feature tasks are checked off, and any
  remaining deferred work is moved to the backlog.

## Python Environment and Packages

- If a Python virtual environment does not already exist, create it with the name `cx_wellio`.
- Install required packages using the Tsinghua PyPI mirror:
  `pip install -i https://pypi.tuna.tsinghua.edu.cn/simple <package-name>`

## Quality

Prefer:

- simple APIs
- explicit naming
- clear error messages
- small modules
- reproducible tests
