import pandas as pd,numpy as np,glob,json,unicodedata
from scipy.stats import nbinom,poisson
rng=np.random.default_rng(4)
ADM={"sisal.it","goldbet.it","admiralbet.it","netbet.it","leovegas.it","eurobet.it","quigioco.it"}
nomi=json.load(open('/home/claude/raccoglitore-quote-adm/state/oddspapi_giocatori.json'))
def norm(s): return unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower().replace('.','').replace("'",'').replace(' jr','').replace(' iii','').replace(' ii','').strip()
def flip(n):
    if not n or ',' not in n: return norm(n)
    a,b=n.split(',',1); return norm(b.strip()+' '+a.strip())
d=pd.concat([pd.read_csv(f,dtype={'giocatore':str,'market_id':str,'partita':str,'esito':str}) for f in glob.glob('/home/claude/raccoglitore-quote-adm/data/censimento_nba_giocatori/**/*.csv.gz',recursive=True)],ignore_index=True)
for c in ['quota_3h','quota_chiusura','linea']: d[c]=pd.to_numeric(d[c],errors='coerce')
lad=d.esito.str.fullmatch(r'\d+\+')
d.loc[lad,'linea']=d.loc[lad,'esito'].str[:-1].astype(float)-0.5; d.loc[lad,'esito']='Over'
d.loc[lad,'tipo']=d.loc[lad,'tipo'].str.replace('players-','playertotals-',regex=False)
STAT={'playertotals-points':['points'],'playertotals-rebounds':['rebounds'],'playertotals-assists':['assists'],'playertotals-3pointers':['three_point_field_goals_made'],
 'playertotals-ptsreb':['points','rebounds'],'playertotals-ptsass':['points','assists'],'playertotals-assreb':['assists','rebounds'],'playertotals-ptsassreb':['points','rebounds','assists'],
 'playertotals-steals':['steals'],'playertotals-blocks':['blocks'],'playertotals-stlblo':['steals','blocks']}
d=d[d.tipo.isin(STAT)&d.esito.isin(['Over','Under'])].drop_duplicates(['partita','bookmaker','tipo','linea','giocatore','esito'],keep='last')
d['nome']=d.giocatore.map(lambda k: flip((nomi.get(k) or [None])[0]))
d['data_utc']=pd.to_datetime(d.inizio,utc=True)
# box score: stagioni 2026 (2025-26) per calibrare, 2027 (in corso) per gli esiti
bx=pd.concat([pd.read_parquet(f'/home/claude/props/box/player_box_{s}.parquet') for s in (2026,2027)],ignore_index=True)
bx=bx[(bx.did_not_play!=True)&bx.minutes.notna()]
bx['nome']=bx.athlete_display_name.map(norm); bx['gdate']=pd.to_datetime(bx.game_date)
for t,c in STAT.items(): bx[t]=bx[c].sum(axis=1)
# esito: data della partita USA = data UTC - 5h
d['gdate']=(d.data_utc-pd.Timedelta(hours=6)).dt.tz_localize(None).dt.normalize()
m=d.merge(bx[['nome','gdate','minutes']+list(STAT)],on=['nome','gdate'],how='left')
m['valore']=[r[t] if pd.notna(mi) else np.nan for t,r,mi in zip(m.tipo,m[list(STAT)].to_dict('records'),m.minutes)]
print('righe',len(d),'con esito',m.valore.notna().mean().round(3))
m=m.dropna(subset=['valore'])
m['vinta']=np.where(m.esito=='Over',m.valore>m.linea,m.valore<m.linea)
m['push']=m.valore==m.linea
# --- modello: media dei 10 match precedenti del giocatore (solo partite prima della data), dispersione stimata sul 2025-26
bx=bx.sort_values('gdate')
prev={}
for t in STAT:
    g=bx.groupby('nome')[t]
    bx[t+'_m10']=g.transform(lambda s: s.shift(1).rolling(10,min_periods=5).mean())
    bx[t+'_min10']=bx.groupby('nome').minutes.transform(lambda s: pd.to_numeric(s,errors='coerce').shift(1).rolling(10,min_periods=5).mean())
# dispersione: rapporto varianza/media per tipo, dal 2025-26
cal=bx[bx.season==2026]
disp={}
for t in STAT:
    z=(((cal[t]-cal[t+'_m10'])**2)/cal[t+'_m10'].clip(lower=0.5)).dropna(); disp[t]=float(z[z<z.quantile(0.995)].mean())
print('dispersione',{k:round(v,2) for k,v in disp.items()})
mm=m.merge(bx[['nome','gdate']+[t+'_m10' for t in STAT]],on=['nome','gdate'],how='left')
mm['mu']=[r.get(t+'_m10') for t,r in zip(mm.tipo,mm[[t+'_m10' for t in STAT]].to_dict('records'))]
mm=mm.dropna(subset=['mu'])
def p_over(mu,line,t):
    mu=max(mu,0.05)
    if disp[t]<=1.02: return 1-poisson.cdf(np.floor(line),mu)
    v=disp[t]*mu; r=mu**2/(v-mu); p=r/(r+mu)
    return 1-nbinom.cdf(np.floor(line),r,p)
mm['p_mod']=[p_over(mu,l,t) if e=='Over' else 1-p_over(mu,l,t)-nbinom.pmf(l,1,1)*0 for mu,l,t,e in zip(mm.mu,mm.linea,mm.tipo,mm.esito)]
a=mm[mm.bookmaker.isin(ADM)&(mm.quota_3h>1.01)&mm.quota_3h.between(1.3,2.5)&~mm.push].copy()
a['prof']=np.where(a.vinta,a.quota_3h-1,-1.0)
a['val_mod']=a.quota_3h*a.p_mod-1
def boot(x):
    if len(x)<10: return [None,None,None,len(x)]
    s=x.groupby('partita').prof.agg(['sum','size']); S,N=s['sum'].values,s['size'].values; i=rng.integers(0,len(S),(2000,len(S))); q=S[i].sum(1)/N[i].sum(1)
    return [float(S.sum()/N.sum()),float(np.percentile(q,2.5)),float(np.percentile(q,97.5)),len(x)]
R={'scommesse_ADM_con_esito':len(a),'partite':int(a.partita.nunique())}
R['sempre_over_tutte_le_quote']=boot(a[a.esito=='Over'])
R['implicita_media']=float((1/a.quota_3h).mean()); R['vinte_reali']=float(a.vinta.mean())
best=a.sort_values('quota_3h').groupby(['partita','tipo','linea','giocatore','esito']).tail(1)
R['miglior_quota_sempre']=boot(best)
for th in [0.0,0.05,0.10,0.15]:
    R[f'modello_valore>{th}']=boot(best[best.val_mod>th])
R['per_tipo_modello_0.10']={t:boot(x) for t,x in best[best.val_mod>0.10].groupby('tipo')}
# calibrazione modello
best['cl']=pd.cut(best.p_mod,[0,.3,.4,.5,.6,.7,1])
R['calibrazione']={str(k):{'prevista':round(float(v.p_mod.mean()),3),'reale':round(float(v.vinta.mean()),3),'n':len(v)} for k,v in best.groupby('cl',observed=True)}
json.dump(R,open('/home/claude/props/risultati_esiti.json','w'),indent=1,default=float)
print(json.dumps(R,indent=1,default=float)); best.to_pickle('/home/claude/props/best_esiti.pkl')
