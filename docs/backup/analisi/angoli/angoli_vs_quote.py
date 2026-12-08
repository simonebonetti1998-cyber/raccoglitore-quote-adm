"""Confronto modello angoli (previsioni_Corners.csv, Serie A) con le linee angoli dei bookmaker (censimento OddsPapi).
- media angoli 'implicita' nelle quote Pinnacle (chiusura, senza margine), con binomiale negativa r=52,7
- chi prevede meglio gli angoli reali: modello o mercato? Il modello aggiunge qualcosa al mercato?
- test scommesse: miglior quota ADM a 3h dove il modello vede valore (>5%), esito reale e CLV
Uso: python angoli_vs_quote.py <cartella uscita classifica (best.pkl)> <censimento csv dir> <catalogo> <uscita>
"""
import sys, glob, json, re
import numpy as np, pandas as pd
from scipy.stats import nbinom
from scipy.optimize import minimize_scalar

OUTC, CENS, CAT, OUT = sys.argv[1:5]
R = 52.701759737614395
cat = {str(x["marketId"]): x for x in json.load(open(CAT))}
fr = [pd.read_csv(f, dtype={"esito": str, "market_id": str, "partita": str}, low_memory=False)
      for f in glob.glob(f"{CENS}/**/*.csv.gz", recursive=True)]
d = pd.concat(fr, ignore_index=True)
d = d[(d.tipo == "totals-corners") & (d.periodo == "fulltime")].copy()
d["linea"] = d.market_id.map(lambda m: float(cat[m]["handicap"]))
for c in ["quota_3h", "quota_chiusura"]:
    d[c] = pd.to_numeric(d[c], errors="coerce")


def p_over(mu, line):
    return 1 - nbinom.cdf(np.floor(line), R, R / (R + mu))


# Pinnacle senza margine (2 esiti: power ~ proporzionale, uso power)
def fair(qo, qu):
    lo, hi = 0.2, 5.0
    for _ in range(60):
        k = (lo + hi) / 2
        s = qo ** -k + qu ** -k
        lo, hi = (k, hi) if s >= 1 else (lo, k)
    return qo ** -k / (qo ** -k + qu ** -k)


pin = d[d.bookmaker == "pinnacle"].pivot_table(index=["partita", "linea"], columns="esito", values="quota_chiusura").dropna()
pin = pin[(pin.Over > 1) & (pin.Under > 1)]
pin["p_over"] = [fair(o, u) for o, u in zip(pin.Over, pin.Under)]
pin = pin.reset_index()
mkt = []
for pid, g in pin.groupby("partita"):
    w = np.exp(-((g.p_over - 0.5) ** 2) / 0.02)               # pesa di piu' le linee vicine al 50%
    f = lambda mu: float((w * (p_over(mu, g.linea.values) - g.p_over.values) ** 2).sum())
    mu = minimize_scalar(f, bounds=(4, 18), method="bounded").x
    main = g.iloc[(g.p_over - 0.5).abs().argmin()]
    mkt.append({"partita": pid, "mu_mercato": mu, "linea_principale": main.linea, "n_linee": len(g)})
mkt = pd.DataFrame(mkt)
info = d.drop_duplicates("partita")[["partita", "inizio", "casa", "ospite"]]
mkt = mkt.merge(info, on="partita")
mkt["data"] = pd.to_datetime(mkt.inizio, utc=True).dt.tz_convert("Europe/Rome").dt.date.astype(str)

FD = ['Atalanta', 'Bologna', 'Cagliari', 'Como', 'Cremonese', 'Fiorentina', 'Frosinone', 'Genoa', 'Inter', 'Juventus', 'Lazio',
      'Lecce', 'Milan', 'Monza', 'Napoli', 'Parma', 'Pisa', 'Roma', 'Sassuolo', 'Torino', 'Udinese', 'Venezia', 'Verona',
      'Empoli', 'Salernitana', 'Spezia', 'Sampdoria']


