import json,pickle,pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether,CondPageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DVB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
cm=28.35
BLU=colors.HexColor('#1f3b63'); VER=colors.HexColor('#1e7d4f'); ROS=colors.HexColor('#b03a2e'); GIA=colors.HexColor('#d4a017'); GRI=colors.HexColor('#f1f3f6')
T=ParagraphStyle('t',fontName='DVB',fontSize=22,leading=27,textColor=BLU,spaceAfter=4)
H=ParagraphStyle('h',fontName='DVB',fontSize=15,leading=19,textColor=BLU,spaceBefore=8,spaceAfter=6)
H3=ParagraphStyle('h3',fontName='DVB',fontSize=11.5,leading=15,textColor=BLU,spaceBefore=6,spaceAfter=3)
N=ParagraphStyle('n',fontName='DV',fontSize=10.2,leading=14.5,spaceAfter=5)
NB=ParagraphStyle('nb',fontName='DV',fontSize=10.2,leading=14.5,spaceAfter=5,backColor=GRI,borderPadding=7,spaceBefore=4)
SM=ParagraphStyle('s',fontName='DV',fontSize=7.6,leading=9.6); SMB=ParagraphStyle('sb',fontName='DVB',fontSize=7.6,leading=9.6,textColor=colors.white)
CAP=ParagraphStyle('c',fontName='DV',fontSize=8.6,leading=11.5,textColor=colors.HexColor('#444444'),spaceAfter=8)
BIG=ParagraphStyle('big',fontName='DVB',fontSize=26,leading=30,textColor=VER,alignment=1)
BIGL=ParagraphStyle('bigl',fontName='DV',fontSize=9,leading=11,alignment=1,textColor=colors.HexColor('#444444'))
def e0(x): return f"{x:,.0f}".replace(',','.')
def e2(x): return f"{x:,.2f}".replace(',','X').replace('.',',').replace('X','.')
def pc(x): return f"{x*100:.0f}%"
def sg(x): return ('+' if x>=0 else '−')+e0(abs(x))
def stelle(s): return '★'*int(s)+'☆'*(5-int(s))
IT={'australia':'Australia','china':'Cina','japan':'Giappone','bahrain':'Bahrain','saudi-arabia':'Arabia Saudita','miami':'Miami','emilia-romagna':'Imola','monaco':'Monaco',
 'spain':'Spagna','barcelona-catalunya':'Barcellona','canada':'Canada','austria':'Austria','great-britain':'Gran Bretagna','belgium':'Belgio','hungary':'Ungheria','netherlands':'Olanda',
 'italy':'Monza','azerbaijan':'Baku','singapore':'Singapore','united-states':'Austin (USA)','mexico':'Messico','sao-paulo':'Brasile','las-vegas':'Las Vegas','qatar':'Qatar','abu-dhabi':'Abu Dhabi'}
def gpn(a,g): return ('Madrid' if (a==2026 and g=='spain') else IT.get(g,g))
NOMI_M={'h2h_scuderie':'Testa a testa fra scuderie','h2h_gara':'Testa a testa piloti (gara)','h2h_compagni':'Testa a testa fra compagni (gara)','top6':'Primi 6 in gara','top10':'Primi 10 (a punti)',
 'doppio_punti':'Tutte e due le auto a punti','h2h_quali_compagni':'Testa a testa compagni in qualifica','q_top6':'Primi 6 in qualifica','q3':'Entra in Q3 (primi 10 in qualifica)',
 'q2':'Entra in Q2 (primi 15)','podio':'Podio','top2':'Primi 2','q_top3':'Primi 3 in qualifica','scuderia_vincente':'Scuderia vincente','scuderia_pole':'Scuderia in pole',
 'vince':'Vincente gara','pole':'Pole position','giro_veloce':'Giro veloce','classificato':'Pilota al traguardo','poleman_vince':'Chi parte in pole vince'}
