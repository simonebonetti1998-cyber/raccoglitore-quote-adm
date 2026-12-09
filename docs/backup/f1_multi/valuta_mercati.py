# Per ogni mercato: probabilita' del modello e dei metodi "ingenui", esito, stelle
import pandas as pd,numpy as np,pickle,itertools,json
import sys
SUF=sys.argv[1] if len(sys.argv)>1 else ''
S=pickle.load(open(f'sim_multi{SUF}.pkl','rb'))
UNPOSTO={'vince','podio','pole','scuderia_vincente','scuderia_pole','poleman_vince','giro_veloce','top2','q_top3'}
rows=[]
def rk(s): return s.rank(method='min')
for (Y,gp),o in S.items():
    g=o['piloti']; n=len(g); drv=list(g.drv); team=g.squadra.values
    sprint=bool(g.sprint.iloc[0]); ns=g.n_sessioni.max()
    r_passo=rk(g.passo_rel.fillna(9)); r_best=rk(g.best_rel.fillna(9)); r_teor=rk(g.teor_rel.fillna(9))
    qpos=g.qpos.fillna(99).values; rank=g['rank'].values; ok_cl=g.classificato.values
    forma_ord=rk(g.forma.fillna(15)).values
    P={}
    for nome,(pr,rit,pq) in o['sim'].items(): P[nome]=(pr,rit,pq)
    def add(merc,sel,fase,p,y,acc,pil):
        rows.append(dict(anno=Y,gp=gp,mercato=merc,selezione=sel,fase=fase,p=p['modello'],p_libere=p.get('libere',np.nan),p_forma=p['solo_forma'],p_griglia=p.get('solo_griglia',np.nan),y=int(y),accordo=bool(acc),sprint=sprint,piloti=pil))
    # --- piloti, gara
    for i,d in enumerate(drv):
        for k,m in [(1,'vince'),(2,'top2'),(3,'podio'),(6,'top6'),(10,'top10')]:
            add(m,d,'gara',{nm:float((P[nm][0][:,i]<=k).mean()) for nm in P},rank[i]<=k,(qpos[i]<=k) and (r_passo[i]<=k+(1 if k>1 else 0)),d)
        add('classificato',d,'gara',{nm:float(1-P[nm][1][:,i].mean()) for nm in P},ok_cl[i],qpos[i]<=12,d)
        for k,m in [(1,'pole'),(3,'q_top3'),(6,'q_top6'),(10,'q3'),(15,'q2')]:
            if qpos[i]>30: continue
            add(m,d,'qualifica',{nm:float((P[nm][2][:,i]<=k).mean()) for nm in P},qpos[i]<=k,(r_best[i]<=k) and (r_teor[i]<=k+(1 if k>1 else 0)),d)
    # giro veloce
    gv=g.giro_veloce.iloc[0]
    if gv in drv:
        for i,d in enumerate(drv): add('giro_veloce',d,'gara',{nm:float(o[f'gv_{nm}'][i]) for nm in P},d==gv,(qpos[i]<=3) and (r_passo[i]<=2),d)
    # poleman vince
    if (qpos==1).any():
        i=int(np.argmax(qpos==1)); add('poleman_vince',drv[i],'gara',{nm:float((P[nm][0][:,i]==1).mean()) for nm in P},rank[i]==1,r_passo[i]<=1,drv[i])
    # testa a testa: compagni + coppie equilibrate per forma (come le offrono i siti)
    for i,j in itertools.combinations(range(n),2):
        comp=team[i]==team[j]; equi=abs(forma_ord[i]-forma_ord[j])<=2
        if not (comp or equi): continue
        for (a,b) in ((i,j),(j,i)):
            pa={nm:float((P[nm][0][:,a]<P[nm][0][:,b]).mean()) for nm in P}
            add('h2h_compagni' if comp else 'h2h_gara',f'{drv[a]}>{drv[b]}','gara',pa,rank[a]<rank[b],(qpos[a]<qpos[b]) and (r_passo[a]<r_passo[b]),f'{drv[a]}|{drv[b]}')
            if comp and qpos[a]<30 and qpos[b]<30:
                pq={nm:float((P[nm][2][:,a]<P[nm][2][:,b]).mean()) for nm in P}
                add('h2h_quali_compagni',f'{drv[a]}>{drv[b]}','qualifica',pq,qpos[a]<qpos[b],(r_best[a]<r_best[b]) and (r_teor[a]<r_teor[b]),f'{drv[a]}|{drv[b]}')
    # scuderie
    ut=sorted(set(team)); PT=np.array([25,18,15,12,10,8,6,4,2,1]+[0]*20)
    pts_real={t:g.punti[team==t].sum() for t in ut}
    wteam=team[int(np.argmin(rank))]; pteam=team[int(np.argmin(qpos))] if (qpos<99).any() else None
    tforma=pd.Series({t:g.forma[team==t].mean() for t in ut}).rank(method='first')
    simpts={nm:np.stack([PT[P[nm][0][:,team==t]-1].sum(1) for t in ut],1) for nm in P}
    for a_,t in enumerate(ut):
        idx=np.where(team==t)[0]
        add('scuderia_vincente',t,'gara',{nm:float((team[np.argmin(P[nm][0],1)]==t).mean()) for nm in P},wteam==t,(qpos[idx].min()==qpos.min()) and (r_passo[idx].min()==1),'|'.join(g.drv[idx]))
        if pteam is not None: add('scuderia_pole',t,'qualifica',{nm:float((team[np.argmin(P[nm][2],1)]==t).mean()) for nm in P},pteam==t,(r_best[idx].min()==1) and (r_teor[idx].min()==1),'|'.join(g.drv[idx]))
        if len(idx)==2:
            add('doppio_punti',t,'gara',{nm:float(((P[nm][0][:,idx]<=10).all(1)).mean()) for nm in P},(rank[idx]<=10).all(),(qpos[idx]<=10).all() and (r_passo[idx]<=10).all(),'|'.join(g.drv[idx]))
        for b_,u in enumerate(ut):
            if u<=t or abs(tforma[t]-tforma[u])>1: continue
            if pts_real[t]==pts_real[u]: continue
            jdx=np.where(team==u)[0]
            for (x,z,xi,zi) in ((t,u,a_,b_),(u,t,b_,a_)):
                px={nm:float((simpts[nm][:,xi]>simpts[nm][:,zi]).mean()+0.5*(simpts[nm][:,xi]==simpts[nm][:,zi]).mean()) for nm in P}
                ix=np.where(team==x)[0]; iz=np.where(team==z)[0]
                add('h2h_scuderie',f'{x}>{z}','gara',px,pts_real[x]>pts_real[z],(qpos[ix].min()<qpos[iz].min()) and (r_passo[ix].min()<r_passo[iz].min()),'|'.join(list(g.drv[ix])+list(g.drv[iz])))
