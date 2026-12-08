import pandas as pd,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
B=[]
for T in ['NBA','Euroleague','Serie_A','Serie_A2']:
  b=pd.read_pickle(f'/home/claude/mercati/out_basket_{T}/best.pkl'); B.append(b)
bk=pd.concat(B); fc=pd.read_pickle('/home/claude/mercati/out_cens/best.pkl')
th=[0,0.005,0.01,0.015,0.02]; lab=['>0%','>0,5%','>1%','>1,5%','>2%']
fig,ax=plt.subplots(figsize=(8,3.2)); x=np.arange(len(th)); w=0.38
for i,(d,n,c) in enumerate([(fc,'Calcio Serie A (gen-dic)','#1F3A5F'),(bk,'Basket (set-dic, dati nuovi)','#D98E04')]):
  v=[d[d.val3>t].clv.mean()*100 for t in th]; ns=[(d.val3>t).sum() for t in th]
  ax.bar(x+(i-.5)*w,v,w,color=c,label=n)
  for xi,vi,ni in zip(x,v,ns): ax.text(xi+(i-.5)*w,vi+0.1,f'{vi:+.1f}%\n{ni}'.replace('.',','),ha='center',fontsize=7)
ax.set_xticks(x); ax.set_xticklabels(lab); ax.axhline(0,color='k',lw=.8); ax.set_ylim(0,3.3)
ax.set_xlabel('Soglia: quota del tuo sito sopra il prezzo giusto di Pinnacle, 3 ore prima'); ax.set_ylabel('CLV medio (%)')
ax.legend(frameon=False,fontsize=8,loc='upper left'); ax.grid(axis='y',alpha=.3); plt.tight_layout(); plt.savefig('fig_basket.png',dpi=170)