VERD={'h2h_scuderie':('G','Il più prevedibile: due squadre, conta la macchina. 83% di previsioni giuste.'),
 'h2h_gara':('G','Due piloti di livello simile: il passo gara dice molto. 76% giuste.'),
 'h2h_compagni':('G','Stessa macchina, conta il pilota. 75% giuste. Quote vicine a 1,80-2,00.'),
 'top6':('G','81% giuste quando siamo sicuri. Ottimo per le multiple.'),
 'top10':('G','82% giuste. Conviene solo per piloti a metà gruppo (quota sopra 1,50).'),
 'doppio_punti':('G','74% giuste. Mercato con poche giocate ma sensato.'),
 'h2h_quali_compagni':('G','76% giuste. Si decide dopo le libere: il giro secco si vede bene.'),
 'q_top6':('G','83% giuste. Le libere dicono molto sul giro secco.'),
 'q3':('G','87% giuste, ma paga poco: solo per piloti al limite della top 10.'),
 'q2':('Y','90% giuste ma la quota minima è 1,02: nessun sito paga abbastanza.'),
 'podio':('Y','Prevedibile, ma il modello è sicuro raramente (meno di 1 volta ogni 7 GP).'),
 'top2':('Y','Troppo stretto: quasi mai una previsione sicura.'),'q_top3':('Y','85% giuste ma meno di 1 occasione a GP: da tenere d’occhio.'),
 'scuderia_vincente':('Y','Si prevede bene, ma il favorito paga poco: quasi mai giocabile.'),'scuderia_pole':('Y','Poche occasioni, la pole è troppo incerta.'),
 'vince':('R','Mai una previsione sicura in 8 anni. Il bookmaker trattiene molto.'),'pole':('R','Il modello batte il caso di pochissimo: decide un decimo.'),
 'giro_veloce':('R','Dipende dalla strategia di fine gara: nessun vantaggio misurabile.'),'classificato':('R','Nessun vantaggio: i ritiri sono casuali. Quote da 1,10.'),
 'poleman_vince':('R','Mai abbastanza sicuro da giocare.')}
O=pd.read_pickle('riepilogo_mercati_tutti.pkl').set_index('mercato'); ST=pd.read_pickle('stelle_per_anno_tutti.pkl').unstack(0)
R=json.load(open('risultati_schedine_multi.json')); GR=json.load(open('gruppi_veri.json')); META=json.load(open('meta_multi_tutti.json'))
G=pd.read_csv('giocate_qualifiche_nuovo.csv'); M=pd.read_pickle('multiple_qualifiche_nuovo.pkl'); C=pd.read_csv('candidati_multi.csv')
CAPX=5000; F=CAPX/100
main={r['anno']:r for r in R['qualifiche|nuovo']['5000']}
# ================= GRAFICI
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
# 1 capitale per anno
def weekend(G,M,a):
    g=G[G.anno==a]; m=M[M.anno==a] if len(M) else M
    W=pd.concat([g[['round','gp','puntata','vincita']],m[['round','gp','puntata','vincita']] if len(m) else None]).groupby(['round','gp']).sum().reset_index()
    W['saldo']=(W.vincita-W.puntata)*F; W['giocato']=W.puntata*F; W['vinto']=W.vincita*F; W['cap']=CAPX+W.saldo.cumsum()
    lost=pd.concat([g[g.esito==0][['round','puntata']],m[m.esito==0][['round','puntata']] if len(m) else None]).groupby('round').puntata.sum()*F
    W['perso']=W['round'].map(lost).fillna(0); return W
WK={a:weekend(G,M,a) for a in (2025,2026)}
fig,ax=plt.subplots(figsize=(8,3.2))
for a,c in ((2025,'#d4a017'),(2026,'#1f3b63')):
    W=WK[a]; ax.plot(np.r_[0,np.arange(1,len(W)+1)],np.r_[CAPX,W.cap.values],marker='o',ms=3.5,lw=2.2,color=c,label=f'{a} ({len(W)} GP con quote)')
ax.axhline(CAPX,color='grey',ls='--',lw=.8); ax.set_xlabel('weekend giocati'); ax.set_ylabel('capitale (€)'); ax.legend(frameon=False); ax.spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig('g_capitale.png',dpi=170); plt.close()
# 2 saldo per weekend 2026
W=WK[2026]; fig,ax=plt.subplots(figsize=(8,3)); ax.bar(range(len(W)),W.saldo,color=['#1e7d4f' if v>=0 else '#b03a2e' for v in W.saldo])
ax.set_xticks(range(len(W))); ax.set_xticklabels([gpn(2026,g) for g in W.gp],rotation=60,ha='right',fontsize=7.5); ax.axhline(0,color='k',lw=.6); ax.set_ylabel('€'); ax.spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig('g_weekend.png',dpi=170); plt.close()
# 3 da dove viene il guadagno
pz={'Testa a testa':float((G[G.mercato=='h2h'].vincita-G[G.mercato=='h2h'].puntata).sum()*F),'Primi 10':float((G[G.mercato=='top10'].vincita-G[G.mercato=='top10'].puntata).sum()*F),
    'Primi 5':float((G[G.mercato=='top5'].vincita-G[G.mercato=='top5'].puntata).sum()*F)}
