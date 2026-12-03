Lohnverrechnung - Desktop-Ausgangsprojekt Wien 2026
Stand: 01.12.2026

Diese lokale Desktop-Anwendung ist die Ausgangsbasis für das Schulprojekt.
Die React-Oberfläche, REST-API, objektorientierte Zielarchitektur, historisierte
Datenhaltung, Rollen und PDF-Ausgaben sind Aufgaben des Entwicklungsteams.
Die Abrechnungsmaske erzeugt eine Vorschau und speichert keine Abrechnung.

START (PowerShell; im Repository-Verzeichnis)

Voraussetzung: Python 3.11 oder 3.12 mit Tk/Tcl (tkinter).
Unter Linux wird gegebenenfalls das Betriebssystempaket python3-tk benötigt.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe seed_demo.py
    .\.venv\Scripts\python.exe main.py --db demo_2026.db

Die Demo enthält sieben fiktive Mitarbeiter:innen passend zu den sieben
Folienbeispielen. Zusatzdaten werden NICHT automatisch vorausgesetzt:
Sie stehen in tests/referenzfaelle_2026.json und sind im Abrechnungstab
einzugeben. Beispiel 1: ID 1 auswählen, Monat 6, Pendlerpauschale 58 EUR,
Pendlereuro 12 EUR. Erwartete Auszahlung: 1.928,97 EUR.

seed_demo.py legt nur neue Dateien an. Existiert demo_2026.db bereits,
einen neuen Dateinamen mit --db angeben. Vorhandene Daten werden nicht ersetzt.
main.py ohne --db verwendet die mitgelieferte stammdatenverwaltung.db neben
main.py, unabhängig vom aktuellen Arbeitsverzeichnis. Für eigene Versuche
die separate Demo verwenden. Ein expliziter --db-Pfad ist relativ zum
Arbeitsverzeichnis oder absolut möglich.

TESTS (im Repository-Verzeichnis)

    .\.venv\Scripts\python.exe -m unittest discover -s tests -v

21 Tests: sieben Folienbeispiele innerhalb eines parametrisierten Tests,
zusätzliche Grenz-/Fehlerfälle, DB-CRUD und sechs GUI-Integrationstests.
Berechnungs- und DB-Tests brauchen nur die Python-Standardbibliothek.
Ohne customtkinter wird die GUI-Testgruppe übersprungen; das ist keine
vollständige Prüfung. Mit installierten requirements muss sie mitlaufen.
GUI-Tests benötigen eine nutzbare Desktop-/Tk-Umgebung.
Getestet wurde mit Python 3.12 und CustomTkinter 5.2.2 unter Windows.
Die visuelle Abnahme von Layout und DPI-Skalierung steht noch aus.

BEDIENUNG

- Personalstammblatt/Mitarbeiterdaten: Erstellen, Ändern und Löschen.
  Datumsformat TT.MM.JJJJ; IDs positiv und eindeutig. Personen vor ihren
  Mitarbeiterdatensätzen anlegen. Verknüpfte Personen können nicht gelöscht
  werden. Historisierung und Deaktivierung fehlen noch.
- Lohnverrechnung: genau eine:n Mitarbeiter:in auswählen. Das laufende
  Bruttogehalt kommt aus dem Mitarbeiterdatensatz. Zusatzwerte gelten für
  die gerade ausgewählte Person; bei einem Personenwechsel selbst prüfen.
- Zahlen: Dezimalpunkt oder Dezimalkomma, ohne Tausendertrennzeichen.
- Wochenstunden sind KEIN EUR-Stundensatz. Der übernommene Parametername
  stundensatz bezeichnet weiterhin die Wochenstunden.
- KV-Teiler für Überstunden separat erfassen (Lehrbeispiele: 143).
- Pendlerpauschale, Pendlereuro und Freibetrag sind MONATSBETRÄGE in EUR.
- Sachbezug ist ein bereits bewerteter EUR-Betrag, nicht der Pkw-Kaufpreis.
- AVAB/AEAB: Anzahl der Kinder mit bestätigtem Anspruch, nicht automatisch
  sämtliche Kinder. Familienbonus zusätzlich nach Alter und Anteil erfassen
  und Anspruch bestätigen; keine automatische Anspruchsprüfung.
- Sonderzahlungen: aktuelles Brutto, aktuelles Jahressechstel und bisherige
  Brutto-SZ des Jahres. Bei Vorbezügen ist außerdem die bereits im J/6
  begünstigte LSt-BMG NACH SV, VOR dem 620-EUR-Freibetrag erforderlich.
  Beispiel 7: 8.750 EUR bisherige Brutto-SZ, 7.256,37 EUR bisherige SZ-LSt-BMG,
  9.500 EUR Jahressechstel und aktuell 4.750 EUR Weihnachtsgeld.
- 100%-Stunden sind hier ausschließlich nachgewiesene Sonntagsüberstunden.
  Ein beliebiger 100%-Zuschlag begründet keine Steuerfreiheit.
- E-Card-Pflicht wird ausdrücklich angehakt und nur im November zugelassen.
- BV-Pflicht und Wiener DGA-Befreiung sind fachlich vorzugeben. Im ersten
  Beschäftigungsmonat ist die BV-Pflicht gesondert zu prüfen.

BERECHNUNGSUMFANG UND LEHRANNAHMEN

