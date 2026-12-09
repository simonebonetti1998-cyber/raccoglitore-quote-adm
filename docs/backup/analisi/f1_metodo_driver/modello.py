import pandas as pd,numpy as np,json,itertools,yaml,glob,unicodedata
from sklearn.linear_model import LogisticRegression
L=pd.read_pickle('/home/claude/f1/metodo_driver/giri_completi.pkl')
# ---------- esito gara (giri completati + posizione finale) e qualifica
R=L[L.ses=='Race']
fin=R.sort_values('lap').groupby(['anno','gp','drv']).agg(giri=('lap','max')).reset_index()
lastpos=R.dropna(subset=['t']).sort_values('lap').groupby(['anno','gp','drv']).lap.max()
# posizione: ordina per giri desc e tempo cumulato
cum=R.groupby(['anno','gp','drv']).t.sum().rename('tcum')
fin=fin.merge(cum,on=['anno','gp','drv'])
fin['rank']=fin.sort_values(['giri','tcum'],ascending=[False,True]).groupby(['anno','gp']).cumcount()+1
fin['rank']=fin.groupby(['anno','gp'])['giri'].rank(ascending=False,method='first')  # placeholder overwritten below
fin=fin.sort_values(['anno','gp','giri','tcum'],ascending=[True,True,False,True]); fin['rank']=fin.groupby(['anno','gp']).cumcount()+1
maxg=fin.groupby(['anno','gp']).giri.transform('max'); fin['classificato']=fin.giri>=0.9*maxg
# ---------- esito UFFICIALE da f1db (penalita' incluse): sostituisce il rank ricavato dai tempi
import yaml as _y, glob as _g, unicodedata as _u
_abbr={}
for _f in _g.glob('/tmp/f1db/src/data/drivers/*.yml'):
    _d=_y.safe_load(open(_f)); _abbr[_d['id']]=_d.get('abbreviation')
def _n(s): return _u.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
_uff=[]
for _y_ in (2025,2026):
    for _rd in sorted(_g.glob(f'/tmp/f1db/src/data/seasons/{_y_}/races/*')):
        _r=_y.safe_load(open(_rd+'/race.yml'))
        for _i,_x in enumerate(_y.safe_load(open(_rd+'/race-results.yml')) or []):
            _pos=_i+1
            _uff.append(dict(anno=_y_,data_uff=pd.Timestamp(_r['date']),nome_uff=_n(_r['officialName']),drv=_abbr.get(_x['driverId']),rank_uff=_pos,
                             classificato_uff=pd.notna(pd.to_numeric(_x.get('position'),errors='coerce'))))
UFF=pd.DataFrame(_uff)
Q=L[(L.ses=='Qualifying')&L.t.notna()].groupby(['anno','gp','drv']).t.min().rename('qbest').reset_index()
Q['qgap']=Q.qbest/Q.groupby(['anno','gp']).qbest.transform('min')-1; Q['qrank']=Q.groupby(['anno','gp']).qbest.rank(method='first')
# ---------- libere: passo lungo corretto (intercetta a gomma nuova), degrado, miglior giro, giro teorico, velocita'
P=L[L.ses.str.startswith('Practice')].copy()
feat=[]
for (a,g),x in P.groupby(['anno','gp']):
    x=x[x.t.notna()]
    best=x.groupby('drv').t.min(); ref=best.min()
    teor=x.groupby('drv')[['s1','s2','s3']].min().sum(axis=1,min_count=3)
    vst=x.groupby('drv')[['vst','vfl','vi2']].max()
    # stint lunghi
    y=x[~x.pin&~x.pout&x.comp.isin(['SOFT','MEDIUM','HARD'])].copy()
    y['n']=y.groupby(['ses','drv','stint']).lap.transform('size'); y=y[y.n>=5]
    med=y.groupby(['ses','drv','stint']).t.transform('median'); y=y[(y.t<med*1.025)&(y.t>med*0.975)]
    rows=[]
    for (s,d,st),z in y.groupby(['ses','drv','stint']):
        if len(z)<5: continue
        b=np.polyfit(z.life,z.t,1)
        rows.append(dict(ses=s,drv=d,comp=z.comp.iloc[0],a=b[1]+b[0]*3,b=b[0],n=len(z)))
    st=pd.DataFrame(rows)
    if len(st):
        off=st.groupby('comp').a.median(); base=off.get('MEDIUM',off.median()); st['a']=st.a-st.comp.map(off-base)
        lp=st.groupby('drv').apply(lambda z: pd.Series({'passo':np.average(z.a,weights=z.n),'degrado':np.average(z.b,weights=z.n),'giri_lunghi':z.n.sum()}),include_groups=False)
    else: lp=pd.DataFrame(columns=['passo','degrado','giri_lunghi'])
    f=pd.DataFrame({'best':best,'teor':teor}).join(vst).join(lp)
    f['best_rel']=f.best/ref-1; f['teor_rel']=f.teor/f.teor.min()-1
    f['passo_rel']=f.passo/f.passo.median()-1 if f.passo.notna().any() else np.nan
    f['vst_rel']=f.vst-f.vst.median(); f['deg_rel']=f.degrado-f.degrado.median()
    f['anno']=a; f['gp']=g; feat.append(f.reset_index().rename(columns={'index':'drv'}))