for t in ('multipla','doppia'):
    m=M[M.tipo==t] if len(M) else M; pz[t.capitalize()]=float((m.vincita-m.puntata).sum()*F) if len(m) else 0
fig,ax=plt.subplots(figsize=(6.5,2.6)); k=list(pz); v=[pz[x] for x in k]
ax.barh(k,v,color=['#1e7d4f' if x>=0 else '#b03a2e' for x in v]); ax.axvline(0,color='k',lw=.6)
for i,x in enumerate(v): ax.text(x+(15 if x>=0 else -15),i,sg(x)+' €',va='center',ha='left' if x>=0 else 'right',fontsize=8)
ax.set_xlabel('guadagno 2025+2026 (€, capitale 5.000)'); ax.spines[['top','right']].set_visible(False); ax.set_xlim(min(v+[0])-150,max(v)+250)
fig.tight_layout(); fig.savefig('g_mercati.png',dpi=170); plt.close()
# 4 stelle previsto vs avverato per anno
fig,axs=plt.subplots(2,4,figsize=(9,4.6),sharey=True); axs=axs.ravel()
for ax,a in zip(axs,range(2019,2027)):
    x=ST.xs(a,axis=1,level=1); s=x.index.values
    ax.bar(s-0.2,x['prob']*100,0.4,color='#9fb3cf',label='previsto'); ax.bar(s+0.2,x['avverate']*100,0.4,color='#1f3b63',label='avverato')
    ax.set_title(str(a),fontsize=10); ax.set_xticks(s); ax.set_xticklabels([f'{i}★' for i in s],fontsize=8); ax.set_ylim(0,100); ax.spines[['top','right']].set_visible(False)
axs[0].set_ylabel('%'); axs[0].legend(fontsize=7,frameon=False,loc='upper left'); fig.tight_layout(); fig.savefig('g_stelle.png',dpi=170); plt.close()
# 5 mappa a colori mercato x anno
ordm=[m for m in ['h2h_scuderie','top10','top6','h2h_gara','q3','q_top6','h2h_quali_compagni','h2h_compagni','doppio_punti'] if m in O.index]
Z=np.array([[O.loc[m,'giuste_per_anno'].get(a,(np.nan,0))[0] for a in range(2019,2027)] for m in ordm])*100
cmap=LinearSegmentedColormap.from_list('x',['#b03a2e','#f4d35e','#1e7d4f'])
fig,ax=plt.subplots(figsize=(8.5,3.8)); im=ax.imshow(Z,cmap=cmap,vmin=60,vmax=95,aspect='auto')
ax.set_xticks(range(8)); ax.set_xticklabels([str(a) for a in range(2019,2027)]); ax.set_yticks(range(len(ordm))); ax.set_yticklabels([NOMI_M[m] for m in ordm],fontsize=8)
for i in range(len(ordm)):
    for j in range(8): ax.text(j,i,f'{Z[i,j]:.0f}%',ha='center',va='center',fontsize=8.5,color='white' if Z[i,j]<70 or Z[i,j]>85 else 'black')
fig.colorbar(im,ax=ax,fraction=0.03,label='previsioni giuste (3★+)'); fig.tight_layout(); fig.savefig('g_mappa.png',dpi=170); plt.close()
# 6 istogramma quote
fig,ax=plt.subplots(figsize=(6,2.4)); ax.hist(G.quota,bins=np.arange(1.5,2.9,0.1),color='#1f3b63',edgecolor='white')
ax.set_xlabel('quota giocata'); ax.set_ylabel('giocate'); ax.spines[['top','right']].set_visible(False); fig.tight_layout(); fig.savefig('g_quote.png',dpi=170); plt.close()
# 7 confronto schemi
lab=[];v1=[];v5=[]
for k,nm in [('qualifiche|attuale','Attuale\ndopo qualifiche'),('qualifiche|nuovo','Nuovo\ndopo qualifiche'),('libere|attuale','Attuale\ndopo libere'),('libere|nuovo','Nuovo\ndopo libere')]:
    lab.append(nm); v1.append(sum(r['saldo'] for r in R[k]['1000'])); v5.append(sum(r['saldo'] for r in R[k]['5000']))
