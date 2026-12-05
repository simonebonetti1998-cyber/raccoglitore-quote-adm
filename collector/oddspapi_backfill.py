"""Recupero STORICO da OddsPapi: ogni variazione di prezzo dei listini ADM su partite giocate.

- /historical-odds NON consuma la quota mensile (docs), ma richiede >=5 s tra chiamate
  e accetta max 3 bookmaker per chiamata.
- /fixtures, /bookmakers, /markets CONSUMANO quota (piano free: 250/mese): li chiamiamo
  poco e mettiamo in cache.
- Riprende da dove si era fermato (state/oddspapi.json): si puo' interrompere in sicurezza.
Variabili: ODDSPAPI_API_KEY, OP_TOURNAMENTS (default "23" = Serie A),
OP_FROM / OP_TO (date AAAA-MM-GG), OP_MAX_MINUTES (default 300, sotto il limite di 6h di GitHub).
"""
import os, sys, time, json
from common import http_get, write_rows, load_state, save_state, log_run, now_utc

BASE = "https://api.oddspapi.io/v4"
KEY = os.environ.get("ODDSPAPI_API_KEY", "")
TOURN = os.environ.get("OP_TOURNAMENTS", "23").split(",")
FROM, TO = os.environ.get("OP_FROM", "2025-08-01"), os.environ.get("OP_TO", "")
MAX_MIN = float(os.environ.get("OP_MAX_MINUTES", "300"))
# listini indipendenti noti + Pinnacle come riferimento "sharp"; i cloni si ricavano dopo
DEFAULT_BOOKS = ["sisal.it", "goldbet.it", "eurobet.it", "bet365.it", "admiralbet.it", "quigioco.it",
                 "netbet.it", "888sport.it", "leovegas.it", "pinnacle"]


def get(path, **p):
    p["apiKey"] = KEY
    return http_get(f"{BASE}{path}", params=p)


def books_to_use(st):
    """Una volta sola: catalogo bookmaker, scarto i cloni (cloneOf) per non duplicare."""
    if "books" not in st:
        try:
            cat = get("/bookmakers")
            items = cat if isinstance(cat, list) else cat.get("data", cat)
            st["catalogo_it"] = {b["slug"]: b.get("cloneOf") for b in items
                                 if str(b.get("slug", "")).endswith(".it")}
            st["books"] = [s for s, c in st["catalogo_it"].items() if not c] + ["pinnacle"]
        except Exception as e:
            print("catalogo non disponibile, uso elenco predefinito:", e)
            st["books"] = DEFAULT_BOOKS
    return st["books"]


def list_fixtures(st):
    if "fixtures" in st:
        return st["fixtures"]
    fx = []
    for t in TOURN:
        p = {"sportId": 10, "tournamentId": t, "from": FROM}
        if TO:
            p["to"] = TO
        res = get("/fixtures", **p)
        items = res if isinstance(res, list) else res.get("data", [])
        for f in items:
            fx.append({k: f.get(k) for k in ["fixtureId", "participant1Name", "participant2Name",
                                             "startTime", "tournamentName"]} | {"tournamentId": t})
    st["fixtures"] = fx
    st["fatti"] = []
    return fx


# Mercati della fase 1 (tempo regolamentare). Il risultato esatto e i mercati secondari
# (corner, cartellini, tiri) sono esclusi per ora: moltiplicherebbero il volume per 4-5 volte.
TIPI = {"1x2", "totals", "bothteamsscore", "doublechance", "spreads", "spreads-european"}
_CAT = None
def catalogo():
    global _CAT
    if _CAT is None:
        _CAT = {}
        for x in load_state("oddspapi_markets", []):
            if x.get("period") == "fulltime" and not x.get("playerProp") and x.get("marketType") in TIPI:
                _CAT[str(x["marketId"])] = (x["marketType"], x.get("handicap"),
                                            {str(o["outcomeId"]): o["outcomeName"] for o in x.get("outcomes", [])})
    return _CAT


