import pandas as pd, numpy as np, json
rng=np.random.default_rng(11)
d=pd.read_pickle('/home/claude/metodi/serie.pkl')
NSEL={'1x2':3,'totals':2,'bothteamsscore':2}
K=['event_id_fonte','mercato','linea']
# ---- Pinnacle senza margine nel tempo
p=d[d.bookmaker=='pinnacle'].sort_values('ts')
w=p.pivot_table(index=K+['ts'],columns='selezione',values='quota',aggfunc='last')
w=w.groupby(level=K).ffill()
rows=[]
w=w.reset_index()
sels=[c for c in w.columns if c not in K+['ts']]
def power(Q):
    Q=np.asarray(Q,float); lo=np.full(len(Q),0.2); hi=np.full(len(Q),5.0)
    for _ in range(50):
        k=(lo+hi)/2; s=np.nansum(Q**-k[:,None],1); hi=np.where(s<1,k,hi); lo=np.where(s>=1,k,lo)
    k=(lo+hi)/2; P=Q**-k[:,None]; return P/np.nansum(P,1)[:,None]
out=[]
for m,g in w.groupby('mercato'):
    cols=[c for c in sels if g[c].notna().any()]
    g=g.dropna(subset=cols,how='any') if len(cols)==NSEL[m] else g.iloc[0:0]
    if not len(g): continue
    P=power(g[cols].values)
    for i,c in enumerate(cols):
        out.append(pd.DataFrame({'event_id_fonte':g.event_id_fonte.values,'mercato':m,'linea':g.linea.values,'ts':g.ts.values,'selezione':c,'p':P[:,i]}))
pf=pd.concat(out).sort_values('ts')
pf['ts']=pd.to_datetime(pf.ts,utc=True)
close=pf.groupby(K+['selezione']).tail(1).rename(columns={'p':'p_close'})[K+['selezione','p_close']]
print('pinnacle fair', len(pf))
KS=K+['selezione']
def pin_at(q, tcol):
    q=q.sort_values(tcol)
    r=pd.merge_asof(q, pf.rename(columns={'ts':tcol,'p':'p_t'}), on=tcol, by=KS, direction='backward')
    return r
def boot(df,col,reps=1000):
    df=df.dropna(subset=[col])
    if len(df)<5: return [np.nan]*3
    s=df.groupby('event_id_fonte')[col].agg(['sum','size']); S,N=s['sum'].values,s['size'].values
    i=rng.integers(0,len(S),(reps,len(S))); m=S[i].sum(1)/N[i].sum(1)
    return [S.sum()/N.sum(),np.percentile(m,2.5),np.percentile(m,97.5)]
R={}
a=d[d.bookmaker!='pinnacle'].sort_values('ts')
# ===== (1) quota appena pubblicata
op=a.groupby(['bookmaker']+KS).head(1).copy()
op=pin_at(op,'ts').merge(close,on=KS)
op['ore_prima']=(op.k-op.ts).dt.total_seconds()/3600
pin_open=pf.groupby(KS).ts.min().rename('pin_open').reset_index()
op=op.merge(pin_open,on=KS,how='left')
op['prima_di_pinnacle']=op.ts<op.pin_open
op['clv']=op.quota*op.p_close-1
op['val_t']=op.quota*op.p_t-1
ok=op[(op.quota.between(1.3,2.5))&((1/op.quota-op.p_close).abs()<0.07)]
R['apertura']={'n':len(ok),'partite':ok.event_id_fonte.nunique(),'ore_prima_mediana':float(ok.ore_prima.median()),
  'pct_prima_di_pinnacle':float(ok.prima_di_pinnacle.mean()),'clv':boot(ok,'clv'),
  'clv_prima_di_pinnacle':boot(ok[ok.prima_di_pinnacle],'clv'),
  'regola_val1':boot(ok[ok.val_t>0.01],'clv'),'regola_n':int((ok.val_t>0.01).sum()),
  'per_listino':ok.groupby('bookmaker').clv.agg(['size','mean']).round(4).to_dict('index')}