fig,ax=plt.subplots(figsize=(7.2,2.8)); x=np.arange(4)
b1=ax.bar(x-0.2,v1,0.4,color='#9fb3cf',label='capitale 1.000 €'); b2=ax.bar(x+0.2,v5,0.4,color='#1f3b63',label='capitale 5.000 €')
for b in list(b1)+list(b2): ax.text(b.get_x()+b.get_width()/2,b.get_height()+(10 if b.get_height()>=0 else -60),sg(b.get_height()),ha='center',fontsize=7.5)
ax.set_xticks(x); ax.set_xticklabels(lab,fontsize=8); ax.axhline(0,color='k',lw=.6); ax.set_ylabel('guadagno 2025+2026 (€)'); ax.legend(frameon=False,fontsize=8); ax.spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig('g_schemi.png',dpi=170); plt.close()
# ================= DOCUMENTO
def tbl(data,w,col_esito=None,sty=None):
    t=Table([[Paragraph(str(c),SMB if i==0 else SM) for c in r] for i,r in enumerate(data)],colWidths=[x*cm for x in w],repeatRows=1)
    s=[('BACKGROUND',(0,0),(-1,0),BLU),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#c8ccd2')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,GRI]),
       ('TOPPADDING',(0,0),(-1,-1),2.5),('BOTTOMPADDING',(0,0),(-1,-1),2.5)]
    if col_esito is not None:
        for i,r in enumerate(data[1:],1):
            v=str(r[col_esito]); s.append(('TEXTCOLOR',(col_esito,i),(col_esito,i),VER if v.startswith('VINTA') else ROS if v.startswith('PERSA') else colors.black))
    if sty: s+=sty
    t.setStyle(TableStyle(s)); return t
st=[]
tot=sum(main[a]['saldo'] for a in main); gioc=sum(main[a]['giocato'] for a in main)
st+=[Paragraph('F1: i mercati migliori, provati su più stagioni',T),Paragraph('Prova onesta su 8 stagioni (2019-2026): ogni stagione prevista solo con i dati degli anni prima, come se fossimo davvero lì. Soldi simulati, nessuna puntata vera.',N),Spacer(1,6)]
kpi=Table([[Paragraph(sg(main[2026]['saldo'])+' €',BIG),Paragraph(sg(main[2025]['saldo'])+' €',BIG),Paragraph('74-87%',ParagraphStyle('b2',parent=BIG,textColor=BLU))],
           [Paragraph(f"2026 con 5.000 € di capitale<br/>{main[2026]['singole']} singole + {main[2026]['multiple']} multiple, resa {main[2026]['resa']*100:+.0f}%",BIGL),
            Paragraph(f"2025 con 5.000 €<br/>solo {main[2025]['gp_giocati']} GP con quote vere disponibili",BIGL),
            Paragraph('previsioni da 3 stelle in su azzeccate<br/>nei mercati verdi, 8 stagioni (2019-2026)',BIGL)]],colWidths=[5.9*cm]*3)
