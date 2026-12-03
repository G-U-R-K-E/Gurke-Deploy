import customtkinter as ctk
from tkinter import ttk, messagebox
from typing import List
import traceback
import ctypes
import copy
import datetime as dt

try:
    import person
    import dbms
    import employee
    import Abrechnung
except ImportError:
    from . import person
    from . import dbms
    from . import employee
    from . import Abrechnung

class MyGUI(ctk.CTk):
    def __init__(self, db_ms : dbms.dbms):
        super().__init__()

        self.title("Lohnverrechnung - Desktop-Vorlage Wien 2026")
        self.geometry("1280x820")
        self.minsize(1050, 650)
        self.db_ms = db_ms

        # Hauptcontainer mit zwei Spalten (Tabelle & Eingabe)
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(expand=True, fill="both", padx=10, pady=10)

        self.main_frame.grid_columnconfigure(0, weight=5)  # Tabelle (größer am Anfang)
        self.main_frame.grid_columnconfigure(1, weight=0)  # Eingabe-Feld (ausgeblendet)
        self.main_frame.grid_rowconfigure(0, weight=1)

        # Frame für Tabelle (links)
        self.table_frame = ctk.CTkFrame(self.main_frame)
        self.table_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        # Frame für Eingabe (rechts) → standardmäßig ausgeblendet
        self.entry_frame = ctk.CTkFrame(self.main_frame)
        self.entry_frame.grid(row=0, column=1, sticky="nse", padx=20, pady=10)
        self.entry_frame.grid_remove()  # Anfangs versteckt

        # Create a tab view
        self.tab_view = ctk.CTkTabview(self.table_frame)
        self.tab_view.pack(expand=True, fill="both")

        # Eingabefeld-Speicherung
        self.entry_fields = {}

        self.last_tab = self.tab_view.get()
        self.check_tab_change()

        # Tabs erstellen
        self.create_tabs()

    def create_tabs(self):
        """Erstellt die Tabs mit Tabellen und CRUD-Buttons"""
        self.tabs = {
            "Personalstammblatt": [row[2] for row in person.person.table_row_names],
            "Mitarbeiterdaten": [row[2] for row in employee.mitarbeiter.table_row_names[:-1]]
            ,"Lohnverrechnung": [row[2] for row in employee.mitarbeiter.table_row_names[:-1]]
        }

        tabs_and_tables = {"Personalstammblatt": person.person.table_name,
                           "Mitarbeiterdaten": employee.mitarbeiter.table_name,
                           "Lohnverrechnung": "ABRECHNUNG"}
        
        self.pers_obj = person.person.select_all(db_ms=self.db_ms)
        self.ma_obj = employee.mitarbeiter.select_all(dbms=self.db_ms)
        
        self.table_container = {}
        self.tree = {}
        dpi_scaling = self.get_dpi_scaling()
        for tab_name, columns in self.tabs.items():
            tab = self.tab_view.add(tab_name)

            
            # Frame für die Tabelle mit Scrollbar

            if tab_name == "Personalstammblatt" or tab_name == "Mitarbeiterdaten":
                self.table_container[tab_name] = ctk.CTkFrame(tab)
                self.table_container[tab_name].pack(expand=True, fill="both", padx=10, pady=10)

                # Scrollbars hinzufügen
                tree_scroll_y = ctk.CTkScrollbar(self.table_container[tab_name], orientation="vertical")
                tree_scroll_y.pack(side="right", fill="y")

                tree_scroll_x = ctk.CTkScrollbar(self.table_container[tab_name], orientation="horizontal")
                tree_scroll_x.pack(side="bottom", fill="x")

                # Treeview (Tabelle) mit Scrollbars
                self.tree[copy.deepcopy(tab_name)] = ttk.Treeview(self.table_container[tab_name], columns=columns, show="headings", yscrollcommand=tree_scroll_y.set, xscrollcommand=tree_scroll_x.set)
                self.tree[tab_name].pack(expand=True, fill="both")

                # Scrollbars mit Tabelle verbinden
                tree_scroll_y.configure(command=self.tree[tab_name].yview)
                tree_scroll_x.configure(command=self.tree[tab_name].xview)

                # Initialize a list to hold maximum lengths for each column
                max_lengths = [0] * len(columns)

                # Set column headings and initial width
                for i, col in enumerate(columns):
                    self.tree[tab_name].heading(col, text=col)
                    self.tree[tab_name].column(col, width=0)  # Set initial width to 0
                
                dpi_scaling = self.get_dpi_scaling()
                style = ttk.Style()
                style.configure("Treeview", rowheight=int(25 * dpi_scaling))  # Setze die Zeilenhöhe dynamisch
                
                # Load data and determine maximum lengths
                item_list = self.pers_obj if tab_name == "Personalstammblatt" else self.ma_obj
                
                for row in item_list:
                    values = row.value()
                    self.tree[tab_name].insert("", "end", values=values)

                    # Update maximum lengths
                    for i, value in enumerate(values):
                        max_lengths[i] = max(max_lengths[i], len(str(value)), 8) 

                # Set column widths based on maximum lengths
                for i, col in enumerate(columns):
                    self.tree[tab_name].column(col, width=int(max_lengths[i] *10 * dpi_scaling))  # Adjust multiplier for padding

                # Buttons für CRUD-Operationen in Stammdaten und Mitarbeiterdaten
                button_frame = ctk.CTkFrame(tab)
                button_frame.pack(fill="x", pady=5)

                create_btn = ctk.CTkButton(button_frame, text="Erstellen", command=lambda: self.show_entry_fields(self.tabs, mode="create", tab_name=self.tab_view.get()))
                create_btn.pack(side="left", padx=5)

                update_btn = ctk.CTkButton(button_frame, text="Aktualisieren", command=lambda: self.show_entry_fields(self.tabs, mode="update", tab_name=self.tab_view.get()))
                update_btn.pack(side="left", padx=5)

                delete_btn = ctk.CTkButton(button_frame, text="Löschen", command=lambda: self.delete_entry(tab_name=self.tab_view.get()))
                delete_btn.pack(side="left", padx=5)

            elif tab_name == "Lohnverrechnung":
                # Neuer Container für LV-Tab mit 2 Spalten (links: Tabelle, rechts: Info)
                lv_main_container = ctk.CTkFrame(tab)
                lv_main_container.pack(fill="both", expand=True, padx=10, pady=10)
                lv_main_container.grid_columnconfigure((0, 1), weight=1)
                lv_main_container.grid_rowconfigure(0, weight=1)

                # Linker Bereich – Tabelle
                self.table_container[tab_name] = ctk.CTkFrame(lv_main_container)
                self.table_container[tab_name].grid(row=0, column=0, sticky="nsew", padx=(0, 10))

                tree_scroll_y = ctk.CTkScrollbar(self.table_container[tab_name], orientation="vertical")
                tree_scroll_y.pack(side="right", fill="y")

                tree_scroll_x = ctk.CTkScrollbar(self.table_container[tab_name], orientation="horizontal")
                tree_scroll_x.pack(side="bottom", fill="x")

                self.tree[tab_name] = ttk.Treeview(
                    self.table_container[tab_name],
                    columns=columns,
                    show="headings",
                    yscrollcommand=tree_scroll_y.set,
                    xscrollcommand=tree_scroll_x.set,
                    selectmode="browse"
                )
                self.tree[tab_name].pack(expand=True, fill="both")

                tree_scroll_y.configure(command=self.tree[tab_name].yview)
                tree_scroll_x.configure(command=self.tree[tab_name].xview)

                # Einträge laden
                max_lengths = [0] * len(columns)
                for row in self.ma_obj:
                    values = row.value()
                    self.tree[tab_name].insert("", "end", values=values)
                    for i, value in enumerate(values):
                        max_lengths[i] = max(max_lengths[i], len(str(value)), 8)

                for i, col in enumerate(columns):
                    self.tree[tab_name].heading(col, text=col)
                    self.tree[tab_name].column(col, width=int(max_lengths[i] * 10 * dpi_scaling))

                # Rechter Bereich – Anzeige für Auswertung
                self.lv_display = ctk.CTkFrame(lv_main_container)
                self.lv_display.grid(row=0, column=1, sticky="nsew")

                self.create_abrechnung_fields()

                self.lv_textbox = ctk.CTkTextbox(self.lv_display, width=380, height=200, wrap="word")
                self.lv_textbox.pack(padx=10, pady=10, fill="both", expand=True)
                self.lv_textbox.insert("0.0", "Mitarbeiter:in links auswählen, Eingaben prüfen und Abrechnung starten.\nVorschau: Ergebnisse werden noch nicht gespeichert.")
                self.lv_textbox.configure(state="disabled")  # Nur-Lese-Modus



                abrechnung_btn = ctk.CTkButton(self.lv_display, text="Lohnverrechnung starten", command=self.starte_abrechnung)
                abrechnung_btn.pack(pady=10)


    def create_abrechnung_fields(self):
        ctk.CTkLabel(self.lv_display, text="Abrechnungsvorschau Wien 2026", font=("Arial", 16, "bold")).pack(pady=(8, 0))
        ctk.CTkLabel(self.lv_display, text="Zusatzwerte gelten für die ausgewählte Person.\nGanze Monate; laufendes Brutto aus Mitarbeiterdaten.").pack()
        form = ctk.CTkScrollableFrame(self.lv_display, height=230)
        form.pack(fill="x", padx=10, pady=5)
        form.grid_columnconfigure(1, weight=1)
        self.lv_fields = {}
        felder = [
            ("monat", "Monat (1-12)", "6"), ("jahr", "Jahr", "2026"),
            ("stundensatz", "Wochenstunden", "38,5"), ("kv_teiler", "KV-Teiler Überstunden", "143"),
            ("mehrstunden0", "Mehrstunden 0% (h)", "0"),
            ("mehrstunden25", "Mehrstunden 25% (h)", "0"),
            ("mehrstunden50", "Mehrstunden 50% (h)", "0"),
            ("überstunden50", "Überstunden 50% (h)", "0"),
            ("überstunden100", "Sonntagsüberstunden 100% (h)", "0"),
            ("sonderzahlungen", "Sonderzahlung brutto (EUR)", "0"),
            ("jahressechstel", "Jahressechstel (EUR)", "0"),
            ("bisherige_sonderzahlungen", "Bisherige SZ brutto (EUR)", "0"),
            ("bisherige_sz_lst_bmg", "Bisherige SZ-LSt-BMG nach SV, vor 620 (EUR)", ""),
            ("sachbezug", "Sachbezug bewertet (EUR)", "0"),
            ("diäten", "Abgabenfreie Diäten (EUR)", "0"),
            ("reisekosten", "Abgabenfreier Kostenersatz (EUR)", "0"),
            ("freibetragsbescheid", "Freibetrag pro Monat (EUR)", "0"),
            ("pendlerpauschale", "Pendlerpauschale pro Monat (EUR)", "0"),
            ("pendlereuro", "Pendlereuro pro Monat (EUR)", "0"),
            ("anzahl_Kinder_AVAB", "Kinder mit AVAB/AEAB-Anspruch", "0"),
            ("kinder_u18_ganz", "Familienbonus unter 18, ganz", "0"),
            ("kinder_u18_halb", "Familienbonus unter 18, halb", "0"),
            ("kinder_ue18_ganz", "Familienbonus ab 18, ganz", "0"),
            ("kinder_ue18_halb", "Familienbonus ab 18, halb", "0"),
            ("dga_wochen", "DGA-Wochen (leer = Lehrannahme)", ""),
        ]
        for i, (name, label, default) in enumerate(felder):
            ctk.CTkLabel(form, text=label, anchor="w", wraplength=230).grid(row=i, column=0, sticky="w", padx=5, pady=2)
            entry = ctk.CTkEntry(form, width=100)
            entry.insert(0, default)
            entry.grid(row=i, column=1, sticky="ew", padx=5, pady=2)
            self.lv_fields[name] = entry
        self.lv_flags = {}
        for i, (name, label, default) in enumerate([
            ("anspruch_fabo", "Familienbonus-Anspruch bestätigt", False),
            ("gewerkschaftmitglied", "Gewerkschaftsmitglied", False),
            ("sonntagsstunden_bestaetigt", "100%-Stunden als Sonntagsstunden nachgewiesen", False),
            ("ecard", "E-Card-Pflicht im November bestätigt", False),
            ("bv_pflichtig", "BV-pflichtig (erster Monat gesondert prüfen)", True),
            ("dga_befreit", "Von Wiener DGA befreit (z. B. über 55 Jahre)", False),
        ], len(felder)):
            checkbox = ctk.CTkCheckBox(form, text=label)
            if default:
                checkbox.select()
            checkbox.grid(row=i, column=0, columnspan=2, sticky="w", padx=5, pady=4)
            self.lv_flags[name] = checkbox

    def starte_abrechnung(self):
        self.lv_textbox.configure(state="normal")
        self.lv_textbox.delete("0.0", "end")
        try:
            selected_items = self.tree["Lohnverrechnung"].selection()
            if len(selected_items) != 1:
                raise ValueError('Bitte genau eine:n Mitarbeiter:in auswählen.')
            werte = self.tree["Lohnverrechnung"].item(selected_items[0])["values"]
            personen = employee.mitarbeiter.select_specific(dbms=self.db_ms, id=int(werte[0]))
            if not personen:
                raise ValueError('Mitarbeiter:in nicht mehr vorhanden. Daten neu laden.')
            ma = personen[0]
            eingaben = {}
            for name, field in self.lv_fields.items():
                value = field.get().strip()
                if name in ("bisherige_sz_lst_bmg", "dga_wochen") and not value:
                    eingaben[name] = None
                elif name in ("monat", "jahr", "anzahl_Kinder_AVAB", "kinder_u18_ganz", "kinder_u18_halb", "kinder_ue18_ganz", "kinder_ue18_halb", "dga_wochen"):
                    try:
                        eingaben[name] = int(value)
                    except ValueError:
                        raise ValueError(f'{name}: eine ganze Zahl eingeben.') from None
                else:
                    try:
                        eingaben[name] = Abrechnung.zahl(value)
                    except ValueError:
                        raise ValueError(f'{name}: eine gültige Zahl ohne Tausendertrennzeichen eingeben.') from None
            for name, flag in self.lv_flags.items():
                eingaben[name] = bool(flag.get())
            ausgabe = Abrechnung.calc_brutto2netto(brutto=ma.salary, **eingaben)
            self.lv_textbox.insert("end", f'{ma.empolyee_ID}: {ma.surname} {ma.name}\n\n{ausgabe}\n\nVorschau; nicht gespeichert.')
        except ValueError as exc:
            self.lv_textbox.insert("end", f'Eingabe prüfen: {exc}')
        except Exception as exc:
            self.lv_textbox.insert("end", f'Abrechnung fehlgeschlagen: {exc}')
            traceback.print_exc()
        finally:
            self.lv_textbox.configure(state="disabled")

    def check_tab_change(self):
        """Erkennt, wenn der Tab gewechselt wurde"""
        current_tab = self.tab_view.get()
        if current_tab != self.last_tab:
            #print(f"📢 Tab gewechselt zu: {current_tab}")
            self.hide_entry_fields()
            self.last_tab = current_tab

        # Überprüfe jede 100ms auf Tab-Wechsel
        self.after(100, self.check_tab_change)
        
    def get_dpi_scaling(self):
        # Ermittelt die DPI-Skalierung
        if not hasattr(ctypes, 'windll'):
            return 1.0
        user32 = ctypes.windll.user32
        user32.SetProcessDPIAware()
        screen_width = user32.GetSystemMetrics(0)
        screen_height = user32.GetSystemMetrics(1)
        dpi = ctypes.windll.shcore.GetScaleFactorForDevice(0)
        return dpi / 100.0

    def reload_trees(self):
        """Lädt die Daten für alle Tabs neu in die Treeview-Tabellen."""
        self.pers_obj = person.person.select_all(db_ms=self.db_ms)
        self.ma_obj = employee.mitarbeiter.select_all(dbms=self.db_ms)
        for tab_name, columns in self.tabs.items():  # ✅ Korrekte Methode, um die Tab-Namen zu erhalten
            
            # Bestimme die richtige Datenquelle basierend auf dem Tab-Namen
            if tab_name == "Personalstammblatt":
                item_list = self.pers_obj
            elif tab_name in ("Mitarbeiterdaten", "Lohnverrechnung"):
                item_list = self.ma_obj
            else:
                continue  # Falls es weitere Tabs gibt, die keine Tabelle enthalten
            
            # Lösche alte Einträge im Treeview
            self.tree[tab_name].delete(*self.tree[tab_name].get_children())
            
            # Füge die neuen Daten hinzu
            for row in item_list:
                self.tree[tab_name].insert("", "end", values=row.value())

        print("🔄 Alle Tabs wurden aktualisiert!")
        if hasattr(self, 'lv_textbox'):
            self.lv_textbox.configure(state='normal')
            self.lv_textbox.delete('0.0', 'end')
            self.lv_textbox.insert('end', 'Daten aktualisiert. Bitte Vorschau neu berechnen.')
            self.lv_textbox.configure(state='disabled')

                   
    def show_entry_fields(self, dict_item : dict [str, List [str]], mode : str, tab_name : str = None):
        """Zeigt die Eingabefelder im rechten Frame und passt das Layout an"""
        selected_item = self.tree[tab_name].selection()
        if mode == 'update' and len(selected_item) != 1:
            messagebox.showwarning('Auswahl fehlt', 'Bitte genau einen Datensatz auswählen.')
            return
        self.geometry("1440x800")
        self.main_frame.grid_columnconfigure(0, weight=3)  # Tabelle kleiner machen
        self.main_frame.grid_columnconfigure(1, weight=2)  # Eingabe-Feld sichtbar machen
        self.entry_frame.grid()  # Frame sichtbar machen

        # Alte Widgets löschen
        for widget in self.entry_frame.winfo_children():
            widget.destroy()

        self.entry_fields.clear()
        
        self.tree : dict [str, ttk.Treeview]

        # Titel für das Eingabe-Panel
        title = "Neuen Eintrag erstellen" if mode == "create" else "Eintrag aktualisieren"
        title_label = ctk.CTkLabel(self.entry_frame, text=title, font=("Arial", 14, "bold"))
        title_label.pack(pady=10)
        selected_item = self.tree[tab_name].selection()
        item_values = self.tree[tab_name].item(selected_item[0], "values") if selected_item else ()
        
        # Dynamische Felder erstellen
        if mode == "create":
            for col in dict_item[tab_name]:
                label = ctk.CTkLabel(self.entry_frame, text=col)
                label.pack()
                entry = ctk.CTkEntry(self.entry_frame)
                entry.pack()
                self.entry_fields[col] = entry  # Speichert die Eingabefelder
        elif mode == "update" and item_values:
            for i, col in enumerate(dict_item[tab_name]):
                label = ctk.CTkLabel(self.entry_frame, text=col)
                label.pack()
                placeholder = item_values[i] if i < len(item_values) else ""
                entry = ctk.CTkEntry(self.entry_frame)
                entry.insert(0, placeholder)
                entry.pack()
                self.entry_fields[col] = entry  # Speichert die Eingabefelder
        elif mode == "update":
            for col in dict_item[tab_name]:
                label = ctk.CTkLabel(self.entry_frame, text=col)
                label.pack()
                entry = ctk.CTkEntry(self.entry_frame)
                entry.pack()
                self.entry_fields[col] = entry  # Speichert die Eingabefelder
        else:
            print("WARNUNG: Unbekannter Modus!")

        # Speichern- und Abbrechen-Buttons
        save_btn = ctk.CTkButton(self.entry_frame, text="Speichern", command=lambda: self.save_entry(mode=mode, columnlist=dict_item[tab_name],tab_name=tab_name))
        save_btn.pack(pady=5)

        cancel_btn = ctk.CTkButton(self.entry_frame, text="Abbrechen", fg_color="gray", command=self.hide_entry_fields)
        cancel_btn.pack(pady=5)

    def hide_entry_fields(self):
        """Versteckt das Eingabe-Frame und vergrößert die Tabelle wieder"""
        self.geometry("1280x820")
        self.entry_frame.grid_remove()
        self.main_frame.grid_columnconfigure(0, weight=3)  # Tabelle wieder groß
        self.main_frame.grid_columnconfigure(1, weight=0)  # Eingabe-Feld unsichtbar

    def save_entry(self, mode : str, columnlist : List[str], tab_name : str = None):
        """Speichert neue oder geänderte Daten"""
        values = [self.entry_fields[col].get() for col in columnlist]
        try:
            values[0] = int(values[0])
            if values[0] < 1:
                raise ValueError('ID muss positiv sein.')
            if tab_name == 'Personalstammblatt':
                if not values[1].strip() or not values[2].strip():
                    raise ValueError('Vorname und Nachname sind erforderlich.')
                dt.datetime.strptime(values[3], '%d.%m.%Y')
            elif tab_name == 'Mitarbeiterdaten':
                values[1] = int(values[1])
                dt.datetime.strptime(values[2], '%d.%m.%Y')
                gehalt = Abrechnung.zahl(values[3])
                if gehalt < 0:
                    raise ValueError('Gehalt darf nicht negativ sein.')
                values[3] = str(gehalt)
                if not any(obj.obj_id == values[1] for obj in self.pers_obj):
                    raise ValueError('Die zugehörige Person muss zuerst angelegt werden.')
        except ValueError as exc:
            messagebox.showerror('Eingabe prüfen', str(exc))
            return
        print(values)

        if mode == "create":
            #db speichern
            #db laden & tree aktualisieren
            try:
                if tab_name == "Personalstammblatt":
                    result = next((obj for obj in self.pers_obj if obj.obj_id == int(values[0])), None)
                    if result is None:
                        new_entry = person.person(id=values[0], nachname=values[1], vorname=values[2], geburtsdatum=values[3], straße=values[4], hausnr=values[5], stiege_top_etc=values[6], plz=values[7], ort=values[8])
                        new_entry.insert(self.db_ms)
                        self.reload_trees()
                    else: 
                        messagebox.showwarning('ID bereits vorhanden', f'Person mit ID {result.obj_id} existiert bereits.')
                        return
                elif tab_name == "Mitarbeiterdaten":
                    result = next((obj for obj in self.ma_obj if obj.empolyee_ID == int(values[0])), None)
                    pers_result = next((obj for obj in self.pers_obj if obj.obj_id == int(values[1])), None)
                    if result is None:
                        new_entry = employee.mitarbeiter(vorname=pers_result.name, nachname=pers_result.surname, geburtsdatum=pers_result.birthdate, eintrittsdatum=values[2], gehalt=values[3], persid=values[1], straße=pers_result.street, hausnr=pers_result.housenr, stiege_top_etc=pers_result.floor, plz=pers_result.zip, ort=pers_result.place, ma_id=values[0])
                        new_entry.insert(self.db_ms)
                        self.reload_trees()
                    else: 
                        messagebox.showwarning('ID bereits vorhanden', f'Mitarbeiter:in mit ID {result.empolyee_ID} existiert bereits.')
                        return
                else:
                    print("WARNUNG: Nicht existenter Tab-Name!")
            except Exception as e:
                error_message = f"""
            🚨 **Fehler während des Einfügens eines neuen Datensatzes in `{tab_name}`** 🚨
            🔹 **Fehlermeldung:** {e}
            🔹 **Aktiver GUI-Tab:** {tab_name}
            🔹 **Werte, die eingefügt werden sollten:** {values}

            📌 **Stack Trace:** 
            {traceback.format_exc()}
            """
                print(error_message)
                messagebox.showerror('Speichern fehlgeschlagen', str(e))
                return

                
            #self.tree.insert("", "end", values=values)
        elif mode == "update":
            selected_item = self.tree[tab_name].selection()
            item_values = self.tree[tab_name].item(selected_item[0], "values") if selected_item else ()
            if selected_item:
                try:
                    if tab_name == "Personalstammblatt":
                        selcted_pers = next((obj for obj in self.pers_obj if obj.obj_id == int(item_values[0])), None)
                        # print(selcted_pers)
                        if selcted_pers is not None:
                            print("Lösche...")
                            selcted_pers.update(self.db_ms, values)
                            self.reload_trees()
                    elif tab_name == "Mitarbeiterdaten":
                        selcted_ma = next((obj for obj in self.ma_obj if obj.empolyee_ID == int(item_values[0])), None)
                        if selcted_ma is not None:
                            print("Lösche...")
                            selcted_ma.update(self.db_ms, values)
                            self.reload_trees()
                    else:
                        print("WARNUNG: Nicht existenter Tab-Name!")
                except Exception as e:
                    error_message = f"""
                🚨 **Fehler während des Löschens eines Datensatzes in `{tab_name}`** 🚨
                🔹 **Fehlermeldung:** {e}
                🔹 **Aktiver GUI-Tab:** {tab_name}
                🔹 **Werte, die gelöscht werden sollten:** {selected_item}

                📌 **Stack Trace:** 
                {traceback.format_exc()}
                """
                    print(error_message)
                    messagebox.showerror('Speichern fehlgeschlagen', str(e))
                    return

        self.hide_entry_fields()  # Felder wieder verstecken

    def delete_entry(self, tab_name : str = None):
        """Löscht den ausgewählten Eintrag"""
        print("Probiere Eintrag aus ", tab_name, "zu Löschen...")
        #print(tab_name, self.tree, self.table_container)
        selected_item = self.tree[tab_name].selection()

        # print(self.pers_obj[50].obj_id)
        if selected_item:
            item_values = self.tree[tab_name].item(selected_item[0], "values")
            print(f"Ausgewählte Zeile: {item_values}")
            try:
                if tab_name == "Personalstammblatt":
                    selcted_pers = next((obj for obj in self.pers_obj if obj.obj_id == int(item_values[0])), None)
                    # print(selcted_pers)
                    if selcted_pers is not None:
                        print("Lösche...")
                        selcted_pers.delete(self.db_ms)
                        self.reload_trees()
                elif tab_name == "Mitarbeiterdaten":
                    selcted_ma = next((obj for obj in self.ma_obj if obj.empolyee_ID == int(item_values[0])), None)
                    if selcted_ma is not None:
                        print("Lösche...")
                        selcted_ma.delete(self.db_ms)
                        self.reload_trees()
                else:
                    print("WARNUNG: Nicht existenter Tab-Name!")
            except Exception as e:
                error_message = f"""
            🚨 **Fehler während des Löschens eines Datensatzes in `{tab_name}`** 🚨
            🔹 **Fehlermeldung:** {e}
            🔹 **Aktiver GUI-Tab:** {tab_name}
            🔹 **Werte, die gelöscht werden sollten:** {selected_item}

            📌 **Stack Trace:** 
            {traceback.format_exc()}
            """
                print(error_message)
                messagebox.showerror('Löschen fehlgeschlagen', str(e))


if __name__ == "__main__":
    print("test")
    #app = MyGUI()
    #app.mainloop()
