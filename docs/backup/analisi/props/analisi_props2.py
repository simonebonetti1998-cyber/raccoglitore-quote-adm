import pandas as pd,numpy as np,glob,json
rng=np.random.default_rng(3)
ADM={"sisal.it","goldbet.it","admiralbet.it","netbet.it","leovegas.it","eurobet.it","quigioco.it"}
d=pd.concat([pd.read_csv(f,dtype={'giocatore':str,'market_id':str,'partita':str,'esito':str}) for f in glob.glob('/home/claude/raccoglitore-quote-adm/data/censimento_nba_giocatori/**/*.csv.gz',recursive=True)],ignore_index=True)
for c in ['quota_3h','quota_chiusura','linea']: d[c]=pd.to_numeric(d[c],errors='coerce')
# scale "N+" -> Over N-0,5 sullo stesso tipo playertotals
lad=d.esito.str.fullmatch(r'\d+\+')
d.loc[lad,'linea']=d.loc[lad,'esito'].str[:-1].astype(float)-0.5
d.loc[lad,'esito']='Over'
d.loc[lad,'tipo']=d.loc[lad,'tipo'].str.replace('players-','playertotals-',regex=False)
d=d[d.tipo.str.startswith('playertotals')&d.esito.isin(['Over','Under'])]
d=d.drop_duplicates(['partita','bookmaker','tipo','linea','giocatore','esito'],keep='last')
K=['partita','tipo','linea','giocatore']
p=d[d.bookmaker=='pinnacle'].pivot_table(index=K,columns='esito',values=['quota_3h','quota_chiusura'],aggfunc='last').dropna()
def fair(o,u):
    lo=np.full(len(o),0.2); hi=np.full(len(o),5.0)
    for _ in range(50):
        k=(lo+hi)/2; s=o**-k+u**-k; hi=np.where(s<1,k,hi); lo=np.where(s>=1,k,lo)
    k=(lo+hi)/2; return o**-k/(o**-k+u**-k)
pin=pd.DataFrame({'pin3_over':fair(p[('quota_3h','Over')].values,p[('quota_3h','Under')].values),
                  'pinc_over':fair(p[('quota_chiusura','Over')].values,p[('quota_chiusura','Under')].values)},index=p.index).reset_index()
a=d[d.bookmaker.isin(ADM)&(d.quota_3h>1.01)].merge(pin,on=K,how='left')
R={'partite':int(d.partita.nunique()),'giocatori':int(d.giocatore.nunique())}
R['righe_ADM_per_sito']=a.groupby('bookmaker').size().to_dict()
R['tipi_per_sito']=a.groupby('bookmaker').tipo.nunique().to_dict()
R['esiti_ADM']=a.esito.value_counts().to_dict()
a['p3']=np.where(a.esito=='Over',a.pin3_over,1-a.pin3_over); a['pc']=np.where(a.esito=='Over',a.pinc_over,1-a.pinc_over)
R['copertura_pinnacle']=float(a.pc.notna().mean())
x=a.dropna(subset=['pc'])
x=x[(1/x.quota_3h-x.p3).abs()<0.15]           # mercato sbagliato (lato singolo: soglia piu' larga, include il margine)
x['ricarico']=(1/x.quota_3h)/x.p3-1
R['ricarico_mediano_per_sito']=x.groupby('bookmaker').ricarico.median().round(4).to_dict()
R['ricarico_mediano_per_tipo']=x.groupby('tipo').ricarico.median().round(4).to_dict()
x=x[x.quota_3h.between(1.3,2.5)]
b=x.sort_values('quota_3h').groupby(K+['esito']).tail(1).copy()
b['clv']=b.quota_3h*b.pc-1; b['val3']=b.quota_3h*b.p3-1
def boot(y,col='clv'):
    if len(y)<5: return [None,None,None,len(y)]
    s=y.groupby('partita')[col].agg(['sum','size']); S,N=s['sum'].values,s['size'].values; i=rng.integers(0,len(S),(2000,len(S))); mm=S[i].sum(1)/N[i].sum(1)
    return [float(S.sum()/N.sum()),float(np.percentile(mm,2.5)),float(np.percentile(mm,97.5)),len(y)]
R['clv_sempre_best']=boot(b)
R['clv_per_tipo']={t:boot(y) for t,y in b.groupby('tipo')}
R['clv_per_sito']={t:boot(y) for t,y in b.groupby('bookmaker')}
R['pct_sopra_giusto']=float((b.clv>0).mean())
for th in [0,0.01,0.02,0.04]: R[f'regola_{th}']=boot(b[b.val3>th])
# disaccordo fra siti ADM (Over stesso giocatore/linea): rapporto quota max/min
g=a[a.esito=='Over'].groupby(K).quota_3h.agg(['min','max','size']); g=g[g['size']>=3]
R['diff_quota_max_min_mediana']=float((g['max']/g['min']-1).median()); R['diff_p90']=float((g['max']/g['min']-1).quantile(.9)); R['linee_3_siti']=len(g)
json.dump(R,open('/home/claude/props/risultati_props.json','w'),indent=1,default=float)
print(json.dumps(R,indent=1,default=float)); b.to_pickle('/home/claude/props/best.pkl')
