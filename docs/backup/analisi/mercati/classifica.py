"""Classifica di TUTTI i tipi di mercato (tipo + periodo) dal censimento Serie A OddsPapi.
Per ogni mercato:
  - margine mediano dei listini ADM dell'utente (quote a 3h, mercati completi)
  - con Pinnacle: CLV della miglior quota ADM a 3h contro la chiusura Pinnacle senza margine (metodo power),
    % di volte sopra il giusto, regola 'quota ADM a 3h sopra il giusto di Pinnacle a 3h'
  - senza Pinnacle: solo confronto con il consenso dei listini ADM (descrittivo)
Filtri: quote 1,30-2,50; 'mercato sbagliato' = probabilita' senza margine del listino lontana piu' di 0,05
da Pinnacle a 3h su almeno un esito -> scartato. IC al 95% con bootstrap a grappoli per partita.
Uso: python classifica.py <cartella censimento> <catalogo mercati json> <uscita>
"""
import sys, glob, json, os
import numpy as np, pandas as pd

CART, CAT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
ADM = {"sisal.it", "goldbet.it", "admiralbet.it", "netbet.it", "leovegas.it", "eurobet.it", "quigioco.it"}
QMIN, QMAX, GAP = 1.30, 2.50, 0.05
MIN_PARTITE, MIN_QUOTE = 30, 100
rng = np.random.default_rng(7)

cat = {str(x["marketId"]): x for x in json.load(open(CAT))}
fr = []
for f in sorted(glob.glob(f"{CART}/**/*.csv.gz", recursive=True)):
    fr.append(pd.read_csv(f, dtype={"linea": str, "esito": str, "market_id": str, "partita": str}, low_memory=False))
d = pd.concat(fr, ignore_index=True)
if os.environ.get("TORNEO"):
    d = d[d.torneo == os.environ["TORNEO"]]
d = d.drop_duplicates(["partita", "bookmaker", "market_id", "esito"], keep="last")
for c in ["quota_24h", "quota_3h", "quota_chiusura"]:
    d[c] = pd.to_numeric(d[c], errors="coerce")
d["lung"] = d["market_id"].map(lambda m: cat.get(m, {}).get("marketLength", np.nan))
d["linea"] = d["market_id"].map(lambda m: cat.get(m, {}).get("handicap", np.nan))
# alcuni mercati hanno esiti che si sovrappongono (doppia chance: somma 2). Somma attesa stimata da Pinnacle per tipo.
_pz = d[(d.bookmaker == "pinnacle") & d.quota_chiusura.gt(1)].groupby(["partita", "market_id", "tipo"]).agg(
    s=("quota_chiusura", lambda q: (1 / q).sum()), n=("esito", "size")).reset_index()
_pz = _pz.merge(d[["market_id", "lung"]].drop_duplicates(), on="market_id")
_pz = _pz[_pz.n == _pz.lung]
somma_tipo = _pz.groupby("tipo").s.median().round().clip(lower=1)
d["somma"] = d.tipo.map(somma_tipo).fillna(1.0)
print("tipi con somma diversa da 1:", somma_tipo[somma_tipo != 1].to_dict())
print("righe", len(d), "partite", d.partita.nunique(), "listini", sorted(d.bookmaker.unique()))


