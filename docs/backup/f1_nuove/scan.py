# "Cose che non mi hai chiesto": taglia le previsioni in tanti modi e tiene solo gli scarti che si ripetono
import pandas as pd,numpy as np,json,sys
SUF=sys.argv[1] if len(sys.argv)>1 else '_tutti'
M=pd.read_pickle(f'previsioni_mercati{SUF}.pkl'); D=pd.read_pickle('dataset_multi.pkl')
D['liv']=D.groupby(['anno','gpid']).forma.rank(method='first')
D=D.sort_values('data'); D['n_gare']=D.groupby('drv').cumcount()
K=D.set_index(['anno','gpid','drv'])
gi=D.groupby(['anno','gpid']).agg(tipo=('tipo','first'),round=('round','first'),t_asf=('t_asf_libere','first'),uml=('umido_libere','first'),umq=('umido_qualifica','first')).reset_index()
VERDI=['h2h_gara','h2h_compagni','h2h_scuderie','top6','top10','q3','q_top6','h2h_quali_compagni','doppio_punti']
X=M[M.mercato.isin(VERDI)&(M.p>=.5)&(M.stelle>=3)].merge(gi,left_on=['anno','gp'],right_on=['anno','gpid'])
def agg(col):
    return [K[col].get((a,g,p),np.nan) for a,g,s in zip(X.anno,X.gp,X.piloti) for p in [s.split('|')[0]]]
X['liv']=[np.nanmean([K.liv.get((a,g,p),np.nan) for p in s.split('|')]) for a,g,s in zip(X.anno,X.gp,X.piloti)]
X['pen']=[max(K.penalita.get((a,g,p),0) or 0 for p in s.split('|')) for a,g,s in zip(X.anno,X.gp,X.piloti)]
X['rookie']=[min(K.n_gare.get((a,g,p),99) for p in s.split('|')) for a,g,s in zip(X.anno,X.gp,X.piloti)]
T={'fascia piloti':pd.cut(X.liv,[0,6,14,30],labels=['testa','metà','fondo']).astype(str),
   'tipo di pista':np.where(X.tipo=='STREET','cittadina','permanente'),
   'weekend':np.where(X.sprint,'sprint','normale'),
   'periodo':pd.cut(X['round'],[0,6,16,30],labels=['inizio','metà','fine']).astype(str),
   'fase':X.fase,'libere e qualifiche d\'accordo':np.where(X.accordo,'sì','no'),
   'penalità in griglia':np.where(X.pen>=3,'sì (3+ posti)','no'),
   'debuttante coinvolto':np.where(X.rookie<20,'sì (meno di 20 gare)','no'),
   'asfalto nelle libere':pd.cut(X.t_asf,[0,30,42,80],labels=['fresco (<30°)','medio','caldo (>42°)']).astype(str),
   'pioggia in libere o qualifica':np.where((X.uml.fillna(0)>0.2)|(X.umq.fillna(0)>0.2),'sì','no')}
rows=[]
for nome,v in T.items():
    X['_t']=v
    for k,g in X.groupby('_t'):
        if k in ('nan','None') or len(g)<60: continue
        a=g[g.anno<=2023]; b=g[g.anno>=2024]
        rows.append(dict(taglio=nome,valore=k,n=len(g),giuste=round(g.y.mean(),3),previste=round(g.p.mean(),3),scarto=round(g.y.mean()-g.p.mean(),3),
             scarto_2019_23=round(a.y.mean()-a.p.mean(),3) if len(a)>30 else None,scarto_2024_26=round(b.y.mean()-b.p.mean(),3) if len(b)>30 else None,
             z=round((g.y.mean()-g.p.mean())/(g.y.std()/np.sqrt(len(g))),1)))
R=pd.DataFrame(rows)
R['solido']=(R.z.abs()>=2.5)&(np.sign(R.scarto_2019_23.fillna(0))==np.sign(R.scarto_2024_26.fillna(0)))&(R.scarto_2019_23.notna())&(R.scarto_2024_26.notna())
R.to_csv(f'scan{SUF}.csv',index=False); pd.set_option('display.width',220); print(R.to_string())
