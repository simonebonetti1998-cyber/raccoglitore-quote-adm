# Schedine 2019-2026 con le regole attuali: esito giusto/sbagliato (euro solo dove ci sono quote vere)
import pandas as pd,numpy as np,itertools,json
M=pd.read_pickle('previsioni_mercati_tutti.pkl'); D=pd.read_pickle('dataset_multi.pkl')
D['liv']=D.groupby(['anno','gpid']).forma.rank(method='first'); lv=D.set_index(['anno','gpid','drv']).liv
wq=D.groupby(['anno','gpid']).umido_qualifica.first(); rnd=D.groupby(['anno','gpid'])['round'].first()
VERDI=['h2h_gara','h2h_compagni','h2h_scuderie','top6','top10','q3','q_top6','h2h_quali_compagni','doppio_punti']
REG={('h2h_scuderie','fondo'):1,('h2h_quali_compagni','fondo'):1,('h2h_compagni','testa'):1}
X=M[M.mercato.isin(VERDI)&(M.p>=0.5)].copy()
X['liv']=[np.nanmean([lv.get((a,g,p),np.nan) for p in s.split('|')]) for a,g,s in zip(X.anno,X.gp,X.piloti)]
X['fascia']=pd.cut(X.liv,[0,6,14,30],labels=['testa','metà','fondo']).astype(str)
X['stelle_n']=np.clip(X.stelle+[REG.get((m,f),0) for m,f in zip(X.mercato,X.fascia)],1,5)
X['q_bag']=[wq.get((a,g),0) or 0 for a,g in zip(X.anno,X.gp)]
X=X[~((X.fase=='qualifica')&(X.q_bag>0.2))]
# nel 2026, con quote vere, le singole giocate avevano probabilita' fra 0,54 e 0,87: sopra 0,87 il sito paga quasi sempre meno di 1,50
# il sito paga almeno 1,50 solo se la probabilita' "di mercato" e' sotto il 67%: come stima del mercato usiamo la previsione ingenua
# (griglia di partenza per la gara, forma per la qualifica) e giochiamo solo dove il nostro studio vede almeno il 5% in piu'
X['p_mkt']=np.where(X.fase=='gara',X.p_griglia,X.p_forma)
X=X[(X.stelle_n>=3)&(X.p_mkt<=0.667)&(X.p>=X.p_mkt*1.05)]
X['q_min']=np.maximum(1.5,1/X.p); X['round']=[rnd.get((a,g)) for a,g in zip(X.anno,X.gp)]
G=[];MU=[]
for (a,g),c in X.groupby(['anno','gp']):
    c=c.sort_values(['stelle_n','p'],ascending=False)
    # un piazzamento per pilota e per fase, al massimo 3 giocate dello stesso mercato
    c['kp']=np.where(c.mercato.str.startswith('h2h')|(c.mercato=='doppio_punti'),c.mercato+c.selezione,c.fase+c.piloti)
    c=c.drop_duplicates('kp'); c=c.groupby('mercato').head(3)
    # niente due giocate sulla stessa coppia di piloti
    usati=[];sel=[]
    for _,r in c.iterrows():
        k=frozenset(r.piloti.split('|'))
        if any(k==u for u in usati): continue
        usati.append(k); sel.append(r)
        if len(sel)==6: break
    sel=pd.DataFrame(sel); G.append(sel)
    best=None
    for n in (3,4,5):
        for comb in itertools.combinations(sel.itertuples(),n):
            fl=sum([z.piloti.split('|') for z in comb],[])
            if len(fl)!=len(set(fl)): continue
            q=float(np.prod([z.q_min for z in comb]))
            if 5<=q<=10:
                pp=float(np.prod([z.p for z in comb]))
                if best is None or pp>best[0]: best=(pp,comb,q)
    if best:
        pp,comb,q=best; MU.append(dict(anno=a,gp=g,round=comb[0].round,gambe=[(z.mercato,z.selezione,z.q_min,z.y,z.p) for z in comb],q_min=q,p=pp,y=int(all(z.y for z in comb))))
G=pd.concat(G); MU=pd.DataFrame(MU)
G.to_pickle('schedine_storiche.pkl'); MU.to_pickle('multiple_storiche.pkl')
R=G.groupby('anno').agg(gp=('gp','nunique'),giocate=('y','size'),giuste=('y','sum'),prob=('p','mean')).assign(pct=lambda d:d.giuste/d.giocate)
R['multiple']=MU.groupby('anno').size(); R['multiple_vinte']=MU.groupby('anno').y.sum()
print(R.round(3).to_string()); print('per stelle',G.groupby('stelle_n').y.agg(['size','mean']).round(3).to_dict())
print('per mercato',G.groupby('mercato').y.agg(['size','mean']).round(3).to_string())
R.to_csv('riepilogo_storico.csv')
