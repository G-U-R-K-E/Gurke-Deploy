# Changelog

All notable changes to the application and its documentation.

Entries are numbered, newest first. Each number matches the entry with the
same number in [`docs/AGENT_CHANGELOG.md`](docs/AGENT_CHANGELOG.md). Use the
heading `## NNN — YYYY-MM-DD` and only those subsections that apply:
`Added`, `Changed`, `Fixed`, `Removed`, and always `Contributors`.

## 003 — 2026-12-03

### Added

- `CLAUDE.md` and `GEMINI.md` for Claude Code and Gemini CLI. Both import
  `AGENTS.md`, which stays the single source of truth for all agents.

### Changed

- Listed `CLAUDE.md` and `GEMINI.md` in the `AGENTS.md` project structure.

### Contributors

- DrxgxM21

## 002 — 2026-12-03

### Added

- Python rules based on PEP 8: layout, imports, naming, type hints, errors,
  money, and database access.
- Docstring policy based on PEP 257 in Google style for modules, classes,
  and functions; `__init__` is documented in the class docstring instead.
- Docstring and PEP 8 rules in `AGENTS.md` conventions and definition of
  done.

### Changed

- Rebuilt `docs/STYLE_GUIDE.md` as a structured guide with normative
  language (BCP 14), numbered sections, a change process, and references.

### Contributors

- DrxgxM21

## 001 — 2026-12-03

### Changed

- Restructured `AGENTS.md` following common AGENTS.md practice: project
  overview, commands and structure first, a definition of done, and
  always/ask-first/never boundaries.
- Numbered the entries in `CHANGELOG.md` to match the agent changelog.
- Added a sources section to agent changelog entries.

### Contributors

- DrxgxM21
