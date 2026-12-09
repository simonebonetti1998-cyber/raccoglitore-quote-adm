import pandas as pd,numpy as np,pickle,json,itertools
O=pickle.load(open('prob_v2.pkl','rb')); Q=pd.read_csv('quote_v2.csv')
NOMI={'VER':'Verstappen','HAD':'Hadjar','RUS':'Russell','ANT':'Antonelli','LEC':'Leclerc','HAM':'Hamilton','NOR':'Norris','PIA':'Piastri','ALO':'Alonso','STR':'Stroll','GAS':'Gasly','COL':'Colapinto','ALB':'Albon','SAI':'Sainz','OCO':'Ocon','BEA':'Bearman','HUL':'Hulkenberg','BOR':'Bortoleto','LAW':'Lawson','LIN':'Lindblad','PER':'Perez','BOT':'Bottas','TSU':'Tsunoda','DOO':'Doohan'}
IT={'Australian':'Australia','Chinese':'Cina','Japanese':'Giappone','Miami':'Miami','Canadian':'Canada','Monaco':'Monaco','Barcelona':'Barcellona','Austrian':'Austria','British':'Gran Bretagna','Belgian':'Belgio','Hungarian':'Ungheria','Dutch':'Olanda','Italian':'Italia (Monza)','Spanish':'Spagna (Madrid)','Azerbaijan':'Azerbaigian','Bahrain':'Bahrain','Singapore':'Singapore','United States':'Stati Uniti','Mexico City':'Messico','São Paulo':'Brasile','Las Vegas':'Las Vegas','Qatar':'Qatar','Abu Dhabi':'Abu Dhabi'}
def it(gp): return IT.get(gp.replace(' Grand Prix',''),gp)
def nm(d): return NOMI.get(d,d)
MERC={'pole':'Pole position','team_pole':'Scuderia in pole','vince':'Vincente gara','podio':'Podio','top5':'Primi 5','top10':'Primi 10','h2h':'Testa a testa','team_most':'Scuderia con piu punti'}
STAKE={1:0.5,2:1.0,3:1.5,4:2.0,5:2.5}
def rk(s,asc=True): return s.rank(ascending=asc,method='min')
cands=[]
for gp,v in O.items():
    P=v['piloti'].copy().reset_index(drop=True); idx={d:i for i,d in enumerate(P.drv)}
    P['r_passo']=rk(P.passo_rel.fillna(P.passo_rel.max() if P.passo_rel.notna().any() else 0)); P['r_teor']=rk(P.teor_rel.fillna(1)); P['r_best']=rk(P.best_rel.fillna(1))
    P['r_deg']=rk(P.deg_rel.fillna(P.deg_rel.median() if P.deg_rel.notna().any() else 0))
    sprint=bool(v['info']['sprint'])
    q=Q[Q.gp==gp]
    for _,r in q.iterrows():
        t=r.tipo; k=r.chiave; p=None; acc=None; drv_used=[]
        if t in ('pole','vince','podio','top5','top10'):
            if k not in idx: continue
            x=P.loc[idx[k]]; drv_used=[k]
            p={'pole':x.q_pole,'vince':x.r_1,'podio':x.r_3,'top5':x.r_5,'top10':x.r_10}[t]
            kk={'pole':1,'vince':1,'podio':3,'top5':5,'top10':10}[t]
            if t=='pole': acc=(x.r_best<=1) and (x.r_teor<=2)
            else: acc=(x.qpos<=kk) and (x.r_passo<=kk+ (1 if kk>1 else 0))
        elif t=='h2h':
            A,B=k.split('>')
            if A not in idx or B not in idx: continue
            i,j=idx[A],idx[B]; p=float((v['pr'][:,i]<v['pr'][:,j]).mean()); drv_used=[A,B]
            a,b=P.loc[i],P.loc[j]; acc=(a.qpos<b.qpos) and (a.r_passo<b.r_passo)
        elif t in ('team_pole','team_most'):
            dct=v['team_pole'] if t=='team_pole' else v['team_most']
            if k not in dct: continue
            p=dct[k]; x=P[P.team==k]
            if t=='team_pole': acc=(x.r_best.min()==1) and (x.r_teor.min()==1)
            else: acc=(x.qpos.min()==P.qpos.min()) and (x.r_passo.min()==1)
        else: continue
        if p is None or p<=0: continue
        st={True:0,False:0}
        base=4 if p>=0.85 else 3 if p>=0.70 else 2 if p>=0.55 else 1
        s=base+(1 if acc else 0)-(1 if sprint else 0)-(1 if t in ('pole','team_pole','podio','vince') else 0)
        if t not in ('h2h','team_pole','team_most'):
            pass
        s=int(np.clip(s,1,5))
        cands.append(dict(gp=gp,tipo=t,chiave=k,p=float(p),quota=float(r.quota),esito=int(r.esito),fonte=r.fonte,stelle=s,accordo=bool(acc),sprint=sprint,piloti='|'.join(drv_used),momento='dopo le libere' if t in ('pole','team_pole') else 'dopo le qualifiche'))
