"""Esplorazione una tantum: lo storico gratuito di OddsPapi copre il tennis (Challenger/ITF)
con i listini dell'utente e Pinnacle? Usa poche richieste a quota (sports, tournaments, fixtures)
e qualche chiamata di storico (gratuite). Scrive state/esplora_tennis.json, senza chiavi.
"""
import os, sys, time, json, datetime as dt
from common import http_get, save_state

BASE = "https://api.oddspapi.io/v4"
KEY = os.environ.get("ODDSPAPI_API_KEY", "")
BOOKS = ["sisal.it", "goldbet.it", "eurobet.it", "admiralbet.it", "netbet.it", "leovegas.it", "quigioco.it",
         "bet365.it", "pinnacle"]


def get(path, **p):
    p["apiKey"] = KEY
    return http_get(f"{BASE}{path}", params=p)


def items(x):
    return x if isinstance(x, list) else (x.get("data") or x.get("items") or [])


def main():
    if not KEY:
        sys.exit("Manca ODDSPAPI_API_KEY")
    if os.environ.get("GIOCATORI"):
        import glob, csv, gzip
        ids = set()
        for f in glob.glob(f"../data/{os.environ['GIOCATORI']}/**/*.csv.gz", recursive=True):
            with gzip.open(f, "rt") as fh:
                for r in csv.DictReader(fh):
                    if r.get("giocatore"):
                        ids.add(r["giocatore"])
        ids = sorted(ids); out = {}
        sid = int(os.environ.get("GIOCATORI_SPORT", "11"))
        for i in range(0, len(ids), 50):
            try:
                res = get("/players", sportId=sid, playerIds=",".join(ids[i:i + 50]))
            except Exception as e:
                out["_errore"] = str(e); break
            if i == 0:
                out["_esempio_risposta"] = str(res)[:400]
            for x in items(res):
                out[str(x.get("playerId"))] = x.get("playerName")
            time.sleep(1.2)
        save_state("oddspapi_giocatori", out); print("giocatori", len(out), "su", len(ids)); return
    if os.environ.get("SOLO_MERCATI"):
        sid = os.environ["SOLO_MERCATI"] if os.environ["SOLO_MERCATI"] != "1" else "12"
        save_state(f"oddspapi_markets_{sid}", get("/markets", sportId=int(sid)))
        if sid != "12":
            save_state(f"oddspapi_tornei_{sid}", get("/tournaments", sportId=int(sid)))
        print("catalogo salvato per lo sport", sid); return
    out, req = {}, 0
    sports = items(get("/sports")); req += 1
    out["sport"] = [{k: s.get(k) for k in ["sportId", "sportName", "slug"]} for s in sports][:60]
    tennis = [s for s in sports if "tennis" in str(s.get("sportName", s.get("slug", ""))).lower()]
    if not tennis:
        out["errore"] = "tennis non trovato"; save_state("esplora_tennis", out); return
    sid = tennis[0]["sportId"]; out["tennis_sportId"] = sid
    tours = items(get("/tournaments", sportId=sid)); req += 1
    out["tornei_totali"] = len(tours)
    def name(t): return str(t.get("tournamentName", t.get("name", "")))
    chall = [t for t in tours if "challenger" in name(t).lower()]
    itf = [t for t in tours if "itf" in name(t).lower()]
    out["tornei_challenger"] = len(chall); out["tornei_itf"] = len(itf)
    out["esempi_tornei"] = [name(t) for t in (chall[:15] + itf[:10])]
    # partite giocate negli ultimi 10 giorni di tutto il tennis (una richiesta)
    oggi = dt.date.today()
    fx = items(get("/fixtures", sportId=sid, **{"from": str(oggi - dt.timedelta(days=10)), "to": str(oggi - dt.timedelta(days=1))})); req += 1
    out["partite_ultimi_10_giorni"] = len(fx)
    tid_ch = {t.get("tournamentId") for t in chall}
    fx_ch = [f for f in fx if f.get("tournamentId") in tid_ch or "challenger" in str(f.get("tournamentName", "")).lower()]
    out["partite_challenger_ultimi_10_giorni"] = len(fx_ch)
    out["campi_fixture"] = sorted(fx[0].keys()) if fx else []
    # storico su 4 partite Challenger: quali listini, quanti prezzi, quali mercati
    prove = []
    for f in fx_ch[:4]:
        res = {"partita": f"{f.get('participant1Name')} - {f.get('participant2Name')}", "torneo": f.get("tournamentName"),
               "inizio": f.get("startTime"), "listini": {}}
        for i in range(0, len(BOOKS), 3):
            g = BOOKS[i:i + 3]
            try:
                h = http_get(f"{BASE}/historical-odds", params={"apiKey": KEY, "fixtureId": f["fixtureId"], "bookmakers": ",".join(g)})
            except RuntimeError as e:
                for b in g: res["listini"][b] = "nessun dato" if "404" in str(e) else str(e)[:80]
                time.sleep(5.2); continue
            for b in g:
                bk = (h or {}).get("bookmakers", {}).get(b)
                if not bk:
                    res["listini"][b] = "assente"; continue
                n = sum(len(e) for m in bk.get("markets", {}).values() for o in m.get("outcomes", {}).values()
                        for e in o.get("players", {}).values())
                res["listini"][b] = {"mercati": len(bk.get("markets", {})), "prezzi": n}
            time.sleep(5.2)
        prove.append(res)
    out["prove_storico"] = prove
    out["richieste_a_quota_usate"] = req
    out["eseguito"] = dt.datetime.utcnow().isoformat() + "Z"
    save_state("esplora_tennis", out)
    print(json.dumps(out, indent=1, ensure_ascii=False)[:4000])


if __name__ == "__main__":
    main()
