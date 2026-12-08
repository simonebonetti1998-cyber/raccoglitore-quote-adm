"""Test pista TENNIS: un modello Elo per superficie batte le quote ATP?
Dati: file annuali tennis-data.co.uk (mirror GitHub edouardthom/ATPBetting), ATP 2000-2018, manca il 2014.
Split temporale: sviluppo 2003-2010 (2000-2002 solo riscaldamento Elo), validazione 2011-2013, test 2015-2018.
Ritiri e walkover: esclusi dalla valutazione delle scommesse (regole di liquidazione diverse tra bookmaker),
ma usati per aggiornare l'Elo solo se la partita e' 'Completed'.
"""
import glob, json, re, numpy as np, pandas as pd
from collections import defaultdict
RNG = np.random.default_rng(11)
OUT = "/home/claude/tennis/out"; import os; os.makedirs(OUT, exist_ok=True)

frames = []
for f in sorted(glob.glob("/home/claude/tennis/raw/atpb_*.xls*")):
    x = pd.read_excel(f)
    x["anno_file"] = int(re.search(r"(\d{4})", f).group(1))
    frames.append(x)
d = pd.concat(frames, ignore_index=True)
d["Date"] = pd.to_datetime(d.Date, errors="coerce")
d = d.dropna(subset=["Date", "Winner", "Loser"]).sort_values(["Date", "ATP", "Round"]).reset_index(drop=True)
d["Comment"] = d.Comment.astype(str).str.strip()
d["Surface"] = d.Surface.astype(str).str.strip()
for c in ["B365W", "B365L", "PSW", "PSL", "WRank", "LRank"]:
    d[c] = pd.to_numeric(d[c], errors="coerce")
# livello torneo (i nomi cambiano negli anni)
lv = d.Series.astype(str).str.strip()
d["livello"] = np.select([lv.eq("Grand Slam"), lv.str.contains("Masters"), lv.isin(["ATP500", "International Gold"]),
                          lv.isin(["ATP250", "International"])], ["Slam", "Masters", "500", "250"], "Altro")

# ---------------------------------------------------------------- Elo sequenziale
def k_factor(n):
    return 250.0 / (n + 5) ** 0.4          # come FiveThirtyEight: piu' partite, meno movimento
elo, elo_s = defaultdict(lambda: 1500.0), defaultdict(lambda: 1500.0)
n, n_s = defaultdict(int), defaultdict(int)
pre = np.zeros((len(d), 4)); cnt = np.zeros((len(d), 2))
for i, r in enumerate(d.itertuples()):
    w, l, s = r.Winner, r.Loser, r.Surface
    pre[i] = [elo[w], elo[l], elo_s[(w, s)], elo_s[(l, s)]]
    cnt[i] = [min(n[w], n[l]), min(n_s[(w, s)], n_s[(l, s)])]
    if r.Comment != "Completed":
        continue
    for E, N, a, b in [(elo, n, w, l), (elo_s, n_s, (w, s), (l, s))]:
        pw = 1 / (1 + 10 ** ((E[b] - E[a]) / 400))
        ka, kb = k_factor(N[a]), k_factor(N[b])
        E[a] += ka * (1 - pw); E[b] -= kb * (1 - pw)
        N[a] += 1; N[b] += 1
d[["eloW", "eloL", "eloSW", "eloSL"]] = pre
d[["n_min", "n_min_s"]] = cnt
p_all = 1 / (1 + 10 ** ((d.eloL - d.eloW) / 400))
p_sur = 1 / (1 + 10 ** ((d.eloSL - d.eloSW) / 400))
d["anno"] = d.Date.dt.year
d["split"] = np.select([d.anno <= 2002, d.anno <= 2010, d.anno <= 2013], ["riscaldamento", "sviluppo", "validazione"], "test")

# peso tra Elo generale e Elo superficie: scelto SOLO sullo sviluppo
dev = (d.split == "sviluppo") & (d.Comment == "Completed") & (d.n_min >= 10)
best_w, best_ll = None, 9
for wgt in np.linspace(0, 1, 11):
    p = wgt * p_sur + (1 - wgt) * p_all
    ll = -np.log(p[dev]).mean()
    if ll < best_ll: best_w, best_ll = wgt, ll
