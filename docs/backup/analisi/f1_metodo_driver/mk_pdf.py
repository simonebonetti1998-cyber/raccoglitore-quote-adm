import json
from reportlab.lib.pagesizes import A4
from reportlab.platypus import PageBreak, SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
NAVY=colors.HexColor('#1F3A5F'); LIGHT=colors.HexColor('#EEF3F8'); GREEN=colors.HexColor('#E6F2E6'); RED=colors.HexColor('#FDECEA'); AMB=colors.HexColor('#FFF4D6')
ss=getSampleStyleSheet()
B=ParagraphStyle('b',parent=ss['BodyText'],fontName='Helvetica',fontSize=10.3,leading=14,spaceAfter=6)
H1=ParagraphStyle('h1',parent=ss['Heading1'],fontName='Helvetica-Bold',fontSize=14.5,textColor=NAVY,spaceBefore=9,spaceAfter=5)
SM=ParagraphStyle('sm',parent=B,fontSize=8.4,leading=10.8)
HW=ParagraphStyle('hw',parent=SM,textColor=colors.white,fontName='Helvetica-Bold')
BOX=ParagraphStyle('box',parent=B,backColor=LIGHT,borderPadding=8,borderColor=NAVY,borderWidth=0.6,spaceBefore=6,spaceAfter=10)
P=lambda t,s=B: Paragraph(t,s)
def tbl(data,w,fills=()):
    t=Table([[Paragraph(str(c),HW if i==0 else SM) for c in r] for i,r in enumerate(data)],colWidths=w)
    st=[('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#BBBBBB')),('BACKGROUND',(0,0),(-1,0),NAVY),('VALIGN',(0,0),(-1,-1),'TOP')]
    for r,c in fills: st.append(('BACKGROUND',(0,r),(-1,r),c))
    t.setStyle(TableStyle(st)); return t
st=[P('F1: il metodo del Driver ricostruito dai dati',ParagraphStyle('t',parent=H1,fontSize=19,leading=23)),
    P('Ogni giro di libere, qualifiche e gara 2025-2026 (126.000 giri, 47 GP) e i prezzi ora per ora di Kalshi, 8 GP 2026 da Singapore ad Abu Dhabi. 9 dicembre 2026',SM),Spacer(1,5)]
st.append(P('<b>In sintesi.</b> Ho ricostruito un modello "stile DriverTech" che usa gli stessi dati del Driver: passo sui giri lunghi, <b>usura delle gomme</b>, giro teorico dai settori, velocità massima, forma e affinità con la pista. '
 '(1) Dopo le libere il modello prevede meglio della sola forma (testa a testa indovinati 77,7% contro 74,0%). Dopo le qualifiche batte anche la griglia (79,9% contro 79,0%). '
 '(2) <b>La scoperta più utile:</b> dopo le qualifiche i prezzi di Kalshi si aggiornano <b>lentamente</b>. Nelle ore successive si spostano verso il modello, in tutte le 8 gare: +27% di valore sul prezzo finale (intervallo 18-39%). È lo stesso schema delle quote del Driver che "crollavano". '
 '(3) Sui risultati veri il +21% <b>non è ancora significativo</b>: 8 gare sono poche, e Kalshi non è un sito italiano. Va verificato dal vivo da marzo.',BOX))
st.append(P('1. Cosa sappiamo del Driver (fonti pubbliche)',H1))
st.append(P('È un ingegnere. Pubblica analisi e pronostici <b>dal giovedì</b> e li aggiorna dopo ogni sessione. Il suo software DriverTech produce 45+ grafici per sessione, pronti un\'ora dopo la bandiera a scacchi: strategia gara, mappatura motore, confronto piloti, meteo con temperatura dell\'asfalto. Gioca su ogni mercato: podio, primi 5/7/10, testa a testa, vincente di gruppo. '
 '<b>La nostra lettura:</b> il suo vantaggio è leggere i dati delle sessioni prima che il mercato li incorpori. Le quote poi crollano perché i bookmaker si correggono, e anche perché lo seguono 60.000 persone.'))
st.append(P('2. Cosa muove le quote (Kalshi, 8 Gran Premi)',H1))
st.append(tbl([['Fatto','Numeri'],
 ['Movimenti grossi del vincente (+15 punti di probabilità)','8 in 8 gare; 5 già prima delle qualifiche (cioè dopo le libere)'],
 ['Testa a testa: favorito all\'apertura','Vince il 72% a prezzo medio 0,69 (+4,7%); gli sfavoriti perdono il 34%'],
 ['Sfavoriti nel vincente (prezzo 5-20%)','Vincono il 6,7%: pagati troppo poco, come nel calcio'],
 ['Dopo le qualifiche','Il prezzo continua a muoversi per ore, nella direzione del modello']],[8*cm,9.6*cm]))
st.append(KeepTogether([P('3. Il modello "stile DriverTech"',H1),Image('fig_modello.png',width=16.6*cm,height=6.3*cm),
 P('Costruito sul 2025, verificato sul 2026 (4.578 coppie di piloti). Le variabili che pesano di più sono l\'<b>usura delle gomme sui giri lunghi</b> e il <b>giro teorico</b> (somma dei migliori settori). Il passo grezzo pesa poco: ecco perché il primo tentativo di ieri non funzionava.',SM)]))
