"""Storico OddsPapi del TENNIS minore (Challenger, singolare maschile): testa a testa (mercato 121)
di Pinnacle e dei listini ADM dell'utente, ogni variazione di prezzo. Serve al test CLV:
il prezzo di un listino ADM batte la chiusura di Pinnacle?

- /fixtures consuma quota (piano free 250/mese): una richiesta per finestra di 10 giorni.
- /historical-odds e' gratuita ma >=5 s tra chiamate, max 3 bookmaker: 2 gruppi = ~10 s a partita.
- Riprende da dove si era fermato (state/oddspapi_tennis.json). Prima le partite piu' recenti.
Variabili: ODDSPAPI_API_KEY, OPT_GIORNI (quanti giorni indietro, default 120),
OPT_FILTRO (default "challenger"), OP_MAX_MINUTES (default 300).
"""
import os, sys, time, datetime as dt
from common import http_get, write_rows, load_state, save_state, log_run, now_utc

BASE = "https://api.oddspapi.io/v4"
KEY = os.environ.get("ODDSPAPI_API_KEY", "")
GIORNI = int(os.environ.get("OPT_GIORNI", "120"))
FILTRO = os.environ.get("OPT_FILTRO", "challenger").lower()
MAX_MIN = float(os.environ.get("OP_MAX_MINUTES", "300"))
GRUPPI = [["pinnacle", "sisal.it", "goldbet.it"], ["admiralbet.it", "netbet.it", "leovegas.it"]]
MERCATO = "121"                       # Winner (moneyline), esiti "1" e "2"


def items(x):
    return x if isinstance(x, list) else (x.get("data") or x.get("items") or [])


def aggiorna_fixtures(st):
    """Scarica le finestre di 10 giorni non ancora scaricate (fino a ieri)."""
    oggi = dt.date.today()
    inizio = oggi - dt.timedelta(days=GIORNI)
    fatte = set(st.setdefault("finestre", []))
    fx = st.setdefault("fixtures", {})
    d, req = inizio, 0
    while d < oggi:
        fine = min(d + dt.timedelta(days=9), oggi - dt.timedelta(days=1))
        chiave = f"{d}_{fine}"
        completa = fine < oggi - dt.timedelta(days=1)
        if chiave not in fatte:
            res = items(http_get(f"{BASE}/fixtures", params={"apiKey": KEY, "sportId": 12, "from": str(d), "to": str(fine)}))
            req += 1
            for f in res:
                nome = str(f.get("tournamentName", "")).lower()
                if FILTRO in nome and "singles" in nome and "women" not in nome:
                    fx[str(f["fixtureId"])] = {k: f.get(k) for k in ["participant1Name", "participant2Name", "startTime",
                                                                     "tournamentName", "statusName"]}
            if completa:
                fatte.add(chiave)          # la finestra che arriva a ieri si riscarica la volta dopo
        d = fine + dt.timedelta(days=1)
    st["finestre"] = sorted(fatte)
    return req


def parse(fid, f, payload, ts):
    rows = []
    for slug, b in (payload.get("bookmakers") or {}).items():
        m = (b.get("markets") or {}).get(MERCATO)
        if not m:
            continue
        for oid, o in (m.get("outcomes") or {}).items():
            for e in (o.get("players") or {}).get("0", []):
                rows.append({
                    "fonte_id": "ODDSPAPI_HIST", "event_id_fonte": fid, "sport": "tennis",
                    "campionato": f.get("tournamentName"), "data_ora_evento_utc": f.get("startTime"),
                    "squadra_casa": f.get("participant1Name"), "squadra_ospite": f.get("participant2Name"),
                    "bookmaker": slug, "mercato": "moneyline", "periodo": "match", "linea": "",
                    "selezione": oid, "quota": e.get("price"), "limite_puntata": e.get("limit", ""),
                    "attiva": int(bool(e.get("active"))), "ts_fornitore_utc": e.get("createdAt"), "ts_rilevazione_utc": ts,
                    "tipo_dato": "REALE_ADM_STORICO" if slug.endswith(".it") else "REALE_RIFERIMENTO_ESTERO"})
    return rows


def main():
    if not KEY:
        sys.exit("Manca ODDSPAPI_API_KEY")
    t0, ts = time.time(), now_utc()
    st = load_state("oddspapi_tennis", {})
    req = aggiorna_fixtures(st)
    save_state("oddspapi_tennis", st)
    done = set(st.get("fatti", []))
    limite = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() - 6 * 3600))   # solo partite finite
    coda = sorted([(f.get("startTime") or "", fid) for fid, f in st["fixtures"].items()
                   if fid not in done and (f.get("startTime") or "") < limite], reverse=True)
    rows, calls, vuote, n = [], 0, 0, 0
    for _, fid in coda:
        if (time.time() - t0) / 60 > MAX_MIN:
            break
        for g in GRUPPI:
            try:
                p = http_get(f"{BASE}/historical-odds", params={"apiKey": KEY, "fixtureId": fid, "bookmakers": ",".join(g)})
            except RuntimeError as e:
                if "HTTP 404" not in str(e) and "RESTRICTED_ACCESS" not in str(e):
                    raise
                p, vuote = None, vuote + 1
            calls += 1
            if p:
                rows += parse(fid, st["fixtures"][fid], p, ts)
            time.sleep(5.2)
        done.add(fid); n += 1
        if len(rows) > 150_000:
            write_rows("oddspapi_tennis", rows); rows = []
            st["fatti"] = sorted(done); save_state("oddspapi_tennis", st)
    path = write_rows("oddspapi_tennis", rows)
    st["fatti"] = sorted(done)
    save_state("oddspapi_tennis", st)
    log_run("oddspapi_tennis", {"richieste_fixtures": req, "partite_in_elenco": len(st["fixtures"]),
                                "partite_fatte_oggi": n, "partite_fatte_totali": len(done),
                                "chiamate_storico": calls, "vuote": vuote, "file": path or "-"})
    print(f"Tennis: {n} partite oggi, {len(done)}/{len(st['fixtures'])} totali, {calls} chiamate, {vuote} vuote")


if __name__ == "__main__":
    main()
