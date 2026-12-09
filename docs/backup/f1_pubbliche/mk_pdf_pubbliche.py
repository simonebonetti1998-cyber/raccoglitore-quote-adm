import pandas as pd,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4;from reportlab.platypus import *;from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle;from reportlab.lib import colors;from reportlab.lib.units import cm
X=pd.read_csv('test_pubbliche_dati.csv');XD=pd.read_csv('test_pubbliche_dopo.csv')
def gioca(X,col):
    p=X[col];ok=(p>=0.55)&(X.quota>=np.maximum(1.5,1/p));Z=X[ok].copy()
    Z['puntata']=np.select([Z[col]>=0.85,Z[col]>=0.70],[4.0,3.0],2.0)*50;Z['saldo']=Z.puntata*(Z.quota*Z.y-1);return Z
def forch(Z):
    W=Z.groupby(['anno','gp']).saldo.sum().values;r=np.random.default_rng(0)
    return np.percentile([W[r.integers(0,len(W),len(W))].sum() for _ in range(4000)],[2.5,97.5])
A=gioca(X,'p_solo_forma');B=gioca(X,'p_libere');C=gioca(XD,'p_modello')
sc=[('Prima delle libere\n2020-22 (onesto)',A),('Tetto: dopo libere\n2020-22',B),('Dopo qualifiche\n2025',C)]
BL='#1f4e79';RE='#c0392b';GR='#27ae60';GY='#95a5a6'
# grafico 1 saldi
f,ax=plt.subplots(figsize=(8,3.6))
for i,(n,Z) in enumerate(sc):
    s=Z.saldo.sum();lo,hi=forch(Z);ax.bar(i,s,color=GR if s>0 else RE,width=.55);ax.errorbar(i,s,yerr=[[s-lo],[hi-s]],color='k',capsize=8)
    ax.text(i,s+(60 if s>0 else -160),f'{s:+.0f} €',ha='center',fontsize=11,weight='bold')
ax.axhline(0,color='k',lw=.8);ax.set_xticks(range(3));ax.set_xticklabels([n for n,_ in sc]);ax.set_ylabel('€ (capitale 5.000)');ax.set_title('Saldo finale e forchetta (95%)');ax.spines[['top','right']].set_visible(False);plt.tight_layout();plt.savefig('pp1.png',dpi=150);plt.close()
# grafico 2 margine
mg={'Top 10':10.2,'Top 6':16.9,'Top 3':18.3,'Vincente':21.7}
f,ax=plt.subplots(figsize=(8,2.8));ax.barh(list(mg),list(mg.values()),color=[GY,RE,RE,RE]);[ax.text(v+.3,i,f'{v:.0f}%',va='center') for i,v in enumerate(mg.values())]
ax.set_xlabel('Margine del bookmaker (%) — quanto si tiene in media');ax.set_title('Il "pizzo" dei bookmaker USA per mercato (24 GP con tabella completa)');ax.spines[['top','right']].set_visible(False);plt.tight_layout();plt.savefig('pp2.png',dpi=150);plt.close()
# grafico 3 per mercato
f,axs=plt.subplots(1,2,figsize=(8,3.2))
for ax,(n,Z) in zip(axs,sc[:2]):
    g=Z.groupby('mercato').agg(n=('y','size'),v=('y','mean'),s=('saldo','sum')).reindex(['top3','top6','top10']).dropna()
    ax.bar(g.index,g.s,color=[GR if v>0 else RE for v in g.s]);[ax.text(i,s,f'{int(r.n)} giocate\n{r.v:.0%} prese',ha='center',va='bottom' if s>0 else 'top',fontsize=8) for i,(s,r) in enumerate(zip(g.s,g.itertuples()))]
    ax.axhline(0,color='k',lw=.8);ax.set_title(n.replace('\n',' '),fontsize=9);ax.spines[['top','right']].set_visible(False)
