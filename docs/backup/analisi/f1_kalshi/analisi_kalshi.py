import pandas as pd,numpy as np,glob,json,yaml,datetime as dt,unicodedata,os
D='/home/claude/raccoglitore-quote-adm/data/kalshi_f1'
EV={'BAH26':('16-bahrain','Bahrain Grand Prix'),'SIN26':('17-singapore','Singapore Grand Prix'),'UNIS26':('18-united-states','United States Grand Prix'),
    'MEX26':('19-mexico','Mexico City Grand Prix'),'BRAZ26':('20-sao-paulo','São Paulo Grand Prix'),'LASV26':('21-las-vegas','Las Vegas Grand Prix'),
    'VEGAS26':('21-las-vegas','Las Vegas Grand Prix'),'QATA26':('22-qatar','Qatar Grand Prix'),'ABUD26':('23-abu-dhabi','Abu Dhabi Grand Prix'),'LUSA26':('22-qatar','Qatar Grand Prix')}
def tmin(v):
    if isinstance(v,int): return v
    h,m=str(v).split(':')[:2]; return int(h)*60+int(m)
def when(r,dk,tk):
    d=r.get(dk); t=r.get(tk)
    if d is None or t is None: return None
    return pd.Timestamp(dt.datetime.combine(d,dt.time())).tz_localize('UTC')+pd.Timedelta(minutes=tmin(t))
def code(name):
    s=unicodedata.normalize('NFKD',name).encode('ascii','ignore').decode()
    last=s.split()[-1]; return last[:3].upper()
# risultati veri da f1db
res={}; cal={}
for k,(fold,_) in EV.items():
    rd=f'/tmp/f1db/src/data/seasons/2026/races/{fold}'
    r=yaml.safe_load(open(rd+'/race.yml'))
    cal[k]={'gara':when(r,'date','time'),'quali':when(r,'qualifyingDate','qualifyingTime'),'fp1':when(r,'freePractice1Date','freePractice1Time')}
    rr=yaml.safe_load(open(rd+'/race-results.yml')) or []; qq=yaml.safe_load(open(rd+'/qualifying-results.yml')) or []
    res[k]={'pos':{x['driverId']:x.get('position') for x in rr},'q':{x['driverId']:x.get('position') for x in qq}}
# prezzi: vincente e podio
def carica(serie):
    out=[]
    for f in glob.glob(f'{D}/{serie}/prezzi/*.csv.gz'):
        ev=f.split('-')[-1].replace('.csv.gz',''); p=pd.read_csv(f); p['ev']=ev; out.append(p)
    p=pd.concat(out); p['t']=pd.to_datetime(p.ts,unit='s',utc=True)
    p['mid']=np.where(p.bid.notna()&p.ask.notna()&(p.ask>0),(p.bid+p.ask)/2,p.prezzo_chiusura)
    p['prob']=p.prezzo_chiusura.fillna(p.mid)
    return p
