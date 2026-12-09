import pandas as pd,numpy as np,json
S=pd.read_csv('sc_storico.csv')
CITT={'Monaco Grand Prix','Singapore Grand Prix','Azerbaijan Grand Prix','Saudi Arabian Grand Prix','Las Vegas Grand Prix','Miami Grand Prix','Australian Grand Prix','Canadian Grand Prix'}
S['key']=S.gp
S.loc[(S.anno<2026)&(S.gp=='Spanish Grand Prix'),'key']='Barcelona Grand Prix'
S.loc[(S.anno==2026)&(S.gp=='Spanish Grand Prix'),'key']='Madrid (nuova)'
S['citt']=S.key.isin(CITT|{'Madrid (nuova)'})
out={}
for ev in ['sc','rossa']:
    res=[]
    for anno_test in (2025,2026):
        tr=S[S.anno<anno_test]; te=S[S.anno==anno_test]
        m=tr[ev].mean(); k=4  # forza della media (gare "virtuali")
        cm=tr.groupby('citt')[ev].mean()
        g=tr.groupby('key')[ev].agg(['sum','size'])
        for _,r in te.iterrows():
            prior=cm[r.citt]
            s,n=(g.loc[r.key] if r.key in g.index else (0,0))
            res.append(dict(anno=anno_test,gp=r.key,y=r[ev],media=m,tipo=prior,circ=(s+k*prior)/(n+k),n=n))
    R=pd.DataFrame(res)
    out[ev]={str(a):{c:round(float(((x[c]-x.y)**2).mean()),4) for c in ['media','tipo','circ']} for a,x in R.groupby('anno')}
    out[ev]['tasso_cittadini_vs_altri_2022_25']=S[S.anno<2026].groupby('citt')[ev].mean().round(3).to_dict()
    R.to_csv(f'sc_prev_{ev}.csv',index=False)
print(json.dumps(out,indent=1,default=str)); json.dump(out,open('sc_test.json','w'),indent=1,default=str)
R=pd.read_csv('sc_prev_sc.csv'); print(R[R.anno==2026].sort_values('circ').to_string())
