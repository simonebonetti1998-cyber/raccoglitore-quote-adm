# Quote vere (Polymarket + Kalshi) per ogni GP, in due momenti: dopo le libere (Q-1h) e dopo le qualifiche (Q+4h)
import pandas as pd,numpy as np,pickle,glob,os,re,unicodedata,yaml
B='/home/claude/raccoglitore-quote-adm/data'
S=pickle.load(open('sim_multi_tutti.pkl','rb')); INFO=pd.read_pickle('info_gare.pkl')
def n(s): return unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower().strip()
ST={'australia':['australia'],'china':['china','chinese'],'japan':['japan'],'bahrain':['bahrain'],'saudi-arabia':['saudi'],'miami':['miami'],'emilia-romagna':['emilia','imola'],
 'monaco':['monaco'],'spain':['spanish','spain '],'barcelona-catalunya':['catalunya','barcelona'],'canada':['canad'],'austria':['austria'],'great-britain':['british','britain'],
 'belgium':['belgi'],'hungary':['hungar'],'netherlands':['dutch','netherlands'],'italy':['italian','italy'],'azerbaijan':['azerbaijan','azerbijan','baku'],'singapore':['singapore'],
 'united-states':['united states','us grand prix','usa grand prix','u.s.'],'mexico':['mexic'],'sao-paulo':['brazil','brazlian','sao paulo'],'las-vegas':['vegas'],'qatar':['qatar'],'abu-dhabi':['abu dhabi']}
anni=sorted(set(a for a,_ in S))
drv_anno={a:set(d for (y,g),o in S.items() if y==a for d in o['piloti'].drv) for a in anni}
CN={}
for f in glob.glob('/tmp/f1db/src/data/drivers/*.yml'):
    d=yaml.safe_load(open(f)); a=d.get('abbreviation')
    if any(a in s for s in drv_anno.values()):
        for k in (d['lastName'],d['name'],d['firstName']+' '+d['lastName']): CN[n(k)]=a
CN.update({'sainz jr.':'SAI','carlos sainz jr.':'SAI','jr.':'SAI','kimi antonelli':'ANT','andrea kimi antonelli':'ANT'})
def sigla(s):
    s=n(s).replace(' jr.','').replace(' jr','')
    if s in CN: return CN[s]
    for k,a in CN.items():
        if len(k)>3 and (s.endswith(' '+k) or s==k.split(' ')[-1]): return a
    return None
def squadra(s,teams):
    s=n(s)+' '
    al=[('racing bulls','Racing Bulls'),('visa','Racing Bulls'),('vcarb','Racing Bulls'),('red bull','Red Bull'),('sauber','Sauber'),('audi','Audi'),('aston','Aston'),('alpine','Alpine'),('haas','Haas'),('williams','Williams'),('mclaren','McLaren'),('ferrari','Ferrari'),('mercedes','Mercedes'),('cadillac','Cadillac')]
    for k,v in al:
        if k in s:
            m=[t for t in teams if n(v) in n(t) and not (v=='Red Bull' and 'racing bulls' in n(t))]
            if m: return m[0]
    return None
GP={}
for (a,g),o in S.items():
    r=INFO[(INFO.anno==a)&(INFO.gpid==g)].iloc[0]; GP[(a,g)]=dict(q=r.q_ts,race=pd.Timestamp(r.data,tz='UTC'),teams=sorted(set(o['piloti'].squadra)))
def trova_gp(t,end):
    tt=n(t); e=pd.Timestamp(end,tz='UTC') if pd.notna(end) else None
    if e is None: return None
    cand=[(a,g) for (a,g) in GP if any(s in tt for s in ST.get(g,[g])) and abs((GP[(a,g)]['race']-e).days)<=12]
    return min(cand,key=lambda k:abs((GP[k]['race']-e).days)) if cand else None
MOM={'libere':-1,'qualifiche':4}
rows=[]
def add(**k): rows.append(k)
e=pd.read_csv(f'{B}/polymarket_f1/eventi.csv')
def tipo(t):
    t=t.lower()
    if 'sprint' in t or 'season' in t or 'championship' in t or 'second' in t or '2nd' in t or 'practice' in t or 'fastest' in t: return None
    if 'constructor pole' in t: return 'scuderia_pole'
    if 'pole' in t: return 'pole'
    if 'head-to-head' in t or 'finish ahead' in t: return 'h2h'
    if 'podium' in t: return 'podio'
    if 'constructor' in t and ('most points' in t or 'scores 1st' in t or 'highest scoring' in t): return 'scuderia_punti'
    if 'winner' in t or re.search(r'will .+ win the',t): return 'vince'
    return None
