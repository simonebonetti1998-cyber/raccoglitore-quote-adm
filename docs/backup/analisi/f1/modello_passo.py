import pandas as pd,numpy as np,itertools,json
L=pd.read_pickle('/home/claude/f1/giri.pkl')
# --- esito gara: giri completati e posizione all'ultimo giro
R=L[L.ses=='Race']
fin=R.sort_values('lap').groupby(['anno','gp','drv']).agg(giri=('lap','max'),pos=('pos','last')).reset_index()
fin['ord']=-fin.giri*100+fin.pos.fillna(99)
fin['rank']=fin.groupby(['anno','gp']).ord.rank(method='first')
# --- qualifica: miglior giro
Q=L[(L.ses=='Qualifying')&L.t.notna()].groupby(['anno','gp','drv']).t.min().rename('qbest').reset_index()
Q['qrank']=Q.groupby(['anno','gp']).qbest.rank(method='first')
Q['qgap']=Q.qbest/Q.groupby(['anno','gp']).qbest.transform('min')-1
# --- passo gara delle libere
P=L[L.ses.str.startswith('Practice')&L.t.notna()&~L.pin&~L.pout&L.comp.isin(['SOFT','MEDIUM','HARD'])].copy()
P['stlen']=P.groupby(['anno','gp','ses','drv','stint']).lap.transform('size')
P=P[P.stlen>=5]
med=P.groupby(['anno','gp','ses','drv','stint']).t.transform('median')
P=P[(P.t<med*1.03)&(P.t>med*0.97)]                     # niente giri lenti/spinti anomali
P=P[P.groupby(['anno','gp','ses','drv','stint']).lap.transform('size')>=5]
# correzione gomma: per ogni gp+sessione, effetto compound ed eta' gomma (minimi quadrati con effetto pilota-stint)
out=[]
for (a,g,s),x in P.groupby(['anno','gp','ses']):
    x=x.copy(); x['st']=x.drv+'_'+x.stint.astype(str)
    # pendenza degrado: dentro ogni stint (demeaned)
    xm=x.t-x.groupby('st').t.transform('mean'); lm=x.life-x.groupby('st').life.transform('mean')
    deg=float((xm*lm).sum()/max((lm*lm).sum(),1e-9)); deg=min(max(deg,0),0.3)
    x['tc']=x.t-deg*(x.life-5)
    cm=x.groupby('comp').tc.median(); base=cm.get('MEDIUM',cm.median())
    x['tc']=x.tc-x.comp.map(cm-base)
    v=x.groupby('drv').agg(passo=('tc','median'),n=('tc','size')).reset_index(); v['anno']=a; v['gp']=g; v['ses']=s
    out.append(v)
V=pd.concat(out)
V['rel']=V.passo/V.groupby(['anno','gp','ses']).passo.transform('median')-1
# combina sessioni: media pesata per giri; FP2 pesa doppio
V['w']=V.n*np.where(V.ses=='Practice 2',2,1)
S=V.groupby(['anno','gp','drv']).apply(lambda z: pd.Series({'passo_rel':np.average(z.rel,weights=z.w),'giri_lunghi':z.n.sum()}),include_groups=False).reset_index()
D=fin.merge(Q,on=['anno','gp','drv'],how='left').merge(S,on=['anno','gp','drv'],how='left')
D.to_pickle('/home/claude/f1/dataset_gara.pkl')
print('copertura passo',D.passo_rel.notna().mean().round(3),'qualifica',D.qrank.notna().mean().round(3))
# --- coppie testa a testa
pairs=[]
for (a,g),x in D.groupby(['anno','gp']):
    x=x.reset_index(drop=True)
    for i,j in itertools.combinations(range(len(x)),2):
        A,B=x.loc[i],x.loc[j]
        pairs.append(dict(anno=a,gp=g,y=float(A['rank']<B['rank']),dq=B.qrank-A.qrank,dqg=(B.qgap-A.qgap)*100,dp=(B.passo_rel-A.passo_rel)*100))
pr=pd.DataFrame(pairs)
pr=pd.concat([pr,pr.assign(y=1-pr.y,dq=-pr.dq,dqg=-pr.dqg,dp=-pr.dp)])   # simmetrico
from sklearn.linear_model import LogisticRegression
def fit_eval(cols):
    tr=pr[(pr.anno==2025)].dropna(subset=cols); te=pr[(pr.anno==2026)].dropna(subset=cols)
    m=LogisticRegression(fit_intercept=False,C=1.0).fit(tr[cols],tr.y)
    p=m.predict_proba(te[cols])[:,1]
    return {'coef':dict(zip(cols,np.round(m.coef_[0],3))),'n_test':int(len(te)/2),'accuratezza':float(((p>0.5)==te.y).mean()),'brier':float(((p-te.y)**2).mean()),'te':te.assign(p=p)}
res={}
common=pr.dropna(subset=['dq','dqg','dp'])
pr=common
for name,cols in (('solo passo libere (prima delle qualifiche)',['dp']),('solo qualifica (posizione)',['dq']),('solo qualifica (distacco in %)',['dqg']),('qualifica + passo libere',['dqg','dp'])):
    r=fit_eval(cols); te=r.pop('te'); res[name]=r
    if name=='qualifica + passo libere': best=te
# calibrazione del modello completo sul 2026
best['cl']=pd.cut(best.p,[0,.2,.35,.5,.65,.8,1])
cal=best.groupby('cl',observed=True).agg(prevista=('p','mean'),reale=('y','mean'),n=('y','size')).round(3)
res['calibrazione_2026']={str(k):v for k,v in cal.to_dict('index').items()}
# guadagno del passo nei testa a testa "stretti" (qualifica vicina): dove la griglia dice poco
st=best[(best.dqg.abs()<0.3)]
res['coppie_vicine_in_qualifica']={'n':int(len(st)/2),'acc_modello':float(((st.p>0.5)==st.y).mean())}
st2=st.assign(pq=st.dqg>0); res['coppie_vicine_in_qualifica']['acc_solo_qualifica']=float(((st2.dqg>0)==st2.y).mean())
json.dump(res,open('/home/claude/f1/risultati_passo.json','w'),indent=1,default=float)
print(json.dumps(res,indent=1,default=float))