R={}
for serie,nome in (('KXF1RACE','vincente'),('KXF1RACEPODIUM','podio')):
    p=carica(serie)
    rows=[]
    for (ev,sel),g in p.groupby(['ev','selezione']):
        c=cal.get(ev)
        if not c: continue
        g=g.sort_values('t')
        def at(t):
            h=g[g.t<=t]; return float(h.prob.iloc[-1]) if len(h) and pd.notna(h.prob.iloc[-1]) else np.nan
        rows.append(dict(ev=ev,sel=sel,apertura=float(g.prob.dropna().iloc[0]) if g.prob.notna().any() else np.nan,
            prima_quali=at(c['quali']-pd.Timedelta(minutes=30)),dopo_quali_1h=at(c['quali']+pd.Timedelta(hours=2)),
            dopo_quali_6h=at(c['quali']+pd.Timedelta(hours=8)),pre_gara=at(c['gara']-pd.Timedelta(minutes=30)),esito=g.esito.iloc[0]=='yes'))
    t=pd.DataFrame(rows); t.to_csv(f'/home/claude/f1/kalshi/{nome}.csv',index=False)
    t['salto_quali']=t.dopo_quali_1h-t.prima_quali
    R[nome]={'gare':int(t.ev.nunique()),'piloti':len(t),
      'movimento_medio_assoluto_apertura_pregara':float((t.pre_gara-t.apertura).abs().mean()),
      'quota_del_movimento_dovuta_alle_qualifiche':float((t.salto_quali.abs()).sum()/((t.pre_gara-t.apertura).abs().sum())),
      'salti_grandi_(+15_punti)':int(((t.pre_gara-t.apertura)>0.15).sum()),
      'salti_grandi_tra_apertura_e_quali':int(((t.prima_quali-t.apertura)>0.15).sum()),
      'salti_grandi_dalle_quali':int((t.salto_quali>0.15).sum()),
      'aggiustamento_dopo_quali_(da +2h a pre-gara)':float((t.pre_gara-t.dopo_quali_1h).abs().mean())}
    # calibrazione pre-gara
    t['cl']=pd.cut(t.pre_gara,[0,.05,.2,.4,.6,.8,1])
    R[nome]['calibrazione_pregara']={str(k):{'prezzo':round(float(v.pre_gara.mean()),3),'reale':round(float(v.esito.mean()),3),'n':len(v)} for k,v in t.groupby('cl',observed=True)}
    # rendimento comprando sempre il favorito pre-gara a prezzo Kalshi
    fav=t.loc[t.groupby('ev').pre_gara.idxmax()]
    R[nome]['favorito_pregara']={'n':len(fav),'vinte':int(fav.esito.sum()),'prezzo_medio':float(fav.pre_gara.mean()),'resa':float((fav.esito/fav.pre_gara-1).mean())}
    fq=t.loc[t.groupby('ev').prima_quali.idxmax()]
    R[nome]['favorito_prima_quali']={'n':len(fq),'vinte':int(fq.esito.sum()),'prezzo_medio':float(fq.prima_quali.mean()),'resa':float((fq.esito/fq.prima_quali-1).mean())}
# testa a testa
out=[]
for f in glob.glob(f'{D}/KXF1H2H/prezzi/*.csv.gz'):
    p=pd.read_csv(f); p['t']=pd.to_datetime(p.ts,unit='s',utc=True); ev=os.path.basename(f).split('-')[1][:-6] if False else os.path.basename(f).split('-')[1]
    evk=[k for k in EV if ev.startswith(k)]
    for sel,g in p.groupby('selezione'):
        g=g.sort_values('t'); pr=g.prezzo_chiusura.dropna()
        if not len(pr): continue
        out.append(dict(mercato=os.path.basename(f),ev=evk[0] if evk else ev,sel=sel,apertura=float(pr.iloc[0]),chiusura=float(pr.iloc[-1]) if len(pr) else np.nan,
                        max_=float(pr.max()),min_=float(pr.min()),esito=g.esito.iloc[0]=='yes'))
h=pd.DataFrame(out); h.to_csv('/home/claude/f1/kalshi/testa_a_testa.csv',index=False)
R['testa_a_testa']={'mercati':int(h.mercato.nunique()),'movimento_medio':float((h.chiusura-h.apertura).abs().mean()),
  'favorito_apertura_vince':float(h[h.apertura>0.5].esito.mean()),'prezzo_medio_favorito_apertura':float(h[h.apertura>0.5].apertura.mean()),
  'resa_favorito_apertura':float((h[h.apertura>0.5].esito/h[h.apertura>0.5].apertura-1).mean()),
  'resa_sfavorito_apertura':float((h[h.apertura<0.5].esito/h[h.apertura<0.5].apertura-1).mean()),
  'n_favoriti':int((h.apertura>0.5).sum())}
json.dump(R,open('/home/claude/f1/kalshi/risultati.json','w'),indent=1,default=float)
print(json.dumps(R,indent=1,default=float))
