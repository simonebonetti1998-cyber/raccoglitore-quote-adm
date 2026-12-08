import pandas as pd,numpy as np,yaml,glob,itertools,json,unicodedata
D=pd.read_pickle('/home/claude/f1/dataset_gara.pkl')
def norm(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
dates={}
for y in (2025,2026):
    races=[yaml.safe_load(open(rd+'/race.yml')) for rd in sorted(glob.glob(f'/tmp/f1db/src/data/seasons/{y}/races/*'))]
    for gp in D[D.anno==y].gp.unique():
        stem=norm(gp.replace(' Grand Prix',''))
        m=[r for r in races if stem in norm(r['officialName'])]
        if not m and stem=='mexico city': m=[r for r in races if 'mexico' in norm(r['officialName'])]
        if not m and stem=='sao paulo': m=[r for r in races if 'paulo' in norm(r['officialName'])]
        if not m and stem=='barcelona': m=[r for r in races if 'barcelona' in norm(r['officialName'])]
        if m: dates[(y,gp)]=str(m[0]['date'])
D['data']=[dates.get((a,g)) for a,g in zip(D.anno,D.gp)]
print('senza data',D[D.data.isna()].gp.unique())
D=D.dropna(subset=['data']).sort_values('data')
D['rep']=D.groupby('drv')['rank'].transform(lambda s: s.shift(1).rolling(3,min_periods=1).mean())
pr=[]
for (a,g),x in D[D.anno==2026].groupby(['anno','gp']):
    x=x.reset_index(drop=True)
    for i,j in itertools.combinations(range(len(x)),2):
        A,B=x.loc[i],x.loc[j]
        if pd.isna(A.rep) or pd.isna(B.rep) or pd.isna(A.passo_rel) or pd.isna(B.passo_rel): continue
        y=A['rank']<B['rank']
        pr.append(dict(y=y,rep=(A.rep<B.rep) if A.rep!=B.rep else None,passo=A.passo_rel<B.passo_rel,dq=A.qrank<B.qrank,
                       accordo=(A.rep<B.rep)==(A.passo_rel<B.passo_rel)))
p=pd.DataFrame(pr).dropna(subset=['rep'])
r={'coppie':len(p),'acc_reputazione_3gare':float((p.rep==p.y).mean()),'acc_passo_libere':float((p.passo==p.y).mean()),'acc_qualifica':float((p.dq==p.y).mean())}
dis=p[~p.accordo]; r['disaccordo_n']=len(dis); r['disaccordo_vince_passo']=float((dis.passo==dis.y).mean())
json.dump(r,open('/home/claude/f1/risultati_reputazione.json','w'),indent=1); print(r)
