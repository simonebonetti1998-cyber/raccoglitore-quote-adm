"""Ricerca di 'sistemi da 55%': regole semplici su scommesse a quota ~2 (Over/Under 2,5 e handicap asiatico)
che vincono piu' del punto di pareggio. Dati reali football-data (Bet365 + quota massima), 6 campionati + molti altri.
Disciplina contro le coincidenze: le regole si scelgono SOLO su sviluppo (2005-2014), poi si guardano su
validazione (2014-2019) e test (2019-2026). Con centinaia di regole provate, qualcuna sembrera' buona per caso:
conta solo cio' che regge negli anni mai visti.
"""
import numpy as np, pandas as pd, itertools
d = pd.read_csv('/home/claude/raw/Matches.csv', low_memory=False)
d['MatchDate'] = pd.to_datetime(d.MatchDate)
d = d[d.MatchDate >= '2005-07-01'].dropna(subset=['FTHome','FTAway']).copy()
d['split'] = np.select([d.MatchDate < '2014-07-01', d.MatchDate < '2019-07-01'], ['sviluppo','validazione'], 'test')
d['gol'] = d.FTHome + d.FTAway
d['mese'] = d.MatchDate.dt.month
d['fase'] = np.select([d.mese.isin([8, 9, 10]), d.mese.isin([11, 12, 1, 2])], ['inizio','meta'], 'fine')
# forza relativa dalle quote 1X2 (probabilita' casa senza margine, proporzionale)
q = 1 / d[['OddHome','OddDraw','OddAway']]
d['pH'] = q.OddHome / q.sum(axis=1)
d['favorito'] = pd.cut(d.pH, [0, .3, .45, .55, .7, 1], labels=['ospite forte','ospite leggero','equilibrata','casa leggera','casa forte'])
# media gol recenti delle due squadre (ultime 6 partite, solo informazioni passate)
d = d.sort_values('MatchDate')
long = pd.concat([d[['MatchDate','HomeTeam','gol']].rename(columns={'HomeTeam':'t'}), d[['MatchDate','AwayTeam','gol']].rename(columns={'AwayTeam':'t'})])
long = long.sort_values('MatchDate'); long['m6'] = long.groupby('t').gol.transform(lambda s: s.shift(1).rolling(6, min_periods=4).mean())
key = long.drop_duplicates(['MatchDate','t']).set_index(['MatchDate','t']).m6
d['m6_casa'] = key.reindex(pd.MultiIndex.from_arrays([d.MatchDate, d.HomeTeam])).to_numpy()
d['m6_osp'] = key.reindex(pd.MultiIndex.from_arrays([d.MatchDate, d.AwayTeam])).to_numpy()
d['forma_gol'] = pd.cut((d.m6_casa + d.m6_osp) / 2, [0, 2.2, 2.7, 3.2, 99], labels=['pochi gol','medi','alti','molti gol'])

# ---- scommesse candidate con quota ~2 (1,80-2,20)
def ah_ret(diff, h, o):
    h = round(h * 4) / 4; r = 0.0
    parts = [(h - .25, .5), (h + .25, .5)] if abs((h * 4) % 2 - 1) < 1e-9 else [(h, 1.0)]
    for L, w in parts:
        x = diff + L; r += w * np.where(x > 0, o - 1, np.where(x == 0, 0.0, -1.0))
    return r
bets = []
for sel, col, colmax, win in [('Over 2,5','Over25','MaxOver25', d.gol >= 3), ('Under 2,5','Under25','MaxUnder25', d.gol <= 2)]:
    s = d[d[col].between(1.80, 2.20)]
    bets.append(s.assign(scommessa=sel, quota=s[col], quota_max=s[colmax], ret=np.where(win[s.index], s[col] - 1, -1.0),
                         ret_max=np.where(win[s.index], s[colmax] - 1, -1.0), vinta=win[s.index].astype(float)))
ah = d.dropna(subset=['HandiSize','HandiHome','HandiAway'])
for sel, col, sign in [('Handicap casa','HandiHome', 1), ('Handicap ospite','HandiAway', -1)]:
    s = ah[ah[col].between(1.80, 2.20)]
    diff = (s.FTHome - s.FTAway) * sign
    r = np.array([ah_ret(df, sign * h, o) for df, h, o in zip(diff, s.HandiSize, s[col])])
    bets.append(s.assign(scommessa=sel, quota=s[col], quota_max=np.nan, ret=r, ret_max=np.nan, vinta=(r > 0).astype(float)))
B = pd.concat(bets, ignore_index=True)

# ---- regole: combinazioni di scommessa x campionato / fase / favorito / forma gol
dims = {'Division': None, 'fase': None, 'favorito': None, 'forma_gol': None}
rules = []
for sel in B.scommessa.unique():
    for k in range(0, 3):
        for combo in itertools.combinations(dims.keys(), k):
            for vals, g in B[B.scommessa == sel].groupby(list(combo), observed=True) if combo else [((), B[B.scommessa == sel])]:
                vals = vals if isinstance(vals, tuple) else (vals,)
                desc = sel + ''.join(f' | {c}={v}' for c, v in zip(combo, vals))
                dv = g[g.split == 'sviluppo']
                if len(dv) < 300: continue
                rules.append((desc, g))
print('regole provate:', len(rules))
rows = []
for desc, g in rules:
    r = {'regola': desc}
    for sp in ['sviluppo', 'validazione', 'test']:
        s = g[g.split == sp]
        r[f'n_{sp}'] = len(s); r[f'roi_{sp}'] = s.ret.mean() * 100 if len(s) else np.nan
        r[f'vinte_{sp}'] = s.vinta.mean() * 100 if len(s) else np.nan
    r['quota_media'] = g.quota.mean()
    rows.append(r)
R = pd.DataFrame(rows)
# selezione SOLO su sviluppo: le 15 regole migliori per ROI con almeno 300 scommesse
top = R.sort_values('roi_sviluppo', ascending=False).head(15)
R.to_csv('/home/claude/sistemi/regole_tutte.csv', index=False); top.to_csv('/home/claude/sistemi/regole_top.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 70)
print(top[['regola','n_sviluppo','roi_sviluppo','n_validazione','roi_validazione','n_test','roi_test','vinte_test','quota_media']].round(1).to_string(index=False))
print('\nquante regole positive in sviluppo:', int((R.roi_sviluppo > 0).sum()), '| di queste positive anche in validazione E test:',
      int(((R.roi_sviluppo > 0) & (R.roi_validazione > 0) & (R.roi_test > 0)).sum()))
both = R[(R.roi_sviluppo > 0) & (R.roi_validazione > 0) & (R.roi_test > 0) & (R.n_test >= 150)].sort_values('roi_test', ascending=False)
print(both[['regola','n_sviluppo','roi_sviluppo','n_validazione','roi_validazione','n_test','roi_test','vinte_test']].round(1).head(12).to_string(index=False))
# base di confronto: tutte le scommesse di ogni tipo
print(B.groupby(['scommessa','split']).agg(n=('ret','size'), roi=('ret', lambda x: x.mean()*100), vinte=('vinta', lambda x: x.mean()*100), quota=('quota','mean')).round(2).to_string())