kpi.setStyle(TableStyle([('BOX',(0,0),(-1,-1),0.6,colors.HexColor('#c8ccd2')),('INNERGRID',(0,0),(-1,-1),0.3,colors.HexColor('#e0e3e8')),('BACKGROUND',(0,0),(-1,-1),GRI),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
st+=[kpi,Spacer(1,8)]
st.append(Paragraph('Il semaforo dei mercati',H3))
def sem(c): return {'G':'● DA GIOCARE','Y':'● FORSE','R':'● TRAPPOLA'}[c]
semrows=[['Verde: da giocare','Giallo: forse','Rosso: trappola']]
gv=[NOMI_M[m] for m in VERD if VERD[m][0]=='G']; yv=[NOMI_M[m] for m in VERD if VERD[m][0]=='Y']; rv=[NOMI_M[m] for m in VERD if VERD[m][0]=='R']+['Safety car, VSC, bandiera rossa','Podio in ordine, piazzamento esatto','Quanti arrivano al traguardo']
semrows.append(['<br/>'.join(gv),'<br/>'.join(yv),'<br/>'.join(rv)])
t=tbl(semrows,[5.9,5.9,5.9],sty=[('BACKGROUND',(0,0),(0,0),VER),('BACKGROUND',(1,0),(1,0),GIA),('BACKGROUND',(2,0),(2,0),ROS),('VALIGN',(0,1),(-1,-1),'TOP')]); st+=[t,Spacer(1,6)]
st.append(Paragraph("<b>In tre righe.</b> 1) Le stelle funzionano in tutti e otto gli anni: più stelle = più previsioni giuste, sempre. 2) I mercati \"verdi\" sono quelli dove conta la velocità della macchina e del pilota: testa a testa, primi 6, primi 10, Q3. 3) Il guadagno in euro è positivo nel 2025 e nel 2026, ma con quote vere solo su pochi mercati e su un campione piccolo: la prova vera è marzo 2027 con le quote dei siti italiani.",NB))
st.append(PageBreak())
# ---- semaforo dettagliato
st.append(Paragraph('1. Tutti i mercati, uno per uno',H))
st.append(Paragraph("Per ogni mercato: quante volte a weekend il nostro studio trova una previsione da 3 stelle in su, quante di queste si sono avverate (2019-2026, previsioni fatte con i soli dati degli anni prima) e la quota minima che serve per non perderci. \"Meglio della forma\" dice quanto il nostro studio batte chi guarda solo i risultati delle ultime gare.",N))
rows=[['Mercato','Verdetto','Occasioni 3★+ a GP','Giuste','Quota minima','Meglio della forma','Perché']]
sty=[]
for i,m in enumerate([m for c in 'GYR' for m in VERD if VERD[m][0]==c],1):
    o=O.loc[m]; c,why=VERD[m]
    rows.append([NOMI_M[m],{'G':'DA GIOCARE','Y':'FORSE','R':'TRAPPOLA'}[c],f"{o.pick3_per_gp:.1f}",pc(o.pick3_giuste) if o.pick3_giuste==o.pick3_giuste and o.pick3_giuste is not None else '—',
                 e2(o.quota_min_mediana) if o.quota_min_mediana==o.quota_min_mediana and o.quota_min_mediana is not None else '—',f"{o.skill_vs_forma*100:+.0f}%",why])
    sty.append(('TEXTCOLOR',(1,i),(1,i),{'G':VER,'Y':GIA,'R':ROS}[c]))
rows.append(['Safety car, VSC, bandiera rossa','TRAPPOLA','—','—','—','—','Eventi casuali: verificato su 2022-2026, lo storico del circuito non aiuta.']); sty.append(('TEXTCOLOR',(1,len(rows)-1),(1,len(rows)-1),ROS))
rows.append(['Podio in ordine, piazzamento esatto','TRAPPOLA','—','—','—','—','Basta un sorpasso per perdere; il bookmaker trattiene molto.']); sty.append(('TEXTCOLOR',(1,len(rows)-1),(1,len(rows)-1),ROS))
rows.append(['Vincente gruppo','DA PROVARE IN DIRETTA','—','1 su 5','—','—','Trovati solo 5 gruppi veri (bet365, Ladbrokes, Unibet). Troppo pochi: si raccolgono da marzo.']); sty.append(('TEXTCOLOR',(1,len(rows)-1),(1,len(rows)-1),BLU))
st.append(tbl(rows,[3.6,2.2,1.6,1.2,1.4,1.5,6.3],sty=sty))
st.append(Paragraph("Come leggerla: il testa a testa fra scuderie ha 5,1 occasioni a weekend, l'83% si avvera e serve una quota di almeno 1,27 (per le singole comunque minimo 1,50). Q2 invece si avvera il 90% delle volte, ma servirebbe una quota di 1,02: nessun sito la paga, quindi non si gioca.",CAP))
st.append(Paragraph('Quanto ci azzecchiamo, anno per anno',H3))
st.append(Image('g_mappa.png',width=17*cm,height=7.6*cm))
st.append(Paragraph("Ogni casella: quante previsioni da 3 stelle in su si sono avverate in quel mercato e in quell'anno. Verde scuro = oltre 85%. Nessun mercato verde scende sotto il 63% in nessun anno. Gli anni più difficili sono il 2022 e il 2023, subito dopo il cambio di regolamento del 2022.",CAP))
st.append(PageBreak())
st.append(Paragraph('2. Le stelle funzionano in tutti gli anni',H))
st.append(Image('g_stelle.png',width=17.5*cm,height=8.9*cm))
st.append(Paragraph("Barre chiare: quanto il nostro studio pensava. Barre scure: quanto è successo davvero. In tutti e otto gli anni le 5 stelle si avverano dall'88 al 95% delle volte e le 1 stella poco più della metà (51-60%). È il risultato più importante: la \"fiducia\" che diamo a una previsione è affidabile.",CAP))
x=ST.copy(); rows=[['Stelle']+[str(a) for a in range(2019,2027)]]
for s in x.index: rows.append([stelle(s)]+[pc(x.loc[s,('avverate',a)]) for a in range(2019,2027)])
st.append(tbl(rows,[2.6]+[1.85]*8))
st.append(Paragraph("Quante previsioni si sono avverate, per stelle e per anno: tutte le previsioni probabili (oltre 50%) su tutti i mercati, giocate o no.",CAP))
st.append(Paragraph('3. I soldi: le schedine 2025 e 2026',H))
st.append(Paragraph(f"Le schedine con soldi simulati si possono fare solo dove esistono <b>quote vere</b> di quel momento. Le abbiamo trovate su Polymarket (testa a testa) e Kalshi (primi 5, primi 10, testa a testa). Regole: solo mercati verdi, solo 3 stelle in su, quota almeno 1,50 e mai sotto la quota minima, puntata del nuovo schema (3★ 2%, 4★ 3%, 5★ 4%), una multipla da quota 5-10 e una doppia con due basi da 0,5%. Capitale di partenza 5.000 €.",N))
st.append(Image('g_capitale.png',width=16.5*cm,height=6.6*cm))
st.append(Paragraph(f"2026: da 5.000 a {e0(5000+main[2026]['saldo'])} € in {main[2026]['gp_giocati']} weekend. 2025: da 5.000 a {e0(5000+main[2025]['saldo'])} € ma in soli {main[2025]['gp_giocati']} weekend, perché per il 2025 le quote vere dei mercati verdi esistono solo per pochi GP.",CAP))
rows=[['Anno','GP giocati','Singole (vinte)','Multiple (vinte)','Giocato','Saldo','Resa','Peggior weekend','Calo massimo','Forchetta 95%']]
for a in (2025,2026):
    r=main[a]; rows.append([str(a),r['gp_giocati'],f"{r['singole']} ({r['vinte']})",f"{r['multiple']} ({r['multiple_vinte']})",e0(r['giocato'])+' €',sg(r['saldo'])+' €',f"{r['resa']*100:+.0f}%",sg(r['peggior_weekend'])+' €','−'+e0(r['calo_massimo'])+' €',f"{sg(r['forchetta'][0])} / {sg(r['forchetta'][1])} €"])
rows.append(['2024','0','—','—','—','—','—','—','—','nessuna quota vera'])
st.append(tbl(rows,[1.2,1.5,1.9,1.9,1.7,1.6,1.2,1.9,1.9,3.0]))
st.append(Paragraph("2024: abbiamo cercato su Polymarket (solo 11 mercati \"vincente\", che è un mercato rosso), Kalshi (non esisteva per la F1) e nelle guide quote di formula1.com (il testo non è leggibile automaticamente). Per il 2024 quindi niente euro: solo la precisione delle previsioni, che è nella mappa a colori.",CAP))
st.append(Image('g_weekend.png',width=16.5*cm,height=6.2*cm))
st.append(Paragraph("Saldo di ogni weekend del 2026 (verde vinto, rosso perso). Si vede che non si vince sempre: ci sono serie di weekend negativi, normali anche per un metodo che funziona.",CAP))
tab=Table([[Image('g_mercati.png',width=9.2*cm,height=3.7*cm),Image('g_quote.png',width=8.2*cm,height=3.3*cm)]],colWidths=[9.4*cm,8.4*cm]); st.append(tab)
st.append(Paragraph("Sinistra: da quali giocate arriva il guadagno (2025+2026). Destra: le quote giocate, quasi tutte fra 1,50 e 2,10: giocate \"probabili\", non colpi di fortuna.",CAP))
st.append(Paragraph('Schema attuale o nuovo? Decidere dopo le libere o dopo le qualifiche?',H3))
st.append(Image('g_schemi.png',width=16*cm,height=6.2*cm))
st.append(Paragraph("Il nuovo schema (solo 3 stelle in su, puntate più alte) guadagna più dell'attuale. Decidere dopo le libere ha reso come decidere dopo le qualifiche nel 2026, ma ha perso nel 2025 (solo 3 GP): per ora la scelta più solida è giocare la gara dopo le qualifiche e usare le libere per le scommesse sulle qualifiche.",CAP))
st.append(PageBreak())
# ---- recap schedine
for a in (2025,2026):
    st.append(Paragraph(f'4. Le schedine {a}, weekend per weekend' if a==2025 else f'5. Le schedine {a}, weekend per weekend',H))
    W=WK[a]; rows=[['GP','Giocate','Giocato (€)','Vinto (€)','Puntate perse (€)','Saldo (€)','Capitale (€)']]
    for _,w in W.iterrows():
        n=len(G[(G.anno==a)&(G.gp==w.gp)])+(len(M[(M.anno==a)&(M.gp==w.gp)]) if len(M) else 0)
        rows.append([gpn(a,w.gp),n,e0(w.giocato),e0(w.vinto),e0(w.perso),sg(w.saldo),e0(w.cap)])
    rows.append(['TOTALE',len(G[G.anno==a])+len(M[M.anno==a]),e0(W.giocato.sum()),e0(W.vinto.sum()),e0(W.perso.sum()),sg(W.saldo.sum()),e0(W.cap.iloc[-1])])
    sty=[('TEXTCOLOR',(5,i),(5,i),VER if W.saldo.iloc[i-1]>=0 else ROS) for i in range(1,len(W)+1)]
    st.append(tbl(rows,[3.6,1.7,2.2,2.2,2.2,2.2,2.4],sty=sty)); st.append(Spacer(1,6))
    for _,w in W.iterrows():
        g=G[(G.anno==a)&(G.gp==w.gp)]; m=M[(M.anno==a)&(M.gp==w.gp)] if len(M) else M
        rows=[['Mercato','Scelta','Stelle','Nostra prob.','Quota','Puntata','Esito','Saldo']]
        def sc(t,k):
            if '>' in k: x,y=k.split('>'); return f"{x} davanti a {y}"
            return k
        for _,r in g.iterrows():
            rows.append([{'h2h':'Testa a testa','top5':'Primi 5','top10':'Primi 10'}[r.mercato],sc(r.mercato,r.selezione),stelle(r.stelle),pc(r.p),e2(r.quota),e0(r.puntata*F)+' €','VINTA' if r.esito else 'PERSA',sg((r.vincita-r.puntata)*F)])
        for _,r in m.iterrows():
            gl=' + '.join(f"{sc(t,k)} ({e2(q)})" for t,k,q,es,p in r.gambe)
            rows.append([r.tipo.capitalize(),gl,'—',pc(r.p),e2(r.quota),e0(r.puntata*F)+' €','VINTA' if r.esito else 'PERSA',sg((r.vincita-r.puntata)*F)])
        blk=[Paragraph(f"{gpn(a,w.gp)} {a} &nbsp;·&nbsp; saldo <font color='{'#1e7d4f' if w.saldo>=0 else '#b03a2e'}'>{sg(w.saldo)} €</font>",H3),tbl(rows,[2.1,5.6,1.8,1.6,1.2,1.6,1.4,1.5],col_esito=6)]
        st.append(KeepTogether(blk))
    st.append(PageBreak())
# ---- gruppi veri
st.append(Paragraph('6. Vincente gruppo: i gruppi veri che abbiamo trovato',H))
st.append(Paragraph("Abbiamo usato solo gruppi offerti davvero dai bookmaker, come chiesto. Nei siti pubblici ne abbiamo trovati 5 completi (gli articoli di bet365 non si possono scaricare automaticamente e non abbiamo forzato). Un esempio di come sono fatti: bet365 mette 4 piloti di livello simile, che cambiano gara per gara.",N))
rows=[['GP','Gruppo','Piloti','Nostra scelta (prob.)','Chi ha vinto il gruppo','Esito']]
for g in GR:
    p=g['p_dopo_quali']; best=max(p,key=p.get)
    rows.append([f"{gpn(g['anno'],g['gp'])} {g['anno']}",g['gruppo'],', '.join(g['piloti']),f"{best} ({pc(p[best])})",g['vincitore'],'GIUSTA' if best==g['vincitore'] else 'SBAGLIATA'])
st.append(tbl(rows,[2.8,3,4.4,2.9,2.6,2],sty=[('TEXTCOLOR',(5,i),(5,i),VER if rows[i][5]=='GIUSTA' else ROS) for i in range(1,len(rows))]))
st.append(Paragraph("1 su 5. Con 4 piloti un ritiro o un incidente decidono spesso il gruppo (Hulkenberg, nostro favorito a Silverstone, è arrivato ultimo). Su 5 casi non si può giudicare: da marzo registriamo ogni gruppo vero con la sua quota e lo valutiamo dopo 6-8 gare.",CAP))
st.append(Paragraph('7. Piano per marzo 2027',H))
for t in ["<b>Mercati:</b> solo verdi. Testa a testa (piloti, compagni, scuderie, qualifica), primi 6, primi 10 per piloti a metà gruppo, primi 6 in qualifica, Q3 per piloti al limite.",
          f"<b>Quante giocate:</b> con le regole di oggi, nel 2026 sarebbero state in media {main[2026]['singole']/max(main[2026]['gp_giocati'],1):.1f} singole a weekend sui soli mercati con quote vere. Con tutti i mercati verdi dei siti italiani le occasioni da 3 stelle in su sono circa 15-25 a weekend (vedi tabella 1): ne giocheremo al massimo 6-8, le migliori.",
          "<b>Puntate:</b> nuovo schema, 3★ 2%, 4★ 3%, 5★ 4%, multipla e doppia 0,5%. Con 1.000 €: 20, 30, 40 € e 5 € per multipla.",
          "<b>Quote italiane:</b> servono in diretta per decidere. Opzioni: (1) gratis: Polymarket e Kalshi automatici ogni 10 minuti come riferimento; (2) Betfair Exchange, che ha licenza ADM in Italia, con dati in ritardo gratuiti tramite il suo servizio per sviluppatori (da verificare quali mercati F1 offre); (3) a pagamento: OddsPapi ha la F1 ma solo con piano a pagamento (preventivo da chiedere). Nessun acquisto senza tuo ok.",
          "<b>Prima di soldi veri:</b> 4-6 weekend giocati su carta con le quote dei siti italiani. Se le previsioni da 3 stelle in su restano sopra il 75% e il saldo sulla carta è positivo, si parte con 1.000 €."]:
    st.append(Paragraph('• '+t,N))
st.append(PageBreak())
st.append(Paragraph('Appendice tecnica',H))
for t in ["Dati: giri di libere, qualifiche e gara 2018-2026 da TracingInsights (licenza Apache 2.0); risultati ufficiali, griglie, giri veloci da f1db. Modelli a finestra mobile: ogni anno 2019-2026 con tutti gli anni precedenti dal 2018. Provate anche le versioni 'solo l'anno prima' e 'ultimi 3 anni': scelta 'tutti gli anni prima' perché migliore sul 2019-2023 (Brier 0,1716 contro 0,1721 e 0,1728), quindi senza guardare gli anni usati per i soldi.",
          "Forza in gara: regressione Ridge del piazzamento su posizione in qualifica, forma (media ultime 4 gare), affinità con il circuito, giro teorico, passo gara sui giri lunghi corretto per la mescola, degrado, velocità. Simulazione di 6.000 gare per GP con rumore calibrato sugli anni di allenamento e più alto dove si sorpassa di più, ritiri per squadra. Qualifica: Ridge su miglior giro, giro teorico, velocità, forma in qualifica.",
          "\"Meglio della forma\" = 1 − Brier(modello)/Brier(modello che usa solo la forma). Dopo le qualifiche il modello in gara rende quanto \"chi parte davanti arriva davanti\" (la griglia contiene quasi tutta l'informazione); il vantaggio vero del nostro studio è prima delle qualifiche: dopo le libere batte la forma del 5-10% nei mercati verdi.",
          "Prezzi: Polymarket all'ultimo prezzo prima della decisione più 2 centesimi, esclusi i mercati fermi a 50-50; Kalshi al prezzo di acquisto (ask) con spread fino a 0,12. Momento della decisione: dopo le libere = 1 ora prima delle qualifiche; dopo le qualifiche = 4 ore dopo l'inizio delle qualifiche.",
          "Forchetta: ricampionamento dei weekend (5.000 volte). Le stelle: base dalla probabilità (55/70/85%), +1 se le fasi del weekend concordano, −1 nei weekend sprint, −1 nei mercati a un solo posto.",
          f"Rumore calibrato per anno: {', '.join(f'{a}: gara {v['rumore']['modello'][0]}, qualifica {v['rumore']['modello'][1]}' for a,v in META.items())}."]:
    st.append(Paragraph('• '+t,CAP))
def foot(c,d):
    c.saveState(); c.setFont('DV',7.5); c.setFillColor(colors.grey); c.drawString(28,18,'Ricerca F1 - simulazione su carta, nessun soldo vero'); c.drawRightString(A4[0]-28,18,f'pag. {d.page}'); c.restoreState()
doc=SimpleDocTemplate('f1_mercati_migliori_piu_stagioni.pdf',pagesize=A4,leftMargin=1.6*cm,rightMargin=1.6*cm,topMargin=1.4*cm,bottomMargin=1.4*cm,title='F1: i mercati migliori, provati su più stagioni')
doc.build(st,onFirstPage=foot,onLaterPages=foot); print('ok')
