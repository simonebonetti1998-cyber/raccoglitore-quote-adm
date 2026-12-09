# Dataset multi-anno: caratteristiche dalle libere (TracingInsights) + esiti ufficiali (f1db)
import json,glob,os,sys,numpy as np,pandas as pd,yaml,unicodedata
ANNI=[int(a) for a in sys.argv[1].split(',')] if len(sys.argv)>1 else [2022,2023,2024,2025,2026]
BASE={2026:'/tmp/ti26'}; BASE.update({y:f'/tmp/ti{y}' for y in range(2018,2026)})
GPID={'Abu Dhabi Grand Prix':'abu-dhabi','Australian Grand Prix':'australia','Austrian Grand Prix':'austria','Azerbaijan Grand Prix':'azerbaijan','Bahrain Grand Prix':'bahrain',
 'Barcelona Grand Prix':'barcelona-catalunya','Belgian Grand Prix':'belgium','British Grand Prix':'great-britain','Canadian Grand Prix':'canada','Chinese Grand Prix':'china',
 'Dutch Grand Prix':'netherlands','Emilia Romagna Grand Prix':'emilia-romagna','Hungarian Grand Prix':'hungary','Italian Grand Prix':'italy','Japanese Grand Prix':'japan',
 'Las Vegas Grand Prix':'las-vegas','Mexico City Grand Prix':'mexico','Mexican Grand Prix':'mexico','Miami Grand Prix':'miami','Monaco Grand Prix':'monaco','Qatar Grand Prix':'qatar',
 'Saudi Arabian Grand Prix':'saudi-arabia','Singapore Grand Prix':'singapore','Spanish Grand Prix':'spain','São Paulo Grand Prix':'sao-paulo','Brazilian Grand Prix':'brazil',
 'United States Grand Prix':'united-states','French Grand Prix':'france','Portuguese Grand Prix':'portugal','Styrian Grand Prix':'styria','70th Anniversary Grand Prix':'70th-anniversary',
 'Tuscan Grand Prix':'tuscany','Eifel Grand Prix':'eifel','Turkish Grand Prix':'turkey','Russian Grand Prix':'russia','Sakhir Grand Prix':'sakhir','German Grand Prix':'germany'}
def num(v):
    try: return float(v)
    except: return np.nan
# ---------- giri
cache='giri.pkl'
L=pd.read_pickle(cache) if os.path.exists(cache) else pd.DataFrame()
fatti=set(L.anno.unique()) if len(L) else set()
rows=[]
for y in ANNI:
    if y in fatti: continue
    for f in glob.glob(f'{BASE[y]}/*/*/*/laptimes.json'):
        gp,ses,drv=f.split('/')[-4:-1]
        if 'Test' in gp or ses not in ('Practice 1','Practice 2','Practice 3','Qualifying','Race'): continue
        d=json.load(open(f)); n=len(d.get('lap',[]) or [])
        def g(k,i):
            v=d.get(k) or []
            return v[i] if i<len(v) else None
        for i in range(n):
            rows.append((y,gp,ses,drv,g('team',i),num(g('lap',i)),num(g('time',i)),g('compound',i),num(g('stint',i)),num(g('life',i)),
                g('pin',i) not in (None,'None'),g('pout',i) not in (None,'None'),num(g('s1',i)),num(g('s2',i)),num(g('s3',i)),num(g('vst',i)),num(g('wTT',i)),g('status',i),bool(g('wR',i)),num(g('wAT',i))))
if rows:
    N=pd.DataFrame(rows,columns=['anno','gp','ses','drv','team','lap','t','comp','stint','life','pin','pout','s1','s2','s3','vst','t_asfalto','status','pioggia','t_aria'])
    L=pd.concat([L,N]); L.to_pickle(cache)
L=L[L.anno.isin(ANNI)]
print('giri',len(L),L.groupby('anno').gp.nunique().to_dict())
# ---------- f1db
abbr={}
for f in glob.glob('/tmp/f1db/src/data/drivers/*.yml'):
    d=yaml.safe_load(open(f)); abbr[d['id']]=d.get('abbreviation')
def ld(p):
    try: return yaml.safe_load(open(p)) or []
    except FileNotFoundError: return []
def tstr(t):
    t=str(t); return f"{int(t)//60:02d}:{int(t)%60:02d}" if t.isdigit() else t
