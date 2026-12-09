import pandas as pd,numpy as np,yaml,glob,json,pickle
from sklearn.linear_model import Ridge
rng=np.random.default_rng(11)
D=pd.read_pickle('../dataset_sim.pkl')
# ---- info ufficiali f1db per gara
abbr={};nome={}
for f in glob.glob('/tmp/f1db/src/data/drivers/*.yml'):
    d=yaml.safe_load(open(f)); abbr[d['id']]=d.get('abbreviation'); nome[d.get('abbreviation')]=d.get('lastName') or d['name']
INFO={};QP=[]
for y in (2025,2026):
    for rd in sorted(glob.glob(f'/tmp/f1db/src/data/seasons/{y}/races/*')):
        r=yaml.safe_load(open(rd+'/race.yml'))
        key=(y,str(r['date']))
        INFO[key]=dict(gpid=r['grandPrixId'],circ=r['circuitId'],tipo=r.get('circuitType'),sprint=bool(r.get('sprintRaceDate')),
            qdate=str(r.get('qualifyingDate')),qtime=str(r.get('qualifyingTime')),rtime=str(r.get('time')),round=r['round'])
        try: q=yaml.safe_load(open(rd+'/qualifying-results.yml')) or []
        except FileNotFoundError: q=[]
        for x in q:
            QP.append(dict(anno=y,data=str(r['date']),drv=abbr.get(x['driverId']),qpos=pd.to_numeric(x.get('position'),errors='coerce'),team_id=x['constructorId']))
QP=pd.DataFrame(QP)
D['dstr']=D.data.dt.date.astype(str)
D=D.merge(QP,left_on=['anno','dstr','drv'],right_on=['anno','data','drv'],how='left',suffixes=('','_q')).drop(columns='data_q')
for k in ['gpid','sprint','tipo','qdate','qtime','round']:
    D[k]=[INFO.get((a,s),{}).get(k) for a,s in zip(D.anno,D.dstr)]
D['qpos']=D.qpos.fillna(D.qrank)
# forma in qualifica (prima della gara corrente)
D=D.sort_values('data')
D['forma_q']=D.groupby('drv').qpos.transform(lambda s:s.shift(1).rolling(4,min_periods=1).mean())
tq=D.groupby(['squadra','data']).qpos.mean().reset_index().sort_values('data')
tq['forma_team_q']=tq.groupby('squadra').qpos.transform(lambda s:s.shift(1).rolling(4,min_periods=1).mean())
D=D.merge(tq[['squadra','data','forma_team_q']],on=['squadra','data'],how='left')
QV=['best_rel','teor_rel','vst_rel','forma_q','forma_team_q']
def XQ(df):
    x=df[QV].copy()
    for c in QV: x[c]=x[c].fillna(x[c].median() if x[c].notna().any() else 10)
    for c in ['best_rel','teor_rel']: x[c]=x[c].clip(upper=0.04)*100
    return x
tr=D[D.anno==2025].dropna(subset=['qpos'])
mq=Ridge(alpha=1.0).fit(XQ(tr),tr.qpos); D['forza_q']=-mq.predict(XQ(D))
def simq(g,sig,n=10000):
    f=g.forza_q.values; perf=f[None,:]+rng.normal(0,sig,(n,len(f)))
    o=np.argsort(-perf,1); pos=np.empty_like(o); pos[np.arange(n)[:,None],o]=np.arange(len(f))[None,:]+1; return pos
best=None
for sig in [1.0,1.5,2.0,2.5,3.0,3.5,4.0]:
    b=[]
    for gp,g in D[D.anno==2025].groupby('gp'):
        g=g.reset_index(drop=True); pos=simq(g,sig,4000); y=g.qpos.values
        b.append(np.mean([((pos<=k).mean(0)-(y<=k))**2 for k in (1,3)]))
    s=float(np.mean(b)); best=(s,sig) if best is None or s<best[0] else best
SIGQ=best[1]
SIG=json.load(open('../risultati_simulatore.json'))['rumore']
PUNTI=np.array([25,18,15,12,10,8,6,4,2,1]+[0]*20)
def simr(g,sig,n=10000):
    f=g.forza.values; k=len(f); s=sig*(1+1.2*(0.75-g.corr_griglia_pista.iloc[0]))
    perf=f[None,:]+rng.normal(0,s,(n,k)); rit=rng.random((n,k))<g.p_dnf.values[None,:]
    perf[rit]=-1e9+rng.random(rit.sum())
    o=np.argsort(-perf,1); pos=np.empty_like(o); pos[np.arange(n)[:,None],o]=np.arange(k)[None,:]+1; return pos,rit
