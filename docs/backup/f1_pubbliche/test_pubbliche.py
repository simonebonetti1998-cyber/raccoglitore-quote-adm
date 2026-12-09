import pandas as pd,numpy as np,pickle,glob,re,yaml,unicodedata,json,sys
S=pickle.load(open('sim_multi_tutti.pkl','rb'))
def n(s): return unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower().replace(' jr.','').replace(' jr','').strip()
CN={}
for f in glob.glob('/tmp/f1db/src/data/drivers/*.yml'):
    d=yaml.safe_load(open(f)); a=d.get('abbreviation')
    for k in (d['lastName'],d['firstName']+' '+d['lastName'],d['name']): CN.setdefault(n(k),set()).add(a)
def sigla(nome,drv):
    s=n(re.sub(r'\(.*?\)','',nome)).replace('raikonen','raikkonen').replace('danil ','daniil ').replace('guanyu zhou','zhou guanyu')
    for k in [s,s.split(' ')[-1],s.split(' ')[0]]:
        c=CN.get(k,set())&set(drv)
        if len(c)==1: return c.pop()
    for d in drv:
        if any(n(x)==s.split(' ')[-1] for x in []): pass
    return None
def dec(a):
    a=str(a).strip()
    if not re.match(r'^[+-]\d+$',a): return np.nan
    v=int(a); return 1+v/100 if v>0 else 1+100/abs(v)
rows=[]
for f in sorted(glob.glob('quote_pub/*.txt')):
    anno,gp=f.split('/')[-1][:-4].split('_',1); anno=int(anno)
    L=open(f).read().strip().split('\n'); data=L[0].split(';')[0].replace('DATA=','')
    cols=L[0].split('COLONNE=')[1].split(';')[1:]
    if (anno,gp) not in S: print('manca sim',anno,gp); continue
    drv=list(S[(anno,gp)]['piloti'].drv)
    for l in L[1:]:
        p=l.split(';'); d=sigla(p[0],drv)
        if d is None: print('nome?',anno,gp,p[0]); continue
        for c,v in zip(cols,p[1:]):
            q=dec(v)
            if q==q: rows.append(dict(anno=anno,gp=gp,drv=d,mercato=c.lower(),quota=q,data=data,fase='dopo' if 'dopo' in data else 'prima'))
Q=pd.DataFrame(rows)
K={'win':1,'top2':2,'top3':3,'top4':4,'top6':6,'top10':10}
Q['k']=Q.mercato.map(K)
# margine: somma delle probabilita' implicite / posti (solo tabelle complete: 20 piloti)
mg=Q.groupby(['anno','gp','mercato']).agg(s=('quota',lambda x:(1/x).sum()),n=('quota','size'),k=('k','first')).reset_index()
mg=mg[mg.n>=19]; mg['margine']=mg.s/mg.k-1
print('MARGINE medio per mercato:',mg.groupby('mercato').margine.median().round(3).to_dict())
out=[]
for (a,g),x in Q.groupby(['anno','gp']):
    o=S[(a,g)]; P=o['piloti']; drv=list(P.drv); rank=P['rank'].values
    for _,r in x.iterrows():
        if r.mercato=='win': continue
        i=drv.index(r.drv); y=int(rank[i]<=r.k)
        rec=dict(anno=a,gp=g,drv=r.drv,mercato=r.mercato,quota=r.quota,y=y,fase=r.fase)
        for nm in ('solo_forma','libere','modello'): rec['p_'+nm]=float((o['sim'][nm][0][:,i]<=r.k).mean())
        out.append(rec)
X=pd.DataFrame(out); XD=X[X.fase=='dopo']; X=X[X.fase=='prima']; XD.to_csv('test_pubbliche_dopo.csv',index=False); X.to_csv('test_pubbliche_dati.csv',index=False)
def gioca(X,col):
    p=X[col]; ok=(p>=0.55)&(X.quota>=np.maximum(1.5,1/p))
    Z=X[ok].copy(); Z['puntata']=np.select([Z[col]>=0.85,Z[col]>=0.70],[4.0,3.0],2.0)*50  # capitale 5.000: 2/3/4%
    Z['saldo']=Z.puntata*(Z.quota*Z.y-1)
    return Z
R={}
for col,nome in [('p_solo_forma','prima delle libere, modello senza libere (onesto)'),('p_libere','tetto: modello dopo le libere con quote di inizio settimana')]:
    Z=gioca(X,col); A=Z.groupby('anno').agg(giocate=('y','size'),vinte=('y','sum'),puntato=('puntata','sum'),saldo=('saldo','sum'))
    A['resa']=A.saldo/A.puntato; R[nome]=A; print('\n==',nome); print(A.round(3).to_string()); print('per mercato',Z.groupby('mercato').agg(n=('y','size'),v=('y','mean'),s=('saldo','sum')).round(2).to_dict())
    rng=np.random.default_rng(0); W=Z.groupby(['anno','gp']).saldo.sum().values
    print('totale',round(Z.saldo.sum()),'forchetta',np.percentile([W[rng.integers(0,len(W),len(W))].sum() for _ in range(4000)],[2.5,97.5]).round())

print('\n== 2025 DOPO LE QUALIFICHE (modello completo, quote vere al nostro momento)')
Z=gioca(XD,'p_modello'); print(Z[['gp','drv','mercato','quota','p_modello','y','puntata','saldo']].round(2).to_string()); print('totale',round(Z.saldo.sum()))
for c in ('p_modello','p_libere'):
    print(c,'brier',round(((XD[c]-XD.y)**2).mean(),3),'mercato',round(((1/XD.quota-XD.y)**2).mean(),3))
