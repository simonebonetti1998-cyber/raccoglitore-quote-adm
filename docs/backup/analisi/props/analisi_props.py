import pandas as pd,numpy as np,glob,json
rng=np.random.default_rng(3)
ADM={"sisal.it","goldbet.it","admiralbet.it","netbet.it","leovegas.it","eurobet.it","quigioco.it"}
d=pd.concat([pd.read_csv(f,dtype={'giocatore':str,'market_id':str,'partita':str}) for f in glob.glob('/home/claude/raccoglitore-quote-adm/data/censimento_nba_giocatori/**/*.csv.gz',recursive=True)])
d=d[d.tipo.str.startswith('playertotals')].drop_duplicates(['partita','bookmaker','market_id','giocatore','esito'],keep='last')
for c in ['quota_3h','quota_chiusura']: d[c]=pd.to_numeric(d[c],errors='coerce')
K=['partita','market_id','giocatore']
def coppie(df,col):
    w=df.pivot_table(index=K+['bookmaker','tipo','linea'],columns='esito',values=col,aggfunc='last').dropna()
    w=w[(w.Over>1)&(w.Under>1)].reset_index()
    lo=np.full(len(w),0.2); hi=np.full(len(w),5.0)
    for _ in range(50):
        k=(lo+hi)/2; s=w.Over**-k+w.Under**-k; hi=np.where(s<1,k,hi); lo=np.where(s>=1,k,lo)
    k=(lo+hi)/2; po=w.Over**-k; pu=w.Under**-k
    w['p_over']=po/(po+pu); w['marg']=1/w.Over+1/w.Under-1
    return w
c3=coppie(d,'quota_3h'); cc=coppie(d,'quota_chiusura')
R={}
R['partite']=int(d.partita.nunique()); R['giocatori']=int(d.giocatore.nunique())
m=c3[c3.bookmaker.isin(ADM)|(c3.bookmaker=='pinnacle')]
R['margine_per_sito']=m.groupby('bookmaker').marg.median().round(4).to_dict()
R['margine_per_tipo_ADM']=m[m.bookmaker.isin(ADM)].groupby('tipo').marg.median().round(4).to_dict()
R['coppie_per_sito']=m.groupby('bookmaker').size().to_dict()
pin3=c3[c3.bookmaker=='pinnacle'][K+['p_over']].rename(columns={'p_over':'pin3'})
pinc=cc[cc.bookmaker=='pinnacle'][K+['p_over']].rename(columns={'p_over':'pinc'})
adm=c3[c3.bookmaker.isin(ADM)].merge(pin3,on=K,how='left').merge(pinc,on=K,how='left')
R['copertura_pinnacle']=float(adm.pinc.notna().mean())
# disaccordo tra siti ADM sulla stessa linea (probabilita' senza margine)
g=adm.groupby(K).p_over.agg(['min','max','size']); g=g[g['size']>=3]
R['disaccordo_ADM_mediano']=float((g['max']-g['min']).median()); R['disaccordo_ADM_p90']=float((g['max']-g['min']).quantile(.9))
# miglior combinazione Over/Under fra siti ADM (surebet / middle a parita' di linea)
best=adm.groupby(K).agg(bo=('Over','max'),bu=('Under','max'),n=('bookmaker','size'))
best=best[best.n>=2]; best['somma']=1/best.bo+1/best.bu
R['linee_con_2_o_piu_siti']=len(best); R['margine_quota_migliore_mediano']=float(best.somma.median()-1); R['pct_surebet_stessa_linea']=float((best.somma<1).mean())
# CLV: miglior quota ADM a 3h contro chiusura Pinnacle, con filtro mercato sbagliato
a=adm.dropna(subset=['pinc','pin3']).copy()
a=a[(a.p_over-a.pin3).abs()<=0.05]
long=pd.concat([a.assign(esito='Over',q=a.Over,pc=a.pinc,p3=a.pin3),a.assign(esito='Under',q=a.Under,pc=1-a.pinc,p3=1-a.pin3)])
long=long[long.q.between(1.3,2.5)]
b=long.sort_values('q').groupby(K+['esito']).tail(1).copy()
b['clv']=b.q*b.pc-1; b['val3']=b.q*b.p3-1
def boot(x,col='clv'):
    if len(x)<5: return [None]*3
    s=x.groupby('partita')[col].agg(['sum','size']); S,N=s['sum'].values,s['size'].values; i=rng.integers(0,len(S),(2000,len(S))); mm=S[i].sum(1)/N[i].sum(1)
    return [float(S.sum()/N.sum()),float(np.percentile(mm,2.5)),float(np.percentile(mm,97.5))]
R['clv_sempre']=boot(b); R['n']=len(b)
R['clv_per_esito']={e:boot(x)+[len(x)] for e,x in b.groupby('esito')}
R['clv_per_tipo']={t:boot(x)+[len(x)] for t,x in b.groupby('tipo')}
for th in [0,0.01,0.02,0.04]:
    x=b[b.val3>th]; R[f'regola_{th}']=boot(x)+[len(x)]
R['clv_per_sito_best']=b.groupby('bookmaker').clv.agg(['size','mean']).round(4).to_dict('index')
# senza Pinnacle: quota ADM contro consenso degli altri siti ADM (fuori dal sito stesso)
cons=adm.groupby(K).p_over.transform('sum'); n=adm.groupby(K).p_over.transform('size')
adm['cons_altri']=(cons-adm.p_over)/(n-1)
x=adm[(n>=4)&adm.pinc.isna()]
lo=pd.concat([x.assign(q=x.Over,pc=x.cons_altri),x.assign(q=x.Under,pc=1-x.cons_altri)])
lo=lo[lo.q.between(1.3,2.5)]; lo['v']=lo.q*lo.pc-1
R['senza_pinnacle_pct_sopra_consenso']=float((lo.v>0).mean()); R['senza_pinnacle_pct_sopra_5pct']=float((lo.v>0.05).mean()); R['senza_pinnacle_n']=len(lo)
json.dump(R,open('/home/claude/props/risultati_props.json','w'),indent=1,default=float)
print(json.dumps(R,indent=1,default=float))
b.to_pickle('/home/claude/props/best.pkl')
