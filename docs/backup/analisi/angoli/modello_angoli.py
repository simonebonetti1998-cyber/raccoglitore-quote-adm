"""Modello pre-partita per ANGOLI totali (e cartellini gialli) - idea dell'utente: medie che tendono a ripetersi.
Dati reali football-data (mirror xgabora). Solo informazioni disponibili PRIMA della partita.
lambda_casa = media_lega_casa * forza_att_casa(squadra di casa, in casa) * forza_dif_ospite(avversario, in trasferta)
con medie esponenziali (emivita 10 partite) e ritorno verso la media di lega (peso n/(n+K)).
Distribuzione: binomiale negativa, dispersione stimata sul solo periodo di sviluppo.
Split: sviluppo fino a giugno 2019, validazione 2019-07 / 2022-06, test da 2022-07.
"""
import sys, json, numpy as np, pandas as pd
from scipy.stats import nbinom, poisson
VAR = sys.argv[1] if len(sys.argv) > 1 else "Corners"      # "Corners" o "Yellow"
OUT = "/home/claude/angoli"
d = pd.read_csv("/home/claude/raw/Matches.csv", low_memory=False)
d["MatchDate"] = pd.to_datetime(d.MatchDate)
d = d.dropna(subset=[f"Home{VAR}", f"Away{VAR}"]).sort_values("MatchDate").reset_index(drop=True)
d["tot"] = d[f"Home{VAR}"] + d[f"Away{VAR}"]
d["split"] = np.select([d.MatchDate < "2019-07-01", d.MatchDate < "2022-07-01"], ["sviluppo", "validazione"], "test")
cov = d.groupby("Division").agg(partite=("tot", "size"), dal=("MatchDate", "min"), media=("tot", "mean"))

HL, K = 10.0, 8.0
alpha = 1 - 0.5 ** (1 / HL)
state = {}                 # (div, team, ruolo) -> [media_fatti, media_subiti, n]
lg = {}                    # div -> [media casa, media trasferta]
pred = np.zeros((len(d), 2)); nmin = np.zeros(len(d))
for i, r in enumerate(d.itertuples()):
    dv = r.Division
    L = lg.setdefault(dv, [5.5, 4.5] if VAR == "Corners" else [1.8, 2.1])
    h = state.get((dv, r.HomeTeam, "H"), [L[0], L[1], 0]); a = state.get((dv, r.AwayTeam, "A"), [L[1], L[0], 0])
    wh, wa = h[2] / (h[2] + K), a[2] / (a[2] + K)
    att_h = 1 + wh * (h[0] / L[0] - 1); dif_a = 1 + wa * (a[1] / L[0] - 1)
    att_a = 1 + wa * (a[0] / L[1] - 1); dif_h = 1 + wh * (h[1] / L[1] - 1)
    pred[i] = [L[0] * att_h * dif_a, L[1] * att_a * dif_h]; nmin[i] = min(h[2], a[2])
    hc, ac = getattr(r, f"Home{VAR}"), getattr(r, f"Away{VAR}")
    h = [h[0] + alpha * (hc - h[0]), h[1] + alpha * (ac - h[1]), h[2] + 1]
    a = [a[0] + alpha * (ac - a[0]), a[1] + alpha * (hc - a[1]), a[2] + 1]
    state[(dv, r.HomeTeam, "H")], state[(dv, r.AwayTeam, "A")] = h, a
    lg[dv] = [L[0] + 0.01 * (hc - L[0]), L[1] + 0.01 * (ac - L[1])]
d["mu"] = pred.sum(1); d["n_min"] = nmin
e = d[d.n_min >= 5].copy()
dev = e[e.split == "sviluppo"]
# dispersione: Var = mu + mu^2 / r  (metodo dei momenti sui residui di sviluppo)
ex = ((dev.tot - dev.mu) ** 2 - dev.mu).mean(); R = (dev.mu ** 2).mean() / ex if ex > 0 else 1e6
def p_over(mu, line):
    k = int(np.floor(line))
    if R > 1e5: return 1 - poisson.cdf(k, mu)
    p = R / (R + mu); return 1 - nbinom.cdf(k, R, p)
lines = [8.5, 9.5, 10.5] if VAR == "Corners" else [3.5, 4.5, 5.5]
res, cal = [], []
for sp in ["sviluppo", "validazione", "test"]:
    s = e[e.split == sp]
    lgm = s.groupby("Division").tot.transform("mean")           # riferimento ingenuo: media di lega (con il senno di poi)
    row = {"insieme": sp, "partite": len(s), "MAE_modello": (s.tot - s.mu).abs().mean(), "MAE_media_lega": (s.tot - lgm).abs().mean(),
           "corr_mu_reale": np.corrcoef(s.mu, s.tot)[0, 1]}
    for L in lines:
        p = p_over(s.mu.to_numpy(), L); y = (s.tot > L).astype(int).to_numpy()
        pl = np.array([p_over(m, L) for m in lgm.to_numpy()])
        row[f"Brier_O{L}"] = ((p - y) ** 2).mean(); row[f"Brier_lega_O{L}"] = ((pl - y) ** 2).mean()
        if sp == "test":
            b = pd.cut(p, [0, .3, .4, .5, .6, .7, .8, 1])
            c = pd.DataFrame({"fascia": b, "p": p, "y": y}).groupby("fascia", observed=True).agg(n=("y", "size"), prevista=("p", "mean"), reale=("y", "mean"))
            c["linea"] = L; cal.append(c.reset_index())
    res.append(row)
res = pd.DataFrame(res); cal = pd.concat(cal)
e[["Division", "MatchDate", "HomeTeam", "AwayTeam", "tot", "mu", "split"]].to_csv(f"{OUT}/previsioni_{VAR}.csv", index=False)
pd.set_option("display.width", 220)
print(f"Variabile: {VAR} | dispersione r = {R:.1f} | partite valutate {len(e)}")
print(cov.sort_values("partite", ascending=False).head(12).to_string())
print(res.round(4).to_string()); print(cal.round(3).to_string())
json.dump({"r": R, "risultati": res.to_dict("records")}, open(f"{OUT}/riepilogo_{VAR}.json", "w"), indent=1, default=float)
