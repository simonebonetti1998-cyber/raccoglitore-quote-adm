import pandas as pd,numpy as np,json,sys
SUF=sys.argv[1] if len(sys.argv)>1 else '_tutti'
M=pd.read_pickle(f'previsioni_mercati{SUF}.pkl'); D=pd.read_pickle('dataset_multi.pkl')
D['liv']=D.groupby(['anno','gpid']).forma.rank(method='first'); lv=D.set_index(['anno','gpid','drv']).liv
VERDI=['h2h_gara','h2h_compagni','h2h_scuderie','top6','top10','q3','q_top6','h2h_quali_compagni','doppio_punti']
M=M[M.mercato.isin(VERDI)&(M.p>=.5)].copy()
M['liv']=[np.nanmean([lv.get((a,g,p),np.nan) for p in s.split('|')]) for a,g,s in zip(M.anno,M.gp,M.piloti)]
M['fascia']=pd.cut(M.liv,[0,6,14,30],labels=['testa','metà','fondo']).astype(str)
A=M[(M.anno<=2023)&(M.stelle>=3)]
cal=A.groupby(['mercato','fascia']).apply(lambda x:pd.Series({'n':len(x),'scarto':x.y.mean()-x.p.mean()}),include_groups=False).reset_index()
cal['corr']=np.where((cal.n>=80)&(cal.scarto>=0.04),1,np.where((cal.n>=80)&(cal.scarto<=-0.04),-1,0))
REG={(r.mercato,r.fascia):int(r['corr']) for _,r in cal.iterrows() if r['corr']!=0}
print('regole decise sul 2019-2023:',REG)
M['stelle2']=np.clip(M.stelle+[REG.get((m,f),0) for m,f in zip(M.mercato,M.fascia)],1,5)
B=M[M.anno>=2024]
for col in ('stelle','stelle2'):
    k=B[B[col]>=3]; print(col,'2024-26 previsioni 3★+',len(k),'giuste',round(k.y.mean(),3),'per stelle',B.groupby(col).y.mean().round(3).to_dict())
# effetto sulle regole corrette, 2024-26
for (m,f),c in REG.items():
    x=B[(B.mercato==m)&(B.fascia==f)&(B.stelle>=2)]; print(m,f,c,'2024-26 n',len(x),'giuste',round(x.y.mean(),3),'prev',round(x.p.mean(),3))
json.dump({f'{m}|{f}':c for (m,f),c in REG.items()},open('regole_fasce.json','w'),indent=1)
