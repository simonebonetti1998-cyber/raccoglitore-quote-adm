# Schedine con soldi simulati, solo dove esistono quote vere; mercati giocabili
import pandas as pd,numpy as np,pickle,itertools,json
import sys
SUF=sys.argv[1] if len(sys.argv)>1 else '_tutti'
REGOLE=len(sys.argv)>2 and sys.argv[2]=='regole'
S=pickle.load(open(f'sim_multi{SUF}.pkl','rb')); Q=pd.read_csv('quote_multi.csv')
GIOCABILI={'h2h','top5','top10'}            # con quote vere disponibili
SCHEMI={'attuale':{1:0,2:1.0,3:1.5,4:2.0,5:2.5},'nuovo':{1:0,2:0,3:2.0,4:3.0,5:4.0}}
MULT=0.5
def rk(s): return s.rank(method='min')
cand=[]
for _,r in Q[Q.mercato.isin(GIOCABILI)].iterrows():
    k=(r.anno,r.gp)
    if k not in S: continue
    o=S[k]; g=o['piloti']; drv=list(g.drv); idx={d:i for i,d in enumerate(drv)}
    nm='libere' if r.momento=='libere' else 'modello'
    pr=o['sim'][nm][0]
    r_passo=rk(g.passo_rel.fillna(9)).values; r_teor=rk(g.teor_rel.fillna(9)).values; qpos=g.qpos.fillna(99).values
    sprint=bool(g.sprint.iloc[0])
    if r.mercato=='h2h':
        A,B=r.selezione.split('>')
        if A not in idx or B not in idx: continue
        i,j=idx[A],idx[B]; p=float((pr[:,i]<pr[:,j]).mean()); pil=[A,B]
        acc=(r_passo[i]<r_passo[j]) and ((qpos[i]<qpos[j]) if r.momento=='qualifiche' else (r_teor[i]<r_teor[j]))
    else:
        d=r.selezione
        if d not in idx: continue
        kk=5 if r.mercato=='top5' else 10; i=idx[d]; p=float((pr[:,i]<=kk).mean()); pil=[d]
        acc=(r_passo[i]<=kk+1) and ((qpos[i]<=kk) if r.momento=='qualifiche' else (r_teor[i]<=kk))
    b=4 if p>=0.85 else 3 if p>=0.70 else 2 if p>=0.55 else 1
    extra=0
    if REGOLE and r.mercato=='h2h':
        lv=g.forma.rank(method='first').values; A_,B_=r.selezione.split('>'); ia,ib=idx[A_],idx[B_]
        if g.squadra.iloc[ia]==g.squadra.iloc[ib] and (lv[ia]+lv[ib])/2<=6: extra=1
    st=int(np.clip(b+(1 if acc else 0)-(1 if sprint else 0)+extra,1,5))
    cand.append(dict(anno=r.anno,gp=r.gp,round=int(o['piloti']['round'].iloc[0]),momento=r.momento,mercato=r.mercato,selezione=r.selezione,piloti='|'.join(pil),
                     p=p,quota=r.quota,fonte=r.fonte,esito=int(r.esito),stelle=st,accordo=bool(acc),sprint=sprint))
