"""[Versione generica per qualsiasi sport: CS_SPORT_ID, CS_TORNEI (id separati da virgola), CS_GIORNI, CS_NOME]
Censimento di TUTTI i mercati (storico OddsPapi): per ogni partita, listino, mercato, linea ed esito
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
COLS = ["partita", "inizio", "casa", "ospite", "torneo", "bookmaker", "market_id", "tipo", "periodo", "linea", "esito", "giocatore",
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
    global PROPS
    PROPS = os.environ.get("CS_PROPS", "0")
    SPORT = os.environ.get("CS_SPORT_ID", "10"); NOME = os.environ.get("CS_NOME", "seriea")
    cat = {}
    for x in load_state("oddspapi_markets" + ("" if SPORT == "10" else f"_{SPORT}"), []):
        cat[str(x["marketId"])] = (x.get("marketType"), x.get("period"), x.get("handicap"),
                                   {str(o["outcomeId"]): o["outcomeName"] for o in x.get("outcomes", [])}, x.get("playerProp"))
    st = load_state(f"oddspapi_censimento_{NOME}" if NOME != "seriea" else "oddspapi_censimento", {"fatti": []})
    done = set(st["fatti"])
    if NOME == "seriea":
        base = load_state("oddspapi", {})
        fixtures = {f["fixtureId"]: f for f in base.get("fixtures", [])}
        coda = [fid for fid in base.get("fatti", []) if fid not in done and fid in fixtures]
    else:
        if "fixtures" not in st:      # una richiesta a quota per torneo, poi in cache
            dal = str(dt.date.today() - dt.timedelta(days=int(os.environ.get("CS_GIORNI", "120"))))
            fx = {}
            for tid in os.environ["CS_TORNEI"].split(","):
                res = http_get(f"{BASE}/fixtures", params={"apiKey": KEY, "sportId": SPORT, "tournamentId": tid, "from": dal})
                for f in (res if isinstance(res, list) else res.get("data", [])):
                    fx[f["fixtureId"]] = {k: f.get(k) for k in ["fixtureId", "participant1Name", "participant2Name", "startTime", "tournamentName"]}
            st["fixtures"] = fx; save_state(f"oddspapi_censimento_{NOME}", st)
        fixtures = st["fixtures"]
        limite = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=6)).isoformat()
        coda = [fid for fid, f in sorted(fixtures.items(), key=lambda kv: kv[1].get("startTime") or "", reverse=True)
                if fid not in done and (f.get("startTime") or "9") < limite]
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
                    if prop and PROPS == "0":
                        continue                       # scommesse sui giocatori: escluse salvo CS_PROPS
                    if not prop and PROPS == "solo":
                        continue
                    for oid, o in (m.get("outcomes") or {}).items():
                      for pid, pl in (o.get("players") or {}).items():
                        if not prop and pid != "0":
                            continue
                        entries = [e for e in (pl or []) if isinstance(e, dict) and e.get("createdAt")]
                        if not entries:
                            continue
                        gioc = "" if pid == "0" else str(entries[-1].get("playerName") or entries[-1].get("participantName") or pid)
                        rows.append({"partita": fid, "inizio": f["startTime"], "casa": f.get("participant1Name"),
                                     "ospite": f.get("participant2Name"), "torneo": f.get("tournamentName", ""), "bookmaker": slug, "market_id": mid,
                                     "tipo": tipo, "periodo": per, "linea": line, "esito": onames.get(str(oid), oid), "giocatore": gioc,
                                     "quota_24h": ultima(entries, t24), "quota_3h": ultima(entries, t3),
                                     "quota_chiusura": ultima(entries, kick), "n_variazioni": len(entries)})
            time.sleep(5.2)
        done.add(fid); n += 1
        if len(rows) > 300_000:
            write_rows(f"censimento_{NOME}", rows, COLS); rows = []
            st["fatti"] = sorted(done); save_state(f"oddspapi_censimento_{NOME}" if NOME != "seriea" else "oddspapi_censimento", st)
    path = write_rows(f"censimento_{NOME}", rows, COLS)
    st["fatti"] = sorted(done); save_state(f"oddspapi_censimento_{NOME}" if NOME != "seriea" else "oddspapi_censimento", st)
    log_run(f"oddspapi_censimento_{NOME}", {"partite_oggi": n, "partite_totali": len(done), "chiamate": calls, "file": path or "-"})
    print(f"Censimento: {n} partite oggi, {len(done)} totali")


if __name__ == "__main__":
    main()
