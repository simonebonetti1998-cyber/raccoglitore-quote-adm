"""Serie A (storico OddsPapi): quale TIPO di mercato ha i prezzi ADM piu' vicini al 'giusto'?
Per ogni partita, mercato e linea: probabilita' di chiusura Pinnacle (senza margine) vs prezzo ADM 3 ore prima.
CLV = prezzo ADM x prob. chiusura - 1. Solo quote 1,30-2,50."""
import glob, numpy as np, pandas as pd
cols = ['event_id_fonte','data_ora_evento_utc','bookmaker','mercato','linea','selezione','quota','ts_fornitore_utc']
fr = []
for f in glob.glob('/home/claude/raccoglitore-quote-adm/data/oddspapi/**/*.csv.gz', recursive=True):
    try: fr.append(pd.read_csv(f, usecols=cols, dtype={'linea': str, 'selezione': str}, low_memory=False))
    except Exception as e: print('file saltato', f, e)
d = pd.concat(fr)
d['quota'] = pd.to_numeric(d.quota, errors='coerce'); d = d.dropna(subset=['quota'])
d['ts'] = pd.to_datetime(d.ts_fornitore_utc, utc=True, format='mixed', errors='coerce')
d['kick'] = pd.to_datetime(d.data_ora_evento_utc, utc=True, format='mixed', errors='coerce')
d = d.dropna(subset=['ts','kick']); d = d[d.ts < d.kick]
d['linea'] = d.linea.fillna('0')
key = ['event_id_fonte','mercato','linea']
# chiusura Pinnacle
pin = d[d.bookmaker == 'pinnacle'].sort_values('ts').groupby(key + ['selezione']).quota.last().reset_index()
n_out = pin.groupby(key).selezione.transform('nunique')
pin['p'] = 1 / pin.quota; pin['p'] = pin.p / pin.groupby(key).p.transform('sum')
pin = pin.rename(columns={'quota':'q_pin_chiusura','p':'p_chiusura'})
# prezzo ADM 3 ore prima
adm = d[(d.bookmaker != 'pinnacle') & (d.ts <= d.kick - pd.Timedelta(hours=3))].sort_values('ts')
adm = adm.groupby(key + ['bookmaker','selezione']).quota.last().reset_index()
adm['marg'] = adm.groupby(key + ['bookmaker']).quota.transform(lambda q: (1/q).sum() - 1)
m = adm.merge(pin, on=key + ['selezione'])
m = m[(m.quota >= 1.30) & (m.quota <= 2.50) & (m.marg > 0) & (m.marg < 0.3)]
m['clv'] = m.quota * m.p_chiusura - 1
rng = np.random.default_rng(3)
def ic(g):
    s = g.groupby('event_id_fonte').clv.agg(['sum','count']); a, b = s['sum'].to_numpy(), s['count'].to_numpy()
    i = rng.integers(0, len(a), (1000, len(a))); x = a[i].sum(1) / b[i].sum(1)
    return pd.Series({'prezzi': len(g), 'partite': g.event_id_fonte.nunique(), 'clv_medio': g.clv.mean()*100,
                      'ic_lo': np.percentile(x,2.5)*100, 'ic_hi': np.percentile(x,97.5)*100,
                      'quota_sopra_giusto_pct': (g.clv > 0).mean()*100, 'margine_medio': g.marg.mean()*100})
t = m.groupby('mercato').apply(ic, include_groups=False).sort_values('clv_medio', ascending=False)
b = m.groupby('bookmaker').apply(ic, include_groups=False).sort_values('clv_medio', ascending=False)
mb = m.groupby(['mercato','bookmaker']).clv.mean().unstack().mul(100).round(1)
pd.set_option('display.width', 200)
print(t.round(2).to_string()); print(b.round(2).to_string()); print(mb.to_string())
t.to_csv('/home/claude/mercati/clv_mercato.csv'); b.to_csv('/home/claude/mercati/clv_listino.csv'); mb.to_csv('/home/claude/mercati/clv_mercato_listino.csv')