F=pd.concat(feat)
D=fin.merge(Q,on=['anno','gp','drv'],how='left').merge(F,on=['anno','gp','drv'],how='left')
# ---------- data dei gp (f1db) per forma e affinita'
def norm(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
GPID={'Abu Dhabi Grand Prix':'abu-dhabi','Australian Grand Prix':'australia','Austrian Grand Prix':'austria','Azerbaijan Grand Prix':'azerbaijan','Bahrain Grand Prix':'bahrain',
 'Barcelona Grand Prix':'barcelona-catalunya','Belgian Grand Prix':'belgium','British Grand Prix':'great-britain','Canadian Grand Prix':'canada','Chinese Grand Prix':'china',
 'Dutch Grand Prix':'netherlands','Emilia Romagna Grand Prix':'emilia-romagna','Hungarian Grand Prix':'hungary','Italian Grand Prix':'italy','Japanese Grand Prix':'japan',
 'Las Vegas Grand Prix':'las-vegas','Mexico City Grand Prix':'mexico','Miami Grand Prix':'miami','Monaco Grand Prix':'monaco','Qatar Grand Prix':'qatar',
 'Saudi Arabian Grand Prix':'saudi-arabia','Singapore Grand Prix':'singapore','Spanish Grand Prix':'spain','São Paulo Grand Prix':'sao-paulo','United States Grand Prix':'united-states'}
dates={}
for y in (2025,2026):
    for rd in sorted(glob.glob(f'/tmp/f1db/src/data/seasons/{y}/races/*')):
        r=yaml.safe_load(open(rd+'/race.yml'))
        for nome,gid in GPID.items():
            if r['grandPrixId']==gid: dates[(y,nome)]=pd.Timestamp(r['date'])
D['data']=[dates.get((a,g)) for a,g in zip(D.anno,D.gp)]
D=D.dropna(subset=['data']).sort_values('data')
D=D.merge(UFF[['data_uff','drv','rank_uff','classificato_uff']],left_on=['data','drv'],right_on=['data_uff','drv'],how='left')
print('esiti ufficiali trovati',D.rank_uff.notna().mean().round(3),'differenze di posizione',(D.rank_uff!=D['rank']).mean().round(3))
D['rank']=D.rank_uff.fillna(D['rank']); D['classificato']=D.classificato_uff.fillna(D.classificato).astype(bool); D=D.drop(columns=['data_uff','rank_uff','classificato_uff'])
D['forma']=D.groupby('drv')['rank'].transform(lambda s: s.shift(1).rolling(4,min_periods=1).mean())
D['forma_team']=D.groupby(['team','anno'])['rank'].transform(lambda s: s.shift(2).rolling(8,min_periods=2).mean()) if 'team' in D else np.nan
# team per pilota dalle libere
tm=L.dropna(subset=['team']).groupby(['anno','gp','drv']).team.first()
D=D.merge(tm.rename('squadra'),on=['anno','gp','drv'],how='left')
D['affinita']=D.apply(lambda r: D[(D.anno==r.anno-1)&(D.gp==r.gp)&(D.drv==r.drv)]['rank'].mean() if r.anno==2026 else np.nan,axis=1)
D['affinita']=D.affinita.fillna(D.forma)
D.to_pickle('/home/claude/f1/metodo_driver/dataset.pkl')
print('righe',len(D),'gp',D.groupby('anno').gp.nunique().to_dict())
print(D[['best_rel','teor_rel','passo_rel','vst_rel','deg_rel','forma','qrank']].notna().mean().round(2).to_dict())
# ---------- modelli: probabilita' di top3/top5/top10 (logistica), train 2025 test 2026
VAR_PRE=['forma','affinita','best_rel','teor_rel','passo_rel','vst_rel','deg_rel']
VAR_BASE=['forma']; VAR_POST=VAR_PRE+['qrank','qgap']; VAR_GRIGLIA=['qrank']
res={}
def prep(df,cols):
    X=df[cols].copy()
    for c in cols: X[c]=X[c].fillna(X[c].median())
    for c in ['best_rel','teor_rel','passo_rel','qgap']:
        if c in X: X[c]=X[c].clip(upper=0.05)*100
    return X
for k in (3,5,10):
    D[f'top{k}']=(D['rank']<=k).astype(int)
    res[f'top{k}']={}
    tr=D[D.anno==2025]; te=D[D.anno==2026]
    for nome,cols in (('solo forma',VAR_BASE),('stile Driver dopo le libere',VAR_PRE),('solo griglia',VAR_GRIGLIA),('stile Driver dopo le qualifiche',VAR_POST)):
        m=LogisticRegression(C=1.0,max_iter=2000).fit(prep(tr,cols),tr[f'top{k}'])
        p=m.predict_proba(prep(te,cols))[:,1]
        te=te.assign(**{f'p_{k}_{nome}':p})
        res[f'top{k}'][nome]={'brier':float(((p-te[f'top{k}'])**2).mean()),'logloss':float(-np.mean(te[f'top{k}']*np.log(np.clip(p,1e-4,1))+(1-te[f'top{k}'])*np.log(np.clip(1-p,1e-4,1))))}
        D.loc[te.index,f'p_{k}_{nome}']=p
        if nome.startswith('stile'): res[f'top{k}'][nome]['coef']=dict(zip(cols,np.round(m.coef_[0],3)))
# ---------- testa a testa
pairs=[]
for (a,g),x in D.groupby(['anno','gp']):
    x=x.reset_index(drop=True)
    for i,j in itertools.combinations(range(len(x)),2):
        A,B=x.loc[i],x.loc[j]; r={'anno':a,'gp':g,'A':A.drv,'B':B.drv,'y':int(A['rank']<B['rank'])}
        for c in VAR_POST: r['d_'+c]=(A[c]-B[c]) if pd.notna(A[c]) and pd.notna(B[c]) else 0.0
        pairs.append(r)
pr=pd.DataFrame(pairs)
for c in ['d_best_rel','d_teor_rel','d_passo_rel','d_qgap']: pr[c]=pr[c].clip(-0.05,0.05)*100
res['testa_a_testa']={}
for nome,cols in (('solo forma',['forma']),('stile Driver dopo le libere',VAR_PRE),('solo griglia',['qrank']),('stile Driver dopo le qualifiche',VAR_POST)):
    cc=['d_'+c for c in cols]; tr=pr[pr.anno==2025]; te=pr[pr.anno==2026]
    m=LogisticRegression(C=1.0,max_iter=2000,fit_intercept=False).fit(tr[cc],tr.y); p=m.predict_proba(te[cc])[:,1]
    res['testa_a_testa'][nome]={'accuratezza':float(((p>0.5)==te.y).mean()),'brier':float(((p-te.y)**2).mean()),'coppie_test':len(te)}
    pr.loc[te.index,'p_'+nome]=p
pr.to_pickle('/home/claude/f1/metodo_driver/coppie.pkl'); D.to_pickle('/home/claude/f1/metodo_driver/dataset_pred.pkl')
json.dump(res,open('/home/claude/f1/metodo_driver/risultati_modello.json','w'),indent=1,default=float)
print(json.dumps(res,indent=1,default=float))