C=pd.DataFrame(cand); C['q_min']=np.maximum(1.5,1/C.p); C.to_csv(f'candidati{SUF}.csv',index=False)
def gioca(C,schema,momento):
    stake=SCHEMI[schema]; G=[];M=[]
    for (a,gp),c in C[C.momento==momento].groupby(['anno','gp']):
        smin=min(k for k,v in stake.items() if v>0)
        ok=c[(c.p>=0.5)&(c.stelle>=smin)&(c.quota>=c.q_min)].sort_values(['stelle','p'],ascending=False)
        ok=ok.drop_duplicates('piloti')
        # un piazzamento per pilota (il piu' probabile che paga abbastanza)
        ok['kp']=np.where(ok.mercato=='h2h',ok.selezione,ok.piloti); ok=ok.drop_duplicates('kp')
        h=ok[ok.mercato=='h2h'].head(4); ok=pd.concat([ok[ok.mercato!='h2h'],h]).sort_values(['stelle','p'],ascending=False).head(6)
        for _,r in ok.iterrows():
            st=stake[r.stelle]; G.append(dict(**r.to_dict(),tipo='singola',puntata=st,vincita=st*r.quota*r.esito))
        basi=c[(c.p>=0.75)&(c.quota>=1.25)&(c.quota<1.5)&(c.quota>=1/c.p)&(c.stelle>=3)].sort_values('p',ascending=False).drop_duplicates('piloti')
        for (_,x),(_,y) in itertools.combinations(basi.iterrows(),2):
            if set(x.piloti.split('|'))&set(y.piloti.split('|')): continue
            qq=x.quota*y.quota
            if qq>=1.6 and qq>=1/(x.p*y.p):
                w=int(x.esito and y.esito); M.append(dict(anno=a,gp=gp,round=x['round'],momento=momento,tipo='doppia',gambe=[(z.mercato,z.selezione,z.quota,z.esito,z.p) for z in (x,y)],quota=qq,p=x.p*y.p,puntata=MULT,esito=w,vincita=MULT*qq*w)); break
        L=c[(c.stelle>=3)&(c.quota>=1/c.p)&(c.quota>=1.2)].sort_values('p',ascending=False).drop_duplicates('piloti').head(12)
        best=None
        for nn in (2,3,4,5):
            for comb in itertools.combinations(L.itertuples(),nn):
                fl=sum([z.piloti.split('|') for z in comb],[])
                if len(fl)!=len(set(fl)): continue
                qq=float(np.prod([z.quota for z in comb]))
                if 5<=qq<=10:
                    pp=float(np.prod([z.p for z in comb]))
                    if best is None or pp>best[0]: best=(pp,comb,qq)
        if best:
            pp,comb,qq=best; w=int(all(z.esito for z in comb))
            M.append(dict(anno=a,gp=gp,round=comb[0].round,momento=momento,tipo='multipla',gambe=[(z.mercato,z.selezione,z.quota,z.esito,z.p) for z in comb],quota=qq,p=pp,puntata=MULT,esito=w,vincita=MULT*qq*w))
    G=pd.DataFrame(G); M=pd.DataFrame(M)
    for d in (G,M):
        if len(d): d['saldo']=d.vincita-d.puntata
    return G,M
def riassunto(G,M,cap):
    f=cap/100
    rows=[]
    for a in sorted(set(G.anno)|set(M.anno if len(M) else [])):
        g=G[G.anno==a]; m=M[M.anno==a] if len(M) else M
        W=pd.concat([g[['round','gp','puntata','vincita']],m[['round','gp','puntata','vincita']] if len(m) else None]).groupby(['round','gp']).sum().reset_index()
        W['saldo']=W.vincita-W.puntata; W['cap']=cap+(W.saldo*f).cumsum()
        rng=np.random.default_rng(2); s=W.saldo.values; bs=[s[rng.integers(0,len(s),len(s))].sum()*f for _ in range(5000)]
        dd=float((np.maximum.accumulate(np.r_[cap,W.cap.values])-np.r_[cap,W.cap.values]).max())
        rows.append(dict(anno=int(a),gp_giocati=len(W),singole=len(g),vinte=int(g.esito.sum()),multiple=len(m),multiple_vinte=int(m.esito.sum()) if len(m) else 0,
            giocato=round(W.puntata.sum()*f),vinto=round(W.vincita.sum()*f),saldo=round(W.saldo.sum()*f),resa=round(W.saldo.sum()/W.puntata.sum(),3) if W.puntata.sum() else 0,
            peggior_weekend=round(W.saldo.min()*f),calo_massimo=round(dd),forchetta=[round(x) for x in np.percentile(bs,[2.5,97.5])]))
    return rows
RES={}
for momento in ('qualifiche','libere'):
    for schema in SCHEMI:
        G,M=gioca(C,schema,momento)
        G.to_csv(f'giocate_{momento}_{schema}{SUF}{"_r" if REGOLE else ""}.csv',index=False); M.to_pickle(f'multiple_{momento}_{schema}{SUF}{"_r" if REGOLE else ""}.pkl')
        RES[f'{momento}|{schema}']={cap:riassunto(G,M,cap) for cap in (1000,5000)}
        print(momento,schema); [print('  ',r) for r in RES[f'{momento}|{schema}'][5000]]
json.dump(RES,open(f'risultati_schedine{SUF}{"_r" if REGOLE else ""}.json','w'),indent=1,default=float)
# previsioni con quota: per stelle (anche non giocate)
print(C[C.p>=0.5].groupby(['anno','momento','stelle']).agg(n=('esito','size'),giuste=('esito','mean'),prob=('p','mean')).round(3).to_string())
