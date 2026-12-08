import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from nomi import nome
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
t=pd.read_csv('/home/claude/mercati/out_cens/classifica_mercati.csv')
r=t[t.in_classifica].sort_values('clv').copy()
r['n']=[nome(a,b) for a,b in zip(r.tipo,r.periodo)]
def fam(x):
    if 'corner' in x: return 'Angoli'
    if 'booking' in x: return 'Cartellini'
    return 'Gol e risultato'
col={'Gol e risultato':'#1F3A5F','Angoli':'#D98E04','Cartellini':'#B03A2E'}
fig,ax=plt.subplots(figsize=(8.2,8.6))
y=np.arange(len(r))
ax.barh(y,r.clv*100,color=[col[fam(x)] for x in r.tipo],height=0.7)
ax.errorbar(r.clv*100,y,xerr=[(r.clv-r.clv_lo)*100,(r.clv_hi-r.clv)*100],fmt='none',ecolor='#555',lw=0.7)
ax.set_yticks(y); ax.set_yticklabels(r.n,fontsize=7.8); ax.axvline(0,color='k',lw=0.8)
ax.set_xlabel('Guadagno atteso per 100 euro giocati (%) - miglior quota fra 7 tuoi siti, 3 ore prima')
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=v,label=k) for k,v in col.items()],loc='upper left',fontsize=8,frameon=False); ax.set_xlim(-10.5,1)
ax.grid(axis='x',alpha=.3); plt.tight_layout(); plt.savefig('fig_classifica.png',dpi=170)

b=pd.read_pickle('/home/claude/mercati/out_cens/best.pkl')
soglie=[0,0.005,0.01,0.015,0.02,0.03]; rows=[]
for s in soglie:
    g=b[b.val3>s]; rows.append((s,len(g),g.clv.mean(),(g.clv>0).mean()))
s=pd.DataFrame(rows,columns=['soglia','n','clv','pct'])
s.to_csv('soglie.csv',index=False)
fig,ax=plt.subplots(figsize=(8,3.2))
x=['tutte']+[f'>{v*100:.1f}%'.replace('.',',') for v in soglie]
vals=[b.clv.mean()]+list(s.clv); ns=[len(b)]+list(s.n)
ax.bar(range(len(x)),np.array(vals)*100,color=['#B03A2E']+['#1F3A5F']*len(soglie))
for i,(v,n) in enumerate(zip(vals,ns)): ax.text(i,v*100+(0.25 if v>0 else -0.7),f'{v*100:+.1f}%\n{n} casi'.replace('.',','),ha='center',fontsize=7.5)
ax.set_xticks(range(len(x))); ax.set_xticklabels(x); ax.axhline(0,color='k',lw=.8)
ax.set_xlabel('Quanto la quota del tuo sito supera il prezzo giusto di Pinnacle, 3 ore prima'); ax.set_ylabel('CLV medio (%)')
ax.set_ylim(-8,6); ax.grid(axis='y',alpha=.3); plt.tight_layout(); plt.savefig('fig_soglie.png',dpi=170)

m=pd.read_csv('/home/claude/angoli/out/angoli_mercato_vs_modello.csv')
fig,ax=plt.subplots(1,2,figsize=(8.2,3.3))
ax[0].scatter(m.mu_mercato,m.mu_modello,s=10,alpha=.6,color='#1F3A5F'); lim=[8,11.5]; ax[0].plot(lim,lim,'k--',lw=.7)
ax[0].set_xlabel('Angoli attesi secondo le quote (Pinnacle)'); ax[0].set_ylabel('Angoli attesi secondo il modello'); ax[0].set_xlim(lim); ax[0].set_ylim(lim)
ax[1].hist(m.tot,bins=np.arange(0,22)-.5,color='#D98E04',alpha=.85); ax[1].axvline(m.mu_mercato.mean(),color='#1F3A5F',lw=1.5,label='media prevista dalle quote')
ax[1].axvline(m.tot.mean(),color='k',ls='--',lw=1.2,label='media reale'); ax[1].legend(fontsize=7,frameon=False); ax[1].set_xlabel('Angoli reali per partita'); ax[1].set_ylabel('Partite')
plt.tight_layout(); plt.savefig('fig_angoli.png',dpi=170)
print(s)
