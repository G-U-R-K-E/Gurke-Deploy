import contextlib
import io
import sqlite3
import tempfile
from pathlib import Path
import unittest

from modules.dbms import dbms
from modules.person import person
from modules.employee import mitarbeiter
from seed_demo import seed_demo


class StammdatenTests(unittest.TestCase):
    def setUp(self):
        self.output = contextlib.redirect_stdout(io.StringIO())
        self.output.__enter__()
        self.db = dbms(':memory:')
        person.initialize_db_table(self.db)
        mitarbeiter.initialize_db_table(self.db)

    def tearDown(self):
        self.db.conn.close()
        self.output.__exit__(None, None, None)

    def test_leere_datenbank(self):
        self.assertEqual(person.select_all(self.db), [])
        self.assertEqual(mitarbeiter.select_all(self.db), [])

    def test_person_crud_vertauscht_keine_namen(self):
        p = person('Ada', 'Muster', '01.01.1990', id=1)
        p.insert(self.db)
        geladen = person.select_specific(self.db, 1)[0]
        self.assertEqual(geladen.value()[1:3], ('Muster', 'Ada'))
        p.update(self.db, (1, 'Neu', 'Ada', '01.01.1990', 'Testgasse', 1, '', 1200, 'Wien'))
        self.assertEqual(person.select_specific(self.db, 1)[0].surname, 'Neu')
        p.delete(self.db)
        self.assertEqual(person.select_all(self.db), [])

    def test_mitarbeiter_aktualisieren_und_fk_schuetzen(self):
        p = person('Ada', 'Muster', '01.01.1990', id=1)
        p.insert(self.db)
        m = mitarbeiter('Ada', 'Muster', '01.01.1990', gehalt='2500,00', persid=1, ma_id=1)
        m.insert(self.db)
        m.update(self.db, (1, 1, '01.01.2020', '3750'))
        self.assertEqual(mitarbeiter.select_specific(self.db, 1)[0].salary, 3750)
        with self.assertRaises(sqlite3.IntegrityError):
            p.delete(self.db)
        self.assertEqual(len(person.select_all(self.db)), 1)
        m.delete(self.db)
        p.delete(self.db)
        self.assertEqual(mitarbeiter.select_all(self.db), [])

    def test_demo_ist_reproduzierbar_und_ueberschreibt_nicht(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'demo.db'
            seed_demo(target)
            before = target.read_bytes()
            with self.assertRaises(FileExistsError):
                seed_demo(target)
            self.assertEqual(target.read_bytes(), before)
            c = sqlite3.connect(target)
            try:
                self.assertEqual(c.execute('SELECT COUNT(*) FROM MITARBEITER').fetchone()[0], 7)
                self.assertEqual(c.execute('PRAGMA foreign_key_check').fetchall(), [])
            finally:
                c.close()


if __name__ == '__main__':
    unittest.main()