axs[0].set_ylabel('€');plt.suptitle('Dove si perde: per mercato (2020-22)');plt.tight_layout();plt.savefig('pp3.png',dpi=150);plt.close()
# grafico 4 2025 cumulato
Cs=C.sort_values(['gp']);f,ax=plt.subplots(figsize=(8,2.8));ax.plot(range(1,len(Cs)+1),Cs.saldo.cumsum(),marker='o',color=BL);ax.axhline(0,color='k',lw=.8)
for i,r in enumerate(Cs.itertuples()): ax.annotate(f'{r.drv} {r.mercato}',(i+1,Cs.saldo.cumsum().iloc[i]),fontsize=7,xytext=(0,6),textcoords='offset points',ha='center')
ax.set_xlabel('giocata n.');ax.set_ylabel('€ cumulati');ax.set_title('2025 dopo le qualifiche: le 10 giocate una per una');ax.spines[['top','right']].set_visible(False);plt.tight_layout();plt.savefig('pp4.png',dpi=150);plt.close()
# grafico 5 brier
br={'Bookmaker':((1/XD.quota-XD.y)**2).mean(),'Nostro modello\ndopo qualifiche':((XD.p_modello-XD.y)**2).mean(),'Nostro modello\ndopo libere':((XD.p_libere-XD.y)**2).mean()}
f,ax=plt.subplots(figsize=(8,2.6));ax.bar(list(br),list(br.values()),color=[GY,BL,'#7fa7d0']);[ax.text(i,v+.002,f'{v:.3f}',ha='center') for i,v in enumerate(br.values())]
ax.set_ylabel('errore (più basso = meglio)');ax.set_title(f'Chi prevede meglio sulle {XD.groupby("gp").ngroups} gare 2025 con quote dopo le qualifiche');ax.set_ylim(0,.18);ax.spines[['top','right']].set_visible(False);plt.tight_layout();plt.savefig('pp5.png',dpi=150);plt.close()
st=getSampleStyleSheet();H=ParagraphStyle('h',parent=st['Heading1'],textColor=colors.HexColor(BL),fontSize=16);H2=ParagraphStyle('h2',parent=st['Heading2'],textColor=colors.HexColor(BL));N=ParagraphStyle('n',parent=st['Normal'],fontSize=10.5,leading=14.5)
BOX=ParagraphStyle('b',parent=N,backColor=colors.HexColor('#fdf2e9'),borderColor=colors.HexColor('#e67e22'),borderWidth=1,borderPadding=7,spaceBefore=6,spaceAfter=10)
P=lambda t,s=N:Paragraph(t,s);I=lambda f,h:Image(f,width=17*cm,height=h*cm)
def tab(rows,w):
    t=Table(rows,colWidths=w);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(BL)),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTSIZE',(0,0),(-1,-1),9),('GRID',(0,0),(-1,-1),.4,colors.grey),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#eef3f8')])]));return t
s=[P('F1: soldi veri 2020-2025 dagli archivi pubblici',H),P('Simulazione, nessun soldo reale. Quote <b>vere</b> pubblicate da sportsbettingdime (DraftKings, BetMGM, FanDuel, Caesars), risultati veri da f1db, previsioni del nostro modello fatte <b>solo con gli anni precedenti</b>. Capitale 5.000 €, puntate 2/3/4% come deciso, regola quota minima = max(1,50 ; 1/p).'),
P('In breve',H2)]
r=[['Scenario','Gare','Giocate','Prese','Puntato','Saldo','Forchetta 95%']]
for n,Z in sc:
    lo,hi=forch(Z);r.append([n.replace('\n',' '),Z.groupby(['anno','gp']).ngroups,len(Z),f'{Z.y.mean():.0%}',f'{Z.puntata.sum():.0f} €',f'{Z.saldo.sum():+.0f} €',f'{lo:+.0f} / {hi:+.0f}'])
