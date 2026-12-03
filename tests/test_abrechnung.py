import json
from decimal import Decimal
from pathlib import Path
import unittest
from unittest.mock import patch

from modules.Abrechnung import calc_brutto2netto, cent


class AbrechnungTests(unittest.TestCase):
    def rechnen(self, **eingaben):
        return calc_brutto2netto(**dict(monat=6, jahr=2026, stundensatz='38.5',
                                       brutto='2500', als_dict=True) | eingaben)

    def test_sieben_folienbeispiele(self):
        faelle = json.loads(Path(__file__).with_name('referenzfaelle_2026.json').read_text(encoding='utf-8'))
        with patch('builtins.input', side_effect=AssertionError('Berechnung darf nicht interaktiv sein')):
            for fall in faelle:
                with self.subTest(beispiel=fall['id']):
                    result = self.rechnen(**fall['eingaben'])
                    for feld, soll in fall['soll'].items():
                        self.assertEqual(result[feld], Decimal(soll), f'Beispiel {fall["id"]}: {feld}')

    def test_sv_stufengrenzen_einschliesslich_grenzwert(self):
        for brutto, sv in [('2225', '341.98'), ('2225.01', '364.23'),
                           ('2427', '397.30'), ('2427.01', '421.57'),
                           ('2630', '456.83'), ('2630.01', '481.82')]:
            with self.subTest(brutto=brutto):
                self.assertEqual(self.rechnen(brutto=brutto)['sv'], Decimal(sv))

    def test_sv_deckel_begrenzt_nicht_andere_dg_abgaben(self):
        r = self.rechnen(brutto='10000', dga_wochen=4)
        self.assertEqual(r['sv'], Decimal('1269.58'))
        self.assertEqual(r['dienstg_sv'], Decimal('1471.24'))
        self.assertEqual(r['bv'], Decimal('153.00'))
        self.assertEqual(r['kommst'], Decimal('300.00'))
        self.assertEqual(r['db'], Decimal('370.00'))
        self.assertEqual(r['dz'], Decimal('36.00'))
        self.assertEqual(r['dga'], Decimal('8.00'))

    def test_dg_abgaben_mit_sonderzahlung(self):
        r = self.rechnen(brutto='3750', sonderzahlungen='3750', jahressechstel='7500', dga_wochen=4)
        for key, value in dict(dienstg_sv='796.13', dienstg_svsonder='768.00',
                               bv='114.75', kommst='225.00', db='277.50', dz='27.00',
                               dga='8.00', dg_gesamt='9716.38').items():
            self.assertEqual(r[key], Decimal(value), key)

    def test_sv_sonderzahlung_jahresdeckel_erschoepft(self):
        for alt, sv in [('13800', '10.24'), ('13860', '0.00'), ('15000', '0.00')]:
            with self.subTest(alt=alt):
                r = self.rechnen(sonderzahlungen='3750', jahressechstel='18000',
                                 bisherige_sonderzahlungen=alt, bisherige_sz_lst_bmg='10000')
                self.assertEqual(r['svsonder'], Decimal(sv))
                self.assertGreaterEqual(r['lst_sb'], 0)

    def test_steuer_wird_nie_negativ(self):
        r = self.rechnen(brutto='1000', pendlereuro='100', anzahl_Kinder_AVAB=4,
                         anspruch_fabo=True, kinder_u18_ganz=4)
        self.assertEqual(r['lst'], Decimal('0'))

    def test_gewerkschaft_und_kostenersatz_auch_in_auszahlung(self):
        r = self.rechnen(brutto='5000', gewerkschaftmitglied=True, diäten='30', reisekosten='17')
        self.assertEqual(r['gewerkschaft'], Decimal('42.30'))
        self.assertEqual(r['auszahlung'], Decimal('5000') - r['sv'] - r['lst'] - Decimal('42.30') + Decimal('47'))

    def test_ueberstunden_beguenstigung_beide_grenzen(self):
        self.assertEqual(self.rechnen(brutto='1000', überstunden50=20)['steuerfreie_zuschlaege'], Decimal('52.43'))
        self.assertEqual(self.rechnen(brutto='10000', überstunden50=20)['steuerfreie_zuschlaege'], Decimal('170.00'))

    def test_dga_befreiung_und_bv_erster_monat(self):
        r = self.rechnen(dga_befreit=True, bv_pflichtig=False)
        self.assertEqual(r['dga'], 0)
        self.assertEqual(r['bv'], 0)
        self.assertEqual(self.rechnen(stundensatz=10)['dga'], 0)

    def test_eingabefehler(self):
        for args in [dict(jahr=2027), dict(monat=0), dict(monat=13), dict(stundensatz=0),
                     dict(brutto=-1), dict(brutto='NaN'), dict(brutto='Infinity'),
                     dict(brutto='1.000,00'), dict(brutto=551.10), dict(kv_teiler=0),
                     dict(überstunden100=1), dict(sonderzahlungen=100),
                     dict(bisherige_sonderzahlungen=1000), dict(anspruch_fabo=True),
                     dict(kinder_u18_ganz=1), dict(anzahl_Kinder_AVAB=-1),
                     dict(anzahl_Kinder_AVAB=1.5), dict(ecard=True), dict(dga_wochen=-1)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.rechnen(**args)

    def test_komma_cent_und_textausgabe(self):
        self.assertEqual(cent('640,125'), Decimal('640.13'))
        text = calc_brutto2netto(6, 2026, '38,5', '2500')
        self.assertIn('Wien 06/2026', text)
        self.assertNotIn('\033', text)


if __name__ == '__main__':
    unittest.main()