def nome(s):
    tok = re.split(r"\W+", s)
    for n in FD:
        if n in tok:
            return n
    return s


mkt["HomeTeam"] = mkt.casa.map(nome); mkt["AwayTeam"] = mkt.ospite.map(nome)
mod = pd.read_csv("/home/claude/angoli/previsioni_Corners.csv")
mod = mod[mod.Division == "I1"]
m = mkt.merge(mod, on=["HomeTeam", "AwayTeam"], how="inner")
m = m[(pd.to_datetime(m.MatchDate) - pd.to_datetime(m.data)).dt.days.abs() <= 2]
# correzione del modello verso la media di lega gia' applicata? (beta 0,42) -> la applico qui sulla media mobile di lega
lega = mod.set_index(pd.to_datetime(mod.MatchDate)).sort_index().tot.rolling("365D").mean()
m["media_lega"] = [lega[:pd.Timestamp(x)].iloc[-1] for x in m.MatchDate]
m["mu_modello"] = m.media_lega + 0.42 * (m.mu - m.media_lega)

res = {"partite_con_linee": int(len(mkt)), "partite_con_angoli_reali": int(len(m))}
if len(m) >= 20:
    for c in ["mu_mercato", "mu_modello", "media_lega"]:
        res[f"MAE_{c}"] = float((m[c] - m.tot).abs().mean())
        res[f"corr_{c}"] = float(np.corrcoef(m[c], m.tot)[0, 1])
        res[f"sd_{c}"] = float(m[c].std())
    res["corr_modello_mercato"] = float(np.corrcoef(m.mu_modello, m.mu_mercato)[0, 1])
    X = np.column_stack([np.ones(len(m)), m.mu_mercato, m.mu_modello - m.mu_mercato])
    beta, *_ = np.linalg.lstsq(X, m.tot.values, rcond=None)
    resid = m.tot.values - X @ beta
    se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * resid.var(ddof=3))
    res["regr_coef_differenza_modello"] = float(beta[2]); res["regr_se"] = float(se[2])
res["sd_mu_mercato_tutte"] = float(mkt.mu_mercato.std())
res["media_mu_mercato"] = float(mkt.mu_mercato.mean())

# test scommesse sulle quote ADM (miglior quota a 3h, filtro mercato sbagliato gia' applicato in best.pkl)
best = pd.read_pickle(f"{OUTC}/best.pkl")
b = best[(best.tipo == "totals-corners") & (best.periodo == "fulltime")].copy()
b["linea_n"] = b.market_id.map(lambda x: float(cat[x]["handicap"]))
b = b.merge(m[["partita", "mu_modello", "mu_mercato", "tot"]], on="partita", how="inner")
po = p_over(b.mu_modello.values, b.linea_n.values)
b["p_mod"] = np.where(b.esito == "Over", po, 1 - po)
b["val_mod"] = b.quota_3h * b.p_mod - 1
b["vinta"] = np.where(b.esito == "Over", b.tot > b.linea_n, b.tot < b.linea_n)
b["profitto"] = np.where(b.vinta, b.quota_3h - 1, -1.0)
sel = b[b.val_mod > 0.05]
res["scommesse_modello"] = int(len(sel)); res["partite_scommesse"] = int(sel.partita.nunique())
if len(sel):
    res["roi_modello"] = float(sel.profitto.mean()); res["clv_modello"] = float(sel.clv.mean())
    res["vinte_pct"] = float(sel.vinta.mean()); res["quota_media"] = float(sel.quota_3h.mean())
res["clv_tutte_angoli"] = float(b.clv.mean()) if len(b) else None
# linee ADM rispetto a Pinnacle: margine e scarto della linea principale
m.to_csv(f"{OUT}/angoli_mercato_vs_modello.csv", index=False)
mkt.to_csv(f"{OUT}/angoli_media_implicita.csv", index=False)
json.dump(res, open(f"{OUT}/angoli_vs_quote.json", "w"), indent=1)
print(json.dumps(res, indent=1))
