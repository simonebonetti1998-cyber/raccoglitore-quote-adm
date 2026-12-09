import json,pickle,pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DVB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
from schedine_v2 import it,nm,MERC,O
G=pd.read_csv('giocate_v2.csv'); M=pd.read_pickle('multiple_v2.pkl'); W=pd.read_csv('weekend_v2.csv'); S=pd.read_csv('scartate_v2.csv'); C=pd.read_csv('candidati_v2.csv')
R=json.load(open('riepilogo_v2.json')); MOD=json.load(open('risultati_modelli_v2.json')); SC=json.load(open('../sc_test.json'))
SIM=json.load(open('../risultati_simulatore.json'))
BLU=colors.HexColor('#1f3b63'); VER=colors.HexColor('#1e7d4f'); ROS=colors.HexColor('#b03a2e'); GRI=colors.HexColor('#f1f3f6'); ORO=colors.HexColor('#c9962b')
T=ParagraphStyle('t',fontName='DVB',fontSize=21,leading=26,textColor=BLU,spaceAfter=6)
H=ParagraphStyle('h',fontName='DVB',fontSize=14,leading=18,textColor=BLU,spaceBefore=10,spaceAfter=5)
H3=ParagraphStyle('h3',fontName='DVB',fontSize=11.5,leading=15,textColor=BLU,spaceBefore=6,spaceAfter=3)
N=ParagraphStyle('n',fontName='DV',fontSize=10,leading=14,spaceAfter=5)
SM=ParagraphStyle('s',fontName='DV',fontSize=7.2,leading=9)
SMB=ParagraphStyle('sb',fontName='DVB',fontSize=7.2,leading=9,textColor=colors.white)
NOTE=ParagraphStyle('no',fontName='DV',fontSize=8.3,leading=11,textColor=colors.HexColor('#444444'),spaceAfter=3)
BOX=ParagraphStyle('bx',fontName='DV',fontSize=10,leading=14,backColor=GRI,borderPadding=7,spaceBefore=4,spaceAfter=10)
def e(x): return f"{x:,.2f}".replace(',','X').replace('.',',').replace('X','.')
def pc(x): return f"{x*100:.0f}%"
def stelle(s): return '★'*int(s)+'☆'*(5-int(s))
def tbl(data,w,col_esito=None):
    t=Table([[Paragraph(str(c),SMB if i==0 else SM) for c in r] for i,r in enumerate(data)],colWidths=w,repeatRows=1)
    st=[('BACKGROUND',(0,0),(-1,0),BLU),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#c8ccd2')),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,GRI]),('TOPPADDING',(0,0),(-1,-1),2.5),('BOTTOMPADDING',(0,0),(-1,-1),2.5)]
    if col_esito is not None:
        for i,r in enumerate(data[1:],1):
            v=str(r[col_esito]); st.append(('TEXTCOLOR',(col_esito,i),(col_esito,i),VER if v.startswith('VINTA') else ROS if v.startswith('PERSA') else colors.black))
    t.setStyle(TableStyle(st)); return t
def scelta(t,k):
    if t=='h2h': a,b=k.split('>'); return f"{nm(a)} davanti a {nm(b)}"
    if t in ('team_pole','team_most'): return k
    return nm(k)
# ---------- bootstrap per weekend
rng=np.random.default_rng(3); sal=W.saldo.values; gio=W.giocato.values
bs=[]
for _ in range(10000):
    i=rng.integers(0,len(W),len(W)); bs.append(sal[i].sum()/max(gio[i].sum(),1e-9))
lo,hi=np.percentile(bs,[2.5,97.5]); roi=W.saldo.sum()/W.giocato.sum(); p_pos=float(np.mean(np.array(bs)>0))
# ---------- grafici
fig,ax=plt.subplots(figsize=(8,3.4)); x=np.arange(len(W))
ax.bar(x,W.saldo,color=['#1e7d4f' if v>=0 else '#b03a2e' for v in W.saldo],alpha=.75,label='saldo del weekend (€)')
ax2=ax.twinx(); ax2.plot(x,W.capitale,color='#1f3b63',lw=2.2,marker='o',ms=3,label='capitale'); ax2.axhline(100,color='grey',lw=.8,ls='--')
ax.set_xticks(x); ax.set_xticklabels(W.gp,rotation=60,ha='right',fontsize=7); ax.set_ylabel('saldo weekend (€)',fontsize=8); ax2.set_ylabel('capitale (€)',fontsize=8)
ax.axhline(0,color='black',lw=.6); fig.tight_layout(); fig.savefig('fig_capitale.png',dpi=170); plt.close()
Cp=C[C.p>=0.5]; ps=Cp.groupby('stelle').agg(prev=('p','mean'),real=('esito','mean'),n=('p','size')).reset_index()
fig,ax=plt.subplots(figsize=(6,2.9)); w_=0.36
ax.bar(ps.stelle-w_/2,ps.prev*100,w_,color='#9fb3cf',label='probabilità del nostro studio'); ax.bar(ps.stelle+w_/2,ps.real*100,w_,color='#1f3b63',label='quante si sono avverate')
for _,r in ps.iterrows(): ax.text(r.stelle+w_/2,r.real*100+1.5,f"{r.real*100:.0f}%",ha='center',fontsize=7)
ax.set_xticks(ps.stelle); ax.set_xticklabels([f"{int(s)} stelle\n(n={int(n)})" for s,n in zip(ps.stelle,ps.n)],fontsize=7.5); ax.set_ylim(0,105); ax.set_ylabel('%',fontsize=8); ax.legend(fontsize=7,loc='upper left')
fig.tight_layout(); fig.savefig('fig_stelle.png',dpi=170); plt.close()
# ---------- documento
st=[]
st+= [Paragraph('F1: stagione 2026, le nostre schedine',T),
      Paragraph('Tutti i 23 Gran Premi giocati "da ingegnere": prima capiamo come andrà la gara dai numeri, poi controlliamo che la quota paghi abbastanza. Simulazione su carta, nessun soldo vero.',N)]
tot=R['totale']; sg=R['singole']; mu=R['multiple']
st.append(Paragraph(f"<b>Capitale:</b> 100 € → <b>{e(tot['capitale_finale'])} €</b> &nbsp;&nbsp; <b>Giocato:</b> {e(tot['giocato'])} € &nbsp;&nbsp; <b>Vinto:</b> {e(tot['vinto'])} € &nbsp;&nbsp; <b>Saldo:</b> {'+' if tot['saldo']>=0 else ''}{e(tot['saldo'])} €<br/>"
    f"<b>Singole:</b> {sg['n']} giocate, {sg['vinte']} vinte ({pc(sg['vinte']/sg['n'])}), quota media {e(sg['quota_media'])} &nbsp;&nbsp; "
    f"<b>Multiple del weekend:</b> {mu.get('multipla',{}).get('n',0)} giocate, {mu.get('multipla',{}).get('vinte',0)} vinte &nbsp;&nbsp; <b>Doppie con le basi:</b> {mu.get('doppia',{}).get('n',0)} giocate, {mu.get('doppia',{}).get('vinte',0)} vinte<br/>"
    f"<b>Resa:</b> {'+' if roi>=0 else ''}{roi*100:.1f}% su quanto giocato. Forchetta onesta (95%, ricampionando i weekend): da {lo*100:+.1f}% a {hi*100:+.1f}%. "
    f"Nel {p_pos*100:.0f}% dei ricampionamenti la stagione chiude in attivo.",BOX))
st.append(Image('fig_capitale.png',width=17*28.35/1.0*0.95/1.0*1, height=7.2*28.35*0.95))
st.append(Paragraph("Barre: quanto si è vinto o perso in ogni weekend. Linea: capitale dall'inizio della stagione.",NOTE))
# principio
st.append(Paragraph('1. Il principio: prima la gara, poi la quota',H))
st.append(Paragraph("Non cerchiamo errori del bookmaker. Cerchiamo di capire <b>come andrà il weekend</b>, come farebbe un ingegnere di pista: chi ha il passo gara migliore sui giri lunghi delle libere, chi consuma meno le gomme, chi ha il giro secco più veloce (giro teorico = somma dei migliori settori), le velocità in rettilineo, come sta andando ogni pilota nelle ultime gare, come andò l'anno prima su quella pista, quanto si sorpassa su quel circuito e quanto si rompono le macchine di ogni scuderia. Con questi numeri facciamo correre <b>10.000 gare simulate</b>: se un pilota arriva nei primi 5 in 7.800 di queste, la nostra probabilità è 78%.",N))
st.append(Paragraph("<b>Solo alla fine guardiamo la quota</b>, come semplice controllo. Esempio: il nostro studio dice che Russell arriva sul podio nell'80% dei casi e il sito paga 1,15. Su 100 giocate da 1 € ne vinci 80, incassi 80 × 1,15 = 92 €: hai indovinato quasi sempre ma hai perso 8 €. Per questo ogni giocata ha una <b>quota minima</b>: 1 diviso la probabilità (con 80% fa 1,25). Per le singole non scendiamo mai sotto <b>1,50</b>, come concordato. Le previsioni molto sicure ma pagate fra 1,25 e 1,49 non si buttano: diventano <b>basi</b> da mettere in coppia in una doppia.",BOX))
st.append(Paragraph('2. Le stelle e quanto si punta',H))
st.append(Paragraph("Le stelle misurano <b>quanto ci fidiamo della previsione</b>, non quanto paga la quota. Partiamo dalla probabilità del nostro studio (sotto 55% = 1 stella, 55-70% = 2, 70-85% = 3, oltre 85% = 4). Poi: <b>+1 stella</b> se le fasi del weekend dicono la stessa cosa (per esempio il pilota è davanti sia in qualifica sia nel passo gara delle libere); <b>−1</b> nei weekend sprint (una sola sessione di libere, dati scarsi); <b>−1</b> per i mercati a un solo posto (pole, vincente, podio), che nel nostro studio sono i più difficili da prevedere.",N))
st.append(tbl([['Stelle','Puntata (su 100 €)','Quando'],[stelle(1),'0,50 €','previsione probabile ma con dubbi'],[stelle(2),'1,00 €','probabile'],[stelle(3),'1,50 €','solida'],[stelle(4),'2,00 €','molto solida, dati concordi'],[stelle(5),'2,50 €','quasi certa e tutto torna'],
    ['Multipla','0,50 €','una a weekend, quota totale 5-10, solo scelte da 3 stelle in su'],['Doppia','come la stella più bassa','due basi sicure (oltre 75%) pagate 1,25-1,49']],[3.2*28.35,4.3*28.35,9.5*28.35]))
st.append(Paragraph("Puntate fisse, sempre uguali per tutta la stagione: non aumentano dopo una vittoria e non si rincorrono le perdite.",NOTE))
st.append(Paragraph('Le stelle funzionano?',H3))
st.append(Image('fig_stelle.png',width=13*28.35,height=6.3*28.35))
pss=R['previsioni_per_stelle']
st.append(Paragraph("Qui ci sono <b>tutte</b> le previsioni probabili del 2026 (oltre 50%), giocate o no. Più stelle = previsioni che si avverano più spesso: "+', '.join(f"{k} stelle {pc(v['avverate'])}" for k,v in pss.items())+". Le stelle quindi separano bene il sicuro dal dubbio. Nelle fasce basse però il modello è un po' troppo ottimista (dice 57-63% e si avverano 53-57%): la stessa cosa si vede nelle singole da 2 stelle.",N))
st.append(PageBreak())
# ---------- weekend per weekend
st.append(Paragraph('3. Le schedine, weekend per weekend',H))
st.append(Paragraph("Per ogni Gran Premio: <b>quando</b> si decide (le scommesse sulle qualifiche un'ora prima delle qualifiche, cioè dopo tutte le libere; quelle sulla gara 4 ore dopo le qualifiche), cosa si gioca, le stelle, la nostra probabilità, la quota minima, la quota presa e com'è andata. Sotto ogni tabella, il perché di ogni scelta.",N))
ordine=W.gp.tolist()
for gp in sorted(O,key=lambda g:O[g]['info']['round']):
    g=G[G.gp==gp]; m=M[M.gp==gp] if len(M) else M; w=W[W.gp==it(gp)].iloc[0]
    blk=[Paragraph(f"GP {int(w['round'])} - {it(gp)}"+(" (weekend sprint)" if O[gp]['info']['sprint'] else ''),H3)]
    if len(g)+len(m)==0:
        blk.append(Paragraph("<b>Nessuna giocata.</b> Per questo GP non c'erano prezzi affidabili sui mercati testa a testa; sugli altri mercati le previsioni probabili erano pagate meno della quota minima. Meglio fermi che giocare a caso.",N)); st.append(KeepTogether(blk)); continue
    rows=[['Quando','Mercato','Scelta','Stelle','Prob.','Q.min','Quota','€','Esito','Saldo']]
    for _,r in g.sort_values('momento',ascending=False).iterrows():
        rows.append(['pre-qualif.' if r.momento=='dopo le libere' else 'pre-gara',MERC[r.tipo],scelta(r.tipo,r.chiave),stelle(r.stelle),pc(r.p),e(r.q_min),e(r.quota),e(r.puntata),'VINTA' if r.esito else 'PERSA',('+' if r.saldo>=0 else '')+e(r.saldo)])
    for _,r in m.iterrows():
        gl=' + '.join(f"{MERC[t]}: {scelta(t,k)} ({e(q)})" for t,k,q,es,p in r.gambe)
        rows.append(['pre-gara','Multipla' if r.tipo_g=='multipla' else 'Doppia',gl,'—',pc(r.p),'—',e(r.quota),e(r.puntata),'VINTA' if r.esito else 'PERSA',('+' if r.saldo>=0 else '')+e(r.saldo)])
    cw=[1.55,1.95,4.15,1.75,1.05,1.1,1.1,1.0,1.3,1.35]
    blk.append(tbl(rows,[c*28.35 for c in cw],col_esito=8))
    blk.append(Paragraph(f"<b>Weekend:</b> giocato {e(w.giocato)} €, vinto {e(w.vinto)} €, saldo {'+' if w.saldo>=0 else ''}{e(w.saldo)} € &nbsp; | &nbsp; capitale {e(w.capitale)} €",NOTE))
    for _,r in g.iterrows(): blk.append(Paragraph(f"• <b>{scelta(r.tipo,r.chiave)}</b> ({MERC[r.tipo].lower()}): {r.motivo}",NOTE))
    for _,r in m.iterrows():
        legs=[gg for gg in r.gambe]; pr=' × '.join(pc(p) for *_,p in legs)
        blk.append(Paragraph(f"• <b>{'Multipla' if r.tipo_g=='multipla' else 'Doppia'}</b>: scelte da 3 stelle in su su piloti diversi. Probabilità che vadano tutte: {pr} = {pc(r.p)}; la quota {e(r.quota)} paga più di 1/{pc(r.p)} = {e(1/r.p)}.",NOTE))
    st.append(KeepTogether(blk[:3])); st+=blk[3:]
st.append(PageBreak())
# ---------- totali
st.append(Paragraph('4. Totali della stagione',H))
st.append(tbl([['GP','Giocate','Giocato','Vinto','Saldo','Capitale']]+[[r.gp,int(r.n),e(r.giocato),e(r.vinto),('+' if r.saldo>=0 else '')+e(r.saldo),e(r.capitale)] for _,r in W.iterrows()]+[['TOTALE',int(W.n.sum()),e(W.giocato.sum()),e(W.vinto.sum()),('+' if W.saldo.sum()>=0 else '')+e(W.saldo.sum()),e(W.capitale.iloc[-1])]],[4*28.35,2*28.35,2.4*28.35,2.4*28.35,2.4*28.35,2.4*28.35]))
st.append(Paragraph('Per tipo di scommessa',H3))
pm=R['per_mercato']; rows=[['Mercato','Giocate','Vinte','Giocato','Saldo','Resa']]
for k,v in sorted(pm.items(),key=lambda kv:-kv[1]['n']): rows.append([MERC[k],v['n'],v['vinte'],e(v['giocato']),('+' if v['saldo']>=0 else '')+e(v['saldo']),f"{v['saldo']/v['giocato']*100:+.0f}%"])
for k,v in mu.items(): rows.append(['Multipla 5-10' if k=='multipla' else 'Doppia con basi',v['n'],v['vinte'],e(v['giocato']),('+' if v['saldo']>=0 else '')+e(v['saldo']),f"{v['saldo']/v['giocato']*100:+.0f}%"])
st.append(tbl(rows,[4.5*28.35,2*28.35,2*28.35,2.5*28.35,2.5*28.35,2*28.35]))
st.append(Paragraph('Per stelle (singole giocate)',H3))
rows=[['Stelle','Giocate','Prob. media','Vinte davvero','Saldo']]
for k,v in R['per_stelle'].items(): rows.append([stelle(int(k)),v['n'],pc(v['prob_media']),pc(v['azzeccate']),('+' if v['saldo']>=0 else '')+e(v['saldo'])])
st.append(tbl(rows,[3.5*28.35,2*28.35,2.6*28.35,2.6*28.35,2.4*28.35]))
# ---------- indovinare vs guadagnare
sq=R['scartate_quota_bassa']
st.append(Paragraph('5. Indovinare non è guadagnare',H))
st.append(Paragraph(f"Abbiamo tenuto da parte le previsioni <b>probabili</b> (oltre 50%, almeno 2 stelle) che <b>non</b> abbiamo giocato perché la quota era sotto la quota minima: sono <b>{sq['n']}</b>. Il nostro studio le dava al {pc(sq['prob_media'])} e se ne sono avverate il <b>{pc(sq['azzeccate'])}</b>: il modello ci vedeva giusto. La quota media però era {e(sq['quota_media'])}. Giocandole tutte a 1 € il risultato sarebbe stato {('+' if sq['saldo_se_giocate_1euro']>=0 else '')}{e(sq['saldo_se_giocate_1euro'])} €: si indovina tantissimo e non si guadagna niente. Il controllo sulla quota minima serve a questo.",N))
# ---------- modelli
st.append(Paragraph('6. Cosa sa prevedere il nostro studio (e cosa no)',H))
pole=MOD['pole']; hq=MOD['h2h_quali_compagni']; hs=SIM['h2h_compagni']
rows=[['Previsione','Come va nel 2026 (dati mai visti dal modello)','Giudizio'],
 ['Testa a testa in gara',f"chi diamo avanti arriva davanti nel {hs['acc_simulatore']*100:.0f}% dei casi fra compagni di squadra",'il nostro mercato migliore'],
 ['Primi 5 / primi 10','previsioni più precise della sola griglia di partenza','buono'],
 ['Testa a testa in qualifica',f"{hq['acc']*100:.0f}% in generale, {hq['acc_sopra_70']*100:.0f}% quando il modello è sicuro (n={hq['n_sopra_70']})",'buono (manca un mercato con prezzi)'],
 ['Scuderia in pole / più punti','la favorita del modello fa la pole nel 57% e vince nel 61% dei GP','utile'],
 ['Pole del singolo pilota',f"il nostro favorito fa la pole solo nel {pole['favorito_fa_pole']*100:.0f}% dei GP (chi era più veloce nelle libere: {pole['piu_veloce_libere_fa_pole']*100:.0f}%)",'debole: −1 stella'],
 ['Podio / vincente','la griglia di partenza da sola fa quasi uguale','debole: −1 stella'],
 ['Giro veloce','dipende da chi rientra a fine gara per gomme nuove: è una scelta di strategia, non di velocità','non giocato'],
 ['Safety car / bandiera rossa','vedi sotto','non giocato']]
st.append(tbl(rows,[4*28.35,9.4*28.35,3.6*28.35]))
qq=C[C.tipo.isin(['pole','team_pole'])]; qp=qq[qq.p>=0.5]
st.append(Paragraph('Le scommesse sulle qualifiche',H3))
st.append(Paragraph(f"Le abbiamo valutate in {qq.gp.nunique()} GP (quelli con prezzi di pole e scuderia in pole), decidendo un'ora prima delle qualifiche con i dati di tutte le libere. Nel 2026 il nostro studio è stato \"sicuro\" (oltre 50%) solo {len(qp)} volte, sempre Mercedes in pole: si sono avverate tutte e due, ma il mercato le pagava meno della quota minima (1,47 e 1,54), quindi niente giocata. Il motivo è semplice: con le nuove regole 2026 in qualifica bastano pochi centesimi per cambiare tutto, e dalle libere non si capisce chi farà la pole. Il testa a testa in qualifica fra compagni invece si prevede bene: è il primo mercato da aggiungere quando avremo prezzi in diretta.",N))
st.append(Paragraph('Safety car e bandiera rossa: avevi ragione tu',H3))
s1=SC['sc']; s2=SC['rossa']
st.append(Paragraph(f"Abbiamo ricostruito dai giri di ogni gara 2022-2026 quando è entrata la safety car e quando c'è stata bandiera rossa. Sui circuiti cittadini la safety car entra un po' più spesso ({s1['tasso_cittadini_vs_altri_2022_25']['true']*100:.0f}% delle gare contro {s1['tasso_cittadini_vs_altri_2022_25']['false']*100:.0f}%). Però usare lo storico del singolo circuito per prevedere il 2026 è andato <b>peggio</b> che dire semplicemente \"succede in metà delle gare\" (errore {s1['2026']['circ']:.3f} contro {s1['2026']['media']:.3f}; più basso è meglio). Esempio: il Canada aveva la safety car quasi sempre e nel 2026 non è entrata; Monza di solito no e nel 2026 sì. Per la bandiera rossa vale lo stesso. Conclusione: <b>sono eventi casuali, non li giochiamo</b>.",N))
# ---------- note oneste
st.append(Paragraph('7. Note oneste',H))
for t in ["Le quote sono quelle dei mercati di previsione <b>Polymarket</b> e <b>Kalshi</b>, non quelle dei siti italiani (Snai, Sisal, Eurobet, ...), che per la F1 non sono disponibili gratis nel passato. Per prudenza abbiamo aggiunto 2 centesimi al prezzo di Polymarket (costo di acquisto) e su Kalshi abbiamo usato il prezzo a cui si compra davvero.",
 "Molti testa a testa su Polymarket restano fermi a 50-50 senza scambi: quelli li abbiamo <b>esclusi</b>, perché non sono un prezzo vero. Per questo in alcuni GP (Messico) non c'erano testa a testa giocabili.",
 "I modelli sono costruiti sul 2025 e verificati sul 2026, che non hanno mai visto. Alcune regole però le abbiamo decise <b>dopo</b> aver studiato il 2026: il −1 alle stelle per pole e podio, e il limite di 3 testa a testa per weekend. Il risultato vero va confermato nel 2027 giocando su carta in diretta.",
 f"Il campione è piccolo ({sg['n']} singole e {mu.get('multipla',{}).get('n',0)} multiple). La forchetta da {lo*100:+.1f}% a {hi*100:+.1f}% dice che la stagione poteva anche chiudere in perdita. Più della resa conta che <b>le stelle funzionano</b> e che i testa a testa si prevedono bene.",
 "Il capitale è simulato e nessuna puntata è stata fatta davvero."]:
    st.append(Paragraph('• '+t,N))
# ---------- idee
st.append(Paragraph('8. Idee "da ingegnere" per il 2027 (da provare)',H))
for t in ["<b>Aggiornamenti tecnici:</b> quando una squadra porta un pacchetto nuovo, pesare di più le libere di quel weekend e di meno la forma passata.",
 "<b>Temperatura dell'asfalto:</b> abbiamo già il dato per ogni giro. Idea: alcune macchine consumano di più le gomme con l'asfalto caldo. Se il degrado di un pilota cresce con la temperatura, il sabato e la domenica caldi vanno corretti.",
 "<b>Meteo:</b> se è prevista pioggia, i testa a testa fra un pilota esperto e un debuttante cambiano molto. Polymarket ha anche i mercati \"pioverà?\".",
 "<b>Piste nuove (Madrid) e debuttanti:</b> nessuno storico, quindi meno stelle e più peso alle libere.",
 "<b>Strategia:</b> chi nelle libere fa i giri lunghi con la gomma dura sta preparando una sola sosta. Su piste dove si sorpassa poco è un vantaggio da misurare.",
 "<b>Testa a testa in qualifica e \"miglior pilota della squadra\":</b> il modello li prevede bene. Su Kalshi esistono mercati simili: li aggiungiamo alla raccolta dati in diretta del 2027."]:
    st.append(Paragraph('• '+t,N))
def foot(c,d):
    c.saveState(); c.setFont('DV',7.5); c.setFillColor(colors.grey); c.drawString(28,18,'Ricerca F1 - simulazione su carta, nessun soldo vero'); c.drawRightString(A4[0]-28,18,f'pag. {d.page}'); c.restoreState()
doc=SimpleDocTemplate('f1_stagione_2026_le_nostre_schedine.pdf',pagesize=A4,leftMargin=1.6*28.35,rightMargin=1.6*28.35,topMargin=1.5*28.35,bottomMargin=1.4*28.35,title='F1: stagione 2026, le nostre schedine')
doc.build(st,onFirstPage=foot,onLaterPages=foot); print('ok',roi,lo,hi,p_pos)
