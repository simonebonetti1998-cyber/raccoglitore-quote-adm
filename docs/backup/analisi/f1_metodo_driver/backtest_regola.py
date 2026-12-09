import pandas as pd,numpy as np,json
P=pd.read_pickle('/home/claude/f1/metodo_driver/prob_simulatore_2026.pkl')
rows=[]
for h in (4,6):
    for src,f in (('Polymarket',f'confronto_polymarket_{h}h.csv'),('Kalshi',f'confronto_kalshi_{h}h.csv')):
        x=pd.read_csv('/home/claude/f1/metodo_driver/'+f)
        x=x.merge(P[['gp','drv','s_3','s_5','s_10']],on=['gp','drv'],how='inner')
        x['p_sim']=[r[f's_{int(r.k)}'] for _,r in x.iterrows()]
        x['fonte']=src; x['ore']=h; rows.append(x)
X=pd.concat(rows)
R={}
for (h,mod),_ in [((h,m),0) for h in (4,6) for m in ('p_sim','p_qua','media')]:
    x=X[X.ore==h].dropna(subset=['post_quali','pre_gara']).copy()
    x['pm']=(x.p_sim+x.p_qua)/2 if mod=='media' else x[mod]
    pr=x.post_quali; quota=1/pr
    sel=x[(quota>=1.30)&(quota<=3.00)&(x.pm>=pr*1.05)].copy()
    o=1/sel.post_quali; sel['kelly']=(0.25*(sel.pm*o-1)/(o-1)).clip(0,0.03)
    sel['prof_unit']=np.where(sel.esito==1,o-1,-1.0)
    sel=sel.sort_values(['gp'])
    cap=100.0; storia=[]
    for gp,g in sel.groupby('gp',sort=False):
        puntate=g.kelly*cap; cap+=float((puntate*g.prof_unit).sum()); storia.append(round(cap,1))
    R[f'+{h}h {mod}']={'giocate':len(sel),'gare':int(sel.gp.nunique()),'vinte':int(sel.esito.sum()),'quota_media':float((1/sel.post_quali).mean()) if len(sel) else None,
        'resa_a_puntata_fissa':float(sel.prof_unit.mean()) if len(sel) else None,'clv':float((sel.pre_gara/sel.post_quali-1).mean()) if len(sel) else None,
        'capitale_finale_da_100':round(cap,1),'andamento':storia,'per_fonte':sel.groupby('fonte').prof_unit.agg(['size','mean']).round(3).to_dict('index')}
json.dump(R,open('/home/claude/f1/metodo_driver/risultati_regola.json','w'),indent=1,default=float)
for k,v in R.items(): print(k,{a:b for a,b in v.items() if a!='andamento'})