st.append(P('4. Il test decisivo: modello contro mercato, nello stesso momento',H1))
st.append(tbl([['Momento','Chi prevede meglio','Regola: modello oltre il prezzo +10%','Valore sul prezzo finale','Resa sui risultati'],
 ['Dopo le libere (prima delle qualifiche)','Mercato leggermente meglio; la media dei due è meglio di entrambi','78 giocate in 8 GP, prezzo medio 0,42','+3,6% (da -10% a +21%)','+30% (da -17% a +94%): fortuna, non prova'],
 ['Dopo le qualifiche (+2 ore)','<b>Modello</b> (errore 0,072 contro 0,080)','90 giocate in 8 GP, prezzo medio 0,45','<b>+27% (da +18% a +39%)</b>','+21% (da -7% a +59%)']],[3.4*cm,3.8*cm,3.6*cm,3.2*cm,3.6*cm],fills=[(2,GREEN)]))
st.append(P('Prezzi presi a metà fra domanda e offerta, solo quando la forbice è al massimo 10 centesimi. Intervalli al 95% ricampionando le gare.',SM))
st.append(P('5. Conclusioni oneste',H1))
st.append(P('<b>Cosa regge:</b> dopo le qualifiche il mercato digerisce le informazioni in ore, non in minuti, e un modello che le elabora subito lo anticipa in tutte le 8 gare. È lo stesso tipo di vantaggio del Driver. '
 '<b>Cosa non sappiamo ancora:</b> (a) 8 gare sono poche e le giocate dello stesso weekend non sono indipendenti; (b) Kalshi è un mercato americano: i siti italiani potrebbero aggiornarsi più in fretta o più lentamente; '
 '(c) ho provato due modi di leggere il prezzo (ultimo scambio e metà forbice), e anche questo è una piccola scelta a posteriori. '
 'Per questo la regola resta <b>da verificare dal vivo</b>, senza soldi, prima di qualsiasi giocata.'))
st.append(P('6. Prossimi passi',H1))
st.append(tbl([['Passo','Quando'],
 ['Polymarket: lo storico più lungo (2024-2026) è in download, poi ripeto il test su più gare','Questa settimana'],
 ['Modello: aggiungo temperatura dell\'asfalto, vento e pioggia; testa a testa fra compagni; "vincente di gruppo"','Inverno'],
 ['Raccolta automatica dei prezzi Kalshi e Polymarket ogni ora nei weekend di gara','Da marzo 2027'],
 ['Quote F1 dei siti italiani: decidere su OddsPapi a pagamento (preventivo da chiedere) per confrontare anche i tuoi siti','Quando vuoi'],
 ['Verifica dal vivo: dopo ogni qualifica il modello indica le giocate, registrate prima della gara','Da marzo 2027']],[13*cm,4.6*cm]))
st.append(PageBreak())
st.append(P('7. Aggiornamento del 9 dicembre: Polymarket e una correzione importante',H1))
st.append(P('Ho scaricato da Polymarket anche il mercato "podio" di 19 Gran Premi 2026. Poi ho rifatto il test con il prezzo letto a 2, 4 e 6 ore dalla qualifica: i prezzi sono orari, quindi a "+2 ore" il prezzo può essere ancora quello di durante o subito dopo la sessione.',B))
st.append(tbl([['Prezzo letto','Mercato','Chi prevede meglio (errore)','Giocate','Valore sul prezzo finale','Resa sui risultati'],
 ['+2 ore','Polymarket, 19 GP','Modello 0,072 contro 0,098','42','+38% (da +24% a +49%)','+33% (da -14% a +95%)'],
 ['+4 ore','Polymarket, 19 GP','Modello 0,072 contro 0,075','45','+5% (da -3% a +13%)','0% (non significativo)'],
 ['+6 ore','Polymarket, 19 GP','Modello 0,072 contro 0,075','50','+4% (da -2% a +11%)','+5% (non significativo)'],
 ['+4 ore','Kalshi, 8 GP','Modello 0,072 contro 0,076','92','+11%','+17%'],
 ['+6 ore','Kalshi, 8 GP','Modello 0,072 contro 0,076','87','+13%','+26%']],[2*cm,3*cm,3.8*cm,1.6*cm,3.6*cm,3.6*cm],fills=[(1,AMB),(2,RED),(3,RED)]))
st.append(P('<b>Correzione onesta:</b> il +27% delle sezioni precedenti era gonfiato dal momento in cui leggevo il prezzo. Gran parte dell\'aggiustamento avviene <b>nelle prime 2-3 ore dopo la qualifica</b>. A 4-6 ore Polymarket ha già quasi raggiunto il modello (+4/5%, non significativo); su Kalshi, più piccolo, resta un ritardo (+11/13%) su 8 gare. '
 '<b>Cosa significa:</b> la "finestra" stile Driver esiste, ma è <b>breve</b>. Serve agire subito dopo la qualifica, con dati minuto per minuto, che raccoglieremo dal vivo da marzo. Per ora nessuna regola è dimostrata.',B))
def foot(c,d):
    c.setFont('Helvetica',8); c.setFillColor(colors.grey); c.drawString(2*cm,1.2*cm,'Progetto inefficienze bookmaker ADM - F1 metodo Driver'); c.drawRightString(19*cm,1.2*cm,f'pag. {d.page}')
SimpleDocTemplate('f1_metodo_driver.pdf',pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.5*cm,bottomMargin=1.8*cm,title='F1: il metodo del Driver ricostruito dai dati').build(st,onFirstPage=foot,onLaterPages=foot)