def parse(fx, payload, ts):
    rows, cat = [], catalogo()
    for slug, b in (payload.get("bookmakers") or {}).items():
        for mid, m in (b.get("markets") or {}).items():
            if cat and str(mid) not in cat:
                continue
            mtype, line, onames = cat.get(str(mid), (mid, "", {}))
            for oid, o in (m.get("outcomes") or {}).items():
                for pid, entries in (o.get("players") or {}).items():
                    if str(pid) != "0":
                        continue  # scommesse sui giocatori escluse in questa fase
                    for e in entries:
                        rows.append({
                            "fonte_id": "ODDSPAPI_HIST", "event_id_fonte": fx["fixtureId"], "sport": "calcio",
                            "campionato": fx.get("tournamentName") or fx["tournamentId"],
                            "data_ora_evento_utc": fx.get("startTime"),
                            "squadra_casa": fx.get("participant1Name"), "squadra_ospite": fx.get("participant2Name"),
                            "bookmaker": slug, "mercato": mtype, "periodo": "full_time", "linea": line,
                            "selezione": onames.get(str(oid), oid), "quota": e.get("price"),
                            "limite_puntata": e.get("limit", ""), "attiva": int(bool(e.get("active"))),
                            "ts_fornitore_utc": e.get("createdAt"), "ts_rilevazione_utc": ts,
                            "tipo_dato": "REALE_ADM_STORICO" if slug.endswith(".it") else "REALE_RIFERIMENTO_ESTERO",
                        })
    return rows


def main():
    if not KEY:
        sys.exit("Manca ODDSPAPI_API_KEY (segreto GitHub).")
    t0, ts = time.time(), now_utc()
    st = load_state("oddspapi", {})
    books = books_to_use(st)
    if "markets" not in st:      # una chiamata, poi cache: serve a tradurre gli ID mercato
        try:
            st["markets"] = get("/markets", sportId=10)
            save_state("oddspapi_markets", st.pop("markets"))
            st["markets"] = "salvati in state/oddspapi_markets.json"
        except Exception as e:
            print("mercati non scaricati:", e)
    fixtures = list_fixtures(st)
    save_state("oddspapi", st)
    done, rows, calls, vuote = set(st.get("fatti", [])), [], 0, 0
    # prima le partite piu' recenti gia' giocate: lo storico gratuito potrebbe non coprire i mesi lontani
    # solo partite finite: il piano gratuito da' lo storico solo dopo il fischio finale (margine 4 ore)
    now = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() - 4 * 3600))
    fixtures = sorted([f for f in fixtures if (f.get("startTime") or "") < now],
                      key=lambda f: f.get("startTime") or "", reverse=True)
    groups = [books[i:i + 3] for i in range(0, len(books), 3)]
    for fx in fixtures:
        if fx["fixtureId"] in done:
            continue
        if (time.time() - t0) / 60 > MAX_MIN:
            break
        for g in groups:
            try:
                payload = http_get(f"{BASE}/historical-odds",
                                   params={"apiKey": KEY, "fixtureId": fx["fixtureId"], "bookmakers": ",".join(g)})
            except RuntimeError as e:
                if "HTTP 404" not in str(e) and "RESTRICTED_ACCESS" not in str(e):
                    raise
                payload, vuote = None, vuote + 1   # nessuno storico per questa partita/gruppo
            calls += 1
            if payload and os.environ.get("OP_DEBUG") == "1" and calls <= 2:
                save_state(f"debug_storico_{calls}", payload)   # struttura grezza, per controllo
            if payload:
                rows += parse(fx, payload, ts)
            time.sleep(5.2)          # limite documentato: >=5 s tra chiamate
        done.add(fx["fixtureId"])
        if len(rows) > 200_000:      # svuoto a blocchi per non saturare la memoria
            write_rows("oddspapi", rows); rows = []
            st["fatti"] = sorted(done); save_state("oddspapi", st)
    path = write_rows("oddspapi", rows)
    st["fatti"] = sorted(done)
    save_state("oddspapi", st)
    log_run("oddspapi", {"chiamate_storico": calls, "risposte_vuote_404": vuote, "righe": len(rows), "partite_completate": len(done),
                         "partite_totali": len(fixtures), "file": path or "-"})
    print(f"OddsPapi: {len(done)}/{len(fixtures)} partite, {calls} chiamate storico, {vuote} vuote, {len(rows)} righe")


if __name__ == "__main__":
    main()
