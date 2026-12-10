"""Storico F1 da Kalshi (API pubblica, nessuna chiave): eventi, mercati e prezzi orari (candlesticks)
per le serie F1 per gara. Salva data/kalshi_f1/<serie>/mercati.csv e data/kalshi_f1/<serie>/prezzi/<evento>.csv.gz.
Riprende da dove era rimasto (state/kalshi_f1.json)."""
import os, json, time, gzip, csv, datetime as dt, requests
K = "https://api.elections.kalshi.com/trade-api/v2"
SERIE = os.environ.get("KF_SERIE", "KXF1RACE,KXF1RACEPODIUM,KXF1H2H,KXF1POLE,KXF1POLEPOSITION,KXF1TOP5,KXF1RACETOP5,KXF1TOP10,KXF1RACETOP10,KXF1RETIRE,KXF1H2HLOTP,KXF1FASTESTLAP,KXF1RACESPRINT,KXMOTOGPRACE").split(",")
MAX_MIN = float(os.environ.get("KF_MINUTI", "50"))
ST = "state/kalshi_f1.json"
st = json.load(open(ST)) if os.path.exists(ST) else {"fatti": []}
fatti = set(st["fatti"]); t0 = time.time(); s = requests.Session()
def get(path, **p):
    for k in range(6):
        r = s.get(K + path, params=p, timeout=60)
        if r.status_code == 429:
            time.sleep(2 + 2 * k); continue
        r.raise_for_status(); return r.json()
    r.raise_for_status()
def ts(x): return int(dt.datetime.fromisoformat(x.replace("Z", "+00:00")).timestamp())
for serie in SERIE:
    os.makedirs(f"data/kalshi_f1/{serie}/prezzi", exist_ok=True)
    mercati, cur = [], None
    while True:
        p = {"series_ticker": serie, "limit": 1000}
        if os.environ.get("KF_DA"): p["min_close_ts"] = int(os.environ["KF_DA"])
        if cur: p["cursor"] = cur
        try:
            r = get("/markets", **p)
        except Exception as e:
            print(serie, "errore", e); break
        mercati += r.get("markets", []); cur = r.get("cursor")
        if not cur or not r.get("markets"): break
    if not mercati:
        print(serie, "nessun mercato"); continue
    col = ["ticker", "event_ticker", "title", "yes_sub_title", "subtitle", "open_time", "close_time", "status", "result", "volume_fp", "open_interest_fp", "rules_primary"]
    with open(f"data/kalshi_f1/{serie}/mercati.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=col, extrasaction="ignore"); w.writeheader(); [w.writerow(m) for m in mercati]
    print(serie, len(mercati), "mercati,", len({m['event_ticker'] for m in mercati}), "eventi")
    per_evento = {}
    for m in mercati:
        if m.get("status") in ("finalized", "settled", "closed", "determined"):
            per_evento.setdefault(m["event_ticker"], []).append(m)
    for ev, ms in sorted(per_evento.items()):
        if ev in fatti: continue
        if (time.time() - t0) / 60 > MAX_MIN: break
        righe = []
        for m in ms:
            a, b = ts(m["open_time"]), min(ts(m["close_time"]), int(time.time()))
            try:
                c = get(f"/series/{serie}/markets/{m['ticker']}/candlesticks", start_ts=a, end_ts=b, period_interval=60)
            except Exception as e:
                print(m["ticker"], "errore candele", str(e)[:120]); continue
            for k in c.get("candlesticks", []):
                pr = k.get("price") or {}; yb = k.get("yes_bid") or {}; ya = k.get("yes_ask") or {}
                righe.append([m["ticker"], m.get("yes_sub_title"), k.get("end_period_ts"), pr.get("close_dollars") or pr.get("close"), pr.get("mean_dollars") or pr.get("mean"),
                              yb.get("close_dollars") or yb.get("close"), ya.get("close_dollars") or ya.get("close"), k.get("volume_fp") or k.get("volume"), m.get("result")])
            time.sleep(0.12)
        with gzip.open(f"data/kalshi_f1/{serie}/prezzi/{ev}.csv.gz", "wt", newline="") as f:
            w = csv.writer(f); w.writerow(["ticker", "selezione", "ts", "prezzo_chiusura", "prezzo_medio", "bid", "ask", "volume", "esito"]); w.writerows(righe)
        fatti.add(ev); st["fatti"] = sorted(fatti); json.dump(st, open(ST, "w"))
        print(ev, len(ms), "mercati,", len(righe), "righe")
json.dump(st, open(ST, "w"))
