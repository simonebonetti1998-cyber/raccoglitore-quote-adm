import pandas as pd,numpy as np,glob,json,yaml,datetime as dt,unicodedata,os
D=pd.read_pickle('/home/claude/f1/metodo_driver/dataset_pred.pkl')
KD='/home/claude/raccoglitore-quote-adm/data/kalshi_f1'
EV={'BAH26':('16-bahrain','Bahrain Grand Prix'),'SIN26':('17-singapore','Singapore Grand Prix'),'UNIS26':('18-united-states','United States Grand Prix'),
    'MEX26':('19-mexico','Mexico City Grand Prix'),'BRAZ26':('20-sao-paulo','São Paulo Grand Prix'),'LASV26':('21-las-vegas','Las Vegas Grand Prix'),
    'QATA26':('22-qatar','Qatar Grand Prix'),'ABUD26':('23-abu-dhabi','Abu Dhabi Grand Prix')}
def tmin(v): return v if isinstance(v,int) else int(str(v).split(':')[0])*60+int(str(v).split(':')[1])
def when(r,d,t): return pd.Timestamp(dt.datetime.combine(r[d],dt.time())).tz_localize('UTC')+pd.Timedelta(minutes=tmin(r[t]))
def code(n):
    s=unicodedata.normalize('NFKD',str(n)).encode('ascii','ignore').decode(); return s.split()[-1][:3].upper()
import sys
MODO=sys.argv[1] if len(sys.argv)>1 else 'ultimo'
SER={'KXF1RACEPODIUM':3,'KXF1TOP5':5,'KXF1TOP10':10}
out=[]
for serie,k in SER.items():
    for ev,(fold,gp) in EV.items():
        f=f'{KD}/{serie}/prezzi/{serie}-{ev}.csv.gz'
        if not os.path.exists(f): continue
        r=yaml.safe_load(open(f'/tmp/f1db/src/data/seasons/2026/races/{fold}/race.yml'))
        tq,tg=when(r,'qualifyingDate','qualifyingTime'),when(r,'date','time')
        p=pd.read_csv(f); p['t']=pd.to_datetime(p.ts,unit='s',utc=True); p['drv']=p.selezione.map(code); sp=p.ask-p.bid; p['px']=np.where(p.bid.notna()&p.ask.notna()&(sp<=0.10)&(p.ask>0),(p.bid+p.ask)/2,np.where(MODO=='ultimo',p.prezzo_chiusura,np.nan))
        for d,g in p.groupby('drv'):
            g=g.sort_values('t')
            def at(t):
                h=g[(g.t<=t)&g.px.notna()]; return float(h.px.iloc[-1]) if len(h) else np.nan
            out.append(dict(ev=ev,gp=gp,k=k,drv=d,pre_quali=at(tq-pd.Timedelta(minutes=30)),post_quali=at(tq+pd.Timedelta(hours=2)),pre_gara=at(tg-pd.Timedelta(minutes=30)),esito=int(g.esito.iloc[0]=='yes')))
K=pd.DataFrame(out)
M=D[D.anno==2026][['gp','drv']+[c for c in D.columns if c.startswith('p_')]]
X=K.merge(M,on=['gp','drv'],how='left')
X['p_lib']=[r[f'p_{r.k}_stile Driver dopo le libere'] for _,r in X.iterrows()]
X['p_qua']=[r[f'p_{r.k}_stile Driver dopo le qualifiche'] for _,r in X.iterrows()]
print('abbinati',X.p_lib.notna().sum(),'su',len(X))
X=X.dropna(subset=['p_lib','pre_quali'])
R={'righe':len(X),'gare':int(X.ev.nunique())}
# 1) chi prevede meglio il risultato: mercato o modello (Brier) nello stesso momento
for nome,pm,pk in (('dopo le libere','p_lib','pre_quali'),('dopo le qualifiche','p_qua','post_quali')):
    x=X.dropna(subset=[pk])
    R[nome]={'brier_mercato':float(((x[pk]-x.esito)**2).mean()),'brier_modello':float(((x[pm]-x.esito)**2).mean()),
             'brier_media_50_50':float((((x[pk]+x[pm])/2-x.esito)**2).mean())}
    # anticipa il movimento? correlazione tra (modello - prezzo) e (prezzo finale - prezzo ora)
    x=x.dropna(subset=['pre_gara'])
    R[nome]['corr_differenza_movimento']=float(np.corrcoef(x[pm]-x[pk],x.pre_gara-x[pk])[0,1])
    # regola fissata: compra quando modello > prezzo * 1.10 (prezzo tra 0.05 e 0.95)
    b=x[(x[pm]>x[pk]*1.10)&x[pk].between(0.05,0.95)]
    R[nome]['regola']={'scommesse':len(b),'gare':int(b.ev.nunique()),'prezzo_medio':float(b[pk].mean()) if len(b) else None,
        'vinte':int(b.esito.sum()),'resa_su_risultati':float((b.esito/b[pk]-1).mean()) if len(b) else None,
        'movimento_medio_prezzo_dopo':float((b.pre_gara-b[pk]).mean()) if len(b) else None,
        'resa_su_prezzo_finale_(clv)':float((b.pre_gara/b[pk]-1).mean()) if len(b) else None}
    R[nome]['per_mercato']={int(k):{'n':len(v),'resa':float((v.esito/v[pk]-1).mean()) if len(v) else None} for k,v in b.groupby('k')}
X.to_csv('/home/claude/f1/metodo_driver/confronto_kalshi.csv',index=False)
json.dump(R,open('/home/claude/f1/metodo_driver/risultati_kalshi_'+MODO+'.json','w'),indent=1,default=float)
print(json.dumps(R,indent=1,default=float))
