import pandas as pd, json
from reportlab.lib.pagesizes import A4
from reportlab.platypus import KeepTogether, SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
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
st=[P('Basket: classifica dei mercati e prova della regola',ParagraphStyle('t',parent=H1,fontSize=19,leading=23)),
    P('NBA, EuroLeague, Serie A e Serie A2, settembre-dicembre 2026 (695 partite). 7 dicembre 2026, pomeriggio',SM),Spacer(1,6)]
st.append(P('<b>In sintesi.</b> (1) Come nel calcio, <b>nessun mercato del basket conviene giocato sempre</b>: con la quota migliore fra i tuoi 7 siti si perde dal 4% (testa a testa) all\'8-9% (Serie A2, handicap e totali dei tempi). '
 '(2) <b>La regola di stamattina ha superato la prova</b>: l\'avevo fissata sul calcio, l\'ho applicata senza ritocchi al basket, che è uno sport diverso con dati mai usati prima, e dà <b>lo stesso risultato</b>: +1,3% su 792 giocate (calcio +1,2% su 128). È il primo risultato positivo del progetto che si ripete su dati nuovi. '
 '(3) L\'ipotesi "Under NBA a inizio stagione" <b>non si vede nei prezzi</b>.',BOX))
st.append(P('1. La regola su dati nuovi',H1))
st.append(P('Regola: giocare solo quando, 3 ore prima, la quota di un tuo sito supera di oltre l\'1% il prezzo giusto di Pinnacle. Le barre mostrano il guadagno atteso misurato sulla chiusura di Pinnacle, per soglie diverse; sotto ogni valore c\'è il numero di giocate.'))
st.append(Image('fig_basket.png',width=16.5*cm,height=6.6*cm))
st.append(tbl([['Soglia 1%','Giocate','Partite','Guadagno atteso','IC 95%','Quota media'],
 ['Calcio Serie A, gen-dic 2026','128','79','+1,2%','da +0,6% a +1,7%','1,69'],
 ['Basket, set-dic 2026','792','364','+1,3%','da +0,9% a +1,6%','1,94'],
 ['   di cui NBA / EuroLeague / Serie A','570 / 151 / 68','-','-','-','-']],[5.2*cm,2.6*cm,1.8*cm,2.6*cm,3.2*cm,2.2*cm],fills=[(2,GREEN)]))
st.append(P('<b>Come funziona:</b> 3 ore prima la quota del tuo sito è in media l\'1,7% sopra il prezzo giusto. Fino alla partenza Pinnacle si corregge un po\' verso il tuo sito, ma ne resta circa tre quarti: +1,2-1,3% alla chiusura. In pratica alcuni siti italiani aggiornano tardi le quote su NBA, EuroLeague e Serie A, e i più lenti sono Eurobet, Goldbet e Sisal.'))
st.append(P('<b>Le cautele, da partner critico:</b> (a) anche nel basket il vantaggio <b>cala nel tempo</b>: ottobre +1,5%, novembre +1,1%, dicembre +0,6% su poche giocate. Lo stesso calo si è visto nel calcio, forse perché i siti si allineano man mano che la stagione va avanti. (b) Il CLV misura il prezzo, non i soldi vinti: il guadagno vero oscilla molto di più. (c) Su NBA ed EuroLeague le giocate sono circa 110 al mese: con 20 euro a giocata sono circa 30 euro di guadagno atteso al mese, prima dei limiti che i siti mettono a chi vince. (d) Serve un controllo automatico prima delle partite, che oggi non abbiamo (vedi sotto).'))
st.append(KeepTogether([P('2. Classifica dei mercati del basket (quota migliore, sempre)',H1),tbl([['Mercato','NBA','EuroLeague','Serie A','Serie A2'],
 ['Testa a testa (vincente)','-4,3% (margine 6,2%)','-4,3% (6,2%)','-4,0% (6,7%)','-6,2% (9,5%)'],
 ['Totale punti (partita)','-4,8% (8,0%)','-4,6% (8,0%)','-4,8% (7,6%)','-8,4% (10,6%)'],
 ['Handicap (partita)','-5,4% (8,0%)','-5,1% (8,0%)','-5,0% (7,9%)','-7,9% (10,6%)'],
 ['Totale punti squadra','-5,6/-6,3% (9%)','-','-','-'],
 ['Totale punti 1 tempo','-5,7% (8,1%)','-6,7% (9,0%)','-6,9% (9,0%)','-8,7% (10,2%)'],
 ['Handicap 1 tempo','-8,8% (11,0%)','-7,3% (7,4%)','-7,8% (8,8%)','-8,4% (9,6%)']],[4.6*cm,3.4*cm,3*cm,3*cm,3.6*cm])]))
st.append(P('Tra parentesi il margine mediano dei tuoi siti. La <b>Serie A2, la lega meno seguita, è la più cara</b> (margini 10-11%) e i tuoi siti vi sono quasi sempre allineati tra loro: per ora la regola non trova occasioni (solo 3). Anche nel basket "meno seguito" significa più caro, non più sbagliato.',SM))
st.append(P('3. Under NBA a inizio stagione',H1))
st.append(P('Settimana per settimana dal 20 ottobre, Over e Under perdono lo stesso (circa -5% contro la chiusura) e Pinnacle mette l\'Under al 49-51%: <b>nei prezzi non c\'è un favore per l\'Under nelle prime settimane</b>. Se l\'errore fosse anche nella chiusura, servirebbero i punteggi finali. Una fonte gratuita c\'è (sporting-events.org, file CSV), ma da qui non riesco a scaricarla. Lo riprendo solo se decidiamo che vale la pena.'))
st.append(P('4. Cosa propongo',H1))
st.append(tbl([['Passo','Costo','Perché'],
 ['Verifica "dal vivo" della regola per 4 settimane: ogni notte, sulle partite giocate, registro cosa avrebbe scelto (solo dati delle 3 ore prima)','Gratis, lo faccio io','Controllo su partite future, senza soldi'],
 ['Se regge: avviso automatico prima delle partite (quote dei tuoi siti + Pinnacle 3 ore prima)','Probabilmente un piano a pagamento (es. odss-api Hobby, 19 euro al mese + IVA); prima ti porto costi e alternative gratuite','Senza avviso la regola non si può usare'],
 ['Prova con importi minimi, solo dopo il tuo via','Decidi tu','Unico modo per vedere i limiti dei siti']],[7.5*cm,5*cm,5.1*cm],fills=[(1,GREEN),(2,AMB),(3,AMB)]))
def foot(c,d):
    c.setFont('Helvetica',8); c.setFillColor(colors.grey); c.drawString(2*cm,1.2*cm,'Progetto inefficienze bookmaker ADM - Basket'); c.drawRightString(19*cm,1.2*cm,f'pag. {d.page}')
SimpleDocTemplate('basket_mercati_e_regola.pdf',pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.8*cm,title='Basket: mercati e regola').build(st,onFirstPage=foot,onLaterPages=foot)
