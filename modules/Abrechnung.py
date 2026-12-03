"""Brutto-Netto-Rechner: Unterrichtsvorlage Wien 2026.

Ganze Monate, vollversicherte Angestellte/Arbeiter:innen, freigegebene Beispiele.
Kein Ersatz für eine vollständige Personalverrechnung. Annahmen: README.txt.
"""

import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


SV_DG_PROZENT = Decimal('0.2038')
SV_DG_IE_PROZENT = Decimal('0.001')
SV_DG_WB_PROZENT = Decimal('0.0075')
SV_DN_GRENZE_0 = Decimal('2225')
SV_DN_GRENZE_1 = Decimal('2427')
SV_DN_GRENZE_2 = Decimal('2630')
SV_DN_PROZENT_0 = Decimal('0.1412')
SV_DN_PROZENT_1 = Decimal('0.1512')
SV_DN_PROZENT_2 = Decimal('0.1612')
SV_DN_PROZENT_3 = Decimal('0.1707')
SV_DN_AK_PROZENT = Decimal('0.005')
SV_DN_WB_PROZENT = Decimal('0.0075')
SV_DN_MBV_PROZENT = Decimal('0.0153')
SV_HBGL = Decimal('6930')
LST_68_1 = Decimal('400')
LST_68_2_STUNDEN = Decimal('15')
LST_68_2_WERT = Decimal('170')
DGA_WIEN = Decimal('2')
KOMM_ST_PROZENT = Decimal('0.03')
DB_PROZENT = Decimal('0.037')
DBZ_PROZENT = Decimal('0.0036')
LST_SZ_FREI = Decimal('620')
LST_AVAB_1K = Decimal('51')
LST_AVAB_2K = Decimal('69')
LST_AVAB_3KUND = Decimal('22.75')
FABO_U18G = Decimal('166.68')
FABO_U18H = Decimal('83.34')
FABO_UE18G = Decimal('58.34')
FABO_UE18H = Decimal('29.17')
OEGB_PROZENT = Decimal('0.01')
OEGB_GRENZWERT = Decimal('42.30')


def zahl(wert):
    """Punkt oder Dezimalkomma; Tausendertrennzeichen sind nicht erlaubt."""
    try:
        ergebnis = Decimal(str(wert).strip().replace(',', '.'))
    except (InvalidOperation, ValueError):
        raise ValueError(f'Ungültige Zahl: {wert!r}') from None
    if not ergebnis.is_finite():
        raise ValueError('Zahlen müssen endlich sein.')
    return ergebnis


def cent(wert):
    return zahl(wert).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def count_mondays_in_month(year, month):
    count = 0
    for day in range(1, 32):
        try:
            if datetime.date(year, month, day).weekday() == 0:
                count += 1
        except ValueError:
            break
    return count


