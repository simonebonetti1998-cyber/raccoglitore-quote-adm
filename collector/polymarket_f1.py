"""Storico F1 da Polymarket (API pubbliche gamma + clob, nessuna chiave). Cerca eventi F1 chiusi,
salva l'elenco mercati e la serie storica dei prezzi (fidelity 60 min) di ogni esito.
data/polymarket_f1/eventi.csv, data/polymarket_f1/prezzi/<event_id>.csv.gz ; stato in state/polymarket_f1.json"""
import os, json, time, gzip, csv, requests
G = "https://gamma-api.polymarket.com"; C = "https://clob.polymarket.com"
s = requests.Session(); s.headers.update({"Accept-Encoding": "gzip", "User-Agent": "ricerca-quote/1.0"})
ST = "state/polymarket_f1.json"; st = json.load(open(ST)) if os.path.exists(ST) else {"fatti": []}
fatti = set(st["fatti"]); t0 = time.time(); MAX_MIN = float(os.environ.get("PM_MINUTI", "45"))
os.makedirs("data/polymarket_f1/prezzi", exist_ok=True)
def get(url, **p):
    for k in range(5):
        r = s.get(url, params=p, timeout=60)
        if r.status_code == 429: time.sleep(3 + 3 * k); continue
        r.raise_for_status(); return r.json()
    r.raise_for_status()
eventi = {}
for tag in ["formula-1", "f1", "formula1", "motorsports"]:
    off = 0
    while True:
        try:
            r = get(f"{G}/events", tag_slug=tag, closed="true", limit=50, offset=off)
        except Exception as e:
            print(tag, "errore", e); break
        if not r: break
        for e in r: eventi[e["id"]] = e
        off += 50
        if len(r) < 50 or off > 3000: break
# filtro: solo F1
ev = {k: e for k, e in eventi.items() if any(x in (e.get("title", "") + e.get("slug", "")).lower() for x in ["grand prix", "f1", "formula 1", "gp "])}
with open("data/polymarket_f1/eventi.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["event_id", "slug", "title", "start", "end", "n_mercati"])
    for k, e in sorted(ev.items(), key=lambda kv: kv[1].get("endDate") or ""):
        w.writerow([k, e.get("slug"), e.get("title"), e.get("startDate"), e.get("endDate"), len(e.get("markets", []))])
print("eventi F1 trovati", len(ev), "su", len(eventi))
SOLO = os.environ.get("PM_FILTRO", "")
for k, e in sorted(ev.items(), key=lambda kv: kv[1].get("endDate") or "", reverse=True):
    if SOLO and not any(x.strip().lower() in e.get("title", "").lower() for x in SOLO.split(",")): continue
    if k in fatti and os.path.exists(f"data/polymarket_f1/prezzi/{k}.csv.gz") and os.path.getsize(f"data/polymarket_f1/prezzi/{k}.csv.gz") > 200: continue
    if (time.time() - t0) / 60 > MAX_MIN: break
    righe = []
    for m in e.get("markets", []):
        try:
            toks = json.loads(m.get("clobTokenIds") or "[]"); outs = json.loads(m.get("outcomes") or "[]"); prz = json.loads(m.get("outcomePrices") or "[]")
        except Exception:
            continue
        for tok, out, fin in zip(toks, outs, prz):
            if out.lower() != "yes" and len(outs) == 2 and outs[0].lower() == "yes":
                continue                      # per mercati Si/No tengo solo il Si
            import datetime as _dt
            fine = int(_dt.datetime.fromisoformat((e.get("endDate") or e.get("closedTime") or "2026-12-31T00:00:00Z").replace("Z", "+00:00")).timestamp())
            inizio = fine - 21 * 86400
            storia = []
            for a in range(inizio, fine, 6 * 86400):
                try:
                    h = get(f"{C}/prices-history", market=tok, startTs=a, endTs=min(a + 6 * 86400, fine), fidelity=60)
                    storia += h.get("history", [])
                except Exception as ex:
                    print("errore storia", str(ex)[:100])
                time.sleep(0.12)
            for pt in storia:
                righe.append([k, m.get("question"), m.get("groupItemTitle"), out, pt.get("t"), pt.get("p"), fin, m.get("volume")])
            time.sleep(0.15)
    with gzip.open(f"data/polymarket_f1/prezzi/{k}.csv.gz", "wt", newline="") as f:
        w = csv.writer(f); w.writerow(["event_id", "domanda", "selezione", "esito_nome", "ts", "prezzo", "prezzo_finale", "volume"]); w.writerows(righe)
    fatti.add(k); st["fatti"] = sorted(fatti); json.dump(st, open(ST, "w"))
    print(e.get("title"), len(e.get("markets", [])), "mercati,", len(righe), "righe")
json.dump(st, open(ST, "w"))
