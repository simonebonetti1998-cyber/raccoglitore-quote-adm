import pandas as pd,numpy as np,json
d=pd.read_csv('/home/claude/raw/Matches.csv',low_memory=False)
d=d.dropna(subset=['FTHome','FTAway','OddHome','OddDraw','OddAway'])
d['dt']=pd.to_datetime(d.MatchDate); d['per']=np.where(d.dt.dt.year<=2018,'sviluppo (fino al 2018)','verifica (2019-2026)')
d['gd']=d.FTHome-d.FTAway; d['g']=d.FTHome+d.FTAway
R={}
def roi(p): p=np.asarray(p,float); n=len(p); return {'n':int(n),'roi':float(p.mean()) if n else None,'se':float(p.std()/np.sqrt(n)) if n>1 else None}
# ---------- (a) handicap asiatico per tipo di linea
a=d.dropna(subset=['HandiSize','HandiHome','HandiAway']).copy()
a['h']=(a.HandiSize*4).round()/4
def settle(margin,h,q):            # margin = gol squadra - gol avversario, h = handicap della squadra
    def part(hh):
        x=margin+hh
        return np.where(x>0,q-1,np.where(x<0,-1.0,0.0))
    frac=(np.abs(h*4)%2==1)          # quarti
    lo=np.where(frac,h-0.25,h); hi=np.where(frac,h+0.25,h)
    return np.where(frac,(part(lo)+part(hi))/2,part(h))
a['p_casa']=settle(a.gd.values,a.h.values,a.HandiHome.values)
a['p_trasf']=settle(-a.gd.values,-a.h.values,a.HandiAway.values)
a['margine']=1/a.HandiHome+1/a.HandiAway-1
a=a[(a.margine>-0.02)&(a.margine<0.12)]
a['tipo_linea']=np.select([(a.h*4)%2==1,(a.h*2)%2==1],['quarto (.25/.75)','mezzo (.5)'],'intero (0, 1, 2)')
A={}
for (per,t),g in a.groupby(['per','tipo_linea']):
    A[f'{per} | {t}']={'casa':roi(g.p_casa),'trasferta':roi(g.p_trasf),'margine_medio':float(g.margine.mean())}
R['a_handicap']=A
# ---------- (b) paura del pareggio: partite equilibrate
d['pH']=1/d.OddHome; d['pA']=1/d.OddAway; d['pD']=1/d.OddDraw; s=d.pH+d.pD+d.pA
d['equil']=((d.pH-d.pA).abs()/s)<0.10
d['p_draw']=np.where(d.gd==0,d.OddDraw-1,-1.0)
d['p_drawmax']=np.where(d.gd==0,d.MaxDraw-1,-1.0)
o=d.dropna(subset=['Under25','Over25']).copy()
o['p_u']=np.where(o.g<=2,o.Under25-1,-1.0); o['p_o']=np.where(o.g>=3,o.Over25-1,-1.0)
B={}
for per in sorted(d.per.unique()):
    x=d[d.per==per]; y=o[o.per==per]
    B[per]={'pareggio_equilibrate':roi(x[x.equil].p_draw),'pareggio_tutte':roi(x.p_draw),'pareggio_equilibrate_quotamax':roi(x[x.equil&x.MaxDraw.notna()].p_drawmax),'quota_media_pareggio_equil':float(x[x.equil].OddDraw.mean()),'pct_partite_equil':float(x.equil.mean()),
            'under25_equilibrate':roi(y[y.equil].p_u),'under25_tutte':roi(y.p_u),'over25_tutte':roi(y.p_o)}
R['b_pareggio']=B
# ---------- (c) fine stagione: squadra motivata contro squadra senza obiettivi
d['stag']=np.where(d.dt.dt.month>=7,d.dt.dt.year,d.dt.dt.year-1)
rows=[]
for (div,st),g in d.sort_values('dt').groupby(['Division','stag']):
    teams=sorted(set(g.HomeTeam)|set(g.AwayTeam)); N=len(teams)
    if N<12: continue
    tot_games=2*(N-1)
    pts={t:0 for t in teams}; played={t:0 for t in teams}
    for r in g.itertuples():
        rem_h=tot_games-played[r.HomeTeam]; rem_a=tot_games-played[r.AwayTeam]
        if min(rem_h,rem_a)<=5 and min(played.values())>=tot_games-8:
            tab=sorted(pts.values(),reverse=True)
            rel=tab[N-3]; eu=tab[5]; top=tab[0]
            def stato(t,rem):
                p=pts[t]; mx=3*rem
                in_lotta = (abs(p-rel)<=3) or (abs(p-eu)<=3) or (top-p<=3)
                senza = (p-rel>mx) and (eu-p>mx) and (top-p>mx)
                return 'lotta' if in_lotta else ('senza' if senza else 'altro')
            rows.append((div,st,r.dt,r.Index,stato(r.HomeTeam,rem_h),stato(r.AwayTeam,rem_a)))
        res=3 if r.FTHome>r.FTAway else (1 if r.FTHome==r.FTAway else 0)
        pts[r.HomeTeam]+=res if res!=1 else 1; pts[r.AwayTeam]+=(3 if res==0 else (1 if res==1 else 0))
        played[r.HomeTeam]+=1; played[r.AwayTeam]+=1
fs=pd.DataFrame(rows,columns=['div','stag','dt','idx','sh','sa']).set_index('idx').join(d[['OddHome','OddAway','MaxHome','MaxAway','gd','per']])
C={}
for per in sorted(fs.per.unique()):
    x=fs[fs.per==per]
    h=x[(x.sh=='lotta')&(x.sa=='senza')]; aw=x[(x.sa=='lotta')&(x.sh=='senza')]
    p=np.concatenate([np.where(h.gd>0,h.OddHome-1,-1.0),np.where(aw.gd<0,aw.OddAway-1,-1.0)])
    hh=h.dropna(subset=['MaxHome']); aa=aw.dropna(subset=['MaxAway']); pm=np.concatenate([np.where(hh.gd>0,hh.MaxHome-1,-1.0),np.where(aa.gd<0,aa.MaxAway-1,-1.0)])
    C[per]={'motivata_vs_senza_obiettivi':roi(p),'stessa_con_quota_max':roi(pm[~np.isnan(pm)]),'partite_fine_stagione':int(len(x))}
R['c_fine_stagione']=C
json.dump(R,open('/home/claude/metodi/risultati_storici.json','w'),indent=1)
print(json.dumps(R,indent=1,default=lambda v: round(v,4)))
