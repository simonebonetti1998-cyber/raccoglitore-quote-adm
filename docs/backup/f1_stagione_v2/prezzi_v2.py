import pandas as pd,numpy as np,pickle,glob,os,re,unicodedata,yaml
B='/home/claude/raccoglitore-quote-adm/data'
O=pickle.load(open('prob_v2.pkl','rb'))
def n(s): return unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower().strip()
# nomi piloti 2026 -> sigla
drv26=set(d for v in O.values() for d in v['drv'])
CN={}
for f in glob.glob('/tmp/f1db/src/data/drivers/*.yml'):
    d=yaml.safe_load(open(f)); a=d.get('abbreviation')
    if a in drv26:
        CN[n(d['lastName'])]=a; CN[n(d['name'])]=a; CN[n(d['firstName']+' '+d['lastName'])]=a
CN.update({'sainz jr.':'SAI','carlos sainz jr.':'SAI','kimi antonelli':'ANT','andrea kimi antonelli':'ANT','zhou':'ZHO'})
def sigla(s):
    s=n(s).replace(' jr.','').replace(' jr','')
    if s in CN: return CN[s]
    for k,a in CN.items():
        if len(k)>3 and (s.endswith(' '+k) or k.endswith(' '+s) or s==k.split(' ')[-1]): return a
    return None
TEAMS=sorted(set(t for v in O.values() for t in v['piloti'].team))
def squadra(s):
    s=n(s)
    al={'red bull':'Red Bull','racing bulls':'Racing Bulls','rb ':'Racing Bulls','vcarb':'Racing Bulls','sauber':'Sauber','audi':'Audi','aston':'Aston','alpine':'Alpine','haas':'Haas','williams':'Williams','mclaren':'McLaren','ferrari':'Ferrari','mercedes':'Mercedes','cadillac':'Cadillac'}
    for k,v in al.items():
        if k in s+' ':
            m=[t for t in TEAMS if n(v) in n(t)]
            if k=='red bull' and 'racing bulls' in s: continue
            if m: return m[0]
    return None
# orari (UTC)
GP={}
for gp,v in O.items():
    i=v['info']; t=str(i['qtime']); t=f"{int(t)//60:02d}:{int(t)%60:02d}" if t.isdigit() else t
    qt=pd.Timestamp(f"{i['qdate']} {t}",tz='UTC')
    GP[gp]=dict(q=qt,dec_q=qt-pd.Timedelta(hours=1),dec_r=qt+pd.Timedelta(hours=4),race=pd.Timestamp(i['dstr'],tz='UTC'))
ALIAS={'barcelona':['catalunya','barcelona'],'mexico city':['mexican','mexico city'],'sao paulo':['brazil','sao paulo'],'united states':['united states','us grand prix'],'las vegas':['las vegas'],'spanish':['spanish']}
def gp_da_titolo(t,data):
    tt=n(t)
    for gp in GP:
        stem=n(gp).replace(' grand prix','')
        for a in ALIAS.get(stem,[stem]):
            if a in tt: return gp
    return None
rows=[]
def add(**k): rows.append(k)
# ---------------- POLYMARKET (prezzo ultimo scambio + 1 centesimo di costo)
e=pd.read_csv(f'{B}/polymarket_f1/eventi.csv'); e=e[e.end.astype(str).str.startswith('2026')]
TIPI=[('Driver Pole','pole'),('Constructor Pole','team_pole'),('Driver Winner','vince'),('Podium','podio'),('Head-to-Head','h2h'),('Constructor Scores 1st','team_most'),('Highest Scoring Constructor','team_most'),('Safety Car','sc'),('Red Flag','rossa')]
for _,r in e.iterrows():
    tipo=next((t for k,t in TIPI if k.lower() in r.title.lower()),None)
    if tipo is None or 'sprint' in r.title.lower(): continue
    gp=gp_da_titolo(r.title,r.end)
    if gp is None: continue
    f=f'{B}/polymarket_f1/prezzi/{r.event_id}.csv.gz'
    if not os.path.exists(f) or os.path.getsize(f)<200: continue
    p=pd.read_csv(f); p['ts']=pd.to_datetime(p.ts,unit='s',utc=True)
    dec=GP[gp]['dec_q'] if tipo in ('pole','team_pole') else GP[gp]['dec_r']
    for (sel,lato),x in p.groupby(['selezione','esito_nome']):
        x=x[(x.ts<=dec)&(x.ts>dec-pd.Timedelta(hours=36))].sort_values('ts')
        if not len(x): continue
        pr=float(x.prezzo.iloc[-1]); esito=int(x.prezzo_finale.iloc[0]>0.5)
        tutto=p[(p.selezione==sel)&(p.esito_nome==lato)&(p.ts<=dec)]
        # mercato vero: il prezzo si e' mosso dal valore di partenza (0,50) e non e' fermo li'
        if tutto.prezzo.round(3).nunique()<3 or abs(pr-0.5)<0.011: continue
        base=dict(gp=gp,fonte='Polymarket',tipo=tipo,decisione=dec)
        if tipo in ('pole','vince','podio'):
            d=sigla(sel); 
            if d: add(**base,chiave=d,lato='si',prezzo=pr,esito=esito)
        elif tipo in ('team_pole','team_most'):
            t=squadra(sel)
            if t: add(**base,chiave=t,lato='si',prezzo=pr,esito=esito)
        elif tipo=='h2h':
            a,b=[s.strip() for s in sel.split(' vs ')]; A,Bb=sigla(a),sigla(b); L=sigla(lato)
            if A and Bb and L:
                o=Bb if L==A else A
                add(**base,chiave=f'{L}>{o}',lato='si',prezzo=pr,esito=esito)
                add(**base,chiave=f'{o}>{L}',lato='si',prezzo=1-pr,esito=1-esito)
        elif tipo in ('sc','rossa'):
            add(**base,chiave='si' if n(lato)=='yes' else 'no',lato=n(lato),prezzo=pr if n(lato)=='yes' else pr,esito=esito)
