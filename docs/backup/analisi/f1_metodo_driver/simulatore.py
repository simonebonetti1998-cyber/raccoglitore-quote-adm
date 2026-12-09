import pandas as pd,numpy as np,yaml,glob,json,os
from sklearn.linear_model import Ridge
rng=np.random.default_rng(7)
D=pd.read_pickle('/home/claude/f1/metodo_driver/dataset_pred.pkl')
# ---------- circuiti e storico f1db (2014-2026): sorpassi, ritiri
rows=[];gpinfo={}
for y in range(2014,2027):
    for rd in sorted(glob.glob(f'/tmp/f1db/src/data/seasons/{y}/races/*')):
        r=yaml.safe_load(open(rd+'/race.yml')); gpinfo[(y,str(r['date']))]=r['circuitId']
        for x in (yaml.safe_load(open(rd+'/race-results.yml')) or []):
            rows.append(dict(anno=y,data=pd.Timestamp(r['date']),circ=r['circuitId'],team=x['constructorId'],pilota=x['driverId'],griglia=pd.to_numeric(x.get('gridPosition'),errors='coerce'),
                             pos=pd.to_numeric(x.get('position'),errors='coerce')))
H=pd.DataFrame(rows)
cl=H.dropna(subset=['griglia','pos']); cl=cl[cl.griglia>0]
sorp=cl[cl.anno<=2025].groupby('circ').apply(lambda g: g.groupby('data').apply(lambda x: x[['griglia','pos']].corr('spearman').iloc[0,1]).mean(),include_groups=False)
media_sorp=sorp.mean()
D['circ']=[gpinfo.get((a,str(d.date())),None) for a,d in zip(D.anno,D.data)]
D['corr_griglia_pista']=D.circ.map(sorp).fillna(media_sorp)
# ritiri: tasso per squadra nelle 10 gare precedenti (dal dataset: non classificati), ristretto verso la media
D=D.sort_values('data'); D['dnf']=(~D.classificato).astype(int)
gm=D.groupby(['squadra','data']).dnf.mean().reset_index().sort_values('data')
gm['dnf_team']=gm.groupby('squadra').dnf.transform(lambda s: s.shift(1).rolling(10,min_periods=1).mean())
D=D.merge(gm[['squadra','data','dnf_team']],on=['squadra','data'],how='left')
base_dnf=D.dnf.mean(); D['p_dnf']=(0.5*D.dnf_team.fillna(base_dnf)+0.5*base_dnf).clip(0.03,0.35)
# ---------- punteggio di forza (regressione del piazzamento fra i classificati), costruito sul 2025
VARS=['qrank','forma','affinita','teor_rel','passo_rel','deg_rel','vst_rel']
def X(df):
    x=df[VARS].copy()
    for c in VARS: x[c]=x[c].fillna(x[c].median() if x[c].notna().any() else 0)
    for c in ['teor_rel','passo_rel']: x[c]=x[c].clip(upper=0.05)*100
    return x
tr=D[(D.anno==2025)&D.classificato]
m=Ridge(alpha=1.0).fit(X(tr),tr['rank'])
D['forza']=-m.predict(X(D))
coef=dict(zip(VARS,np.round(m.coef_,3)))
# ---------- simulazione: prestazione = forza + rumore; rumore piu' grande dove la griglia conta meno
def simula(g,sig,n=10000):
    f=g.forza.values; pd_=g.p_dnf.values; k=len(f)
    s=sig*(1+1.2*(0.75-g.corr_griglia_pista.iloc[0]))
    perf=f[None,:]+rng.normal(0,s,(n,k))
    rit=rng.random((n,k))<pd_[None,:]
    perf[rit]=-1e9+rng.random(rit.sum())
    ordine=np.argsort(-perf,axis=1); pos=np.empty_like(ordine); r=np.arange(k)
    pos[np.arange(n)[:,None],ordine]=r[None,:]+1
    return pos,rit
def probs(g,sig):
    pos,rit=simula(g,sig)
    out=pd.DataFrame({'drv':g.drv.values})
    for kk in (1,3,5,7,10): out[f's_{kk}']=(pos<=kk).mean(0)
    return out,pos
# calibra il rumore sul 2025 (Brier medio top3/top10)
best=None
for sig in [1.5,2.0,2.5,3.0,3.5,4.0,5.0]:
    b=[]
    for (a,gp),g in D[D.anno==2025].groupby(['anno','gp']):
        o,_=probs(g.reset_index(drop=True),sig); y=g['rank'].values
        b.append(np.mean([(o[f's_{k}']-(y<=k))**2 for k in (3,10)]))
    sc=float(np.mean(b)); best=(sc,sig) if best is None or sc<best[0] else best
SIG=best[1]
# verifica 2026
res={'coef':coef,'rumore':SIG,'sorpassi_meno_griglia':sorp.sort_values().head(5).round(2).to_dict(),'sorpassi_piu_griglia':sorp.sort_values().tail(5).round(2).to_dict()}
allp=[];H2H=[]
for (a,gp),g in D[D.anno==2026].groupby(['anno','gp']):
    g=g.reset_index(drop=True); o,pos=probs(g,SIG); o['gp']=gp; o['rank']=g['rank'].values; allp.append(o)
    # testa a testa fra compagni
    for t,x in g.groupby('squadra'):
        if len(x)!=2: continue
        i,j=x.index
        H2H.append(dict(gp=gp,A=g.drv[i],B=g.drv[j],p=float((pos[:,i]<pos[:,j]).mean()),y=int(g['rank'][i]<g['rank'][j]),
                        qa=g.qrank[i]<g.qrank[j]))
P=pd.concat(allp); H2=pd.DataFrame(H2H)
P=P.merge(D[D.anno==2026][['gp','drv']+[c for c in D.columns if c.startswith('p_') and 'qualifiche' in c]],on=['gp','drv'])
for k in (3,5,10):
    y=(P['rank']<=k)
    res[f'top{k}_brier']={'simulatore':float(((P[f's_{k}']-y)**2).mean()),'logistico':float(((P[f'p_{k}_stile Driver dopo le qualifiche']-y)**2).mean())}
res['h2h_compagni']={'n':len(H2),'acc_simulatore':float(((H2.p>0.5)==H2.y).mean()),'acc_qualifica':float((H2.qa==H2.y).mean()),'brier':float(((H2.p-H2.y)**2).mean())}
# calibrazione podio
P['cl']=pd.cut(P.s_3,[0,.1,.3,.5,.7,.9,1.0001])
res['calibrazione_podio']={str(k):{'prevista':round(float(v.s_3.mean()),3),'reale':round(float((v['rank']<=3).mean()),3),'n':len(v)} for k,v in P.groupby('cl',observed=True)}
P.to_pickle('/home/claude/f1/metodo_driver/prob_simulatore_2026.pkl'); H2.to_pickle('/home/claude/f1/metodo_driver/h2h_compagni_2026.pkl'); D.to_pickle('/home/claude/f1/metodo_driver/dataset_sim.pkl')
json.dump(res,open('/home/claude/f1/metodo_driver/risultati_simulatore.json','w'),indent=1,default=float)
print(json.dumps(res,indent=1,default=float))
