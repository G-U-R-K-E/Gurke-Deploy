"""GUI-Integration mit fiktiver In-Memory-DB; benötigt Tk und requirements.txt."""
import contextlib
import io
import unittest
from unittest.mock import patch

try:
    from modules.gui import MyGUI
except ImportError as exc:
    raise unittest.SkipTest(f'GUI-Abhängigkeit fehlt: {exc}')

from modules.dbms import dbms
from modules.person import person
from modules.employee import mitarbeiter


class GuiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = contextlib.redirect_stdout(io.StringIO())
        cls.output.__enter__()
        cls.db = dbms(':memory:')
        person.initialize_db_table(cls.db)
        mitarbeiter.initialize_db_table(cls.db)
        p = person('Ada', 'Muster', '01.01.1990', id=1)
        p.insert(cls.db)
        m = mitarbeiter('Ada', 'Muster', '01.01.1990', gehalt=2500, persid=1, ma_id=1)
        m.insert(cls.db)
        try:
            cls.app = MyGUI(cls.db)
            cls.app.withdraw()
            cls.app.update_idletasks()
        except Exception:
            cls.db.conn.close()
            cls.output.__exit__(None, None, None)
            raise

    @classmethod
    def tearDownClass(cls):
        cls.app.destroy()
        cls.db.conn.close()
        cls.output.__exit__(None, None, None)

    def setUp(self):
        self.app.reload_trees()
        for key, value in dict(monat='6', pendlerpauschale='58', pendlereuro='12').items():
            field = self.app.lv_fields[key]
            field.delete(0, 'end')
            field.insert(0, value)

    def ausgabe(self):
        return self.app.lv_textbox.get('0.0', 'end')

    def auswaehlen(self):
        tree = self.app.tree['Lohnverrechnung']
        tree.selection_set(tree.get_children()[0])

    def test_keine_auswahl_ist_sichtbar(self):
        self.app.starte_abrechnung()
        self.assertIn('genau eine:n', self.ausgabe())
        vorher = self.ausgabe()
        self.app.lv_textbox.insert('end', 'unerlaubte Änderung')
        self.assertEqual(self.ausgabe(), vorher)

    def test_wiederholte_abrechnung_erhaelt_mitarbeiterliste(self):
        self.auswaehlen()
        for _ in range(2):
            self.app.starte_abrechnung()
            self.assertIn('1928.97', self.ausgabe())
        self.assertIsInstance(self.app.ma_obj, list)
        self.assertEqual(len(self.app.ma_obj), 1)
        self.assertIn('Muster Ada', self.ausgabe())

    def test_fehler_entfernt_altes_ergebnis(self):
        self.auswaehlen()
        self.app.starte_abrechnung()
        self.app.lv_fields['monat'].delete(0, 'end')
        self.app.lv_fields['monat'].insert(0, '13')
        self.app.starte_abrechnung()
        self.assertIn('Eingabe prüfen', self.ausgabe())
        self.assertNotIn('1928.97', self.ausgabe())
        vorher = self.ausgabe()
        self.app.lv_textbox.insert('end', 'unerlaubte Änderung')
        self.assertEqual(self.ausgabe(), vorher)

    def test_neu_anlegen_ohne_tabellenauswahl(self):
        self.app.show_entry_fields(self.app.tabs, 'create', 'Personalstammblatt')
        self.assertEqual(len(self.app.entry_fields), 9)
        self.app.hide_entry_fields()

    def test_aktualisierung_erscheint_auch_im_abrechnungstab(self):
        self.db.execute_command('UPDATE MITARBEITER SET EMPL_BRUTTOGEHALT = 3000 WHERE EMPL_ID = 1')
        try:
            self.app.reload_trees()
            self.assertEqual(self.app.ma_obj[0].salary, 3000)
            tree = self.app.tree['Lohnverrechnung']
            self.assertEqual(float(tree.item(tree.get_children()[0], 'values')[3]), 3000)
            self.assertIn('neu berechnen', self.ausgabe())
        finally:
            self.db.execute_command('UPDATE MITARBEITER SET EMPL_BRUTTOGEHALT = 2500 WHERE EMPL_ID = 1')

    def test_fk_fehler_erscheint_im_dialog(self):
        tree = self.app.tree['Personalstammblatt']
        tree.selection_set(tree.get_children()[0])
        with patch('modules.gui.messagebox.showerror') as dialog:
            self.app.delete_entry('Personalstammblatt')
        dialog.assert_called_once()
        self.assertEqual(len(person.select_all(self.db)), 1)


if __name__ == '__main__':
    unittest.main()