def devig(df, col):
    """Probabilita' senza margine (metodo power) e margine, solo per mercati completi."""
    g = df.groupby(["partita", "bookmaker", "market_id"])
    ok = df[col].gt(1.0)
    n = ok.groupby([df.partita, df.bookmaker, df.market_id]).transform("sum")
    comp = (n == df["lung"]) & ok
    x = df[comp].copy()
    code = x.groupby(["partita", "bookmaker", "market_id"]).ngroup().values
    lq = np.log(x[col].values)
    S = np.bincount(code, x["somma"].values) / np.bincount(code)          # somma attesa delle probabilita' (1, o 2 per doppia chance)
    marg = np.bincount(code, 1 / x[col].values) / S - 1
    lo, hi = np.full(code.max() + 1, 0.2), np.full(code.max() + 1, 5.0)
    for _ in range(50):
        k = (lo + hi) / 2
        s = np.bincount(code, np.exp(-k[code] * lq))
        hi = np.where(s < S, k, hi); lo = np.where(s >= S, k, lo)
    k = (lo + hi) / 2
    p = np.exp(-k[code] * lq); p = p / np.bincount(code, p)[code] * S[code]
    out = pd.Series(np.nan, index=df.index); out[x.index] = p
    m = pd.Series(np.nan, index=df.index); m[x.index] = marg[code]
    return out, m


d["p3"], d["marg3"] = devig(d, "quota_3h")
d["pc"], _ = devig(d, "quota_chiusura")

KEY = ["partita", "market_id", "esito"]
pin = d[d.bookmaker == "pinnacle"][KEY + ["p3", "pc", "quota_3h", "quota_chiusura", "marg3"]].rename(
    columns={"p3": "pin_p3", "pc": "pin_pc", "quota_3h": "pin_q3", "quota_chiusura": "pin_qc", "marg3": "pin_marg"})
adm = d[d.bookmaker.isin(ADM)].copy()

# margini ADM per tipo+periodo (un valore per partita/listino/mercato)
mg = adm.dropna(subset=["marg3"]).drop_duplicates(["partita", "bookmaker", "market_id"])
marg_tab = mg.groupby(["tipo", "periodo"]).agg(margine_adm=("marg3", "median"), n_mercati_adm=("marg3", "size"),
                                                 partite_adm=("partita", "nunique"))
pm = d[(d.bookmaker == "pinnacle")].dropna(subset=["marg3"]).drop_duplicates(["partita", "market_id"])
marg_pin = pm.groupby(["tipo", "periodo"]).agg(margine_pin=("marg3", "median"))
listini_tab = mg.groupby(["tipo", "periodo"]).bookmaker.nunique().rename("listini_adm")

# controllo 'mercato sbagliato' per listino
a = adm.dropna(subset=["p3"]).merge(pin, on=KEY, how="left")
a["scarto"] = (a.p3 - a.pin_p3).abs()
gmax = a.groupby(["partita", "bookmaker", "market_id"]).scarto.transform("max")
a["con_pin"] = a.groupby(["partita", "bookmaker", "market_id"]).pin_p3.transform(lambda s: s.notna().all())
a_pin = a[a.con_pin & (gmax <= GAP) & a.pin_pc.notna()].copy()
a_scart = a[a.con_pin & (gmax > GAP)]
scartati = a_scart.drop_duplicates(["partita", "bookmaker", "market_id"]).groupby(["tipo", "periodo"]).size().rename("mercati_scartati")

# miglior quota ADM a 3h per selezione (una scommessa per selezione)
a_pin = a_pin[(a_pin.quota_3h >= QMIN) & (a_pin.quota_3h <= QMAX)]
best = a_pin.sort_values("quota_3h").groupby(KEY).tail(1).copy()
best["clv"] = best.quota_3h * best.pin_pc - 1
best["val3"] = best.quota_3h * best.pin_p3 - 1
best["inizio"] = pd.to_datetime(best["inizio"], utc=True)
best.to_pickle(f"{OUT}/best.pkl")


def boot(df, col, reps=1000):
    if len(df) == 0:
        return np.nan, np.nan, np.nan
    s = df.groupby("partita")[col].agg(["sum", "size"])
    S, N = s["sum"].values, s["size"].values
    idx = rng.integers(0, len(S), (reps, len(S)))
    m = S[idx].sum(1) / N[idx].sum(1)
    return S.sum() / N.sum(), np.percentile(m, 2.5), np.percentile(m, 97.5)