# ===== quote a T-72/-48/-24/-3h (miglior quota ADM a quell'istante)
snap=[]
for h in [72,48,24,3]:
    ev=a[KS+['bookmaker','k']].drop_duplicates(['bookmaker']+KS).copy(); ev['tq']=ev.k-pd.Timedelta(hours=h)
    x=pd.merge_asof(ev.sort_values('tq'),a[['bookmaker']+KS+['ts','quota']].sort_values('ts').rename(columns={'ts':'tq'}),on='tq',by=['bookmaker']+KS,direction='backward')
    x=x.dropna(subset=['quota']); x['h']=h; snap.append(x)
snap=pd.concat(snap)
snap=pin_at(snap.rename(columns={'tq':'ts'}),'ts').merge(close,on=KS)
snap['clv']=snap.quota*snap.p_close-1; snap['val_t']=snap.quota*snap.p_t-1
snap=snap[((1/snap.quota-snap.p_close).abs()<0.07)]
best=snap.sort_values('quota').groupby(KS+['h']).tail(1)
bq=best[best.quota.between(1.3,2.5)]
R['per_orario']={int(h):{'n':len(g),'clv_best':boot(g,'clv',400),'regola_n':int((g.val_t>0.01).sum()),'regola':boot(g[g.val_t>0.01],'clv',400)} for h,g in bq.groupby('h')}
# ===== (2) trading: punta alla quota di Pinnacle/ADM a T-72h, banca in chiusura sull'exchange (~ prezzo giusto Pinnacle +1% di spread), commissione 4,5%
pt=[]
for h in [72,48,24]:
    ev=pf[KS].drop_duplicates().merge(d[['event_id_fonte','k']].drop_duplicates('event_id_fonte'),on='event_id_fonte')
    ev['ts']=ev.k-pd.Timedelta(hours=h)
    x=pin_at(ev,'ts').merge(close,on=KS).dropna(subset=['p_t']); x['h']=h; pt.append(x)
pt=pd.concat(pt)
pt['mossa']=pt.p_close-pt.p_t      # >0: la quota e' scesa (prob salita)
# trading con back alla miglior quota ADM a T-h e lay alla chiusura exchange
tb=best[best.h.isin([72,48,24])].copy()
tb['q_lay']=1/tb.p_close*1.01
tb['green']=(tb.quota/tb.q_lay-1)
tb['green_netto']=np.where(tb.green>0,tb.green*(1-0.045),tb.green)
tq=tb[tb.quota.between(1.3,2.5)]
R['trading']={int(h):{'n':len(g),'pct_in_guadagno':float((g.green>0).mean()),'medio':boot(g,'green_netto',400),
   'pct_scende_10pct':float(((g.quota/g.q_lay)>1.10).mean())} for h,g in tq.groupby('h')}
# prevedibilita' del movimento: segnali fissati a priori, divisione temporale
pt['t']=pt.k if 'k' in pt else None
pt=pt.merge(d[['event_id_fonte','k']].drop_duplicates('event_id_fonte'),on='event_id_fonte',suffixes=('','_y'))
med=pt.k.median()
# segnale A: momentum Pinnacle nelle 24h precedenti (p a T-h vs T-h-24)
mom=[]
for h in [72,48]:
    ev=pt[pt.h==h][KS+['k','p_t','mossa']].copy(); ev['ts']=ev.k-pd.Timedelta(hours=h+24)
    x=pin_at(ev.drop(columns=['p_t']).rename(columns={}),'ts').rename(columns={'p_t':'p_prima'})
    x=x.merge(ev[KS+['p_t']],on=KS); x['mom']=x.p_t-x.p_prima; x['h']=h; mom.append(x)
mom=pd.concat(mom).dropna(subset=['mom'])
res={}
for nome,g in (('sviluppo',mom[mom.k<=med]),('verifica',mom[mom.k>med])):
    c=np.corrcoef(g.mom,g.mossa)[0,1]
    up=g[g.mom>0.01]; dn=g[g.mom<-0.01]
    res[nome]={'n':len(g),'corr_momentum':float(c),'mossa_dopo_salita':float(up.mossa.mean()),'mossa_dopo_discesa':float(dn.mossa.mean()),'n_up':len(up),'n_dn':len(dn)}
