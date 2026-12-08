import pandas as pd,numpy as np,json,itertools
g=pd.read_pickle('/home/claude/f1/gare.pkl'); q=pd.read_pickle('/home/claude/f1/qualifiche.pkl'); fp=pd.read_pickle('/home/claude/f1/libere.pkl')
g['posn']=pd.to_numeric(g.pos,errors='coerce'); g=g[g.pos!='DNS']
g['dnf']=g.posn.isna()
g['ordine']=np.where(g.posn.notna(),g.posn,1000-g.giri.fillna(0))
g['griglia']=pd.to_numeric(g.griglia,errors='coerce')
q['qpos']=pd.to_numeric(q.qpos,errors='coerce')
g=g.merge(q[['anno','gp','pilota','qpos']],on=['anno','gp','pilota'],how='left')
g['era']=pd.cut(g.anno,[2009,2013,2021,2025,2026],labels=['2010-13','2014-21','2022-25','2026'])
R={}
R['dnf_per_era']=g.groupby('era',observed=True).dnf.mean().round(3).to_dict()
# A) compagni di squadra: chi parte davanti in qualifica finisce davanti in gara?
tm=[]
for (a,k,t),x in g.groupby(['anno','gp','team']):
    if len(x)!=2 or x.qpos.isna().any(): continue
    x=x.sort_values('qpos'); f,s=x.iloc[0],x.iloc[1]
    tm.append(dict(anno=a,gp=k,era=f.era,team=t,davanti_gara=f.ordine<s.ordine,dnf_f=f.dnf,dnf_s=s.dnf,diffq=s.qpos-f.qpos,pf=f.pilota,ps=s.pilota))
tm=pd.DataFrame(tm)
R['compagni_davanti_in_qualifica_vince_h2h']=tm.groupby('era',observed=True).davanti_gara.agg(['mean','size']).round(3).to_dict('index')
tm['gapcl']=pd.cut(tm.diffq,[0,1,3,6,25],labels=['1 posto','2-3','4-6','7+'])
R['compagni_per_distacco_q']=tm[tm.anno>=2022].groupby('gapcl',observed=True).davanti_gara.agg(['mean','size']).round(3).to_dict('index')
# B) qualsiasi coppia (team diversi), 2022-2026: P(davanti in gara | differenza di griglia)
pr=[]
for (a,k),x in g[g.anno>=2022].groupby(['anno','gp']):
    x=x.dropna(subset=['griglia']); x=x[x.griglia>0]
    for (_,i),(_,j) in itertools.combinations(x.iterrows(),2):
        if i.team==j.team: continue
        if i.griglia>j.griglia: i,j=j,i
        pr.append((a,int(j.griglia-i.griglia),i.ordine<j.ordine,int(i.griglia)))
pr=pd.DataFrame(pr,columns=['anno','dg','davanti','gi'])
pr['dgcl']=pd.cut(pr.dg,[0,1,2,3,5,8,25],labels=['1','2','3','4-5','6-8','9+'])
R['coppie_per_distacco_griglia_2022_26']=pr.groupby('dgcl',observed=True).davanti.agg(['mean','size']).round(3).to_dict('index')
# C) vittoria e podio per posizione di partenza
gg=g[g.anno>=2022]
R['vittoria_podio_per_griglia_2022_26']={int(p):{'vittoria':round(float((x.posn==1).mean()),3),'podio':round(float((x.posn<=3).mean()),3),'n':len(x)} for p,x in gg.groupby('griglia') if 1<=p<=10}
R['vittoria_podio_per_griglia_2026']={int(p):{'vittoria':round(float((x.posn==1).mean()),3),'podio':round(float((x.posn<=3).mean()),3),'n':len(x)} for p,x in g[g.anno==2026].groupby('griglia') if 1<=p<=8}
# D) forma stagionale: il record di qualifica fra compagni finora predice la prossima qualifica?
tm=tm.sort_values(['anno','gp']); out=[]
for (a,t),x in tm.groupby(['anno','team']):
    rec={}
    for r in x.itertuples():
        pair=tuple(sorted([r.pf,r.ps])); w=rec.get(pair,[0,0])
        a_lead=pair[0]==r.pf  # pair[0] e' davanti in qualifica oggi?
        n=w[0]+w[1]
        if n>=4:
            fav=pair[0] if w[0]>w[1] else (pair[1] if w[1]>w[0] else None)
            if fav: out.append(dict(anno=a,n=n,quota_record=max(w)/n,fav_davanti=(fav==r.pf)))
        if a_lead: w[0]+=1
        else: w[1]+=1
        rec[pair]=w
o=pd.DataFrame(out); o['cl']=pd.cut(o.quota_record,[0.5,0.6,0.7,0.8,0.9,1.01],labels=['50-60%','60-70%','70-80%','80-90%','90-100%'])
R['forma_qualifica_compagni']=o.groupby('cl',observed=True).fav_davanti.agg(['mean','size']).round(3).to_dict('index')
# E) libere 3 (o 2): chi e' davanti fra compagni in FP3 lo e' anche in qualifica?
fp['fpos']=pd.to_numeric(fp.fpos,errors='coerce')
f3=fp[fp.sessione=='3'].merge(q[['anno','gp','pilota','team','qpos']],on=['anno','gp','pilota'])
fo=[]
for (a,k,t),x in f3.groupby(['anno','gp','team']):
    if len(x)!=2 or x.fpos.isna().any() or x.qpos.isna().any(): continue
    x=x.sort_values('fpos'); fo.append(dict(anno=a,ok=x.iloc[0].qpos<x.iloc[1].qpos))
fo=pd.DataFrame(fo); R['FP3_predice_qualifica_compagni']={'2014-21':round(float(fo[fo.anno.between(2014,2021)].ok.mean()),3),'2022-26':round(float(fo[fo.anno>=2022].ok.mean()),3),'n_2022_26':int((fo.anno>=2022).sum())}
json.dump(R,open('/home/claude/f1/risultati.json','w'),indent=1,default=str)
print(json.dumps(R,indent=1,default=str))
tm.to_pickle('/home/claude/f1/compagni.pkl'); pr.to_pickle('/home/claude/f1/coppie.pkl')