M=pd.DataFrame(rows)
def stelle(r):
    p=r.p; b=4 if p>=0.85 else 3 if p>=0.70 else 2 if p>=0.55 else 1
    return int(np.clip(b+(1 if r.accordo else 0)-(1 if r.sprint else 0)-(1 if r.mercato in UNPOSTO else 0),1,5))
M['stelle']=M.apply(stelle,axis=1)
M.to_pickle(f'previsioni_mercati{SUF}.pkl')
# ---- riepilogo per mercato
out=[]
for m,x in M.groupby('mercato'):
    bs=((x.p-x.y)**2).mean(); bf=((x.p_forma-x.y)**2).mean(); bg=((x.p_griglia-x.y)**2).mean(); bc=((x.y.mean()-x.y)**2).mean()
    sk=x[(x.p>=0.5)&(x.stelle>=3)]
    per_anno={int(a):round(float(1-((z.p-z.y)**2).mean()/((z.p_forma-z.y)**2).mean()),3) for a,z in x.groupby('anno')}
    hit_anno={int(a):(round(float(z.y.mean()),3),len(z)) for a,z in sk.groupby('anno')}
    bl=((x.p_libere-x.y)**2).mean()
    out.append(dict(mercato=m,fase=x.fase.iloc[0],n=len(x),skill_libere_vs_forma=round(1-bl/bf,3),skill_vs_forma=round(1-bs/bf,3),skill_vs_griglia=round(1-bs/bg,3) if bg==bg else None,skill_vs_costante=round(1-bs/bc,3),
        skill_per_anno=per_anno,pick3=len(sk),pick3_per_gp=round(len(sk)/x.groupby(['anno','gp']).ngroups,2),
        pick3_giuste=round(float(sk.y.mean()),3) if len(sk) else None,pick3_prob=round(float(sk.p.mean()),3) if len(sk) else None,
        quota_min_mediana=round(float((1/sk.p).median()),2) if len(sk) else None,giuste_per_anno=hit_anno))
O=pd.DataFrame(out).sort_values('skill_vs_forma',ascending=False); O.to_pickle(f'riepilogo_mercati{SUF}.pkl')
pd.set_option('display.width',250); print(O.drop(columns=['skill_per_anno','giuste_per_anno']).to_string())
# stelle per anno (tutte le previsioni probabili)
st=M[M.p>=0.5].groupby(['anno','stelle']).agg(n=('y','size'),avverate=('y','mean'),prob=('p','mean')).round(3)
print(st.unstack(0).to_string()); st.to_pickle(f'stelle_per_anno{SUF}.pkl')