s+=[tab(r,[5.4*cm,1.1*cm,1.4*cm,1.2*cm,1.9*cm,1.9*cm,2.8*cm]),Spacer(1,8),I('pp1.png',7.6),
P('<b>La verità scomoda:</b> sulle quote di inizio settimana (2020-22) i mercati "piazzamento" (top 3/6/10) contro i bookmaker USA <b>perdono</b>: −926 € con il modello onesto, e anche nel caso migliore possibile (−107 €) non si guadagna. Il bookmaker si tiene dal 10% al 22%: il nostro vantaggio sulle probabilità non basta a coprire quel pizzo.',BOX),
P('<b>La buona notizia (piccola):</b> al nostro vero momento di gioco, <b>dopo le qualifiche</b>, nel 2025 il modello prevede un po\' meglio del bookmaker e le 10 giocate fanno +354 € (7 su 10 prese). Ma 10 giocate sono pochissime: la forchetta va da una perdita a un guadagno.',BOX),PageBreak(),
P('1. Quanto si tiene il bookmaker',H2),I('pp2.png',5.6),P('Margine = quanto la somma delle probabilità implicite supera il 100%. Nel top 10 il pizzo è il più basso (10%); su vincente, podio e top 6 è quasi il doppio. Su Betfair Exchange la commissione è circa 5% solo sulle vincite: per questo il conto Betfair resta la strada migliore per i testa a testa.'),
P('2. Dove si perde',H2),I('pp3.png',6.4),P('Il top 6 prima delle libere è il buco nero: 10 giocate, 0 prese. Il modello senza libere sopravvaluta alcuni piloti di metà gruppo a inizio settimana; il bookmaker su questo ne sa di più. Il top 10 è in pari, il podio è leggermente positivo ma su 3-5 giocate (troppo poche per crederci).'),PageBreak(),
P('3. Il 2025 al nostro vero momento (dopo le qualifiche)',H2),I('pp4.png',5.6)]
r=[['GP','Pilota','Mercato','Quota','Nostra p','Esito','Puntata','Saldo']]+[[z.gp,z.drv,z.mercato,f'{z.quota:.2f}',f'{z.p_modello:.0%}','presa' if z.y else 'persa',f'{z.puntata:.0f}',f'{z.saldo:+.0f}'] for z in Cs.itertuples()]
s+=[tab(r,[2.8*cm,1.4*cm,1.7*cm,1.4*cm,1.7*cm,1.5*cm,1.7*cm,1.7*cm]),Spacer(1,8),I('pp5.png',5.2),
P(f'Su {XD.groupby("gp").ngroups} gare 2025 il modello dopo le qualifiche sbaglia meno del bookmaker (0,125 contro 0,131, su '+str(len(XD))+' previsioni). Il modello "dopo le libere" invece sbaglia di più (0,144): dopo le qualifiche il bookmaker sa cose che le libere non dicono.'),PageBreak(),
P('Cose che non mi hai chiesto',H2)]
for t in ['<b>Il guadagno 2026 (+746 €) era misurato su Polymarket/Kalshi, che hanno commissioni basse.</b> Se i bookmaker italiani hanno margini simili a quelli USA (10-20%, da verificare con la raccolta ADM), lo stesso metodo renderebbe molto meno. Il posto dove giocare conta quanto il metodo.',
'<b>6 giocate su 10 nel 2025 sono top 10 di piloti di metà/bassa classifica</b> (Alonso, Bearman, Hadjar): 5 su 6 prese. Conferma quello che avevamo visto: il valore sta in fondo alla griglia, non sui primi.',
'<b>Il top 6 a inizio settimana va tolto.</b> Proposta: niente top 6 prima delle libere, solo dopo le qualifiche.',
'<b>Giocare prima delle libere non conviene</b>: si perde sia con modello onesto sia nel caso migliore. Il momento giusto resta dopo le qualifiche (o al massimo dopo le libere).',
'<b>I testa a testa (il nostro mercato più forte) qui non ci sono</b>: questi archivi hanno solo vincente/podio/top 6/top 10. Per misurarli con soldi veri serve l\'archivio Betfair (conto gratuito, verifica identità).',
'<b>Le tabelle 2025 sono parziali</b> (8-15 piloti su 20): mancano soprattutto i piloti di fondo, proprio quelli dove abbiamo più valore. Il risultato vero potrebbe essere più alto o più basso.',
'<b>Sono quote di un solo bookmaker per articolo</b>, non la migliore sul mercato: chi confronta più siti (in Italia: Snai, Sisal, Eurobet, Goldbet...) prende di solito quote un po\' più alte.']: s.append(P('• '+t))
s+=[P('Limiti e onestà dei dati',H2),P('Dati <b>veri</b>: quote pubblicate, risultati f1db. Dati <b>simulati</b>: le probabilità del nostro modello. Niente inventato: le righe che non tornavano (es. Hamilton a Singapore 2025, piloti sostitutivi senza dati) sono state tolte. Quote USA in formato americano convertite in decimali. 2020-22: 24 GP con quote del martedì-giovedì. 2025: '+str(XD.groupby('gp').ngroups)+' GP con quote dopo le qualifiche.'),
P('Prossimo passo consigliato',H2),P('Aprire il conto Betfair (gratis) e scaricare l\'archivio BASIC: è l\'unico modo per misurare i testa a testa con soldi veri sugli anni passati. In alternativa: raccogliere le quote ADM dal vivo da marzo 2027 in prova a carta.')]
SimpleDocTemplate('f1_soldi_veri_archivi_pubblici.pdf',pagesize=A4,leftMargin=2*cm,rightMargin=2*cm,topMargin=1.6*cm,bottomMargin=1.6*cm).build(s)
