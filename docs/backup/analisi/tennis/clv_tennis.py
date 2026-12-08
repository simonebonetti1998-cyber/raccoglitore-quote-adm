"""Test CLV sul tennis Challenger: i prezzi dei listini ADM dell'utente battono la chiusura di Pinnacle?
Per ogni partita e listino, al momento della decisione T (H ore prima dell'inizio):
  prezzo ADM disponibile a T  vs  probabilita' di chiusura Pinnacle (ultimo prezzo prima dell'inizio, senza margine).
  CLV = prezzo ADM x prob. chiusura - 1. Positivo = prezzo migliore del "giusto" (secondo Pinnacle a chiusura).
Regola candidata: punta quando il prezzo ADM a T supera la probabilita' Pinnacle *a T* (senza margine) di una soglia.
Solo quote tra 1,30 e 2,50 (scelta dell'utente: niente sfavoriti a quote alte).
Uso: python3 clv_tennis.py <cartella data/oddspapi_tennis> [ore_prima=3]
"""
import sys, glob, numpy as np, pandas as pd
SRC = sys.argv[1]; H = float(sys.argv[2]) if len(sys.argv) > 2 else 3
RNG = np.random.default_rng(5)
d = pd.concat([pd.read_csv(f) for f in glob.glob(f"{SRC}/**/*.csv.gz", recursive=True)])
d["ts"] = pd.to_datetime(d.ts_fornitore_utc, utc=True, format="mixed", errors="coerce")
d["kick"] = pd.to_datetime(d.data_ora_evento_utc, utc=True, format="mixed", errors="coerce")
d = d.dropna(subset=["ts", "kick", "quota"]).sort_values("ts")
d = d[d.ts < d.kick]                                   # solo prezzi pre-partita
d["selezione"] = d.selezione.astype(str).replace({"121": "1", "122": "2"})   # id OddsPapi del mercato 121

def last_before(g, t):
    g = g[g.ts <= t]
    return g.groupby("selezione").quota.last() if len(g) else None

righe = []
for fid, g in d.groupby("event_id_fonte"):
    kick = g.kick.iloc[0]; T = kick - pd.Timedelta(hours=H)
    pin = g[g.bookmaker == "pinnacle"]
    close = last_before(pin, kick)
    pinT = last_before(pin, T)
    if close is None or pinT is None or set(close.index) != {"1", "2"} or set(pinT.index) != {"1", "2"}:
        continue
    pc = (1 / close) / (1 / close).sum(); pt = (1 / pinT) / (1 / pinT).sum()
    for bk, gb in g[g.bookmaker != "pinnacle"].groupby("bookmaker"):
        q = last_before(gb, T)
        if q is None or set(q.index) != {"1", "2"}:
            continue
        for s in ["1", "2"]:
            righe.append({"partita": fid, "torneo": g.campionato.iloc[0], "inizio": kick, "listino": bk, "esito": s,
                          "quota": q[s], "p_pin_T": pt[s], "p_pin_chiusura": pc[s],
                          "valore_vs_pin_T": q[s] * pt[s] - 1, "clv": q[s] * pc[s] - 1,
                          "margine_listino": (1 / q).sum() - 1})
r = pd.DataFrame(righe)
# controllo "partita/mercato sbagliato": il listino senza margine deve stare entro 5 punti da Pinnacle a T
r["p_adm"] = (1 / r.quota) / (1 + r.margine_listino)
r["gap"] = (r.p_adm - r.p_pin_T).abs()
scartati = int((r.gap > 0.05).sum())
r = r[r.gap <= 0.05]
print(f"Scartati come partita sbagliata: {scartati}")
r = r[(r.quota >= 1.30) & (r.quota <= 2.50)]
def boot(x, cl):
    """IC 95% ricampionando le partite (piu' scommesse sulla stessa partita non sono indipendenti)."""
    g = pd.DataFrame({"x": x, "c": cl}).groupby("c").x.agg(["sum", "count"]); s, n = g["sum"].to_numpy(), g["count"].to_numpy()
    if len(s) < 5: return np.nan, np.nan
    i = RNG.integers(0, len(s), (2000, len(s))); m = s[i].sum(1) / n[i].sum(1)
    return np.percentile(m, 2.5) * 100, np.percentile(m, 97.5) * 100
out = []
for nome, m in [("tutti i prezzi ADM (riferimento)", np.ones(len(r), bool))] + \
               [(f"valore vs Pinnacle a T > {t:.0%}", r.valore_vs_pin_T > t) for t in [0.0, 0.01, 0.02, 0.03, 0.05]]:
    s = r[m]
    if len(s) == 0: continue
    lo, hi = boot(s.clv.to_numpy(), s.partita.to_numpy())
    out.append({"selezione": nome, "scommesse": len(s), "partite": s.partita.nunique(), "clv_medio_%": s.clv.mean() * 100,
                "ic_lo": lo, "ic_hi": hi, "quota_media": s.quota.mean()})
out = pd.DataFrame(out)
per_listino = r.groupby("listino").agg(prezzi=("clv", "size"), clv_medio_pct=("clv", lambda x: x.mean() * 100),
                                       margine_medio_pct=("margine_listino", lambda x: x.mean() * 100),
                                       quota_sopra_pin_T_pct=("valore_vs_pin_T", lambda x: (x > 0).mean() * 100))
pd.set_option("display.width", 200)
print(f"Partite con Pinnacle completo: {r.partita.nunique()} | decisione {H:g} ore prima")
print(out.round(2).to_string()); print(per_listino.round(2).to_string())
r.to_csv(f"/home/claude/tennis/out/clv_righe_{H:g}h.csv", index=False); out.to_csv(f"/home/claude/tennis/out/clv_sintesi_{H:g}h.csv", index=False)