# segnale B: favorito (p>0.5) vs no; segnale C: ADM sopra Pinnacle (valore) predice discesa?
pv=tb.copy(); pv['mossa']=pv.p_close-pv.p_t
for nome,g in (('sviluppo',pv[pv.k<=med]),('verifica',pv[pv.k>med])):
    res[nome]['mossa_fav']=float(g[g.p_t>0.5].mossa.mean()); res[nome]['mossa_non_fav']=float(g[g.p_t<=0.5].mossa.mean())
    res[nome]['mossa_se_ADM_sopra']=float(g[g.val_t>0.01].mossa.mean()); res[nome]['mossa_altri']=float(g[g.val_t<=0.01].mossa.mean())
R['prevedibilita']=res
R['pin_movimento_medio_assoluto']={int(h):float(g.mossa.abs().mean()) for h,g in pt.groupby('h')}
# ===== (3) surebet tra i 7 siti
sb=snap.groupby(K+['h','selezione']).quota.max().reset_index()
n=sb.groupby(K+['h']).selezione.transform('size'); sb['nsel']=sb.mercato.map(NSEL)
sb=sb[n==sb.nsel]
tot=sb.groupby(K+['h']).quota.apply(lambda q:(1/q).sum()).reset_index(name='somma')
R['surebet']={int(h):{'mercati':len(g),'pct_surebet':float((g.somma<1).mean()),'margine_medio_best':float(g.somma.mean()-1),
  'n_surebet':int((g.somma<1).sum()),'rend_medio_surebet':float((1/g[g.somma<1].somma-1).mean()) if (g.somma<1).any() else None} for h,g in tot.groupby('h')}
R['surebet_per_mercato']=tot[tot.somma<1].groupby(['mercato','h']).size().to_dict()
R['surebet_per_mercato']={str(k):v for k,v in R['surebet_per_mercato'].items()}
# ===== (4) squadre popolari e favoriti in casa (1x2, T-3h, per listino)
x=snap[(snap.mercato=='1x2')&(snap.h==3)].merge(d[['event_id_fonte','squadra_casa','squadra_ospite']].drop_duplicates('event_id_fonte'),on='event_id_fonte')
POP=['Juventus','Inter','Milan','Napoli','Roma']
def pop(s): return any(t in str(s) for t in POP)
x['squadra']=np.where(x.selezione=='1',x.squadra_casa,np.where(x.selezione=='2',x.squadra_ospite,'X'))
x['popolare']=x.squadra.map(pop)
x['contro_popolare']=(x.selezione!='X')&(~x.popolare)&np.where(x.selezione=='1',x.squadra_ospite.map(pop),x.squadra_casa.map(pop))
x['fav_casa']=(x.selezione=='1')&(x.p_t>0.5)
x['marg_rel']=x.quota*x.p_close-1
G={}
for nome,mask in (('su squadra popolare',x.popolare),('contro squadra popolare',x.contro_popolare),('altre squadre',(x.selezione!='X')&~x.popolare&~x.contro_popolare),
                  ('favorita in casa',x.fav_casa),('pareggio',x.selezione=='X')):
    g=x[mask]; G[nome]={'n':len(g),'clv_medio_listino':boot(g,'marg_rel',400)}
R['popolari']=G
json.dump(R,open('/home/claude/metodi/risultati.json','w'),indent=1,default=float)
print(json.dumps(R,indent=1,default=lambda v: round(float(v),4)))

# --- (4 bis) confronto a parita' di quota (1,30-2,50)
y=x[x.quota.between(1.3,2.5)&(x.selezione!='X')]
G2={}
for nome,mask in (('popolare',y.popolare),('contro popolare',y.contro_popolare),('altre',~y.popolare&~y.contro_popolare)):
    g=y[mask]; G2[nome]={'n':len(g),'quota_media':float(g.quota.mean()),'clv':boot(g,'marg_rel',600)}
for nome,mask in (('casa',y.selezione=='1'),('trasferta',y.selezione=='2')):
    g=y[mask]; G2[nome]={'n':len(g),'quota_media':float(g.quota.mean()),'clv':boot(g,'marg_rel',600)}
R['popolari_stessa_quota']=G2
json.dump(R,open('/home/claude/metodi/risultati.json','w'),indent=1,default=float)
print(json.dumps(G2,indent=1,default=lambda v: round(float(v),4)))