def calc_brutto2netto(monat: int, jahr: int, stundensatz: float, brutto: float,
                     mehrstunden0=0, mehrstunden25=0, mehrstunden50=0,
                     überstunden50=0, überstunden100=0, sonderzahlungen=0,
                     sachbezug=0, diäten=0, reisekosten=0,
                     freibetragsbescheid=0, pendlerpauschale=0, pendlereuro=0,
                     anzahl_Kinder_AVAB=0, anspruch_fabo=False,
                     gewerkschaftmitglied=False, jahressechstel=0, *,
                     bisherige_sonderzahlungen=0, bisherige_sz_lst_bmg=None,
                     kinder_u18_ganz=0, kinder_u18_halb=0,
                     kinder_ue18_ganz=0, kinder_ue18_halb=0,
                     kv_teiler=143, ecard=False, bv_pflichtig=True,
                     dga_befreit=False, dga_wochen=None,
                     sonntagsstunden_bestaetigt=False, als_dict=False):
    """Rechnet ohne Terminaleingaben; bisherige Aufrufe liefern weiterhin Text.

    stundensatz = Wochenstunden (übernommener Name), kv_teiler = Monatsdivisor
    für Überstunden. Mehrstunden: Monatsgehalt / (4,33 * Wochenstunden).
    Alle Geldwerte in EUR, Pendlereuro und Freibeträge als Monatswerte.
    bisherige_sonderzahlungen: Brutto-SZ des Jahres vor diesem Monat.
    bisherige_sz_lst_bmg: davon bereits im J/6 begünstigte Grundlage NACH SV,
    VOR dem jährlichen 620-EUR-Freibetrag; bei Vorbezügen explizit erforderlich.
    ecard: im November bestehende Zahlungspflicht ausdrücklich bestätigen.
    dga_wochen: bestätigte Wochenanzahl; sonst Montagszählung als Lehrannahme
    für ein bereits vor Monatsbeginn bestehendes durchgehendes Dienstverhältnis.
    als_dict: Decimal-Ergebnisse statt formatiertem Text (noch kein JSON-Vertrag).
    """
    if type(jahr) is not int or jahr != 2026:
        raise ValueError('Die Vorlage enthält ausschließlich Parameter für Wien 2026.')
    if type(monat) is not int or not 1 <= monat <= 12:
        raise ValueError('Monat muss eine ganze Zahl zwischen 1 und 12 sein.')
    stundensatz, kv_teiler = zahl(stundensatz), zahl(kv_teiler)
    if stundensatz <= 0 or kv_teiler <= 0:
        raise ValueError('Wochenstunden und KV-Teiler müssen positiv sein.')
    if ecard and monat != 11:
        raise ValueError('Der E-Card-Abzug ist hier nur im November vorgesehen.')
    if dga_wochen is not None and (type(dga_wochen) is not int or not 0 <= dga_wochen <= 6):
        raise ValueError('DGA-Wochen müssen ganzzahlig zwischen 0 und 6 liegen.')
    kinder = [anzahl_Kinder_AVAB, kinder_u18_ganz, kinder_u18_halb,
              kinder_ue18_ganz, kinder_ue18_halb]
    if any(type(n) is not int or n < 0 for n in kinder):
        raise ValueError('Kinderzahlen müssen nichtnegative ganze Zahlen sein.')
    if not anspruch_fabo and any(kinder[1:]):
        raise ValueError('Kinder für Familienbonus angegeben: Anspruch bestätigen.')

    # Eingabewerte in der übernommenen Reihenfolge übernehmen.
    werte = [brutto, mehrstunden0, mehrstunden25, mehrstunden50, überstunden50,
             überstunden100, sonderzahlungen, sachbezug, diäten, reisekosten,
             freibetragsbescheid, pendlerpauschale, pendlereuro, jahressechstel,
             bisherige_sonderzahlungen]
    werte = [zahl(wert) for wert in werte]
    if any(wert < 0 for wert in werte):
        raise ValueError('Beträge und Stunden dürfen nicht negativ sein.')
    (brutto, mehrstunden0, mehrstunden25, mehrstunden50, überstunden50,
     überstunden100, sonderzahlungen, sachbezug, diäten, reisekosten,
     freibetragsbescheid, pendlerpauschale, pendlereuro, jahressechstel,
     bisherige_sonderzahlungen) = werte
    if überstunden100 and not sonntagsstunden_bestaetigt:
        raise ValueError('100%-Stunden sind hier nur als bestätigte Sonntagsüberstunden abgebildet.')
    if sonderzahlungen and jahressechstel <= 0:
        raise ValueError('Für Sonderzahlungen muss das Jahressechstel angegeben werden.')
    if bisherige_sz_lst_bmg is None:
        if bisherige_sonderzahlungen:
            raise ValueError('Bei früheren Sonderzahlungen ist deren begünstigte LSt-Grundlage anzugeben.')
        bisherige_sz_lst_bmg = Decimal('0')
    else:
        bisherige_sz_lst_bmg = zahl(bisherige_sz_lst_bmg)
        if not 0 <= bisherige_sz_lst_bmg <= bisherige_sonderzahlungen:
            raise ValueError('Bisherige begünstigte LSt-Grundlage passt nicht zu den Brutto-Sonderzahlungen.')

    teiler1 = cent(brutto / (Decimal('4.33') * stundensatz))
    teiler2 = cent(brutto / kv_teiler)
    brlohn = cent(brutto + cent(mehrstunden0 * teiler1)
                  + cent(mehrstunden25 * teiler1 * Decimal('1.25'))
                  + cent(mehrstunden50 * teiler1 * Decimal('1.5')))
    ü50grund = cent(überstunden50 * teiler2)
    ü50zuschl = cent(überstunden50 * teiler2 * Decimal('0.5'))
    ü100grund = cent(überstunden100 * teiler2)
    ü100zuschl = cent(überstunden100 * teiler2)
    brlohn = cent(brlohn + ü50grund + ü50zuschl + ü100grund + ü100zuschl)
    sv_bmg = cent(brlohn + sachbezug)
    if sv_bmg <= Decimal('551.10'):
        raise ValueError('Geringfügige bzw. beitragsfreie Fälle sind in dieser Vorlage nicht freigegeben.')
    sv_basis = min(sv_bmg, SV_HBGL)
    if sv_bmg <= SV_DN_GRENZE_0:
        prsv = SV_DN_PROZENT_0
    elif sv_bmg <= SV_DN_GRENZE_1:
        prsv = SV_DN_PROZENT_1
    elif sv_bmg <= SV_DN_GRENZE_2:
        prsv = SV_DN_PROZENT_2
    else:
        prsv = SV_DN_PROZENT_3
    sv = cent(sv_basis * (prsv + SV_DN_AK_PROZENT + SV_DN_WB_PROZENT))
    dienstg_sv = cent(sv_basis * (SV_DG_PROZENT + SV_DG_IE_PROZENT + SV_DG_WB_PROZENT))
    uebernahme = Decimal('0.00')
    if sachbezug:
        pr20 = cent(brlohn * Decimal('0.2'))
        svtemp = cent(sv_basis * prsv)
        if svtemp > pr20:
            uebernahme = svtemp - pr20
            sv = pr20 + cent(sv_basis * (SV_DN_AK_PROZENT + SV_DN_WB_PROZENT))
            dienstg_sv += uebernahme

    # Sonderzahlungen haben eine eigene SV-Höchstgrundlage und keine AK/WF.
    restsonder = max(2 * SV_HBGL - bisherige_sonderzahlungen, Decimal('0'))
    sz_sv_basis = min(sonderzahlungen, restsonder)
    if sonderzahlungen <= SV_DN_GRENZE_0:
        prsvsonder = SV_DN_PROZENT_0
    elif sonderzahlungen <= SV_DN_GRENZE_1:
        prsvsonder = SV_DN_PROZENT_1
    elif sonderzahlungen <= SV_DN_GRENZE_2:
        prsvsonder = SV_DN_PROZENT_2
    else:
        prsvsonder = SV_DN_PROZENT_3
    svsonder = cent(sz_sv_basis * prsvsonder)
    dienstg_svsonder = cent(sz_sv_basis * (SV_DG_PROZENT + SV_DG_IE_PROZENT))
    offenes_sechstel = max(jahressechstel - bisherige_sonderzahlungen, Decimal('0'))
    sz_im_sechstel = min(sonderzahlungen, offenes_sechstel)
    # SV wird proportional zugeteilt; der Rest verbleibt beim Tarifteil.
    sv_im_sechstel = cent(svsonder * sz_im_sechstel / sonderzahlungen) if sonderzahlungen else Decimal('0')
    sz_beguenstigt = cent(sz_im_sechstel - sv_im_sechstel)
    sz_tarif = cent(sonderzahlungen - sz_im_sechstel - (svsonder - sv_im_sechstel))
    rest_beguenstigt = max(Decimal('83333') - bisherige_sz_lst_bmg, Decimal('0'))
    sz_tarif += max(sz_beguenstigt - rest_beguenstigt, Decimal('0'))
    sz_beguenstigt = min(sz_beguenstigt, rest_beguenstigt)
    steuern_sz = []
    for grundlage in (bisherige_sz_lst_bmg, bisherige_sz_lst_bmg + sz_beguenstigt):
        rest = max(grundlage - LST_SZ_FREI, Decimal('0'))
        steuer = min(rest, Decimal('24380')) * Decimal('0.06')
        rest = max(rest - Decimal('24380'), Decimal('0'))
        steuer += min(rest, Decimal('25000')) * Decimal('0.27')
        rest = max(rest - Decimal('25000'), Decimal('0'))
        steuer += min(rest, Decimal('33333')) * Decimal('0.3575')
        steuern_sz.append(cent(steuer))
    lst_sb = steuern_sz[1] - steuern_sz[0]
    # Freigrenze im vereinbarten Lehrumfang ohne Aufrollung früherer Monate.
    if jahressechstel <= Decimal('2615'):
        lst_sb = Decimal('0.00')

    av = Decimal('0')
    if anzahl_Kinder_AVAB == 1:
        av = LST_AVAB_1K
    elif anzahl_Kinder_AVAB >= 2:
        av = LST_AVAB_2K + LST_AVAB_3KUND * (anzahl_Kinder_AVAB - 2)
    FaBoP = Decimal('0')
    if anspruch_fabo:
        if not any(kinder[1:]):
            raise ValueError('Für den Familienbonus sind Alter/Anteil über Kinderzahlen anzugeben.')
        FaBoP = (kinder_u18_ganz * FABO_U18G + kinder_u18_halb * FABO_U18H
                 + kinder_ue18_ganz * FABO_UE18G + kinder_ue18_halb * FABO_UE18H)
    ÖGB_wert = cent(min(brlohn * OEGB_PROZENT, OEGB_GRENZWERT)) if gewerkschaftmitglied else Decimal('0')
    ecard_wert = Decimal('26.85') if ecard else Decimal('0')
    ü50zuschl_st = min(cent(min(überstunden50, LST_68_2_STUNDEN) * teiler2 * Decimal('0.5')), LST_68_2_WERT)
    ü100zuschl_st = min(ü100zuschl, LST_68_1)
    lst_bmg = max(cent(sv_bmg - sv - freibetragsbescheid - pendlerpauschale
                       - ü50zuschl_st - ü100zuschl_st - ÖGB_wert - ecard_wert + sz_tarif), Decimal('0'))
    # Effektiv-Monatstarif: VAB und Werbungskosten sind im Abzug enthalten.
    if lst_bmg <= Decimal('1139.25'):
        lst = Decimal('0')
    elif lst_bmg <= Decimal('1843.67'):
        lst = lst_bmg * Decimal('0.20') - Decimal('269.18')
    elif lst_bmg <= Decimal('3049.17'):
        lst = lst_bmg * Decimal('0.30') - Decimal('453.55')
    elif lst_bmg <= Decimal('5874.75'):
        lst = lst_bmg * Decimal('0.40') - Decimal('758.46')
    elif lst_bmg <= Decimal('8749.25'):
        lst = lst_bmg * Decimal('0.48') - Decimal('1228.44')
    elif lst_bmg <= Decimal('83344.33'):
        lst = lst_bmg * Decimal('0.50') - Decimal('1403.43')
    else:
        lst = lst_bmg * Decimal('0.55') - Decimal('5570.65')
    lst = max(cent(lst - FaBoP - pendlereuro - av), Decimal('0.00'))
    netto = cent(brlohn - sv - lst - ÖGB_wert - ecard_wert)
    sobz = cent(sonderzahlungen - svsonder - lst_sb)
    auszahlung = cent(netto + sobz + diäten + reisekosten)
    lnk_bmg = cent(sv_bmg + sonderzahlungen)
    kommst = cent(lnk_bmg * KOMM_ST_PROZENT)
    db = cent(lnk_bmg * DB_PROZENT)
    dz = cent(lnk_bmg * DBZ_PROZENT)
    BV = cent(lnk_bmg * SV_DN_MBV_PROZENT) if bv_pflichtig else Decimal('0.00')
    wochen = count_mondays_in_month(jahr, monat) if dga_wochen is None else dga_wochen
    dga = Decimal('0.00') if dga_befreit or stundensatz <= 10 else wochen * DGA_WIEN
    dg_gesamt = cent(brlohn + sonderzahlungen + diäten + reisekosten + dienstg_sv
                     + dienstg_svsonder + kommst + db + dz + BV + dga)
    ergebnis = dict(monat=monat, jahr=jahr, geldbrutto=cent(brlohn), sachbezug=cent(sachbezug),
                    sv_bmg=sv_bmg, sv_basis=sv_basis, sv=sv, lst_bmg=lst_bmg, lst=lst,
                    sonderzahlungen=cent(sonderzahlungen), svsonder=svsonder, lst_sb=lst_sb,
                    sz_im_sechstel=cent(sz_im_sechstel), sz_tarif=cent(sz_tarif),
                    netto=netto, sobz=sobz, auszahlung=auszahlung, gewerkschaft=ÖGB_wert,
                    ecard=ecard_wert, steuerfreie_zuschlaege=ü50zuschl_st + ü100zuschl_st,
                    dienstg_sv=dienstg_sv, dienstg_svsonder=dienstg_svsonder,
                    dg_uebernahme=uebernahme, kommst=kommst, db=db, dz=dz, bv=BV,
                    dga=cent(dga), dg_gesamt=dg_gesamt)
    string2print_farblos = (
        f'Lohnverrechnung Wien {monat:02d}/{jahr}\n'
        f'Geldbrutto: {brlohn:.2f} EUR | Sachbezug: {sachbezug:.2f} EUR\n'
        f'SV-Bemessungsgrundlage: {sv_bmg:.2f} EUR | SV laufend: {sv:.2f} EUR\n'
        f'LSt-Bemessungsgrundlage: {lst_bmg:.2f} EUR | Lohnsteuer: {lst:.2f} EUR\n'
        f'Netto laufend nach weiteren Abzügen: {netto:.2f} EUR\n'
        f'Sonderzahlung brutto: {sonderzahlungen:.2f} EUR | netto: {sobz:.2f} EUR\n'
        f'SV Sonderzahlung: {svsonder:.2f} EUR | LSt Sonderzahlung: {lst_sb:.2f} EUR\n'
        f'Gewerkschaft: {ÖGB_wert:.2f} EUR | E-Card: {ecard_wert:.2f} EUR\n'
        f'AUSZAHLUNG inkl. Kostenersatz: {auszahlung:.2f} EUR\n\n'
        f'DG-SV laufend/SZ: {dienstg_sv:.2f} / {dienstg_svsonder:.2f} EUR\n'
        f'Kommunalsteuer: {kommst:.2f} EUR | DB: {db:.2f} EUR | DZ: {dz:.2f} EUR\n'
        f'BV: {BV:.2f} EUR | Wiener DGA: {dga:.2f} EUR\n'
        f'DG-Aufwand ohne Bewertung der Sachleistung: {dg_gesamt:.2f} EUR'
    )
    return ergebnis if als_dict else string2print_farblos


if __name__ == '__main__':
    try:
        print(calc_brutto2netto(monat=int(input('Monat (1-12): ')), jahr=2026,
                               stundensatz=input('Wochenstunden: '), brutto=input('Bruttogehalt: ')))
    except ValueError as exc:
        print(f'Eingabefehler: {exc}')
