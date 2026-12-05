"""Unisce tutti i file raccolti (data/**/*.csv.gz) in un database SQLite per l'analisi.
Uso: python carica_database.py [percorso_db]   (default: quote_adm.sqlite)
Rimuove i duplicati esatti (stessa fonte, evento, bookmaker, mercato, linea, selezione,
quota e timestamp del fornitore) ma conserva ogni variazione di prezzo.
"""
import glob, os, sys, sqlite3
import pandas as pd
from common import DATA, COLUMNS

db = sys.argv[1] if len(sys.argv) > 1 else "quote_adm.sqlite"
files = sorted(glob.glob(os.path.join(DATA, "**", "*.csv.gz"), recursive=True))
if not files:
    sys.exit("Nessun file raccolto ancora.")
df = pd.concat([pd.read_csv(f, dtype=str) for f in files], ignore_index=True)
key = ["fonte_id", "event_id_fonte", "bookmaker", "mercato", "periodo", "linea", "selezione",
       "quota", "ts_fornitore_utc"]
n0 = len(df)
df = df.drop_duplicates(subset=key)
df["quota"] = pd.to_numeric(df.quota, errors="coerce")
con = sqlite3.connect(db)
df[COLUMNS].to_sql("quote_raccolte", con, if_exists="replace", index=False)
con.execute("CREATE INDEX IF NOT EXISTS ix_ev ON quote_raccolte(event_id_fonte, mercato, bookmaker)")
con.commit(); con.close()
print(f"{len(files)} file, {n0} righe lette, {len(df)} osservazioni uniche -> {db}")
print(df.groupby(["fonte_id", "tipo_dato"]).agg(eventi=("event_id_fonte", "nunique"),
      bookmaker=("bookmaker", "nunique"), osservazioni=("quota", "size")).to_string())
