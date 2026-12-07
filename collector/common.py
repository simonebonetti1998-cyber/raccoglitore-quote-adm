"""Funzioni comuni: HTTP con retry, scrittura append-only, stato persistente.

Ogni esecuzione scrive un NUOVO file CSV.gz in data/<fonte>/AAAA/MM/GG/HHMMSS.csv.gz:
nessuna osservazione viene mai sovrascritta (requisito del progetto).
"""
import csv, gzip, json, os, time, datetime as dt
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
STATE = os.path.join(ROOT, "state")

# Colonne dell'archivio (stesse di archivio_quote.csv / tabella `quote`)
COLUMNS = ["fonte_id", "event_id_fonte", "sport", "campionato", "data_ora_evento_utc",
           "squadra_casa", "squadra_ospite", "bookmaker", "famiglia_listino", "mercato", "periodo",
           "linea", "selezione", "quota", "limite_puntata", "attiva", "sospesa",
           "ts_fornitore_utc", "ts_rilevazione_utc", "tipo_dato"]


def now_utc():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def http_get(url, params=None, headers=None, max_tries=6, timeout=60):
    """GET con gestione 429 (rispetta retryMs / Retry-After) e retry su 5xx."""
    for attempt in range(max_tries):
        r = requests.get(url, params=params, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return r.json()
        if r.status_code == 304:
            return None
        if r.status_code == 429:
            wait = 6.0
            try:
                wait = float(r.json().get("error", {}).get("retryMs", 6000)) / 1000
            except Exception:
                wait = float(r.headers.get("Retry-After", 6))
            time.sleep(wait + 0.5)
            continue
        if r.status_code >= 500:
            time.sleep(2 ** attempt)
            continue
        # 4xx diversi da 429: errore vero (chiave errata, quota finita, parametro sbagliato)
        raise RuntimeError(f"HTTP {r.status_code} su {url}: {r.text[:300]}")
    raise RuntimeError(f"Troppi tentativi falliti su {url}")


def write_rows(source, rows, columns=None):
    """Scrive un nuovo file compresso con le righe; ritorna il percorso (o None se vuoto)."""
    if not rows:
        return None
    t = dt.datetime.now(dt.timezone.utc)
    folder = os.path.join(DATA, source, t.strftime("%Y"), t.strftime("%m"), t.strftime("%d"))
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, t.strftime("%H%M%S") + ".csv.gz")
    cols = columns or COLUMNS
    with gzip.open(path, "wt", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})
    return path


def load_state(name, default=None):
    p = os.path.join(STATE, name + ".json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return default if default is not None else {}


def save_state(name, obj):
    os.makedirs(STATE, exist_ok=True)
    with open(os.path.join(STATE, name + ".json"), "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)


def log_run(source, info):
    """Registro delle esecuzioni: serve a dimostrare che la raccolta e' davvero attiva."""
    os.makedirs(STATE, exist_ok=True)
    with open(os.path.join(STATE, f"registro_{source}.csv"), "a") as f:
        f.write(f'{now_utc()},{source},{json.dumps(info, ensure_ascii=False).replace(",", ";")}\n')
