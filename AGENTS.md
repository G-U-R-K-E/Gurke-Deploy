# AGENTS.md

Instructions for AI coding agents working in `G-U-R-K-E/Gurke-Deploy`.

## Required Reading (Cross-Repo Standards)

All engineering guidelines, Git/commit rules, reference PDFs, and central changelogs live in the sibling repository `../Documents` ([G-U-R-K-E/Documents](https://github.com/G-U-R-K-E/Documents)). Open `../Documents/gurke.code-workspace` for multi-root access.

Before implementing non-trivial changes, committing, or updating changelogs, **actively read** the relevant file in `../Documents/guidelines/` when accessible in the workspace:
- `../Documents/guidelines/coding-standards.md`
- `../Documents/guidelines/git-and-commits.md`
- `../Documents/guidelines/changelog-policy.md`

Before planning, implementing, or reviewing project requirements, **always read both** project briefs in `../Documents/Input/` when accessible:
- `../Documents/Input/Verbesserte_Angabe.pdf` (**primary source:** updated project brief, always preferred)
- `../Documents/Input/LV_Projektbeschreibung_2026_2027.pdf` (**secondary source:** original project brief, supplementary context)

Reading both PDFs is mandatory. Whenever requirements or details overlap or differ between them, **always prefer `../Documents/Input/Verbesserte_Angabe.pdf` over `../Documents/Input/LV_Projektbeschreibung_2026_2027.pdf`**, and use `LV_Projektbeschreibung_2026_2027.pdf` only for supplementary details not superseded by `Verbesserte_Angabe.pdf`.

## Project Context

- **Current baseline:** Local Python 3.11/3.12 desktop application (CustomTkinter 5.2.2, SQLite, `unittest`) implementing employee master data and payroll preview calculations for the seven approved Vienna 2026 reference cases.
- **Target architecture (not yet built):** FastAPI backend, React/TypeScript frontend, REST/JSON API, historically reproducible payroll runs, and EN/DE UI localization. Never describe planned features as already implemented.

## Commands

Run from the `Gurke-Deploy` repository root in PowerShell:

```powershell
# Setup
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Seed fictional demo DB (never overwrites an existing file)
.\.venv\Scripts\python.exe seed_demo.py --db demo_2026.db

# Run desktop app
.\.venv\Scripts\python.exe main.py --db demo_2026.db

# Run tests
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# Lint & format check on new/modified files (avoid running on untouched legacy modules)
.\.venv\Scripts\ruff.exe check <modified_files>
.\.venv\Scripts\ruff.exe format --check <modified_files>
```

## Non-Negotiable Code & Domain Rules

- **English only:** Write all new code identifiers, comments, docstrings, documentation, and commits in clean English.
- **End-user localization (i18n):** For the planned React frontend, never hardcode user-visible UI strings; route all copy through localization keys supporting English and German.
- **Tooling-enforced style:** Follow [`pyproject.toml`](pyproject.toml) (Ruff: PEP 8, imports, Python 3.11+ syntax, type hints, Google-style docstrings). Apply full rules to all new and modified code; never mix unrelated legacy reformatting into functional commits.
- **Docstrings:** Add Google-style docstrings (PEP 257) to every module, public class, public function, and public method. Do **not** add a docstring to `__init__` when the class docstring documents constructor `Args:` (`D107` ignored). For future TypeScript/React code, use TSDoc (`/** ... */`) on all exported functions, hooks, classes, services, and components.
- **Money & dates:** Use `Decimal` created from strings (`Decimal("0.2038")`) with `ROUND_HALF_UP` cent rounding. Never use `float` for monetary amounts (and treat API amounts as `string` in TypeScript). Use `datetime.date` and ISO 8601 (`YYYY-MM-DD`) internally.
- **Security & safety:** Use parameterized SQL only; never use bare `except:`; keep calculation code free of `print()`, `input()`, and GUI/DB coupling. For future auth/API code, hash passwords with Argon2/bcrypt, load secrets from environment variables only, and enforce RBAC server-side on every protected endpoint.
- **Legacy compatibility:** Preserve existing public APIs, GUI fields, SQLite schema, and `seed_demo.py` no-overwrite behavior unless a task explicitly calls for a migration.

## Commits & Central Changelogs

- **Commits:** Use Conventional Commits in English (`<type>(<scope>): <imperative summary>`). During larger tasks or long sessions on a **topic branch**, create clean automatic checkpoint commits after each self-contained, verified milestone (passing tests/lint). Never commit broken code, and never push or commit directly to `main` unless explicitly asked.
- **Central changelogs (in `../Documents` only):**
  - Do **not** create `CHANGELOG.md` or `AGENT_CHANGELOG.md` files inside `Gurke-Deploy`.
  - Update changelogs **once per completed file-changing task/session** (never per intermediate checkpoint commit), listing all session commit SHAs:
    1. Resolve the human contributor's GitHub handle (`gh api user --jq .login`, fallback `git config user.name`). Never credit the AI.
    2. Update `../Documents/changelogs/contributors/<GitHubHandle>.md` (**automatically create this file** from `../Documents/changelogs/contributors/000_example.md` if it does not exist yet).
    3. Create a full session log at `../Documents/changelogs/agent/YYYY-MM-DD_HHMM_<GitHubHandle>_<slug>.md` following `../Documents/changelogs/agent/000_example.md`, including all required sections: Metadata (`Timestamp (Europe/Vienna)`, `Contributor`, `Agent / Tool & Model`, `Repository & Branch`, `Commits`, `Contributor Log`), `Summary & Goal`, verbatim `User Prompts`, `Agent Response & Key Decisions`, `Files Changed`, `Sources & References`, `Verification & Checks`, and `Open Issues & Follow-ups`.
    4. When committing, record the changelog update as its own separate commit in `../Documents` (`docs(changelog): log <short-topic>`).
  - **Fallback if `../Documents` is unreachable:** Never create fallback changelog files in `Gurke-Deploy`; print the ready-to-save entries in your reply and tell the user the exact target paths in `Documents/changelogs/`.

## Definition of Done

1. Relevant tests pass (`unittest` / `pytest`); explicitly state if GUI tests were skipped.
2. `ruff check` and `ruff format --check` pass on all new and modified Python files (state if Ruff is unavailable).
3. New or modified public classes and functions include type hints and Google-style docstrings (excluding `__init__`).
4. Central changelogs in `../Documents/changelogs/` are updated once per completed task, unless the user explicitly opted out.

## Boundaries

- **Always:** Use fictional personnel data only; keep SQLite databases disposable; keep `README.baseline.txt` unmodified as historical reference.
- **Ask first:** Changing expected values in `tests/referenzfaelle_2026.json`, altering the SQLite schema, adding new dependencies, or pushing to `main`.
- **Never:** Commit real personnel records, credentials, `.env` files, or generated `.db` files; create changelog or style-guide duplicates inside `Gurke-Deploy`.
