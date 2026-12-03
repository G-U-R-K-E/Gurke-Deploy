# Style Guide

| | |
| --- | --- |
| **Applies to** | All code, tests, and documentation in this repository |
| **Status** | Binding for new and changed code |
| **Last updated** | 2026-12-03 |
| **Change history** | [`CHANGELOG.md`](../CHANGELOG.md) |

## Contents

1. [Purpose and scope](#1-purpose-and-scope)
2. [Normative language and precedence](#2-normative-language-and-precedence)
3. [Project status and boundaries](#3-project-status-and-boundaries)
4. [Architecture and refactoring](#4-architecture-and-refactoring)
5. [Python code](#5-python-code)
6. [Docstrings and comments](#6-docstrings-and-comments)
7. [React frontend (planned)](#7-react-frontend-planned)
8. [REST and data contracts (planned)](#8-rest-and-data-contracts-planned)
9. [Persistence and historical payroll](#9-persistence-and-historical-payroll)
10. [Testing](#10-testing)
11. [Documentation](#11-documentation)
12. [Commit messages](#12-commit-messages)
13. [Changing this guide](#13-changing-this-guide)
14. [References](#14-references)

## 1. Purpose and scope

This guide keeps the code base consistent, reviewable, and safe for a payroll
domain where small arithmetic or data errors have real consequences. It
applies to everyone who changes this repository, including coding agents
(see [`AGENTS.md`](../AGENTS.md)).

**Legacy code.** Parts of the baseline predate this guide (for example
lowercase class names, mixed docstring formats, long lines, and `float`
annotations for money). The rules apply to **new code and to every line you
change**. Do not reformat untouched code in the same commit as a functional
change; use a separate `style` or `refactor` commit instead.

## 2. Normative language and precedence

- The keywords **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY**
  are used as described in [BCP 14](https://www.rfc-editor.org/info/bcp14)
  ([RFC 2119](https://www.rfc-editor.org/rfc/rfc2119),
  [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174)) when written in
  capitals.
- Precedence when rules conflict: explicit task requirements, then this
  guide, then the external standards in [References](#14-references).
- A deviation from a MUST rule needs a short justification in the code
  review or commit body. A deviation from a SHOULD rule needs a good reason.

## 3. Project status and boundaries

- The current implementation is a Python/Tkinter desktop baseline using
  CustomTkinter and SQLite. Its calculation preview is not persisted.
- The target described by the project brief is a local application with a
  Python backend, React frontend, REST API using JSON, and persistent,
  historically reproducible payroll data. Treat that target as planned until
  the corresponding code and tests exist.
- Technical documentation MUST be written in English. README files and
  product-facing application text MUST be German.
- Use fictional personnel data only. This teaching project is not a complete
  or production payroll system.

## 4. Architecture and refactoring

- Before a behavior-preserving refactor, identify the code smell, capture the
  relevant existing behavior with tests, and record the intended change.
  Document defect fixes separately and use source-backed expected results.
- Payroll/domain calculations SHOULD be independent of the GUI and database.
  The target architecture separates React presentation, API request handling,
  domain logic, and persistence.
- Dependencies MUST flow toward the domain logic. The frontend calls the API;
  it MUST NOT access the database or reimplement payroll calculations.
- Apply SOLID and GoF patterns only where they solve a demonstrated design
  problem. Explain trade-offs and tests for patterns used as individual
  evidence. Do not add layers, abstractions, or patterns just to meet a count.
- Public function names, GUI fields, and the SQLite schema MUST stay stable
  until a coordinated migration is planned. Refactors MUST NOT silently change
  intended behavior.

## 5. Python code

### 5.1 Baseline

- Python code MUST follow [PEP 8](https://peps.python.org/pep-0008/) in its
  current version. PEP 8 is a living document; the linked page is always the
  latest revision. The rules below refine or tighten it.
- Code MUST run on every Python version supported in
  [`README.md`](../README.md) (currently 3.11 and 3.12). Do not use syntax
  newer than the oldest supported version, such as the 3.12 `type` statement
  ([PEP 695](https://peps.python.org/pep-0695/)).
- Source files MUST be UTF-8 encoded without an encoding declaration.

### 5.2 Layout and formatting

- Use four spaces per indentation level; never tabs.
- Limit code lines to 79 characters and docstring/comment lines to 72, as
  recommended by PEP 8. Break long expressions inside parentheses, not with
  backslashes.
- Separate top-level functions and classes with two blank lines and methods
  with one blank line.
- Use one quote style per file. In new files, prefer single quotes for short
  strings and always use `"""` for docstrings.
- Use f-strings for string formatting. Compare with `None` using `is` or
  `is not`.
- Do not leave trailing whitespace. End every file with one newline.

### 5.3 Imports

- Put imports at the top of the module, after the module docstring, in three
  groups separated by a blank line: standard library, third-party packages
  (for example `customtkinter`), then local modules.
- Use one import per line for modules (`import os`, not `import os, sys`).
  Importing several names from one module on one line is fine.
- Prefer absolute imports (`from modules.dbms import dbms`). Wildcard imports
  (`from x import *`) MUST NOT be used.
- Avoid circular imports by moving shared code into a lower-level module,
  not by importing inside functions.

### 5.4 Naming

| Element | Convention | Example |
| --- | --- | --- |
| Module, package | `snake_case` | `payroll_period.py` |
| Class, exception | `CapWords`; exceptions end in `Error` | `PayrollPeriod`, `ValidationError` |
| Function, method, variable | `snake_case` | `calculate_net_salary` |
| Constant | `UPPER_SNAKE_CASE` | `SV_HBGL` |
| Internal (non-public) name | leading underscore | `_round_cent` |

- New identifiers MUST be English. Established Austrian payroll
  abbreviations (for example `SV`, `LST`, `DB`, `DZ`) MAY be used in constant
  names; explain them in a comment or docstring on first use.
- Existing public names (for example the classes `person`, `mitarbeiter`, and
  `dbms`, and German function names) stay unchanged until a coordinated
  migration renames them.
- Names SHOULD describe meaning, not type (`gross_salary`, not `value2`).

### 5.5 Type hints

- New public functions and methods MUST annotate all parameters and the
  return type, following [PEP 484](https://peps.python.org/pep-0484/).
- Use built-in generics such as `list[str]` and `dict[str, int]`
  ([PEP 585](https://peps.python.org/pep-0585/)) and `X | None`
  ([PEP 604](https://peps.python.org/pep-0604/)) instead of `typing.List` or
  `Optional[X]`.
- Annotate money as `Decimal`, never as `float`.
- Type information belongs in annotations; do not repeat types in docstrings.

### 5.6 Errors and validation

- Validate inputs at system boundaries (GUI, database, future API). Raise
  clear domain or validation errors with a German user-facing message where
  the user will see it.
- Catch specific exceptions only. A bare `except:` MUST NOT be used.
  `except Exception:` is allowed only at the top-level GUI or API boundary,
  where the error is logged and shown to the user as a German message.
- Use `raise ... from error` to keep the cause, or `from None` when the
  cause would only confuse users.
- Calculation code MUST NOT call `input()` or `print()`; it returns values or
  raises errors. Do not show tracebacks to users.

### 5.7 Money and dates

- Use `Decimal` for every payroll amount and apply the documented
  `ROUND_HALF_UP` cent rounding at the specified calculation steps. Never use
  binary floating-point for money.
- Create `Decimal` values from strings (`Decimal('0.2038')`), never from
  floats.
- Use `datetime.date` for dates internally and ISO 8601 (`2026-12-03`) at
  technical interfaces. German formats (`03.12.2026`) are for display only.

### 5.8 Database access

- Use parameterized SQL for all values. Values MUST NOT be built into SQL
  strings with f-strings or concatenation.
- Keep schema changes in documented, versioned migrations and test
  constraints and foreign keys.

### 5.9 Dependencies

- Prefer the standard library and existing dependencies. A new dependency
  MUST be justified, pinned in `requirements.txt`, and agreed by the team.

## 6. Docstrings and comments

### 6.1 When a docstring is required

Docstrings follow [PEP 257](https://peps.python.org/pep-0257/), formatted in
[Google style](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings).

| Element | Docstring |
| --- | --- |
| Module | MUST, describing its purpose in one or two sentences |
| Public class | MUST |
| Public function or method, including `@classmethod`, `@staticmethod`, and `@property` | MUST |
| `__init__` | MUST NOT; document constructor arguments in the class docstring |
| Other special methods (`__str__`, `__eq__`, ...) | MAY, only when behavior is not obvious |
| Internal function or method (`_name`) | SHOULD, when the logic is not obvious from name and signature |
| Test method | MAY; a descriptive `test_...` name is usually enough |

Placing constructor arguments in the class docstring is a deliberate project
rule that deviates from PEP 257, which documents the constructor in
`__init__`. It keeps one place to read about how to create an object.

### 6.2 Format

- Always use triple double quotes `"""`.
- The first line is a one-line summary in the imperative mood ("Calculate
  ...", not "Calculates ..."), ending with a period, on the same line as the
  opening quotes.
- For more than one line, add a blank line after the summary, then the
  description, then sections in this order as needed: `Args`, `Returns` (or
  `Yields`), `Raises`, `Attributes` (classes), `Example`.
- Indent section entries by four spaces. Write `name: Description.` without
  types, because types are in the annotations.
- Docstrings for new code MUST be English. When you change a function with a
  German or reST-style (`:param:`) docstring, convert that docstring to this
  format.

### 6.3 Content

- Describe **what** the code does and what callers must know, not how it is
  implemented.
- State units (EUR, percent as a fraction such as `0.2038`), rounding, valid
  ranges, and side effects such as database writes.
- Document every exception a caller is expected to handle in `Raises`.
- Keep docstrings in sync with the code. An outdated docstring is a defect.

### 6.4 Examples

Function:

```python
def calculate_employer_contribution(gross: Decimal, rate: Decimal) -> Decimal:
    """Calculate an employer contribution for one payroll month.

    Args:
        gross: Monthly gross salary in EUR.
        rate: Contribution rate as a fraction, for example
            ``Decimal('0.037')`` for 3.7 %.

    Returns:
        The contribution in EUR, rounded to cents with ROUND_HALF_UP.

    Raises:
        ValueError: If ``gross`` or ``rate`` is negative.
    """
```

Class:

```python
class PayrollPeriod:
    """A calendar month for which a payroll is calculated.

    Args:
        year: Calendar year, for example 2026.
        month: Month from 1 to 12.

    Attributes:
        year: Calendar year of the period.
        month: Month of the period.

    Raises:
        ValueError: If ``month`` is outside 1 to 12.
    """

    def __init__(self, year: int, month: int) -> None:
        if not 1 <= month <= 12:
            raise ValueError('Monat muss zwischen 1 und 12 liegen.')
        self.year = year
        self.month = month
```

Short public function:

```python
def is_leap_year(year: int) -> bool:
    """Return whether ``year`` is a Gregorian leap year."""
```

### 6.5 Comments

- Comments explain **why**, not what the code already says.
- Every payroll constant or rule MUST cite its source document and page, for
  example `# Lohnverrechnung_Wien_2026.pdf, p. 12`.
- Do not add commented-out code; version control keeps old code.
- Mark known follow-up work as `# TODO(#issue): description`.

## 7. React frontend (planned)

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

## 8. REST and data contracts (planned)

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

## 9. Persistence and historical payroll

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

## 10. Testing

- All seven approved Vienna 2026 cases in `tests/referenzfaelle_2026.json`
  are binding reference results. Add boundary and error cases, including
  employer-side amounts where relevant.
- Use unit tests for calculations, rounding, validation, and historical
  selection; integration tests for persistence and API behavior; and
  reproducible system tests for complete user workflows.
- Name tests after the behavior they check (`test_rounds_half_up_to_cent`).
  Test one behavior per test; use `subTest` for tables of cases.
- Use concrete expected values and explain the rule or source behind them.
  Test both successful results and meaningful failure cases.
- Tests MUST be deterministic and MUST NOT depend on existing local database
  files; use temporary or in-memory databases.
- Run the documented test command after Python behavior changes. State
  clearly when GUI tests are skipped because CustomTkinter or a desktop
  environment is unavailable.

## 11. Documentation

- Keep `README.md` focused on setup, run, tests, current status, and links.
  Put detailed assumptions and architecture/API/data-model decisions in
  dedicated documents.
- Keep examples fictional and label unresolved decisions as open. Cite source
  pages for payroll rules and distinguish current implementation from target
  design.
- Use one H1 heading per Markdown document, descriptive link text, and fenced
  code blocks with a language tag. Verify relative link targets after edits.
- For future file-changing tasks, follow `AGENTS.md` for both changelogs and
  the human prompt author's committing account.

## 12. Commit messages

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

## 13. Changing this guide

- Propose changes like code changes: one focused commit with type
  `docs(style)`, an entry in [`CHANGELOG.md`](../CHANGELOG.md), and an updated
  *Last updated* date.
- New rules SHOULD come from a real problem (a review finding, a bug, or a
  repeated question), not from preference alone.
- No linter or formatter is configured yet, so the rules are checked in
  review. Adopting a tool such as [Ruff](https://docs.astral.sh/ruff/) is an
  open team decision; its configuration would then become the authoritative
  source for the formatting rules in [section 5](#5-python-code).

## 14. References

- [PEP 8 – Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [PEP 257 – Docstring Conventions](https://peps.python.org/pep-0257/)
- [PEP 484 – Type Hints](https://peps.python.org/pep-0484/)
- [PEP 585 – Type Hinting Generics in Standard Collections](https://peps.python.org/pep-0585/)
- [PEP 604 – Allow writing union types as `X | Y`](https://peps.python.org/pep-0604/)
- [Google Python Style Guide, section 3.8: Comments and Docstrings](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)
- [Python `decimal` module](https://docs.python.org/3/library/decimal.html)
- [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/)
- [Pro Git: Commit Guidelines](https://git-scm.com/book/en/v2/Distributed-Git-Contributing-to-a-Project#_commit_guidelines)
- [Git: Submitting Patches](https://git-scm.com/docs/SubmittingPatches)
- [BCP 14 (RFC 2119, RFC 8174)](https://www.rfc-editor.org/info/bcp14)