C=pd.DataFrame(cands)
C['q_min']=np.maximum(1.50,1/C.p)
# ---------- motivo in parole
def motivo(r):
    v=O[r.gp]; P=v['piloti'].reset_index(drop=True); n=len(P)
    def info(d):
        x=P[P.drv==d].iloc[0]
        pas=P.passo_rel.rank(method='min')[x.name] if pd.notna(x.passo_rel) else None
        teo=P.teor_rel.rank(method='min')[x.name]
        parts=[]
        if pd.notna(teo): parts.append(f"giro teorico {int(teo)}o")
        if pas is not None and pd.notna(pas): parts.append(f"passo gara {int(pas)}o nelle libere")
        if r.tipo not in ('pole','team_pole') and pd.notna(x.qpos): parts.append(f"parte {int(x.qpos)}o")
        if pd.notna(x.deg_rel) and P.deg_rel.notna().sum()>5 and P.deg_rel.rank()[x.name]<=5: parts.append("consuma poco le gomme")
        if pd.notna(x.forma) and x.forma<=4: parts.append(f"in forma (media {x.forma:.1f} nelle ultime gare)")
        return f"{nm(d)}: "+', '.join(parts)
    t=r.tipo; pp=f"{r.p*100:.0f}%"
    if t=='h2h':
        A,B=r.chiave.split('>'); s=f"{info(A)}; {info(B)}. Nelle 10.000 gare simulate {nm(A)} chiude davanti il {pp} delle volte."
    elif t in ('team_pole','team_most'):
        x=P[P.team==r.chiave]; s=f"{r.chiave}: "+'; '.join(info(d) for d in x.drv)+f". Probabilita' dal nostro studio: {pp}."
    else:
        s=info(r.chiave)+f". {MERC[t]} nel {pp} delle simulazioni."
    if r.sprint: s+=" Weekend sprint: una sola sessione di libere, dati piu' scarsi."
    return s
# ---------- scelta per weekend
cap=100.0; giocate=[]; scartate=[]; multiple=[]; diario=[]
ordine=sorted(O,key=lambda g:O[g]['info']['round'])
for gp in ordine:
    c=C[C.gp==gp].copy()
    prob=c[(c.p>=0.50)&(c.stelle>=2)]
    ok=prob[prob.quota>=prob.q_min].copy()
    sc=prob[prob.quota<prob.q_min]
    # niente doppioni: per pilota una sola giocata "piazzamento" (la piu' probabile che paga abbastanza)
    ok['k_pil']=np.where(ok.tipo.isin(['vince','podio','top5','top10','pole']),ok.chiave+ok.tipo.isin(['pole']).map({True:'_q',False:'_r'}),ok.tipo+ok.chiave)
    ok=ok.sort_values(['stelle','p'],ascending=False).drop_duplicates('k_pil')
    h=ok[ok.tipo=='h2h']; ok=pd.concat([ok[ok.tipo!='h2h'],h.head(3)])
    sel=ok.sort_values(['stelle','p'],ascending=False).head(6)
    if len(sel)<3:
        # pochi segnali forti: completo con previsioni 'probabili' meno sicure (1 stella, puntata minima)
        ex=c[(c.p>=0.45)&(c.quota>=np.maximum(1.5,1/c.p))&~c.index.isin(sel.index)].copy()
        usati=set(sum([x.split('|') for x in sel.piloti],[]))
        if len(ex): ex=ex[~ex.piloti.map(lambda s: bool(set(s.split('|'))&usati))].sort_values('p',ascending=False)
        if len(ex):
            ex=ex.drop_duplicates('piloti').head(3-len(sel)); ex['stelle']=1
            sel=pd.concat([sel,ex])
    # gare usate per le note
    for _,r in sel.iterrows():
        st=STAKE[r.stelle]; vin=st*r.quota if r.esito else 0
        giocate.append(dict(**r.to_dict(),tipo_g='singola',puntata=st,vincita=vin,saldo=vin-st,motivo=motivo(r)))
    for _,r in sc.iterrows(): scartate.append(r.to_dict())
    # basi per la doppia
    basi=c[~c.tipo.isin(['pole','team_pole'])&(c.p>=0.75)&(c.quota>=1.25)&(c.quota<1.50)&(c.quota>=1/c.p)&(c.stelle>=3)].sort_values('p',ascending=False)
    basi=basi.drop_duplicates('piloti')
    dop=None
    for (i1,a),(i2,b) in itertools.combinations(basi.iterrows(),2):
        if set(a.piloti.split('|'))&set(b.piloti.split('|')): continue
        qq=a.quota*b.quota
        if qq>=1.6 and qq>=1/(a.p*b.p): dop=(a,b); break
    if dop is not None:
        a,b=dop; st=STAKE[min(a.stelle,b.stelle)]; win=int(a.esito and b.esito)
        multiple.append(dict(gp=gp,tipo_g='doppia',gambe=[(a.tipo,a.chiave,a.quota,a.esito,a.p) for a in dop],quota=a.quota*b.quota,p=a.p*b.p,puntata=st,esito=win,vincita=st*a.quota*b.quota*win,saldo=st*a.quota*b.quota*win-st))
    # multipla 5-10
    L=c[~c.tipo.isin(['pole','team_pole'])&(c.stelle>=3)&(c.quota>=1/c.p)&(c.quota>=1.20)].sort_values('p',ascending=False).drop_duplicates('piloti').head(12)
    best=None
    for nn in (2,3,4,5):
        for comb in itertools.combinations(L.itertuples(),nn):
            pil=[x.piloti for x in comb]; flat=sum([s.split('|') for s in pil],[])
            if len(flat)!=len(set(flat)): continue
            qq=np.prod([x.quota for x in comb])
            if 5<=qq<=10:
                pp=np.prod([x.p for x in comb])
                if best is None or pp>best[0]: best=(pp,comb,qq)
    if best:
        pp,comb,qq=best; win=int(all(x.esito for x in comb))
        multiple.append(dict(gp=gp,tipo_g='multipla',gambe=[(x.tipo,x.chiave,x.quota,x.esito,x.p) for x in comb],quota=qq,p=pp,puntata=0.5,esito=win,vincita=0.5*qq*win,saldo=0.5*qq*win-0.5))