Nur Wien 2026, vollversicherte Arbeiter:innen/Angestellte und ganze Monate.
Andere Jahre und Grundlagen bis einschließlich 551,10 EUR werden abgelehnt.
Alle sieben Beispiele aus Lohnverrechnung_Wien_2026.pdf sind als verbindliche
Referenzfälle umgesetzt. Die gemeinsame händische Rechnung der Beispiele
1 und 6 schränkt diesen Umfang nicht ein. Historisierung innerhalb 2026 ist
Teil des Pflichtkerns. Weitere tatsächliche Abrechnungsjahre wie 2025 sind
eine Erweiterung mit passenden Jahresparametern, Regeln, Quellen und Tests.

Geldrechnung: Decimal, kaufmännisches Runden auf Cent (ROUND_HALF_UP).
Stundengrundlohn zuerst runden, danach Grundlohn- und Zuschlagssummen;
SV-Beträge, Bemessungsgrundlagen und Abgaben ebenfalls auf Cent.
Beim Sachbezugsfall werden Haupt- und Nebenbeiträge getrennt gerundet.
Mehrstundengrundlohn: Brutto / (4,33 * Wochenstunden); KV-Abweichungen sind
vor Verwendung fachlich festzulegen. Ergebnisse enthalten keine ANSI-Farben.

Sonderzahlungen: verbleibende jährliche SV-Höchstgrundlage, offenes J/6,
620-EUR-Freibetrag und progressive Stufen. Die SV der aktuellen SZ wird
proportional auf J/6 und Überhang verteilt; Restcent verbleibt beim Tarifteil.
Kein Kontrollsechstel, keine rückwirkende Aufrollung, keine unterjährige
Neuberechnung früherer Steuerabzüge bei wechselnden Freigrenzen.
Diese Abläufe sind außerhalb der vorliegenden Referenzprüfung.

Diäten/Kostenersätze werden als bereits geprüfte abgabenfreie Beträge
übergeben. Die Vorlage entscheidet nicht über deren rechtliche Zulässigkeit.
Pkw-Bewertung, andere Sachbezugskategorien und Reisekostenregeln sind nicht
vollständig modelliert. Die übernommene 20%-Regel ist im Folienfall geprüft.

DG: SV-Höchstgrundlagen getrennt für laufenden Bezug und SZ; BV, DB, DZ und
Kommunalsteuer mit eigener ungekappter Grundlage. Betriebliche Freibeträge
bei niedriger GESAMTER Lohnsumme und besondere Befreiungen sind nicht
abgebildet. Der DG-Aufwand enthält Geldbezüge, Kostenersätze und DG-Abgaben,
jedoch keine Kostenbewertung des bereitgestellten Sachbezugs.

Wiener DGA: leer gelassene Wochenzahl übernimmt die alte Montagszählung als
explizite Lehrannahme für ein durchgehend bestehendes Dienstverhältnis.
Sie ist keine allgemeine Berechnung angefangener Beschäftigungswochen.
Ein-/Austritte und Monatswechsel benötigen ein festgelegtes Zuordnungsschema
oder eine fachlich bestätigte Wochenanzahl. Höchstens 10 Wochenstunden
sind automatisch befreit; weitere Befreiungen sind ausdrücklich anzukreuzen.

Offene fachliche Modellierung umfasst außerdem Teilmonate, Lehrlinge,
Mehrfachbeschäftigung, verschiedene Regionen/Jahre und weitere Sonderfälle.
Der bereitgestellte Code ist keine vollständige Abnahme-Spezifikation.

TECHNISCHE SCHNITTSTELLE

modules.Abrechnung.calc_brutto2netto(...) liefert standardmäßig den Text wie
beim bisherigen Aufruf. Mit als_dict=True liefert die Funktion Ergebnisse
mit Decimal-Werten (u. a. sv, lst, auszahlung, dienstg_sv, bv, dg_gesamt).
Das ist kein fertiger REST-/JSON-Vertrag: Geldformat, Datentypen und
Fehlerantworten sind im Projekt zu vereinbaren. Ungültige Eingaben führen
zu ValueError; es erfolgen keine input()-Aufrufe innerhalb der Berechnung.

SQLite enthält weiterhin nur PERSON und MITARBEITER, ohne historische
Versionen oder Abrechnungsergebnisse. Es wurden keine vorhandenen
Datensätze migriert oder verändert. Fremdschlüssel werden jetzt geprüft.

FACHLICHE QUELLEN

- Mitgelieferte Westermann-Tabelle: 776;r_die_Praxis_2026.pdf, Seite 2 (Wien).
- Mitgelieferte Folien: Lohnverrechnung_Wien_2026.pdf, Beispiele 1-7;
  konkrete Foliennummern und Sollwerte in tests/referenzfaelle_2026.json.
- ÖGK, Sozialversicherungswerte 2026:
  https://www.oegk.at/cdscontent/?contentid=10007.907722&portal=oegkdgportal
- ÖGK, Wohnbauförderungsbeitrag:
  https://www.oegk.at/cdscontent/?contentid=10007.905054&portal=oegkdgportal
- BMF, Gesetzesänderung 2026, Überstundenzuschläge:
  https://www.bmf.gv.at/presse/pressemeldungen/2026/jaenner-2026/was-wird-neu.html
- Stadt Wien, Dienstgeberabgabe:
  https://www.wien.gv.at/amtswege/dienstgeberabgabe

Die ursprüngliche Codeversion und Lehrkräfte-Hinweise liegen außerhalb
dieses Ordners in Lehrkraefte. Für die Schüler:innen-Ausgabe nur den
vorbereiteten Code und die ausdrücklich freigegebenen Unterlagen verteilen.