# ---- regola: punto solo se il prezzo ADM a T supera la probabilita' Pinnacle *a T* (senza margine)
pinT = d[(d.bookmaker == 'pinnacle') & (d.ts <= d.kick - pd.Timedelta(hours=3))].sort_values('ts').groupby(key + ['selezione']).quota.last().reset_index()
pinT['pT'] = 1 / pinT.quota; pinT['pT'] = pinT.pT / pinT.groupby(key).pT.transform('sum')
m2 = m.merge(pinT[key + ['selezione', 'pT']], on=key + ['selezione'])
m2['valore_T'] = m2.quota * m2.pT - 1
rows = []
for mk, g in list(m2.groupby('mercato')) + [('TUTTI', m2)]:
    for t in [0.0, 0.01, 0.02, 0.03]:
        s = g[g.valore_T > t]
        if len(s) < 15: continue
        r = ic(s); r['mercato'] = mk; r['soglia'] = t; rows.append(r)
R = pd.DataFrame(rows)[['mercato','soglia','prezzi','partite','clv_medio','ic_lo','ic_hi','quota_sopra_giusto_pct']]
print(R.round(2).to_string()); R.to_csv('/home/claude/mercati/regola_T.csv', index=False)

# ---- controllo di plausibilita': esempi dei casi migliori per mercato
for mk in ['spreads-european', 'totals', 'spreads']:
    s = m2[(m2.mercato == mk) & (m2.valore_T > 0.02)].sort_values('clv', ascending=False).head(4)
    print(mk); print(s[['event_id_fonte','bookmaker','linea','selezione','quota','q_pin_chiusura','pT','p_chiusura','clv']].round(3).to_string())
# quante linee EH Pinnacle ha davvero
print(pin[pin.mercato=='spreads-european'].groupby('linea').size().head(10))
print(adm[adm.mercato=='spreads-european'].groupby(['linea']).size().head(10))

# ---- stesso test con il controllo "mercato sbagliato": la probabilita' senza margine del listino
#      deve stare entro 5 punti da quella di Pinnacle a T su tutti gli esiti (altrimenti e' un altro mercato/linea)
m2['p_adm'] = (1 / m2.quota)
tot = adm.assign(inv=1/adm.quota).groupby(key + ['bookmaker']).inv.sum().rename('inv_tot')
m2 = m2.join(tot, on=key + ['bookmaker']); m2['p_adm'] = m2.p_adm / m2.inv_tot
m2['gap'] = (m2.p_adm - m2.pT).abs()
m2['gap_max'] = m2.groupby(key + ['bookmaker']).gap.transform('max')
ok = m2[m2.gap_max <= 0.05]
print('scartati come mercato/linea non corrispondente:', int((m2.gap_max > 0.05).sum()), 'su', len(m2))
rows = []
for mk, g in list(ok.groupby('mercato')) + [('TUTTI', ok)]:
    for t in [0.0, 0.01, 0.02, 0.03]:
        s = g[g.valore_T > t]
        if len(s) < 15: continue
        r = ic(s); r['mercato'] = mk; r['soglia'] = t; rows.append(r)
R2 = pd.DataFrame(rows)[['mercato','soglia','prezzi','partite','clv_medio','ic_lo','ic_hi','quota_sopra_giusto_pct']]
print(R2.round(2).to_string()); R2.to_csv('/home/claude/mercati/regola_T_pulita.csv', index=False)
base = ok.groupby('mercato').apply(ic, include_groups=False)[['prezzi','clv_medio','quota_sopra_giusto_pct']]
print(base.round(2).to_string())

# ---- stabilita' nel tempo: stagione 2025/26 (gen-mag) contro 2026/27 (ago-dic)
kk = d.drop_duplicates('event_id_fonte').set_index('event_id_fonte').kick
ok = ok.assign(per=np.where(ok.event_id_fonte.map(kk) < pd.Timestamp('2026-07-01', tz='UTC'), 'gen-mag 2026', 'ago-dic 2026'))
for p, g in ok.groupby('per'):
    s = g[g.valore_T > 0.01]; r = ic(s); print(p, 'soglia 1%:', int(r.prezzi), 'prezzi, CLV %.2f%% [%.2f; %.2f]' % (r.clv_medio, r.ic_lo, r.ic_hi))
