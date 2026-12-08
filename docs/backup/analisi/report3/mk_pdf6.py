from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
NAVY=colors.HexColor('#1F3A5F'); LIGHT=colors.HexColor('#EEF3F8'); GREEN=colors.HexColor('#E6F2E6'); RED=colors.HexColor('#FDECEA'); AMB=colors.HexColor('#FFF4D6')
ss=getSampleStyleSheet()
B=ParagraphStyle('b',parent=ss['BodyText'],fontName='Helvetica',fontSize=10.5,leading=14.5,spaceAfter=6)
H1=ParagraphStyle('h1',parent=ss['Heading1'],fontName='Helvetica-Bold',fontSize=15,textColor=NAVY,spaceBefore=10,spaceAfter=6)
SM=ParagraphStyle('sm',parent=B,fontSize=8.5,leading=11)
HW=ParagraphStyle('hw',parent=SM,textColor=colors.white,fontName='Helvetica-Bold')
BOX=ParagraphStyle('box',parent=B,backColor=LIGHT,borderPadding=8,borderColor=NAVY,borderWidth=0.6,spaceBefore=6,spaceAfter=10)
P=lambda t,s=B: Paragraph(t,s)
def tbl(data,w,fills=None):
    t=Table([[Paragraph(str(c),HW if i==0 else SM) for c in r] for i,r in enumerate(data)],colWidths=w)
    st=[('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#BBBBBB')),('BACKGROUND',(0,0),(-1,0),NAVY),('VALIGN',(0,0),(-1,-1),'TOP')]
    for (r,c) in (fills or []): st.append(('BACKGROUND',(0,r),(-1,r),c))
    t.setStyle(TableStyle(st)); return t
st=[P('Cinque metodi a confronto',ParagraphStyle('t',parent=H1,fontSize=21,leading=25)),
    P('Serie A di calcio, 331 partite (dic 2025 - dic 2026), tutte le variazioni di quota dei tuoi 7 siti e di Pinnacle. 7 dicembre 2026, sera',SM),Spacer(1,6)]
st.append(P('<b>In sintesi.</b> Ho provato sui dati quattro metodi diversi dal "valore", compresi i tuoi due, e ho avviato il quinto. '
 'Le quote appena pubblicate, il trading prima della partita e le squadre popolari <b>non funzionano</b>. Le surebet esistono, ma sono <b>rare</b>. '
 'Il motivo è uno solo: anche prendendo la quota migliore fra i tuoi siti, il margine è di circa il 6%, mentre in 3 giorni la quota di Pinnacle si sposta in media di circa 2,5 punti di probabilità. '
 'Chi si limita a scegliere il momento giusto non recupera il margine: bisogna conoscere la probabilità vera meglio del bookmaker. Per questo il quinto metodo, le scommesse sui giocatori NBA, è il più promettente.',BOX))
st.append(Image('fig_metodi.png',width=16.5*cm,height=6.4*cm))
st.append(P('Resa media per 100 euro, misurata contro il prezzo giusto di Pinnacle alla partenza. Quote fra 1,30 e 2,50, mercati sbagliati scartati, intervalli raggruppati per partita.',SM))
st.append(P('La tabella',H1))
st.append(tbl([['Metodo','Cosa ho misurato','Risultato','Verdetto','Prossimo passo'],
 ['1. Quote appena pubblicate','Prima quota di ogni sito (in media 7 giorni prima) contro la chiusura','-3,9% su 9.012 quote. Il 30% esce prima di Pinnacle, ma proprio quelle rendono peggio: -4,6%','<b>No</b>. I siti italiani aprono con prezzi prudenti, non "sbagliati"','Nessuno'],
 ['2. Trading prima della partita','Punta alla quota migliore 3, 2 o 1 giorno prima, banca alla chiusura su Betfair (spread 1%, commissione 4,5%)','Esci in guadagno solo nel 18% dei casi; resa media -4,8%. Un calo di quota di oltre il 10% capita meno di 1 volta su 100','<b>No</b> con le quote dei bookmaker','Prevedere i movimenti: con segnali semplici niente (correlazione 0,03 in sviluppo, 0,00 in verifica)'],
 ['3. Surebet tra i tuoi siti','Somma delle quote migliori sotto 1 a 72, 48, 24 e 3 ore','Esistono nell\'1,6% dei mercati a 3 ore (29 casi in un anno), con resa media del 2,9%; a 3 giorni lo 0,3%','<b>Esiste ma è rara</b>, ed è il metodo che fa limitare il conto più in fretta','Rifare il conto con tutti i 16 listini dei tuoi 18 siti'],
 ['4. Squadre popolari','1X2 su Juve, Inter, Milan, Napoli, Roma contro le altre, a parità di quota','Popolari -3,2%, altre -3,7%. Casa -3,6%, trasferta -3,1%','<b>No</b>: i siti non le "gonfiano"','Nessuno'],
 ['5. Giocatori NBA','Catalogo: 440 mercati (punti, rimbalzi, assist, triple, combinazioni)','Censimento delle ultime 2 settimane NBA lanciato stasera','<b>Da vedere</b>','Confronto con Pinnacle, poi modello nostro con le statistiche dei giocatori']],
 [2.9*cm,3.9*cm,4.3*cm,3.2*cm,3.3*cm],fills=[(1,RED),(2,RED),(3,AMB),(4,RED),(5,GREEN)]))
st.append(P('Cosa ne ricavo',H1))
st.append(P('(1) <b>Scegliere il momento giusto non basta</b>, che sia entrare presto, fare trading o seguire il mercato. Il margine dei siti italiani è più grande dei movimenti tipici delle quote. '
 '(2) Un metodo vincente deve sapere <b>qualcosa che il bookmaker non sa</b>, cioè un modello migliore del suo, in mercati dove lui lavora con meno cura. Oppure deve sfruttare le occasioni in cui il bookmaker regala margine di proposito (quote maggiorate, promozioni). '
 '(3) Per questo i prossimi tre filoni in parallelo sono: <b>giocatori NBA</b> (dati in arrivo), <b>quote maggiorate e promozioni</b> dei tuoi siti (da censire) e <b>modello F1</b> (inverno, prova da marzo). '
 'Il trading su exchange "puro", cioè punta e banca entrambe sull\'exchange, richiede lo storico di Betfair, che oggi non abbiamo: se ti interessa, verifico l\'accesso gratuito.'))
def foot(c,d):
    c.setFont('Helvetica',8); c.setFillColor(colors.grey); c.drawString(2*cm,1.2*cm,'Progetto inefficienze bookmaker ADM - Cinque metodi a confronto'); c.drawRightString(19*cm,1.2*cm,f'pag. {d.page}')
SimpleDocTemplate('cinque_metodi_a_confronto.pdf',pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.8*cm,title='Cinque metodi a confronto').build(st,onFirstPage=foot,onLaterPages=foot)