R=[];INFO=[]
for y in range(2014,2027):
    for rd in sorted(glob.glob(f'/tmp/f1db/src/data/seasons/{y}/races/*')):
        r=yaml.safe_load(open(rd+'/race.yml'))
        fl=ld(rd+'/fastest-laps.yml'); fld=abbr.get(fl[0]['driverId']) if fl else None
        INFO.append(dict(anno=y,gpid=r['grandPrixId'],circ=r['circuitId'],tipo=r.get('circuitType'),data=pd.Timestamp(r['date']),round=r['round'],
            sprint=bool(r.get('sprintRaceDate')),q_ts=pd.Timestamp(f"{r.get('qualifyingDate')} {tstr(r.get('qualifyingTime'))}",tz='UTC') if r.get('qualifyingDate') and r.get('qualifyingTime') is not None else pd.NaT,
            giro_veloce=fld))
        q={abbr.get(x['driverId']):pd.to_numeric(x.get('position'),errors='coerce') for x in ld(rd+'/qualifying-results.yml')}
        gr={abbr.get(x['driverId']):pd.to_numeric(x.get('positionNumber',x.get('position')),errors='coerce') for x in ld(rd+'/starting-grid-positions.yml')}
        for i,x in enumerate(ld(rd+'/race-results.yml')):
            d=abbr.get(x['driverId'])
            R.append(dict(anno=y,gpid=r['grandPrixId'],data=pd.Timestamp(r['date']),drv=d,team_id=x['constructorId'],rank=i+1,
                classificato=pd.notna(pd.to_numeric(x.get('position'),errors='coerce')),punti=float(x.get('points') or 0),
                griglia=gr.get(d),qpos=q.get(d)))
R=pd.DataFrame(R); INFO=pd.DataFrame(INFO)
R.to_pickle('risultati_f1db.pkl'); INFO.to_pickle('info_gare.pkl')
# ---------- caratteristiche dalle libere (stesso metodo della v2)
P=L[L.ses.str.startswith('Practice')]
feat=[]
for (a,g),x in P.groupby(['anno','gp']):
    x=x[x.t.notna()]
    if not len(x): continue
    best=x.groupby('drv').t.min(); ref=best.min()
    teor=x.groupby('drv')[['s1','s2','s3']].min().sum(axis=1,min_count=3); vst=x.groupby('drv').vst.max()
    y_=x[~x.pin&~x.pout&x.comp.isin(['SOFT','MEDIUM','HARD'])].copy()
    y_['n']=y_.groupby(['ses','drv','stint']).lap.transform('size'); y_=y_[y_.n>=5]
    med=y_.groupby(['ses','drv','stint']).t.transform('median'); y_=y_[(y_.t<med*1.025)&(y_.t>med*0.975)]
    rows=[]
    for (s,d,st),z in y_.groupby(['ses','drv','stint']):
        if len(z)<5 or z.life.isna().all(): continue
        b=np.polyfit(z.life.fillna(z.life.median()),z.t,1); rows.append(dict(drv=d,comp=z.comp.iloc[0],a=b[1]+b[0]*3,b=b[0],n=len(z)))
    st=pd.DataFrame(rows)
    if len(st):
        off=st.groupby('comp').a.median(); base=off.get('MEDIUM',off.median()); st['a']=st.a-st.comp.map(off-base)
        lp=st.groupby('drv').apply(lambda z: pd.Series({'passo':np.average(z.a,weights=z.n),'degrado':np.average(z.b,weights=z.n),'giri_lunghi':z.n.sum()}),include_groups=False)
    else: lp=pd.DataFrame(columns=['passo','degrado','giri_lunghi'])
    f=pd.DataFrame({'best':best,'teor':teor,'vst':vst}).join(lp)
    f['best_rel']=f.best/ref-1; f['teor_rel']=f.teor/f.teor.min()-1
    f['passo_rel']=f.passo/f.passo.median()-1 if f.passo.notna().any() else np.nan
    f['vst_rel']=f.vst-f.vst.median(); f['deg_rel']=f.degrado-f.degrado.median()
    f['n_sessioni']=x.ses.nunique(); f['anno']=a; f['gp']=g
    feat.append(f.reset_index().rename(columns={'index':'drv'}))