for _,r in e.iterrows():
    tp=tipo(r.title)
    if tp is None: continue
    k=trova_gp(r.title,r.end)
    if k is None: continue
    f=f'{B}/polymarket_f1/prezzi/{r.event_id}.csv.gz'
    if not os.path.exists(f) or os.path.getsize(f)<200: continue
    p=pd.read_csv(f); p['ts']=pd.to_datetime(p.ts,unit='s',utc=True)
    for mom,dh in MOM.items():
        if tp in ('pole','scuderia_pole') and mom=='qualifiche': continue
        dec=GP[k]['q']+pd.Timedelta(hours=dh if tp not in ('pole','scuderia_pole') else -1)
        for (sel,lato),x in p.groupby(['selezione','esito_nome']):
            x2=x[(x.ts<=dec)&(x.ts>dec-pd.Timedelta(hours=36))].sort_values('ts')
            if not len(x2): continue
            pr=float(x2.prezzo.iloc[-1]); es=int(x2.prezzo_finale.iloc[0]>0.5)
            if x[x.ts<=dec].prezzo.round(3).nunique()<3 or abs(pr-0.5)<0.011: continue
            base=dict(anno=k[0],gp=k[1],fonte='Polymarket',mercato=tp,momento=mom)
            if tp in ('pole','vince','podio'):
                d=sigla(sel)
                if d: add(**base,selezione=d,prezzo=pr,esito=es)
            elif tp in ('scuderia_pole','scuderia_punti'):
                t=squadra(sel,GP[k]['teams'])
                if t: add(**base,selezione=t,prezzo=pr,esito=es)
            else:
                if ' vs ' in sel:
                    a_,b_=[s.strip() for s in sel.split(' vs ')]; A,Bb=sigla(a_),sigla(b_); L=sigla(lato)
                else:
                    m=re.search(r'will (.+?) finish ahead of (.+?) in',n(r.title)); A,Bb=(sigla(m.group(1)),sigla(m.group(2))) if m else (None,None); L=A if n(lato)=='yes' else None
                if A and Bb and L:
                    o=Bb if L==A else A
                    add(**base,selezione=f'{L}>{o}',prezzo=pr,esito=es); add(**base,selezione=f'{o}>{L}',prezzo=1-pr,esito=1-es)
KT={'KXF1POLE':'pole','KXF1RACE':'vince','KXF1RACEPODIUM':'podio','KXF1TOP5':'top5','KXF1TOP10':'top10','KXF1H2H':'h2h','KXF1H2HLOTP':'h2h'}
for s,tp in KT.items():
    f=f'{B}/kalshi_f1/{s}/mercati.csv'
    if not os.path.exists(f): continue
    m=pd.read_csv(f)
    for ev,x in m.groupby('event_ticker'):
        ct=pd.to_datetime(x.close_time.iloc[0],utc=True)
        k=min([g for g in GP if pd.notna(GP[g]['q'])],key=lambda g:abs((GP[g]['race'] if tp!='pole' else GP[g]['q'])-ct))
        if abs((GP[k]['race'] if tp!='pole' else GP[k]['q'])-ct)>pd.Timedelta(days=2.5): continue
        fp=f'{B}/kalshi_f1/{s}/prezzi/{ev}.csv.gz'
        if not os.path.exists(fp): continue
        p=pd.read_csv(fp); p['ts']=pd.to_datetime(p.ts,unit='s',utc=True)
        for mom,dh in MOM.items():
            if tp=='pole' and mom=='qualifiche': continue
            dec=GP[k]['q']+pd.Timedelta(hours=dh if tp!='pole' else -1)
            for _,mk in x.iterrows():
                y=p[(p.ticker==mk.ticker)&(p.ts<=dec)&(p.ts>dec-pd.Timedelta(hours=36))].sort_values('ts')
                if not len(y) or pd.isna(y.ask.iloc[-1]) or pd.isna(y.bid.iloc[-1]): continue
                ask=float(y.ask.iloc[-1]); bid=float(y.bid.iloc[-1])
                if ask-bid>0.12 or bid<=0: continue
                es=int(mk.result=='yes'); base=dict(anno=k[0],gp=k[1],fonte='Kalshi',mercato=tp,momento=mom)
                if tp=='h2h':
                    mm=re.match(r'Will (.+) beat (.+) in the',mk.title)
                    if mm:
                        A,Bb=sigla(mm.group(1)),sigla(mm.group(2))
                        if A and Bb: add(**base,selezione=f'{A}>{Bb}',prezzo=ask,esito=es)
                else:
                    d=sigla(mk.yes_sub_title)
                    if d: add(**base,selezione=d,prezzo=ask,esito=es)
Q=pd.DataFrame(rows)
Q.loc[Q.fonte=='Polymarket','prezzo']+=0.02
Q=Q[(Q.prezzo>0.02)&(Q.prezzo<0.98)]; Q['quota']=1/Q.prezzo
Q=Q.sort_values('quota').groupby(['anno','gp','mercato','selezione','momento'],as_index=False).tail(1)
Q.to_csv('quote_multi.csv',index=False)
print(Q.groupby(['anno','mercato','momento']).size().unstack(fill_value=0).to_string()); print(Q.groupby('anno').gp.nunique())
