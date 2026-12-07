"""Censimento di TUTTI i mercati (Serie A, storico OddsPapi): per ogni partita, listino, mercato, linea ed esito
salva solo cio' che serve al confronto, non ogni variazione (sarebbero ~1 GB):
  - quota del listino 3 ore prima dell'inizio (e 24 ore prima)
  - quota di Pinnacle 3 ore prima e alla chiusura (ultima prima dell'inizio)
  - margine del listino su quel mercato e linea
Cosi' si puo' fare la classifica di tutti i ~380 tipi di mercato: costo, quante volte i listini ADM pagano
piu' del giusto (chiusura Pinnacle), quante occasioni.
Usa le partite gia' in state/oddspapi.json (Serie A). Storico gratuito, >=5 s tra chiamate.
Variabili: ODDSPAPI_API_KEY, OP_MAX_MINUTES (default 300).
"""
import os, sys, time, datetime as dt
from common import http_get, write_rows, load_state, save_state, log_run, now_utc

BASE = "https://api.oddspapi.io/v4"
KEY = os.environ.get("ODDSPAPI_API_KEY", "")
MAX_MIN = float(os.environ.get("OP_MAX_MINUTES", "300"))
GRUPPI = [["pinnacle", "sisal.it", "goldbet.it"], ["admiralbet.it", "netbet.it", "leovegas.it"],
          ["eurobet.it", "quigioco.it", "bet365.it"]]
COLS = ["partita", "inizio", "casa", "ospite", "bookmaker", "market_id", "tipo", "periodo", "linea", "esito",
        "quota_24h", "quota_3h", "quota_chiusura", "n_variazioni"]


def ts(s):
    return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00"))


def ultima(entries, limite):
    best = None
    for e in entries:
        t = ts(e["createdAt"])
        if t <= limite and (best is None or t > best[0]):
            best = (t, e["price"])
    return best[1] if best else ""


def main():
    if not KEY:
        sys.exit("Manca ODDSPAPI_API_KEY")
    t0 = time.time()
    cat = {}
    for x in load_state("oddspapi_markets", []):
        cat[str(x["marketId"])] = (x.get("marketType"), x.get("period"), x.get("handicap"),
                                   {str(o["outcomeId"]): o["outcomeName"] for o in x.get("outcomes", [])}, x.get("playerProp"))
    base = load_state("oddspapi", {})
    st = load_state("oddspapi_censimento", {"fatti": []})
    done = set(st["fatti"])
    fixtures = {f["fixtureId"]: f for f in base.get("fixtures", [])}
    coda = [fid for fid in base.get("fatti", []) if fid not in done and fid in fixtures]
    rows, n, calls = [], 0, 0
    for fid in coda:
        if (time.time() - t0) / 60 > MAX_MIN:
            break
        f = fixtures[fid]
        kick = ts(f["startTime"]); t3, t24 = kick - dt.timedelta(hours=3), kick - dt.timedelta(hours=24)
        for g in GRUPPI:
            try:
                p = http_get(f"{BASE}/historical-odds", params={"apiKey": KEY, "fixtureId": fid, "bookmakers": ",".join(g)})
            except RuntimeError as e:
                if "HTTP 404" not in str(e) and "RESTRICTED_ACCESS" not in str(e):
                    raise
                p = None
            calls += 1
            for slug, b in ((p or {}).get("bookmakers") or {}).items():
                for mid, m in (b.get("markets") or {}).items():
                    tipo, per, line, onames, prop = cat.get(str(mid), (str(mid), "", "", {}, False))
                    if prop:
                        continue                       # scommesse sui giocatori: escluse per volume
                    for oid, o in (m.get("outcomes") or {}).items():
                        entries = [e for e in (o.get("players") or {}).get("0", []) if e.get("createdAt")]
                        if not entries:
                            continue
                        rows.append({"partita": fid, "inizio": f["startTime"], "casa": f.get("participant1Name"),
                                     "ospite": f.get("participant2Name"), "bookmaker": slug, "market_id": mid,
                                     "tipo": tipo, "periodo": per, "linea": line, "esito": onames.get(str(oid), oid),
                                     "quota_24h": ultima(entries, t24), "quota_3h": ultima(entries, t3),
                                     "quota_chiusura": ultima(entries, kick), "n_variazioni": len(entries)})
            time.sleep(5.2)
        done.add(fid); n += 1
        if len(rows) > 300_000:
            write_rows("censimento_seriea", rows, COLS); rows = []
            st["fatti"] = sorted(done); save_state("oddspapi_censimento", st)
    path = write_rows("censimento_seriea", rows, COLS)
    st["fatti"] = sorted(done); save_state("oddspapi_censimento", st)
    log_run("oddspapi_censimento", {"partite_oggi": n, "partite_totali": len(done), "chiamate": calls, "file": path or "-"})
    print(f"Censimento: {n} partite oggi, {len(done)} totali")


if __name__ == "__main__":
    main()
