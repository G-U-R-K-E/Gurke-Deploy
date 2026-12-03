import ctypes
from pathlib import Path
import argparse
import modules.dbms as dbms
import modules.employee as emp
import modules.person as p
import modules.gui as gui

def set_dpi_awareness():
    if not hasattr(ctypes, 'windll'):
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception as e:
        print(f"Error setting DPI awareness: {e}")

if __name__ == "__main__":

    set_dpi_awareness()
    parser = argparse.ArgumentParser(description='Lohnverrechnung: Desktop-Vorlage Wien 2026')
    parser.add_argument('--db', type=Path, default=Path(__file__).resolve().with_name('stammdatenverwaltung.db'))
    args = parser.parse_args()
    db_name = str(args.db.resolve())
    db_ms = dbms.dbms(db_name)


    
    p.person.initialize_db_table(db_ms=db_ms)
    emp.mitarbeiter.initialize_db_table(dbms=db_ms)


    try:
        GUI = gui.MyGUI(db_ms=db_ms)
        GUI.mainloop()
    finally:
        db_ms.conn.close()
    
