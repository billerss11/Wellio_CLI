# AGENTS.md

## Project

Wellio is an offline Python library and CLI for reading, inspecting, and
converting LAS, DLIS, and WITSML well-log data. Keep the core reusable by a
future GUI.

## Engineering Rules

- Keep changes small, readable, and maintainable.
- Do not overengineer.
- Prefer existing mature libraries over implementing file formats manually.
- Dependency direction: `CLI / GUI / API -> wellio-core -> format adapters`.
  Core and parsers must not depend on UI layers.
- Keep format-specific logic inside parser/adaptor modules.
- Do not remove native format information during normalization.
- Add tests for changed behavior.
- Use type hints for public APIs.
- Remove unused code and dependencies.
- Prefer simple APIs, explicit names, clear errors, small modules, and
  reproducible tests.

## Workflow and Tracking

- `docs/PROJECT.md` is the source of truth for product goals, V1 scope, and
  exclusions.
- Significant public-behavior, data-model, or architecture changes get a
  numbered `specs/` directory with `spec.md`, `plan.md`, and `tasks.md`.
  Read the spec and plan, then complete its tasks incrementally.
- Small fixes, refactors, configuration changes, and documentation-only work
  need no spec unless broadly impactful.
- Log costly-to-reverse decisions in `docs/DECISIONS.md`; do not log routine
  implementation choices.
- Log deferred work, unresolved questions, and technical debt in
  `docs/BACKLOG.md`.
- `docs/CLI.md` is the user CLI reference. Changes to public commands,
  arguments, options, output, or errors must update it in the same change and
  keep `--help` consistent.
- Done means: implementation complete, relevant tests passing, affected docs
  updated, feature tasks checked, and deferred work moved to the backlog.

## Environment

- Reuse the existing environment; otherwise create `cx_wellio`.
- Install packages from the Tsinghua PyPI mirror:
  `pip install -i https://pypi.tuna.tsinghua.edu.cn/simple <package-name>`
