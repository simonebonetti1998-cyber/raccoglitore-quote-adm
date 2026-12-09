# Modelli a finestra mobile: ogni anno previsto solo con gli anni precedenti
import pandas as pd,numpy as np,pickle,json,sys
from sklearn.linear_model import Ridge
rng=np.random.default_rng(5)
D=pd.read_pickle('dataset_multi.pkl');
import os
MF='/home/claude/raccoglitore-quote-adm/data/meteo/meteo_gare.json'
MET=json.load(open(MF)) if os.path.exists(MF) and os.environ.get('SENZA_METEO')!='1' else []
def pioggia(h,giorno,ora,durata):
    if not h or 'time' not in h or not ora or ora=='None' or not giorno: return np.nan
    t0=pd.Timestamp(f'{giorno} {ora}'); t=pd.to_datetime(h['time']); pr=np.array([x if x is not None else np.nan for x in h['precipitation']],dtype=float)
    m=(t>=t0)&(t<=t0+pd.Timedelta(hours=durata)); return float(np.nansum(pr[m])) if m.any() else np.nan
GI=pd.read_csv('/home/claude/raccoglitore-quote-adm/data/meteo/gare_input.csv'); LON={(int(a),g):float(l) for a,g,l in zip(GI.anno,GI.gpid,GI.lon)}
def ora_stimata(a,g):
    h=int(round(15-LON.get((a,g),0)/15))%24; return f'{h:02d}:00'
mm=[]
for x in MET:
    a_=int(x['anno'])
    if x['ora_gara'] in ('None','',None): x['ora_gara']=ora_stimata(a_,x['gpid'])
    mm.append(dict(anno=int(x['anno']),gpid=x['gpid'],pg_prev=pioggia(x.get('prev'),x['data'],x['ora_gara'],2),pq_prev=pioggia(x.get('prev'),x['data_q'],x['ora_q'],1),
                   pg_oss=pioggia(x.get('oss'),x['data'],x['ora_gara'],2)))
MM=pd.DataFrame(mm,columns=['anno','gpid','pg_prev','pq_prev','pg_oss']); D=D.merge(MM,on=['anno','gpid'],how='left')
D['rainf']=(D.pg_prev.fillna(0)/1.0).clip(0,1); D['rainq']=(D.pq_prev.fillna(0)/0.5).clip(0,1)
D['bag_abil']=D.rainf*D.abil_bagnato.fillna(0); D['bagq_abil']=D.rainq*D.abil_bagnato.fillna(0)
D['qrank']=D.qpos
R=pd.read_pickle('risultati_f1db.pkl'); INFO=pd.read_pickle('info_gare.pkl')
ANNI_TEST=[int(a) for a in sys.argv[1].split(',')] if len(sys.argv)>1 else [2023,2024,2025,2026]
WIN=int(sys.argv[2]) if len(sys.argv)>2 else 99
SUF=sys.argv[3] if len(sys.argv)>3 else ''
RV=['qrank','forma','affinita','teor_rel','passo_rel','deg_rel','vst_rel','bag_abil']
QV=['best_rel','teor_rel','vst_rel','forma_q','forma_team_q','bagq_abil']
def X(df,cols):
    x=df[cols].copy().astype(float)
    for c in cols: x[c]=x[c].fillna(x[c].median() if x[c].notna().any() else 10)
    for c in ['best_rel','teor_rel','passo_rel']:
        if c in x: x[c]=x[c].clip(upper=0.05)*100
    return x
def ordina(perf):
    n,k=perf.shape; o=np.argsort(-perf,1); pos=np.empty_like(o); pos[np.arange(n)[:,None],o]=np.arange(k)[None,:]+1; return pos.astype(np.int8)
def sim_gara(f,pdnf,corr,sig,n,rain=0.0,kr=0.0):
    s=sig*(1+1.2*(0.75-corr))*(1+kr*rain); perf=f[None,:]+rng.normal(0,s,(n,len(f)))
    rit=rng.random((n,len(f)))<pdnf[None,:]; perf[rit]=-1e9+rng.random(rit.sum()); return ordina(perf),rit