righe = []
for (t, p), g in best.groupby(["tipo", "periodo"]):
    r = {"tipo": t, "periodo": p, "quote": len(g), "partite": g.partita.nunique()}
    r["clv"], r["clv_lo"], r["clv_hi"] = boot(g, "clv")
    r["pct_sopra_giusto"] = (g.clv > 0).mean()
    gr = g[g.val3 > 0]
    r["regola_n"], r["regola_partite"] = len(gr), gr.partita.nunique()
    r["regola_clv"], r["regola_lo"], r["regola_hi"] = boot(gr, "clv")
    r["quota_media"] = g.quota_3h.mean()
    righe.append(r)
tab = pd.DataFrame(righe).set_index(["tipo", "periodo"])
tab = marg_tab.join(marg_pin).join(listini_tab).join(scartati).join(tab, how="left").reset_index()

# senza Pinnacle: consenso ADM (descrittivo)
nop = a[~a.con_pin]
cons = nop.groupby(KEY).p3.transform("mean")
nop = nop.assign(sopra_cons=(nop.quota_3h * cons - 1) > 0)
nopt = nop[(nop.quota_3h >= QMIN) & (nop.quota_3h <= QMAX)].groupby(["tipo", "periodo"]).agg(
    quote_senza_pin=("sopra_cons", "size"), pct_sopra_consenso=("sopra_cons", "mean"))
tab = tab.merge(nopt.reset_index(), on=["tipo", "periodo"], how="left")
tab["in_classifica"] = (tab.partite >= MIN_PARTITE) & (tab.quote >= MIN_QUOTE)
tab = tab.sort_values(["in_classifica", "clv"], ascending=[False, False])
tab.to_csv(f"{OUT}/classifica_mercati.csv", index=False)

# stabilita' nel tempo per i migliori: prima meta' / seconda meta' delle partite
med = best.inizio.median()
st = []
for (t, p), g in best.groupby(["tipo", "periodo"]):
    for nome, gg in (("prima", g[g.inizio <= med]), ("seconda", g[g.inizio > med])):
        v = boot(gg, "clv", 300); rr = boot(gg[gg.val3 > 0], "clv", 300)
        st.append({"tipo": t, "periodo": p, "meta": nome, "n": len(gg), "clv": v[0], "regola_n": (gg.val3 > 0).sum(), "regola_clv": rr[0]})
pd.DataFrame(st).to_csv(f"{OUT}/stabilita.csv", index=False)

# per listino (tutti i mercati con Pinnacle)
a_pin["clv"] = a_pin.quota_3h * a_pin.pin_pc - 1
a_pin["val3"] = a_pin.quota_3h * a_pin.pin_p3 - 1
per_list = []
for b, g in a_pin.groupby("bookmaker"):
    v = boot(g, "clv", 300); gr = g[g.val3 > 0]; rr = boot(gr, "clv", 300)
    per_list.append({"listino": b, "quote": len(g), "clv": v[0], "pct_sopra": (g.clv > 0).mean(),
                     "regola_n": len(gr), "regola_clv": rr[0], "regola_lo": rr[1], "regola_hi": rr[2]})
pd.DataFrame(per_list).to_csv(f"{OUT}/per_listino.csv", index=False)

riep = {"righe": int(len(d)), "partite": int(d.partita.nunique()), "dal": str(d.inizio.min()), "al": str(d.inizio.max()),
        "tipi_periodo_totali": int(len(tab)), "con_pinnacle": int(tab.quote.notna().sum()),
        "in_classifica": int(tab.in_classifica.sum()), "selezioni_valutate": int(len(best)),
        "clv_tutto": boot(best, "clv"), "regola_tutto": boot(best[best.val3 > 0], "clv"),
        "regola_n": int((best.val3 > 0).sum())}
json.dump(riep, open(f"{OUT}/riepilogo.json", "w"), indent=1, default=float)
print(json.dumps(riep, indent=1, default=float))
print(tab[tab.in_classifica].head(25).to_string())
