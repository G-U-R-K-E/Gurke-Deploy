# Style Guide

## Project status and boundaries

- The current implementation is a Python/Tkinter desktop baseline using
  CustomTkinter and SQLite. Its calculation preview is not persisted.
- The target described by the project brief is a local application with a
  Python backend, React frontend, REST API using JSON, and persistent,
  historically reproducible payroll data. Treat that target as planned until
  the corresponding code and tests exist.
- Write technical documentation in English. README files and product-facing
  application text are German.
- Use fictional personnel data only. This teaching project is not a complete
  or production payroll system.

## Refactoring and architecture

- Before a behavior-preserving refactor, identify the code smell, capture the
  relevant existing behavior with tests, and record the intended change.
  Document defect fixes separately and use source-backed expected results.
- Keep payroll/domain calculations independent of the GUI and database where
  practical. The target architecture separates React presentation, API
  request handling, domain logic, and persistence.
- Keep dependencies flowing toward the domain logic. The frontend calls the
  API; it must not access the database or reimplement payroll calculations.
- Apply SOLID and GoF patterns only where they solve a demonstrated design
  problem. Explain trade-offs and tests for patterns used as individual
  evidence. Do not add layers, abstractions, or patterns just to meet a count.
- Preserve current public function names, GUI fields, and SQLite schema until
  a coordinated migration is planned. Refactors must not silently change
  intended behavior.

## Python backend

- Use four-space indentation, `snake_case` for new modules/functions/variables,
  `CapWords` for new classes, and `UPPER_SNAKE_CASE` for constants.
- Keep new identifiers, comments, docstrings, and technical error details in
  English. Preserve existing public names and German user-facing messages
  unless a coordinated change explicitly migrates them.
- Use `Decimal` for every payroll amount and apply the documented
  `ROUND_HALF_UP` cent-rounding rules at the specified calculation steps. Do
  not use binary floating-point for money.
- Validate inputs at system boundaries. Raise clear domain/validation errors;
  do not call `input()` in calculation code or expose tracebacks to users.
- Use parameterized SQL for values. Keep schema changes in documented,
  versioned migrations and test constraints and foreign keys.
- Prefer the standard library and existing dependencies. Justify and document
  new dependencies.

## React frontend

- Use React components for presentation and interaction; keep payroll rules
  and authoritative validation on the backend.
- Use the team's agreed JavaScript or TypeScript conventions consistently.
  Do not introduce a second frontend language or state-management library
  without an agreed need.
- Keep components focused, use explicit props and predictable state, and
  extract shared components only when reuse is real.
- Centralize HTTP calls and response/error handling. Cover loading, empty,
  success, validation-error, and server-error states.
- Keep user-visible copy in German. Build accessible forms and navigation:
  semantic elements, labels, keyboard access, and visible validation feedback.
- Never store secrets in frontend code. If authentication is required for a
  four-person team, enforce authorization on the server for every protected
  request. The three-person-team scope does not require login.

## REST and data contracts

- Keep JSON as the API exchange format. Document each route's purpose,
  responsibility, method/path, request and response fields, types, units,
  date/money formats, validation, errors, and authorization.
- Use concrete, synchronized success and error examples. Update API consumers,
  providers, tests, and documentation together when a contract changes.
- Use ISO 8601 dates and one explicitly agreed exact representation for money
  in JSON. Prefer decimal strings such as `"2500.00"`; never round-trip payroll
  amounts through JavaScript binary floating-point arithmetic.
- Keep internal module contracts documented where they cross team or layer
  boundaries. Avoid exposing database schemas directly as API contracts.

## Persistence and historical payroll

- Use the database selected and justified by the team; do not assume the
  current SQLite schema is the final production model.
- Document money storage precisely. Use an exact decimal representation (for
  example integer cents or decimal text), never approximate floating-point
  storage for payroll amounts.
- Model time-dependent personal data, contracts, and calculation parameters
  with explicit validity periods. Agree and document boundary semantics,
  overlap rules, mid-month changes, and retroactive correction handling.
- Do not overwrite information needed by earlier payrolls. A completed
  payroll must preserve or reference the exact inputs, parameter versions, and
  results required to reproduce its calculation.
- Add migrations and tests for schema changes. Cover valid-time selection,
  gaps, overlaps, and historical reproduction.

## Tests and domain references

- Keep all seven approved Vienna 2026 cases in
  `tests/referenzfaelle_2026.json` as binding reference results. Add boundary
  and error cases, including employer-side amounts where relevant.
- Use unit tests for calculations, rounding, validation, and historical
  selection; integration tests for persistence and API behavior; and
  reproducible system tests for complete user workflows.
- Use concrete expected values and explain the rule or source behind them.
  Test both successful results and meaningful failure cases.
- Run the repository's documented test command after Python behavior changes.
  State clearly when GUI tests are skipped because CustomTkinter or a desktop
  environment is unavailable.

## Documentation and maintenance

- Keep `README.md` focused on setup, run, tests, current status, and links.
  Put detailed assumptions and architecture/API/data-model decisions in
  dedicated documents.
- Keep examples fictional and label unresolved decisions as open. Cite source
  pages for payroll rules and distinguish current implementation from target
  design.
- Use one H1 heading per Markdown document and descriptive links. Verify
  relative link targets after edits.
- For future file-changing tasks, follow `AGENTS.md` for both changelogs and
  the human prompt author's committing account.

## Commit messages

Use [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
with one focused, reviewable change per commit:

```text
<type>[optional scope][!]: <imperative summary>

[optional body explaining context and reason]

[optional footer(s)]
```

- Use a lowercase type from this project vocabulary:
  `feat`, `fix`, `refactor`, `docs`, `test`, `build`, `ci`, `perf`, `style`,
  or `revert`. Use `feat` for user-visible capability and `fix` for a defect;
  choose the most specific type for other work.
- Add a short, lowercase scope when it helps locate the change, for example
  `payroll`, `history`, `api`, `frontend`, `db`, or `tests`.
- Write the summary in the imperative and describe the outcome, not the file
  touched. Omit a trailing period. Aim for 50 characters or fewer for the
  entire subject line, including type and scope; shorten or omit the scope if
  necessary.
- Separate subject and body with a blank line. The body is optional; when
  needed, explain why the change is needed and any important trade-off or
  behavior change. Do not merely repeat the diff. Wrap body lines at about
  72 characters.
- Use footers for useful references, for example `Refs: #24`. Mark an
  incompatible API, database, or user-facing contract with `!` before the
  colon or a `BREAKING CHANGE: ...` footer. Describe the impact and migration
  needed. The Conventional Commits specification accepts either marker; use
  both only when the explicit footer adds useful detail.
- Keep unrelated changes in separate commits. Review the staged diff and run
  relevant checks before committing.
- This is a readable-history convention; do not imply that releases or
  version bumps are automated.

Examples:

```text
refactor(payroll): isolate tax calculation
feat(frontend): show monthly payslips
fix(history): keep prior contract versions
docs(api): document error responses
```

Breaking API example:

```text
feat(api)!: serialize payroll amounts as strings

BREAKING CHANGE: clients must parse monetary JSON fields
as decimal strings instead of numbers.
```

Further reading: [Pro Git: Commit Guidelines](https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project#_commit_guidelines)
and [Git: Submitting Patches](https://git-scm.com/docs/SubmittingPatches).