G=pd.DataFrame(giocate); S=pd.DataFrame(scartate); M=pd.DataFrame(multiple)
G['round']=G.gp.map(lambda g:O[g]['info']['round']); 
if len(M): M['round']=M.gp.map(lambda g:O[g]['info']['round'])
G.to_csv('giocate_v2.csv',index=False); S.to_csv('scartate_v2.csv',index=False); M.to_pickle('multiple_v2.pkl'); C.to_csv('candidati_v2.csv',index=False)
# ---------- riepilogo
w=[]
for gp in ordine:
    g=G[G.gp==gp]; m=M[M.gp==gp] if len(M) else M
    w.append(dict(gp=it(gp),round=O[gp]['info']['round'],n=len(g)+len(m),giocato=g.puntata.sum()+(m.puntata.sum() if len(m) else 0),
                  vinto=g.vincita.sum()+(m.vincita.sum() if len(m) else 0)))
W=pd.DataFrame(w); W['saldo']=W.vinto-W.giocato; W['capitale']=100+W.saldo.cumsum(); W.to_csv('weekend_v2.csv',index=False)
R={'singole':{'n':len(G),'vinte':int(G.esito.sum()),'giocato':G.puntata.sum(),'vinto':G.vincita.sum(),'quota_media':G.quota.mean()},
   'per_mercato':G.groupby('tipo').apply(lambda x:{'n':len(x),'vinte':int(x.esito.sum()),'giocato':x.puntata.sum(),'saldo':x.saldo.sum()},include_groups=False).to_dict(),
   'per_stelle':G.groupby('stelle').apply(lambda x:{'n':len(x),'azzeccate':float(x.esito.mean()),'prob_media':float(x.p.mean()),'saldo':x.saldo.sum()},include_groups=False).to_dict(),
   'multiple':M.groupby('tipo_g').apply(lambda x:{'n':len(x),'vinte':int(x.esito.sum()),'giocato':x.puntata.sum(),'saldo':x.saldo.sum(),'quota_media':x.quota.mean()},include_groups=False).to_dict() if len(M) else {},
   'scartate_quota_bassa':{'n':len(S),'azzeccate':float(S.esito.mean()) if len(S) else None,'prob_media':float(S.p.mean()) if len(S) else None,'quota_media':float(S.quota.mean()) if len(S) else None,
        'saldo_se_giocate_1euro':float((S.esito*S.quota-1).sum()) if len(S) else None},
   'totale':{'giocato':W.giocato.sum(),'vinto':W.vinto.sum(),'saldo':W.saldo.sum(),'capitale_finale':float(W.capitale.iloc[-1]),'min_capitale':float(W.capitale.min())},
   'tutti_i_candidati_probabili':{'n':int(((C.p>=.5)&(C.stelle>=2)).sum())}}
# per tutte le previsioni: come si avverano per stelle (giocate o no)
Cp=C[C.p>=0.5]; R['previsioni_per_stelle']=Cp.groupby('stelle').apply(lambda x:{'n':len(x),'avverate':float(x.esito.mean()),'prob_media':float(x.p.mean())},include_groups=False).to_dict()
json.dump(R,open('riepilogo_v2.json','w'),indent=1,default=float)
print(W.to_string()); print(json.dumps(R,indent=1,default=float))
