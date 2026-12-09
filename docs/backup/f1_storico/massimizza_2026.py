import pandas as pd,numpy as np,itertools,json
C=pd.read_csv('candidati_tutti.csv'); C=C[C.anno==2026].copy(); C['q_min']=np.maximum(1.5,1/C.p)
ST={3:2.0,4:3.0,5:4.0}
def gioca(C,cap_s=6,cap_h=4,momenti=('qualifiche',),cap0=5000,compone=False,multi=True,doppia=True):
    rows=[];mult=[];cap=cap0
    for (r_,gp),c in C[C.momento.isin(momenti)].groupby(['round','gp']):
        ok=c[(c.p>=0.5)&(c.stelle>=3)&(c.quota>=c.q_min)].copy()
        # se la stessa scommessa passa in tutti e due i momenti, si gioca la prima volta (dopo le libere): niente scelta a posteriori
        ok['ord']=ok.momento.map({'libere':0,'qualifiche':1}); ok=ok.sort_values('ord').drop_duplicates(['mercato','selezione'])
        ok['kp']=np.where(ok.mercato=='h2h',ok.selezione,ok.piloti+ok.momento); ok=ok.sort_values(['stelle','p'],ascending=False).drop_duplicates('kp')
        h=ok[ok.mercato=='h2h'].head(cap_h); ok=pd.concat([ok[ok.mercato!='h2h'],h]).sort_values(['stelle','p'],ascending=False).head(cap_s)
        base=cap if compone else cap0
        sal=0
        for _,r in ok.iterrows():
            st=base*ST[r.stelle]/100; v=st*r.quota*r.esito; rows.append(dict(gp=gp,round=r_,momento=r.momento,mercato=r.mercato,selezione=r.selezione,stelle=r.stelle,p=r.p,quota=r.quota,esito=r.esito,puntata=st,saldo=v-st)); sal+=v-st
        if multi:
            L=c[(c.stelle>=3)&(c.quota>=1/c.p)&(c.quota>=1.2)].sort_values('p',ascending=False).drop_duplicates('piloti').head(12); best=None
            for n in (2,3,4,5):
                for comb in itertools.combinations(L.itertuples(),n):
                    fl=sum([z.piloti.split('|') for z in comb],[])
                    if len(fl)!=len(set(fl)): continue
                    q=float(np.prod([z.quota for z in comb]))
                    if 5<=q<=10:
                        pp=float(np.prod([z.p for z in comb]))
                        if best is None or pp>best[0]: best=(pp,comb,q)
            if best:
                st=base*0.005; w=all(z.esito for z in best[1]); mult.append(dict(gp=gp,round=r_,quota=best[2],esito=int(w),puntata=st,saldo=st*best[2]*w-st)); sal+=st*best[2]*w-st
        cap+=sal
    G=pd.DataFrame(rows); M=pd.DataFrame(mult)
    W=pd.concat([G[['round','puntata','saldo']],M[['round','puntata','saldo']] if len(M) else None]).groupby('round').sum()
    c=cap0+W.saldo.cumsum(); dd=float((np.maximum.accumulate(np.r_[cap0,c.values])-np.r_[cap0,c.values]).max())
    rng=np.random.default_rng(1); s=W.saldo.values; bs=[s[rng.integers(0,len(s),len(s))].sum() for _ in range(5000)]
    return dict(singole=len(G),vinte=int(G.esito.sum()),pct=round(G.esito.mean(),3),multiple=len(M),mult_vinte=int(M.esito.sum()) if len(M) else 0,giocato=round(W.puntata.sum()),saldo=round(W.saldo.sum()),
                resa=round(W.saldo.sum()/W.puntata.sum(),3),calo=round(dd),peggior=round(W.saldo.min()),forchetta=[round(x) for x in np.percentile(bs,[2.5,97.5])]),G,M,W
V=[('A. Base (come nel PDF)',dict()),
   ('B. Più giocate a weekend (8, fino a 6 testa a testa)',dict(cap_s=8,cap_h=6)),
   ('C. Si gioca anche dopo le libere',dict(momenti=('libere','qualifiche'))),
   ('D. B + C insieme',dict(cap_s=8,cap_h=6,momenti=('libere','qualifiche'))),
   ('E. D + puntate sul capitale che cresce',dict(cap_s=8,cap_h=6,momenti=('libere','qualifiche'),compone=True)),
   ('F. D senza multipla',dict(cap_s=8,cap_h=6,momenti=('libere','qualifiche'),multi=False))]
OUT={}
for nome,kw in V:
    r,G,M,W=gioca(C,**kw); OUT[nome]=r; print(nome,r)
    if nome.startswith('D.'): G.to_csv('max2026_giocate.csv',index=False); M.to_csv('max2026_multiple.csv',index=False); W.to_csv('max2026_weekend.csv')
json.dump(OUT,open('max2026.json','w'),indent=1,default=float)
