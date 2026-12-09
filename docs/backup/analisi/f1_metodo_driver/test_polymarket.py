import pandas as pd,numpy as np,glob,json,yaml,datetime as dt,unicodedata,os
D=pd.read_pickle('/home/claude/f1/metodo_driver/dataset_pred.pkl')
PM='/home/claude/raccoglitore-quote-adm/data/polymarket_f1'
E=pd.read_csv(f'{PM}/eventi.csv'); E['end']=pd.to_datetime(E.end,utc=True)
MAP={'Brazilian':'São Paulo Grand Prix','Mexican':'Mexico City Grand Prix','Catalunya':'Barcelona Grand Prix'}
def tmin(v): return v if isinstance(v,int) else int(str(v).split(':')[0])*60+int(str(v).split(':')[1])
def when(r,d,t): return pd.Timestamp(dt.datetime.combine(r[d],dt.time())).tz_localize('UTC')+pd.Timedelta(minutes=tmin(r[t]))
races=[yaml.safe_load(open(rd+'/race.yml')) for rd in sorted(glob.glob('/tmp/f1db/src/data/seasons/2026/races/*'))]
def code(n): s=unicodedata.normalize('NFKD',str(n)).encode('ascii','ignore').decode(); return s.split()[-1][:3].upper()
out=[]
for tipo,k in (('Driver Podium Finish',3),('Driver Winner',1)):
    for _,e in E[E.title.str.contains(tipo)&(E.end.dt.year==2026)].iterrows():
        f=f'{PM}/prezzi/{e.event_id}.csv.gz'
        if not os.path.exists(f): continue
        w=e.title.split(' Grand Prix')[0]; gp=MAP.get(w,w+' Grand Prix')
        stem={'Brazilian':'paulo','Mexican':'mexico','Catalunya':'barcelona','United States':'united states','Las Vegas':'las vegas','Abu Dhabi':'abu dhabi'}.get(w,w.lower()[:5])
        rr=sorted([r for r in races if stem in unicodedata.normalize('NFKD',r['officialName']).encode('ascii','ignore').decode().lower()],key=lambda r: abs((pd.Timestamp(r['date']).tz_localize('UTC')-e.end).days))
        if not rr or gp not in set(D[D.anno==2026].gp): continue
        r=rr[0]; tq,tg=when(r,'qualifyingDate','qualifyingTime'),when(r,'date','time')
        p=pd.read_csv(f); p['t']=pd.to_datetime(p.ts,unit='s',utc=True); p['drv']=p.selezione.map(code)
        for d,g in p.groupby('drv'):
            g=g.sort_values('t')
            at=lambda t: float(g[g.t<=t].prezzo.iloc[-1]) if (g.t<=t).any() else np.nan
            out.append(dict(ev=e.event_id,gp=gp,k=k,drv=d,pre_quali=at(tq-pd.Timedelta(minutes=30)),post_quali=at(tq+pd.Timedelta(hours=2)),pre_gara=at(tg-pd.Timedelta(minutes=30)),esito=int(float(g.prezzo_finale.iloc[0])>0.5)))
K=pd.DataFrame(out)
# probabilita' di vittoria non c'e' nel modello: uso solo il podio (k=3)
K=K[K.k==3]
M=D[D.anno==2026][['gp','drv','p_3_stile Driver dopo le libere','p_3_stile Driver dopo le qualifiche']].rename(columns={'p_3_stile Driver dopo le libere':'p_lib','p_3_stile Driver dopo le qualifiche':'p_qua'})
X=K.merge(M,on=['gp','drv'],how='inner').dropna(subset=['p_lib'])
R={'gare':int(X.gp.nunique()),'righe':len(X)}
rng=np.random.default_rng(2)
for nome,pm,pk in (('dopo le libere','p_lib','pre_quali'),('dopo le qualifiche','p_qua','post_quali')):
    x=X.dropna(subset=[pk,'pre_gara'])
    R[nome]={'brier_mercato':float(((x[pk]-x.esito)**2).mean()),'brier_modello':float(((x[pm]-x.esito)**2).mean()),'corr_differenza_movimento':float(np.corrcoef(x[pm]-x[pk],x.pre_gara-x[pk])[0,1])}
    b=x[(x[pm]>x[pk]*1.10)&x[pk].between(0.05,0.95)].copy(); b['r']=b.esito/b[pk]-1; b['c']=b.pre_gara/b[pk]-1
    ev=b.gp.unique(); rs=[];cs=[]
    for _ in range(3000):
        s=rng.choice(ev,len(ev)); y=pd.concat([b[b.gp==q] for q in s]); rs.append(y.r.mean()); cs.append(y.c.mean())
    R[nome]['regola']={'scommesse':len(b),'gare':int(b.gp.nunique()),'prezzo_medio':float(b[pk].mean()),'vinte':int(b.esito.sum()),
        'resa':float(b.r.mean()),'resa_ic':list(np.percentile(rs,[2.5,97.5])),'clv':float(b.c.mean()),'clv_ic':list(np.percentile(cs,[2.5,97.5])),
        'gare_con_clv_positivo':int((b.groupby('gp').c.mean()>0).sum())}
X.to_csv('/home/claude/f1/metodo_driver/confronto_polymarket.csv',index=False)
json.dump(R,open('/home/claude/f1/metodo_driver/risultati_polymarket.json','w'),indent=1,default=float)
print(json.dumps(R,indent=1,default=float))
