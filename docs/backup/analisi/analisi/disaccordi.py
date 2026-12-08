"""Mappa dei disaccordi tra i listini dell'utente: dove i bookmaker non sono d'accordo sulla probabilita'.
Usa l'ultima sincronizzazione completa di odss-api (calcio e tennis)."""
import sys, glob, json, re, numpy as np, pandas as pd
sys.path.insert(0, '/home/claude/analisi')
from unisci_eventi import unisci
from scipy.optimize import brentq
R = '/home/claude/raccoglitore-quote-adm'
U = json.load(open(f'{R}/state/bookmaker_utente.json'))
mine = set(U['bookmaker'])

def power(q):
    try:
        k = brentq(lambda k: (q ** k).sum() - 1, 0.3, 5); return q ** k
    except Exception: return q / q.sum()

def analisi(x, outcomes, gruppo):
    """x: righe di un mercato; una riga per partita x listino -> disaccordo per partita."""
    x = x[x.bookmaker.isin(mine) & (x.sospesa == 0)]
    p = x.pivot_table(index=['partita_id', 'famiglia_listino'], columns='selezione', values='quota', aggfunc='max')
    p = p.reindex(columns=outcomes).dropna().reset_index()
    P = np.vstack([power(1 / r) for r in p[outcomes].to_numpy(float)])
    p[[f'p_{o}' for o in outcomes]] = P
    cons = p.groupby('partita_id')[[f'p_{o}' for o in outcomes]].median()
    p = p.join(cons, on='partita_id', rsuffix='_c')
    sc = np.abs(P - p[[f'p_{o}_c' for o in outcomes]].to_numpy()).max(axis=1)
    p['scarto'] = sc
    sosp = int((sc > 0.06).sum())
    p = p[sc <= 0.06]                                  # probabile partita sbagliata nella fonte: fuori
    o0 = f'p_{outcomes[0]}'
    g = p.groupby('partita_id').agg(listini=('famiglia_listino', 'nunique'), sd=(o0, 'std'),
                                    rng=(o0, lambda s: s.max() - s.min()), p_med=(o0, 'median'))
    g = g[g.listini >= 4]
    g = g.join(gruppo, how='left')
    return g, sosp

out = {}
# ---------------- calcio
fc = sorted(glob.glob(f'{R}/data/odss/2026/12/06/*.csv.gz'))[-1]
c = pd.read_csv(fc)
c = c[(c.mercato == '1x2') & (c.periodo == 'full_time')]
c['partita_id'] = c.event_id_fonte.map(unisci(c))
SA = ['bologna','roma','monza','como','frosinone','inter','napoli','lecce','genoa','torino','lazio','atalanta','juventus','udinese','milan','parma','venezia','sassuolo','fiorentina','cagliari']
def comp(g):
    names = ' '.join(g.campionato.dropna().astype(str).str.lower().unique())
    teams = (str(g.squadra_casa.iloc[0]) + ' ' + str(g.squadra_ospite.iloc[0])).lower()
    if any(k in names for k in ['women', 'femmin', 'wsl', ' w ', 'frauen', 'liga f']): return 'Femminile'
    if any(k in names for k in ['u19', 'u21', 'u20', 'u23', 'primavera', 'youth', 'giovanil']): return 'Giovanili'
    if 'champions' in names and not any(k in names for k in ['afc', 'caf', 'concacaf', 'asian', 'african']): return 'Champions League'
    if 'europa league' in names or 'conference' in names: return 'Europa/Conference'
    if 'serie a' in names and sum(t in teams for t in SA) >= 2: return 'Serie A'
    if 'serie b' in names: return 'Serie B'
    if 'serie c' in names: return 'Serie C'
    if 'serie d' in names: return 'Serie D'
    if any(k in names for k in ['premier league', 'la liga', 'laliga', 'bundesliga', 'ligue 1']) and 'women' not in names: return 'Top europei'
    return 'Altri campionati'
cg = c.groupby('partita_id').apply(comp, include_groups=False).rename('gruppo')
gc, sc_c = analisi(c, ['HOME', 'DRAW', 'AWAY'], cg)
nm = c.drop_duplicates('partita_id').set_index('partita_id')[['squadra_casa', 'squadra_ospite', 'campionato', 'data_ora_evento_utc']]
gc = gc.join(nm)
# ---------------- tennis (gruppi = event_id della fonte: l'ordine dei giocatori e' coerente dentro lo stesso id)
ft = sorted(glob.glob(f'{R}/data/odss/tennis/**/*.csv.gz', recursive=True))[-1]
t = pd.read_csv(ft)
t = t[t.mercato == 'moneyline']
t['partita_id'] = t.event_id_fonte
def tier(name):
    s = str(name).lower()
    if 'challenger' in s or '125k' in s or '100k' in s or '75k' in s or '50k' in s: return 'Challenger'
    if 'itf' in s or re.search(r'\b(m15|m25|w15|w35|w50|w75|w100)\b', s): return 'ITF'
    if 'wta' in s or 'women' in s: return 'WTA'
    if 'atp' in s or 'davis' in s: return 'ATP'
    return 'Altro (nome paese: probabilmente ITF/Challenger)'
tg = t.groupby('partita_id').campionato.first().map(tier).rename('gruppo')
sel = t.selezione.value_counts().index[:2].tolist()
gt, sc_t = analisi(t, sorted(sel), tg)
gt = gt.join(t.drop_duplicates('partita_id').set_index('partita_id')[['squadra_casa', 'squadra_ospite', 'campionato', 'data_ora_evento_utc']])

def tab(g, label):
    r = g.groupby('gruppo').agg(partite=('sd', 'size'), listini_medi=('listini', 'mean'),
                                disaccordo_medio_pp=('sd', lambda s: s.mean() * 100),
                                forbice_media_pp=('rng', lambda s: s.mean() * 100),
                                quota_partite_forbice_oltre_5pp=('rng', lambda s: (s > 0.05).mean() * 100))
    r.insert(0, 'sport', label); return r.round(2).sort_values('disaccordo_medio_pp', ascending=False)
T = pd.concat([tab(gc, 'calcio'), tab(gt, 'tennis')])
T.to_csv('disaccordi_tabella.csv')
top = pd.concat([gc.assign(sport='calcio'), gt.assign(sport='tennis')]).sort_values('rng', ascending=False).head(15)
top.to_csv('disaccordi_top.csv')
out = {'file_calcio': fc, 'file_tennis': ft, 'partite_calcio': int(len(gc)), 'partite_tennis': int(len(gt)),
       'scartate_partita_sbagliata': {'calcio': sc_c, 'tennis': sc_t}, 'selezioni_tennis': sel,
       'listini_utente': U['listini']}
json.dump(out, open('disaccordi.json', 'w'), indent=1)
pd.set_option('display.width', 220)
print(json.dumps(out, indent=1)); print(T.to_string())
print(top[['sport', 'gruppo', 'campionato', 'squadra_casa', 'squadra_ospite', 'listini', 'p_med', 'rng']].round(3).to_string())