d["p_elo"] = best_w * p_sur + (1 - best_w) * p_all      # prob. che vinca il vincitore reale

# probabilita' di mercato senza margine (proporzionale; in un mercato a 2 esiti power e Shin sono molto vicini)
for b in ["PS", "B365"]:
    q1, q2 = 1 / d[f"{b}W"], 1 / d[f"{b}L"]
    d[f"p_{b}"] = q1 / (q1 + q2)
    d[f"ovr_{b}"] = q1 + q2 - 1
ok = (d.Comment == "Completed") & (d.n_min >= 10) & d.p_PS.notna() & d.p_B365.notna() & (d.ovr_B365 > 0) & (d.ovr_B365 < 0.2)
e = d[ok & (d.split != "riscaldamento")].copy()

# ---------------------------------------------------------------- 1) calibrazione (log-loss, Brier)
cal = []
for sp in ["sviluppo", "validazione", "test"]:
    s = e[e.split == sp]
    for nome, col in [("Elo per superficie", "p_elo"), ("Pinnacle senza margine", "p_PS"), ("Bet365 senza margine", "p_B365")]:
        p = s[col].clip(1e-6, 1 - 1e-6)
        cal.append({"insieme": sp, "modello": nome, "partite": len(s), "log_loss": -np.log(p).mean(),
                    "brier": ((1 - p) ** 2).mean()})
cal = pd.DataFrame(cal); cal.to_csv(f"{OUT}/calibrazione.csv", index=False)

# ---------------------------------------------------------------- 2) l'Elo aggiunge informazione al mercato?
from sklearn.linear_model import LogisticRegression
lg = lambda p: np.log(p / (1 - p))
stack = []
for sp in ["sviluppo", "validazione", "test"]:
    s = e[e.split == sp]
    # orientamento casuale: metà delle righe dal punto di vista del perdente
    flip = RNG.random(len(s)) < 0.5
    y = np.where(flip, 0, 1)
    pm = np.where(flip, 1 - s.p_PS, s.p_PS); pe = np.where(flip, 1 - s.p_elo, s.p_elo)
    lr = LogisticRegression(C=1e6).fit(np.column_stack([lg(pm), lg(pe)]), y)
    stack.append({"insieme": sp, "peso_mercato": lr.coef_[0][0], "peso_elo": lr.coef_[0][1]})
stack = pd.DataFrame(stack)

# ---------------------------------------------------------------- 3) ROI teorico: punto dove l'Elo vede valore
def boot(r, B=2000):
    r = np.asarray(r); idx = RNG.integers(0, len(r), (B, len(r))); m = r[idx].mean(1)
    return np.percentile(m, 2.5) * 100, np.percentile(m, 97.5) * 100
def bets(s, t, price):
    """Per ogni partita valuta entrambi i giocatori: punta se p_elo * quota - 1 > t (al massimo un lato)."""
    evW = s.p_elo * s[f"{price}W"] - 1; evL = (1 - s.p_elo) * s[f"{price}L"] - 1
    bw, bl = (evW > t) & (evW >= evL), (evL > t) & (evL > evW)
    r = np.concatenate([s[f"{price}W"][bw] - 1, -np.ones(bl.sum())])
    fav = np.concatenate([(s.p_PS[bw] >= 0.5), ((1 - s.p_PS[bl]) >= 0.5)])
    lvl = np.concatenate([s.livello[bw], s.livello[bl]])
    return r, fav, lvl
roi = []
for sp in ["sviluppo", "validazione", "test"]:
    s = e[e.split == sp]
    for price in ["B365", "PS"]:
        for t in [0.0, 0.03, 0.05, 0.10, 0.15, 0.20]:
            r, fav, lvl = bets(s, t, price)
            if len(r) < 30: continue
            lo, hi = boot(r)
            roi.append({"insieme": sp, "prezzo": price, "soglia": t, "scommesse": len(r), "roi": r.mean() * 100, "ic_lo": lo, "ic_hi": hi})
