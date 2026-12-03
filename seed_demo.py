"""Erzeugt eine neue Demo-DB; vorhandene Dateien werden nie überschrieben."""
import argparse
import json
from pathlib import Path

from modules.dbms import dbms
from modules.person import person
from modules.employee import mitarbeiter


def seed_demo(path):
    path = Path(path).resolve()
    # Exklusives Anlegen verhindert ein versehentliches Überschreiben.
    with path.open('xb'):
        pass
    db = dbms(str(path))
    try:
        person.initialize_db_table(db)
        mitarbeiter.initialize_db_table(db)
        faelle = json.loads(Path(__file__).with_name('tests').joinpath('referenzfaelle_2026.json').read_text(encoding='utf-8'))
        for fall in faelle:
            i = fall['id']
            p = person(vorname=f'Fall {i}', nachname='Muster', geburtsdatum='01.01.1990',
                       id=i, straße='Testgasse', hausnr=i, plz=1200, ort='Wien')
            p.insert(db)
            m = mitarbeiter(vorname=p.name, nachname=p.surname, geburtsdatum=p.birthdate,
                            eintrittsdatum='01.01.2020', gehalt=fall['eingaben']['brutto'], persid=i, ma_id=i)
            m.insert(db)
    finally:
        db.conn.close()
    return path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=Path(__file__).with_name('demo_2026.db'))
    args = parser.parse_args()
    try:
        print(f'Demo-Datenbank angelegt: {seed_demo(args.db)}')
        print('IDs 1-7 entsprechen den Folienbeispielen; Zusatzwerte stehen in tests/referenzfaelle_2026.json.')
    except FileExistsError:
        parser.exit(1, 'Datei existiert bereits. Bitte einen neuen --db-Pfad wählen.\n')