def sim_q(f,sig,n,rain=0.0,kq=0.0): return ordina(f[None,:]+rng.normal(0,sig*(1+kq*rain),(n,len(f))))
OUT={}; META={}
for Y in ANNI_TEST:
    tr=D[(D.anno<Y)&(D.anno>=Y-WIN)].copy(); te=D[D.anno==Y].copy()
    # sorpassi per circuito (correlazione griglia-arrivo) dagli anni prima
    cl=R[(R.anno<Y)&R.classificato&R.griglia.notna()&(R.griglia>0)].merge(INFO[['anno','gpid','circ']],on=['anno','gpid'])
    sorp=cl.groupby(['circ','data']).apply(lambda x:x[['griglia','rank']].corr('spearman').iloc[0,1],include_groups=False).groupby('circ').mean()
    msorp=float(sorp.mean())
    for df in (tr,te): df['corr']=df.circ.map(sorp).fillna(msorp)
    base_dnf=float((~tr.classificato).mean())
    for df in (tr,te): df['p_dnf']=(0.5*df.dnf_team.fillna(base_dnf)+0.5*base_dnf).clip(0.03,0.35)
    trc=tr[tr.classificato]
    modelli={'modello':(RV,QV),'libere':([v for v in RV if v!='qrank'],QV),'solo_forma':(['forma'],['forma_q']),'solo_griglia':(['griglia_vera'],['forma_q'])}
    forze={}
    for nome,(rv,qv) in modelli.items():
        mr=Ridge(alpha=1.0).fit(X(trc,rv),trc['rank']); mq=Ridge(alpha=1.0).fit(X(tr.dropna(subset=['qpos']),qv),tr.dropna(subset=['qpos']).qpos)
        tr[f'fr_{nome}']=-mr.predict(X(tr,rv)); te[f'fr_{nome}']=-mr.predict(X(te,rv))
        tr[f'fq_{nome}']=-mq.predict(X(tr,qv)); te[f'fq_{nome}']=-mq.predict(X(te,qv))
    # calibra rumore sugli anni di allenamento (solo modello principale; per i confronti stesso procedimento)
    sig={}
    for nome in modelli:
        best=None
        for s in [2.0,2.5,3.0,3.5,4.0,5.0]:
            b=[]
            for gp,g in tr.groupby(['anno','gpid']):
                pos,_=sim_gara(g[f'fr_{nome}'].values,g.p_dnf.values,g['corr'].iloc[0],s,1500); y=g['rank'].values
                b.append(np.mean([((pos<=k).mean(0)-(y<=k))**2 for k in (3,10)]))
            v=np.mean(b); best=(v,s) if best is None or v<best[0] else best
        bq=None
        for s in [1.0,1.5,2.0,2.5,3.0,3.5,4.0]:
            b=[]
            for gp,g in tr.dropna(subset=['qpos']).groupby(['anno','gpid']):
                pos=sim_q(g[f'fq_{nome}'].values,s,1500); y=g.qpos.values
                b.append(np.mean([((pos<=k).mean(0)-(y<=k))**2 for k in (1,3,10)]))
            v=np.mean(b); bq=(v,s) if bq is None or v<bq[0] else bq
        kr_b=None;kq_b=None
        wet=[(k_,g) for k_,g in tr.groupby(['anno','gpid']) if g.rainf.iloc[0]>0.2]
        wetq=[(k_,g) for k_,g in tr.dropna(subset=['qpos']).groupby(['anno','gpid']) if g.rainq.iloc[0]>0.2]
        for kr in [0.0,0.25,0.5,1.0]:
            b=[]
            for k_,g in wet:
                pos,_=sim_gara(g[f'fr_{nome}'].values,g.p_dnf.values,g['corr'].iloc[0],best[1],1500,g.rainf.iloc[0],kr); y=g['rank'].values
                b.append(np.mean([((pos<=k).mean(0)-(y<=k))**2 for k in (3,10)]))
            v=np.mean(b) if b else 0; kr_b=(v,kr) if kr_b is None or v<kr_b[0] else kr_b
        for kq in [0.0,0.25,0.5,1.0]:
            b=[]
            for k_,g in wetq:
                pos=sim_q(g[f'fq_{nome}'].values,bq[1],1500,g.rainq.iloc[0],kq); y=g.qpos.values
                b.append(np.mean([((pos<=k).mean(0)-(y<=k))**2 for k in (1,3,10)]))
            v=np.mean(b) if b else 0; kq_b=(v,kq) if kq_b is None or v<kq_b[0] else kq_b
        sig[nome]=(best[1],bq[1],kr_b[1],kq_b[1],len(wet),len(wetq))
    # giro veloce: softmax della forza, beta calibrato sugli anni prima
    def pgv(f,pcl,beta): e=np.exp(beta*(f-f.max()))*pcl; return e/e.sum()
    gvb=None
    for beta in [0.1,0.2,0.3,0.5,0.8]:
        ll=[]
        for gp,g in tr.groupby(['anno','gpid']):
            gv=g.giro_veloce.iloc[0]
            if gv is None or gv not in set(g.drv): continue
            p=pgv(g.fr_modello.values,1-g.p_dnf.values,beta); ll.append(-np.log(p[list(g.drv).index(gv)]+1e-9))
        v=np.mean(ll); gvb=(v,beta) if gvb is None or v<gvb[0] else gvb
    META[Y]={'rumore':{k:v for k,v in sig.items()},'beta_giro_veloce':gvb[1],'anni_allenamento':sorted(tr.anno.unique().tolist())}
    for gp,g in te.groupby('gpid'):
        g=g.reset_index(drop=True); o={'piloti':g,'sim':{}}
        for nome in modelli:
            pr,rit=sim_gara(g[f'fr_{nome}'].values,g.p_dnf.values,g['corr'].iloc[0],sig[nome][0],6000,g.rainf.iloc[0],sig[nome][2])
            pq=sim_q(g[f'fq_{nome}'].values,sig[nome][1],6000,g.rainq.iloc[0],sig[nome][3])
            o['sim'][nome]=(pr,rit,pq)
            o[f'gv_{nome}']=pgv(g[f'fr_{nome}'].values,1-g.p_dnf.values,gvb[1])
        OUT[(Y,gp)]=o
    print(Y,META[Y],flush=True)
pickle.dump(OUT,open(f'sim_multi{SUF}.pkl','wb')); json.dump({str(k):v for k,v in META.items()},open(f'meta_multi{SUF}.json','w'),indent=1,default=str)
