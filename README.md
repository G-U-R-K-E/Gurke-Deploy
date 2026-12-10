# Gurke-Deploy

[![Python 3.11 | 3.12](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![CustomTkinter 5.2.2](https://img.shields.io/badge/UI-CustomTkinter%205.2.2-1F2937?style=flat-square)](https://github.com/TomSchimansky/CustomTkinter)
[![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Ruff](https://img.shields.io/badge/Code%20Style-Ruff-261230?style=flat-square&logo=ruff&logoColor=white)](https://docs.astral.sh/ruff/)

Local Python desktop baseline for the G.U.R.K.E Austrian payroll project. It stores fictional employee records in SQLite and calculates monthly payroll previews for all seven approved Vienna 2026 reference cases.

**Current scope:** Desktop prototype only. Payroll previews are not persisted yet. The planned FastAPI backend, React/TypeScript frontend, historical persistence, and English/German localization are under development and not part of this baseline.

## Quick Start

Requires **Python 3.11 or 3.12** with Tk/Tcl (`tkinter`). Run from the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe seed_demo.py --db demo_2026.db
.\.venv\Scripts\python.exe main.py --db demo_2026.db
```

`seed_demo.py` generates a fresh SQLite database with seven fictional employees matching the Vienna 2026 reference cases (IDs 1 to 7). It refuses to overwrite existing files; pass a different filename with `--db` if needed.

## Running Tests & Linting

Run the test suite:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

GUI tests require `customtkinter` and an active desktop session. If they are skipped, treat the test run as partial.

Lint and check formatting on new or modified files with [Ruff](https://docs.astral.sh/ruff/) (configured in [`pyproject.toml`](pyproject.toml)):

```powershell
.\.venv\Scripts\python.exe -m pip install ruff
.\.venv\Scripts\ruff.exe check <modified_files>
.\.venv\Scripts\ruff.exe format --check <modified_files>
```

Existing baseline modules in `modules/` are updated to match Ruff rules as they get refactored.

## Project Layout

| Path | Description |
| --- | --- |
| `main.py` | Desktop entry point (supports `--db <path>`) |
| `seed_demo.py` | Creates a local demo database with the 7 reference cases |
| `modules/Abrechnung.py` | Payroll calculation and `Decimal` (`ROUND_HALF_UP`) rounding |
| `modules/person.py`, `modules/employee.py` | Person and employee master data models |
| `modules/dbms.py` | SQLite access layer |
| `modules/gui.py` | CustomTkinter desktop interface |
| `tests/` | Unit, database, GUI tests, and `referenzfaelle_2026.json` |
| `pyproject.toml` | Project metadata and Ruff configuration |
| `README.baseline.txt` | Original German teaching baseline notes (unmodified legacy reference) |

## Documentation & Standards

Guidelines, reference PDFs, and central changelogs live in [G-U-R-K-E/Documents](https://github.com/G-U-R-K-E/Documents):

- Project Briefs (read both; prefer `Verbesserte_Angabe.pdf` on any differences): [`Verbesserte_Angabe.pdf`](https://github.com/G-U-R-K-E/Documents/blob/main/Input/Verbesserte_Angabe.pdf) (primary) and [`LV_Projektbeschreibung_2026_2027.pdf`](https://github.com/G-U-R-K-E/Documents/blob/main/Input/LV_Projektbeschreibung_2026_2027.pdf) (original)
- [Coding Standards](https://github.com/G-U-R-K-E/Documents/blob/main/guidelines/coding-standards.md)
- [Git & Commit Workflow](https://github.com/G-U-R-K-E/Documents/blob/main/guidelines/git-and-commits.md)
- [Changelog Policy](https://github.com/G-U-R-K-E/Documents/blob/main/guidelines/changelog-policy.md)
- [Central Changelogs](https://github.com/G-U-R-K-E/Documents/tree/main/changelogs)