# ---------------- KALSHI (prezzo "ask" = quanto paghi davvero)
KT={'KXF1POLE':'pole','KXF1RACE':'vince','KXF1RACEPODIUM':'podio','KXF1TOP5':'top5','KXF1TOP10':'top10','KXF1H2H':'h2h','KXF1H2HLOTP':'h2h'}
for s,tipo in KT.items():
    f=f'{B}/kalshi_f1/{s}/mercati.csv'
    if not os.path.exists(f): continue
    m=pd.read_csv(f)
    for ev,x in m.groupby('event_ticker'):
        ct=pd.to_datetime(x.close_time.iloc[0],utc=True)
        gp=min(GP,key=lambda g: abs((GP[g]['race'] if tipo!='pole' else GP[g]['q'])-ct))
        ref=GP[gp]['race'] if tipo!='pole' else GP[gp]['q']
        if abs(ref-ct)>pd.Timedelta(days=2.5): continue
        fp=f'{B}/kalshi_f1/{s}/prezzi/{ev}.csv.gz'
        if not os.path.exists(fp): continue
        p=pd.read_csv(fp); p['ts']=pd.to_datetime(p.ts,unit='s',utc=True)
        dec=GP[gp]['dec_q'] if tipo=='pole' else GP[gp]['dec_r']
        for _,mk in x.iterrows():
            y=p[(p.ticker==mk.ticker)&(p.ts<=dec)&(p.ts>dec-pd.Timedelta(hours=36))].sort_values('ts')
            if not len(y) or pd.isna(y.ask.iloc[-1]) or pd.isna(y.bid.iloc[-1]): continue
            ask=float(y.ask.iloc[-1]); bid=float(y.bid.iloc[-1])
            if ask-bid>0.12 or bid<=0: continue
            esito=int(mk.result=='yes')
            if tipo=='h2h':
                mm=re.match(r'Will (.+) beat (.+) in the',mk.title)
                if not mm: continue
                A,Bb=sigla(mm.group(1)),sigla(mm.group(2))
                if A and Bb: add(gp=gp,fonte='Kalshi',tipo='h2h',decisione=dec,chiave=f'{A}>{Bb}',lato='si',prezzo=ask,esito=esito)
            else:
                d=sigla(mk.yes_sub_title)
                if d: add(gp=gp,fonte='Kalshi',tipo=tipo,decisione=dec,chiave=d,lato='si',prezzo=ask,esito=esito)
Q=pd.DataFrame(rows)
Q.loc[Q.fonte=='Polymarket','prezzo']=Q.loc[Q.fonte=='Polymarket','prezzo']+0.02
Q=Q[(Q.prezzo>0.02)&(Q.prezzo<0.98)]
Q['quota']=1/Q.prezzo
# miglior quota fra le due fonti per la stessa scommessa
Q=Q.sort_values('quota').groupby(['gp','tipo','chiave'],as_index=False).tail(1)
Q.to_csv('quote_v2.csv',index=False)
print(Q.groupby(['tipo','fonte']).size().unstack(fill_value=0)); print(Q.groupby('tipo').gp.nunique())
