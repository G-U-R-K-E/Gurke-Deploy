# Lohnverrechnung — Ausgangsprojekt Wien 2026

Lokale Python-Desktopanwendung als Ausgangsbasis für das Schulprojekt
**Lohnverrechnung 2026/27**. Sie verwaltet Personen und Mitarbeiter:innen in
SQLite und berechnet die freigegebenen Wien-2026-Referenzfälle.

> **Projektstand:** Dieses Repository enthält die Desktop-Vorlage mit
> Tkinter/CustomTkinter. React, REST-API, historische Datenhaltung und
> gespeicherte Abrechnungsergebnisse sind geplante Projektziele und hier noch
> nicht umgesetzt. Die Anwendung ist keine vollständige oder produktive
> Lohnverrechnungssoftware.

## Schnellstart

Benötigt Python 3.11 oder 3.12 mit Tk/Tcl. Die Befehle sind für PowerShell im
Repository-Verzeichnis geschrieben:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe seed_demo.py
.\.venv\Scripts\python.exe main.py --db demo_2026.db
```

`seed_demo.py` erstellt eine neue Datenbank mit sieben fiktiven Fällen. Es
überschreibt keine vorhandene Datei; wähle bei Bedarf mit `--db` einen neuen
Dateinamen. In der Abrechnungsansicht entsprechen die IDs 1–7 den
Referenzbeispielen.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Die Tests decken die sieben Referenzfälle, Grenz- und Fehlerfälle,
Stammdatenzugriffe und die Desktop-Oberfläche ab. Die GUI-Tests benötigen
CustomTkinter sowie eine nutzbare Tk-/Desktop-Umgebung. Ohne GUI-Abhängigkeit
wird diese Testgruppe übersprungen; das ist keine vollständige Prüfung.

## Projektstruktur

- `modules/Abrechnung.py` — Berechnung und Rundung mit `Decimal`.
- `modules/person.py`, `modules/employee.py` — Personen- und Mitarbeiterdaten.
- `modules/dbms.py` — SQLite-Zugriff.
- `modules/gui.py` — Desktop-Oberfläche.
- `tests/referenzfaelle_2026.json` — Testeingaben und Sollwerte für alle
  sieben Wien-2026-Fälle.
- `seed_demo.py` — reproduzierbares Anlegen einer lokalen Demo-Datenbank.
- `README.txt` — ausführliche fachliche Annahmen, Grenzen und Bedienhinweise.

## Fachlicher Umfang

Die Vorlage konzentriert sich auf vollversicherte Arbeiter:innen und
Angestellte in Wien für 2026 und ganze Abrechnungsmonate. Sie enthält
laufende Bezüge, Sonderzahlungen und die in den sieben Referenzfällen
beschriebenen Regeln. Vereinfachungen und nicht abgebildete Sonderfälle sind
in [`README.txt`](README.txt) dokumentiert.

Die Projektbeschreibung und Fachunterlagen liegen im
[Documents-Repository](https://github.com/G-U-R-K-E/Documents). Ergebnisse
aus den Referenzfällen sind Unterrichts- und Testwerte, keine individuelle
Lohn- oder Rechtsberatung.