F=pd.concat(feat)
F['gpid']=F.gp.map(GPID)
print('GP senza mappa:',sorted(set(F[F.gpid.isna()].gp)))
tm=L.dropna(subset=['team']).groupby(['anno','gp','drv']).team.first().rename('squadra').reset_index(); tm['gpid']=tm.gp.map(GPID)
# ---------- dataset: una riga per pilota per gara (dagli esiti ufficiali)
D=R[R.anno.isin(ANNI)].merge(F.drop(columns='gp'),on=['anno','gpid','drv'],how='left').merge(tm.drop(columns='gp'),on=['anno','gpid','drv'],how='left')
D=D.merge(INFO,on=['anno','gpid','data'],how='left')
D['squadra']=D.squadra.fillna(D.team_id)
# forma: usa anche le gare degli anni prima (R contiene 2014-2026)
H=R.sort_values('data').copy()
H['forma']=H.groupby('drv')['rank'].transform(lambda s:s.shift(1).rolling(4,min_periods=1).mean())
H['forma_q']=H.groupby('drv').qpos.transform(lambda s:s.shift(1).rolling(4,min_periods=1).mean())
H['dnf']=(~H.classificato).astype(int)
tt=H.groupby(['team_id','data']).agg(dnf=('dnf','mean'),rk=('rank','mean'),qk=('qpos','mean')).reset_index().sort_values('data')
tt['dnf_team']=tt.groupby('team_id').dnf.transform(lambda s:s.shift(1).rolling(10,min_periods=1).mean())
tt['forma_team']=tt.groupby('team_id').rk.transform(lambda s:s.shift(1).rolling(4,min_periods=1).mean())
tt['forma_team_q']=tt.groupby('team_id').qk.transform(lambda s:s.shift(1).rolling(4,min_periods=1).mean())
D=D.merge(H[['data','drv','forma','forma_q']],on=['data','drv'],how='left').merge(tt[['team_id','data','dnf_team','forma_team','forma_team_q']],on=['team_id','data'],how='left')
# affinita': piazzamento sullo stesso circuito l'anno prima
Hc=H.merge(INFO[['anno','gpid','circ']],on=['anno','gpid'])
aff=Hc[['anno','circ','drv','rank']].copy(); aff['anno']=aff.anno+1
D=D.merge(aff.rename(columns={'rank':'affinita'}).drop_duplicates(['anno','circ','drv']),on=['anno','circ','drv'],how='left')
D['affinita']=D.affinita.fillna(D.forma)
D['qrank']=D.qpos
# ---- meteo delle sessioni (dai dati dei giri)
L['bagnato']=L.comp.isin(['INTERMEDIATE','WET'])
W=L.groupby(['anno','gp','ses']).agg(pioggia=('pioggia','mean'),gomme_bag=('bagnato','mean'),t_asf=('t_asfalto','mean')).reset_index()
W['umido']=W.gomme_bag  # il sensore di pioggia (wR) da' falsi allarmi: uso le gomme da bagnato
W['tipo_s']=np.where(W.ses.str.startswith('Practice'),'libere',W.ses.str.lower().replace({'qualifying':'qualifica','race':'gara'}))
Wp=W.pivot_table(index=['anno','gp'],columns='tipo_s',values=['umido','t_asf'],aggfunc='mean'); Wp.columns=[f'{a}_{b}' for a,b in Wp.columns]; Wp=Wp.reset_index(); Wp['gpid']=Wp.gp.map(GPID)
D=D.merge(Wp.drop(columns='gp'),on=['anno','gpid'],how='left')
# griglia vera (con penalita'); chi parte dai box = ultimo
D['griglia_vera']=D.griglia.where(D.griglia>0)
D['griglia_vera']=D.griglia_vera.fillna(D.groupby(['anno','gpid']).griglia_vera.transform('max')+1).fillna(D.qpos)
D['penalita']=(D.griglia_vera-D.qpos).clip(lower=0)
# abilita' sul bagnato: quanto il pilota guadagna rispetto alla forma nelle gare bagnate PRECEDENTI
D=D.sort_values('data')
D['guadagno']=D.forma-D['rank']
D['bag_gara']=(D.umido_gara>0.25).astype(float)
def abil(g):
    num=(g.guadagno*g.bag_gara).shift(1).cumsum(); den=g.bag_gara.shift(1).cumsum()
    return (num/(den+3)).fillna(0)
D['abil_bagnato']=D.groupby('drv',group_keys=False).apply(abil)
D.to_pickle('dataset_multi.pkl')
print('righe',len(D),'gp per anno',D.groupby('anno').gpid.nunique().to_dict())
print('copertura',D[['best_rel','teor_rel','passo_rel','qpos','forma','squadra']].notna().groupby(D.anno).mean().round(2).to_string())
