"""Ricostruzione onesta della stagione 2026, gara per gara.
Regole fissate prima di guardare i risultati:
 - modello: simulatore (costruito solo sul 2025), probabilita' calcolate con i dati fino alla qualifica
 - prezzo: quello di mercato 4 ore dopo l'inizio della qualifica (Polymarket e Kalshi), una giocata per esito (prezzo migliore)
 - singole: quota 1,30-3,00 e valore >= 5%; puntata 1/4 Kelly, massimo 3% del capitale
 - multipla del giorno: le 2-3 singole con piu' valore su piloti diversi, 0,5% del capitale
"""
import pandas as pd,numpy as np,json
P=pd.read_pickle('/home/claude/f1/metodo_driver/prob_simulatore_2026.pkl')
T=pd.read_csv('/home/claude/f1/metodo_driver/prezzi_stagione_4h.csv').dropna(subset=['post_quali'])
T=T[(T.post_quali>0.01)&(T.post_quali<0.99)]
T=T.merge(P[['gp','drv','s_1','s_3','s_5','s_10']],on=['gp','drv'],how='inner')
T['p']=[r[f's_{int(r.k)}'] for _,r in T.iterrows()]
T['quota']=1/T.post_quali
T=T.sort_values('quota').groupby(['gp','drv','k']).tail(1)       # prezzo migliore fra le due fonti
T['valore']=T.p*T.quota-1
cal=pd.read_pickle('/home/claude/f1/metodo_driver/dataset_sim.pkl')[['gp','data']].drop_duplicates()
cal=cal[cal.data.dt.year==2026]
T=T.merge(cal,on='gp')
MERC={1:'Vincente',3:'Podio',5:'Primi 5',10:'Primi 10'}
cap=100.0; diario=[]; giocate=[]
for gp,g in T.sort_values('data').groupby('data',sort=True):
    nome=g.gp.iloc[0]
    s=g[(g.quota.between(1.30,3.00))&(g.valore>=0.05)].sort_values('valore',ascending=False).copy()
    o=s.quota; s['frazione']=(0.25*s.valore/(o-1)).clip(0,0.03); s['puntata']=(s.frazione*cap).round(2)
    s['vinta']=s.esito==1; s['profitto']=np.where(s.vinta,s.puntata*(s.quota-1),-s.puntata)
    # multipla
    m=s.drop_duplicates('drv').head(3)
    multi=None
    if len(m)>=2:
        q=float(np.prod(m.quota)); st=round(0.005*cap,2); v=bool(m.vinta.all())
        multi=dict(selezioni=' + '.join(f"{MERC[int(r.k)]} {r.drv}" for _,r in m.iterrows()),quota=round(q,2),puntata=st,vinta=v,profitto=round(st*(q-1) if v else -st,2))
    prof=float(s.profitto.sum())+(multi['profitto'] if multi else 0)
    for _,r in s.iterrows():
        giocate.append(dict(gp=nome,data=str(r.data.date()),mercato=MERC[int(r.k)],pilota=r.drv,quota=round(r.quota,2),prob_modello=round(r.p,3),valore=round(r.valore,3),
                            puntata=r.puntata,vinta=bool(r.vinta),profitto=round(r.profitto,2),fonte=r.fonte,prezzo_alla_partenza=r.pre_gara))
    cap+=prof
    diario.append(dict(gp=nome,data=str(g.data.iloc[0].date()),singole=len(s),vinte=int(s.vinta.sum()),puntato=round(float(s.puntata.sum())+(multi['puntata'] if multi else 0),2),
                       profitto=round(prof,2),capitale=round(cap,2),multipla=multi))
G=pd.DataFrame(giocate); Dg=pd.DataFrame(diario)
G.to_csv('/home/claude/f1/metodo_driver/stagione2026_giocate.csv',index=False); Dg.to_json('/home/claude/f1/metodo_driver/stagione2026_diario.json',orient='records',indent=1,force_ascii=False)
mul=[d['multipla'] for d in diario if d['multipla']]
R={'gran_premi':len(Dg),'singole':len(G),'vinte':int(G.vinta.sum()),'quota_media':float(G.quota.mean()),'puntato_totale':float(G.puntata.sum()),
   'profitto_singole':float(G.profitto.sum()),'resa_singole':float(G.profitto.sum()/G.puntata.sum()),'multiple':len(mul),'multiple_vinte':sum(m['vinta'] for m in mul),
   'profitto_multiple':float(sum(m['profitto'] for m in mul)),'capitale_finale':round(cap,2),
   'clv_medio':float((G.prezzo_alla_partenza*G.quota-1).mean()),
   'per_mercato':G.groupby('mercato').apply(lambda x: {'n':len(x),'vinte':int(x.vinta.sum()),'resa':round(float(x.profitto.sum()/x.puntata.sum()),3)},include_groups=False).to_dict()}
json.dump(R,open('/home/claude/f1/metodo_driver/stagione2026_riepilogo.json','w'),indent=1,default=float)
print(json.dumps(R,indent=1,default=float)); print(Dg[['gp','singole','vinte','puntato','profitto','capitale']].to_string())