OUT={}
for gp,g in D[D.anno==2026].groupby('gp'):
    g=g.reset_index(drop=True)
    pq=simq(g,SIGQ); pr,rit=simr(g,SIG)
    pil=pd.DataFrame({'drv':g.drv,'team':g.squadra,'qpos':g.qpos,'rank':g['rank'],'classificato':g.classificato,
        'q_pole':(pq==1).mean(0),'q_top3':(pq<=3).mean(0),'q_top10':(pq<=10).mean(0),
        'r_1':(pr==1).mean(0),'r_3':(pr<=3).mean(0),'r_5':(pr<=5).mean(0),'r_10':(pr<=10).mean(0),'r_dnf':rit.mean(0),
        'best_rel':g.best_rel,'teor_rel':g.teor_rel,'passo_rel':g.passo_rel,'deg_rel':g.deg_rel,'vst_rel':g.vst_rel,
        'forma':g.forma,'forma_q':g.forma_q,'affinita':g.affinita,'giri_lunghi':g.giri_lunghi})
    teams=g.squadra.values; ut=sorted(set(teams))
    tp_pole={t:float((teams[np.argmin(pq,1)]==t).mean()) for t in ut}
    tp_win={t:float((teams[np.argmin(pr,1)]==t).mean()) for t in ut}
    pts=PUNTI[pr-1]; tpts=np.stack([pts[:,teams==t].sum(1) for t in ut],1)
    top=np.argmax(tpts+rng.random(tpts.shape)*1e-3,1); tp_most={t:float((top==i).mean()) for i,t in enumerate(ut)}
    OUT[gp]=dict(piloti=pil,pq=pq.astype(np.int8),pr=pr.astype(np.int8),drv=list(g.drv),team_pole=tp_pole,team_win=tp_win,team_most=tp_most,
                 info={k:g[k].iloc[0] for k in ['gpid','sprint','tipo','qdate','qtime','round','dstr']})
pickle.dump(OUT,open('prob_v2.pkl','wb'))
D.to_pickle('dataset_v2.pkl')
# verifiche 2026 (fuori campione per le qualifiche)
P=pd.concat([v['piloti'].assign(gp=k) for k,v in OUT.items()])
res={'rumore_qualifica':SIGQ,'coef_qualifica':dict(zip(QV,np.round(mq.coef_,2)))}
y=P.qpos==1; res['pole']={'brier_modello':float(((P.q_pole-y)**2).mean()),'pole_azzeccate_favorito':float(P.loc[P.groupby('gp').q_pole.idxmax()].qpos.eq(1).mean()) if False else None}
fav=P.sort_values('q_pole').groupby('gp').tail(1); res['pole']['favorito_fa_pole']=float((fav.qpos==1).mean())
# baseline: chi era piu' veloce nelle libere
bl=P.sort_values('best_rel').groupby('gp').head(1); res['pole']['piu_veloce_libere_fa_pole']=float((bl.qpos==1).mean())
for nm,c in [('pole','q_pole')]:
    P['cl']=pd.cut(P[c],[0,.2,.4,.6,.8,1.001]); res['calibrazione_pole']={str(k):[round(float(v[c].mean()),2),round(float((v.qpos==1).mean()),2),len(v)] for k,v in P.groupby('cl',observed=True)}
# H2H qualifica fra compagni
h=[]
for gp,v in OUT.items():
    p=v['piloti']
    for t,x in p.groupby('team'):
        if len(x)!=2: continue
        i,j=x.index; pa=float((v['pq'][:,i]<v['pq'][:,j]).mean())
        h.append(dict(p=pa,y=int(p.qpos[i]<p.qpos[j])))
h=pd.DataFrame(h); res['h2h_quali_compagni']={'n':len(h),'acc':float(((h.p>.5)==h.y).mean()),'acc_sopra_70':float(((h[(h.p>.7)|(h.p<.3)].p>.5)==h[(h.p>.7)|(h.p<.3)].y).mean()),'n_sopra_70':int(((h.p>.7)|(h.p<.3)).sum())}
json.dump(res,open('risultati_modelli_v2.json','w'),indent=1,default=str); print(json.dumps(res,indent=1,default=str))
