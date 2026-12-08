import pandas as pd, numpy as np, json
d = pd.read_pickle('oss.pkl')
d['ts'] = pd.to_datetime(d.ts_fornitore_utc, utc=True, format='mixed', errors='coerce')
d['kick'] = pd.to_datetime(d.data_ora_evento_utc, utc=True, format='mixed', errors='coerce')
# ultima quota disponibile per partita/bookmaker/mercato/linea/selezione
d = d.sort_values('ts').drop_duplicates(['partita_id','bookmaker','mercato','periodo','linea','selezione'], keep='last')
d = d[d.sospesa == 0]
SA = ['bologna','roma','monza','como','frosinone','inter','napoli','lecce','genoa','torino','lazio','atalanta',
      'juventus','udinese','milan','parma','venezia','sassuolo','fiorentina','cagliari']
def comp(g):
    names = ' '.join(g.campionato.dropna().astype(str).str.lower().unique())
    teams = (g.squadra_casa.iloc[0] + ' ' + g.squadra_ospite.iloc[0]).lower()
    if 'champions' in names and not any(k in names for k in ['women','youth','afc','caf','concacaf','asian','african']): return 'Champions League'
    if 'europa league' in names: return 'Europa League'
    if 'conference' in names: return 'Conference League'
    if 'serie a' in names and 'women' not in names and sum(t in teams for t in SA) >= 2: return 'Serie A'
    if 'serie d' in names: return 'Serie D'
    if 'serie b' in names: return 'Serie B'
    return 'Altri'
cm = d.groupby('partita_id').apply(comp, include_groups=False); d['comp'] = d.partita_id.map(cm)
out = {}
out['copertura'] = dict(osservazioni=int(len(d)), partite=int(d.partita_id.nunique()), bookmaker=int(d.bookmaker.nunique()),
                        famiglie=int(d.famiglia_listino.nunique()), per_comp=d.groupby('comp').partita_id.nunique().to_dict(),
                        mercati=d.groupby('mercato').size().to_dict())
fam = d.groupby('famiglia_listino').bookmaker.unique().apply(lambda x: ', '.join(sorted(x)))
out['famiglie'] = fam.to_dict()
# 1X2 tempo regolamentare, una riga per famiglia (i cloni hanno quote uguali)
x = d[(d.mercato=='1x2') & (d.periodo=='full_time')]
p = x.pivot_table(index=['partita_id','comp','famiglia_listino'], columns='selezione', values='quota', aggfunc='max').dropna().reset_index()
p['ovr'] = (1/p.HOME + 1/p.DRAW + 1/p.AWAY - 1) * 100
fm = p.groupby('famiglia_listino').agg(partite=('ovr','size'), margine=('ovr','median')).query('partite>=30').sort_values('margine')
fmc = p[p.comp.isin(['Serie A','Champions League'])].groupby('famiglia_listino').ovr.median()
fm['margine_SerieA_Champions'] = fmc
out['margine_famiglie'] = fm.round(2).reset_index().to_dict('records')
cmg = p.groupby('comp').agg(partite=('partita_id','nunique'), margine_mediano=('ovr','median')).round(2)
# quota migliore tra famiglie
best = p.groupby(['partita_id','comp']).agg(H=('HOME','max'), D=('DRAW','max'), A=('AWAY','max'), fam=('famiglia_listino','nunique')).reset_index()
best = best[best.fam >= 4]
best['ovr_best'] = (1/best.H + 1/best.D + 1/best.A - 1) * 100
cmg['margine_quota_migliore'] = best.groupby('comp').ovr_best.median().round(2)
out['per_competizione'] = cmg.reset_index().to_dict('records')
out['surebet_1x2'] = best[best.ovr_best < 0].sort_values('ovr_best').head(10).round(3).to_dict('records')
out['n_best'] = int(len(best))
# quote "fuori consenso": prob. senza margine (power) per famiglia -> consenso = mediana tra famiglie
from scipy.optimize import brentq
def power(q):
    try:
        k = brentq(lambda k: (q**k).sum()-1, 0.3, 5); return q**k
    except Exception: return q/q.sum()
P = p.copy()
P[['pH','pD','pA']] = np.vstack([power(1/np.array(r)) for r in P[['HOME','DRAW','AWAY']].to_numpy()])
cons = P.groupby('partita_id')[['pH','pD','pA']].median()
P = P.join(cons, on='partita_id', rsuffix='_c')
P = P[P.partita_id.map(P.groupby('partita_id').size()) >= 4]
# controllo "partita sbagliata": se un listino e' lontano dal consenso su TUTTI gli esiti insieme
# (es. la fonte ha messo la quota della squadra femminile sotto la partita maschile) non e' un'occasione
P['scarto_max'] = np.abs(P[['pH','pD','pA']].to_numpy() - P[['pH_c','pD_c','pA_c']].to_numpy()).max(axis=1)
P['scarto_somma'] = np.abs(P[['pH','pD','pA']].to_numpy() - P[['pH_c','pD_c','pA_c']].to_numpy()).sum(axis=1)
sosp = P[P.scarto_max > 0.06]
out['sospette_partita_sbagliata'] = int(len(sosp))
sosp.merge(d.drop_duplicates('partita_id')[['partita_id','squadra_casa','squadra_ospite']], on='partita_id')[['squadra_casa','squadra_ospite','famiglia_listino','HOME','DRAW','AWAY','pH','pH_c','scarto_max']].to_csv('sospette.csv', index=False)
P = P[P.scarto_max <= 0.06]
rows = []
for s, q, c in [('1','HOME','pH_c'),('X','DRAW','pD_c'),('2','AWAY','pA_c')]:
    ev = P[q] * P[c] - 1
    rows.append(pd.DataFrame({'partita_id':P.partita_id,'comp':P.comp,'famiglia':P.famiglia_listino,'esito':s,'quota':P[q],'prob_consenso':P[c],'ev_vs_consenso':ev}))
E = pd.concat(rows)
out['ev_distribuzione'] = {f'>{t}%': int((E.ev_vs_consenso > t/100).sum()) for t in [0,2,5,10]}
out['ev_totale'] = int(len(E))
out['ev_per_famiglia'] = E[E.ev_vs_consenso>0.02].groupby('famiglia').size().sort_values(ascending=False).head(10).to_dict()
top = E.sort_values('ev_vs_consenso', ascending=False).head(12).merge(d.drop_duplicates('partita_id')[['partita_id','squadra_casa','squadra_ospite','kick']], on='partita_id')
top['partita'] = top.squadra_casa + ' - ' + top.squadra_ospite
out['ev_top'] = top[['partita','comp','famiglia','esito','quota','prob_consenso','ev_vs_consenso']].round(3).to_dict('records')
json.dump(out, open('fotografia.json','w'), indent=1, default=str, ensure_ascii=False)
p.to_csv('p1x2.csv', index=False); best.to_csv('best.csv', index=False); E.to_csv('ev.csv', index=False)
print(json.dumps({k:out[k] for k in ['copertura','per_competizione','ev_distribuzione','ev_totale','ev_per_famiglia','n_best']}, indent=1, default=str, ensure_ascii=False))
print(pd.DataFrame(out['margine_famiglie']).to_string()); print(pd.DataFrame(out['surebet_1x2']).to_string()); print(pd.DataFrame(out['ev_top']).to_string())