roi = pd.DataFrame(roi); roi.to_csv(f"{OUT}/roi_soglie.csv", index=False)
# soglia scelta sullo sviluppo (Bet365, il prezzo realmente giocabile)
dv = roi[(roi.insieme == "sviluppo") & (roi.prezzo == "B365")]
T = float(dv.sort_values("roi", ascending=False).soglia.iloc[0])
# dettaglio per livello torneo e favorito/sfavorito alla soglia scelta
det = []
for sp in ["sviluppo", "validazione", "test"]:
    s = e[e.split == sp]
    r, fav, lvl = bets(s, T, "B365")
    for nome, m in [("tutte", np.ones(len(r), bool)), ("favoriti", fav), ("sfavoriti", ~fav)] + [(f"livello {x}", lvl == x) for x in ["Slam", "Masters", "500", "250"]]:
        if m.sum() < 30: continue
        lo, hi = boot(r[m])
        det.append({"insieme": sp, "gruppo": nome, "scommesse": int(m.sum()), "roi": r[m].mean() * 100, "ic_lo": lo, "ic_hi": hi})
det = pd.DataFrame(det); det.to_csv(f"{OUT}/roi_dettaglio.csv", index=False)

# ---------------------------------------------------------------- 4) controllo: puntare sempre sul favorito / sfavorito (bias favorito-sfavorito)
flb = []
for sp in ["sviluppo", "validazione", "test"]:
    s = e[e.split == sp]
    favW = s.p_B365 >= 0.5
    r_fav = np.where(favW, s.B365W - 1, -1.0); r_dog = np.where(~favW, s.B365W - 1, -1.0)
    flb.append({"insieme": sp, "roi_sempre_favorito": r_fav.mean() * 100, "roi_sempre_sfavorito": r_dog.mean() * 100,
                "margine_B365": s.ovr_B365.mean() * 100, "margine_PS": s.ovr_PS.mean() * 100})
flb = pd.DataFrame(flb)

summary = {"partite_totali": int(len(d)), "partite_valutate": int(len(e)), "per_split": e.split.value_counts().to_dict(),
           "anni": sorted(d.anno.unique().tolist()), "peso_superficie": best_w, "soglia_scelta_sviluppo": T,
           "ritiri_walkover_esclusi": int((d.Comment != "Completed").sum()), "commenti": d.Comment.value_counts().to_dict(),
           "livelli": e.livello.value_counts().to_dict()}
json.dump(summary, open(f"{OUT}/riepilogo.json", "w"), indent=1, default=str)
pd.set_option("display.width", 200)
print(json.dumps(summary, indent=1, default=str)); print(cal.round(4).to_string()); print(stack.round(3).to_string())
print(roi.round(2).to_string()); print(det.round(2).to_string()); print(flb.round(2).to_string())

# ---------------------------------------------------------------- 5) partite "poco seguite": entrambi oltre il 100 del ranking
low = e[(e.WRank > 100) & (e.LRank > 100)]
extra = []
for sp in ["sviluppo", "validazione", "test"]:
    s = low[low.split == sp]
    if len(s) < 50: continue
    flip = RNG.random(len(s)) < 0.5
    y = np.where(flip, 0, 1)
    pm = np.where(flip, 1 - s.p_PS, s.p_PS); pe = np.where(flip, 1 - s.p_elo, s.p_elo)
    lr = LogisticRegression(C=1e6).fit(np.column_stack([lg(pm), lg(pe)]), y)
    r, fav, lvl = bets(s, T, "B365")
    lo, hi = boot(r) if len(r) > 30 else (np.nan, np.nan)
    extra.append({"insieme": sp, "partite": len(s), "logloss_elo": -np.log(s.p_elo).mean(), "logloss_PS": -np.log(s.p_PS).mean(),
                  "peso_elo": lr.coef_[0][1], "scommesse": len(r), "roi_B365": r.mean() * 100, "ic_lo": lo, "ic_hi": hi,
                  "margine_B365": s.ovr_B365.mean() * 100})
extra = pd.DataFrame(extra); extra.to_csv(f"{OUT}/poco_seguite.csv", index=False)
print(extra.round(3).to_string())
cal.to_csv(f"{OUT}/calibrazione.csv", index=False); stack.to_csv(f"{OUT}/stack.csv", index=False); flb.to_csv(f"{OUT}/favorito_sfavorito.csv", index=False)
