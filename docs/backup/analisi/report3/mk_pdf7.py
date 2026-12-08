from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
NAVY=colors.HexColor('#1F3A5F'); LIGHT=colors.HexColor('#EEF3F8'); GREEN=colors.HexColor('#E6F2E6'); RED=colors.HexColor('#FDECEA'); AMB=colors.HexColor('#FFF4D6'); GREY=colors.HexColor('#F0F0F0')
ss=getSampleStyleSheet()
B=ParagraphStyle('b',parent=ss['BodyText'],fontName='Helvetica',fontSize=10.5,leading=14.5,spaceAfter=6)
H1=ParagraphStyle('h1',parent=ss['Heading1'],fontName='Helvetica-Bold',fontSize=15,textColor=NAVY,spaceBefore=10,spaceAfter=6)
SM=ParagraphStyle('sm',parent=B,fontSize=8.3,leading=10.6)
HW=ParagraphStyle('hw',parent=SM,textColor=colors.white,fontName='Helvetica-Bold')
BOX=ParagraphStyle('box',parent=B,backColor=LIGHT,borderPadding=8,borderColor=NAVY,borderWidth=0.6,spaceBefore=6,spaceAfter=10)
P=lambda t,s=B: Paragraph(t,s)
def tbl(data,w,fills=None):
    t=Table([[Paragraph(str(c),HW if i==0 else SM) for c in r] for i,r in enumerate(data)],colWidths=w,repeatRows=1)
    st=[('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#BBBBBB')),('BACKGROUND',(0,0),(-1,0),NAVY),('VALIGN',(0,0),(-1,-1),'TOP')]
    for (r,c) in (fills or []): st.append(('BACKGROUND',(0,r),(-1,r),c))
    t.setStyle(TableStyle(st)); return t
st=[P('Catalogo dei metodi: prima tornata',ParagraphStyle('t',parent=H1,fontSize=21,leading=25)),
    P('15 metodi provati fra il 7 e l\'8 dicembre 2026 su: quote dei tuoi siti e di Pinnacle (Serie A, basket, giocatori NBA) e 25 anni di risultati e quote di 38 campionati (238.000 partite)',SM),Spacer(1,6)]
st.append(P('<b>In sintesi.</b> Su 15 metodi, <b>10 sono scartati</b>, 2 rimandati per mancanza di dati e <b>3 restano in gara</b>. '
 '(1) <b>Scommesse sui giocatori NBA:</b> i tuoi siti non sono d\'accordo tra loro e, dove c\'è un riferimento, si trova +3,5%. È il più promettente. '
 '(2) <b>Favorita in trasferta in Serie A</b> (quote 1,30-2,50): dal 2019 vince il 58% a quota media 1,91, con resa +7,9% su 882 partite. È il tuo profilo "55% a quota 2", ma potrebbe essere in parte fortuna (vedi sotto). '
 '(3) <b>Pareggio nelle partite equilibrate:</b> la "paura del pareggio" esiste, ma con le quote normali non basta a guadagnare. '
 'Nessuno dei tre è ancora un metodo: sono <b>candidati da verificare su partite future</b>.',BOX))
st.append(P('La tabella completa',H1))
R=[['#','Metodo','Come l\'ho provato','Risultato','Verdetto']]
rows=[
 ('1','Giocatori NBA (punti, rimbalzi, assist...)','93 partite, 6 tuoi siti, chiusura Pinnacle','Giocate sempre -7%. Siti in disaccordo: differenza mediana 7,8%, in un caso su 10 oltre il 29%. Sopra il giusto di oltre il 2%: <b>+3,5%</b> su 323 giocate, stabile nelle due settimane','IN GARA',GREEN),
 ('2','Favorita in trasferta, Serie A','Risultati reali, quota media di mercato, 2000-2026','Prima del 2019: circa 0%. Dal 2019: <b>+7,9%</b> su 882 partite, vinte il 58% a quota 1,91. Positiva in 5 stagioni su 7','IN GARA (con cautela)',GREEN),
 ('3','"Paura del pareggio" (Lezana 2026)','Pareggio quando le due squadre si equivalgono, 38 campionati','Perde meno del pareggio qualsiasi (-3,7% contro -6,3% dal 2019), ma resta negativo. Con la quota migliore fra decine di siti +1,4%, non significativo','IN GARA, debole',AMB),
 ('4','Regola "quota sopra il giusto 3 ore prima"','Calcio e basket, chiusura Pinnacle','+1,2% / +1,3%, in calo nel tempo','SCARTATO (piccolo, rischio limiti)',RED),
 ('5','Quote appena pubblicate','Prima quota di ogni sito, Serie A','-3,9%; quelle uscite prima di Pinnacle -4,6%','SCARTATO',RED),
 ('6','Trading prima della partita','Entra 1-3 giorni prima, esci alla chiusura','In guadagno solo il 18% delle volte; media -4,8%','SCARTATO',RED),
 ('7','Surebet fra i tuoi siti','Quote migliori sommate','1,6% dei mercati, +2,9% quando c\'è; rischio limiti massimo','SCARTATO (raro)',RED),
 ('8','Squadre popolari','1X2 a parità di quota','Popolari -3,2%, altre -3,7%','SCARTATO',RED),
 ('9','Handicap asiatico a quarti di linea (Hegarty-Whelan 2024)','Risultati reali, 38 campionati','Quarti -3,3%, interi -2,1/-3,3%, mezzi -1,8/-5,7%: tutti in linea con il margine','SCARTATO',RED),
 ('10','Fine stagione: motivata contro senza obiettivi','Classifiche ricostruite, ultime 5 giornate','-5,9% prima del 2019, -4,8% dopo: il mercato ne tiene già conto','SCARTATO',RED),
 ('11','NBA: squadra alla seconda partita in due giorni','Quote dei tuoi siti contro Pinnacle','Nessuna differenza (-6,0% contro -5,3%): i siti italiani si adeguano a Pinnacle','SCARTATO sui prezzi',RED),
 ('12','Angoli con modello nostro','Serie A, 193 partite','Modello simile alle quote; CLV -3,5%','SCARTATO per ora',RED),
 ('13','Tipo di scommessa "più conveniente"','102 mercati Serie A, 6 tornei di basket','Tutti negativi, dal -2,4% al -9%','SCARTATO',RED),
 ('14','Cartellini e arbitro','Serve la designazione degli arbitri','Nessuna fonte gratuita raggiungibile da qui','RIMANDATO',GREY),
 ('15','Bet builder (combinate sulla stessa partita)','Servono le quote delle combinate','I dati che ho non le contengono: si vedono solo sui siti','RIMANDATO',GREY)]
fills=[]
for k,r in enumerate(rows,1): R.append(list(r[:5])); fills.append((k,r[5]))
st.append(tbl(R,[0.85*cm,3.55*cm,3.5*cm,6.2*cm,3.3*cm],fills))
st.append(P('Rese misurate sui risultati veri (metodi 2, 3, 9, 10) oppure contro il prezzo giusto di Pinnacle alla chiusura (gli altri). Quote 1,30-2,50. Per i metodi storici: sviluppo fino al 2018, verifica dal 2019.',SM))
st.append(KeepTogether([P('Il candidato a sorpresa: favorita in trasferta in Serie A',H1),
 Image('fig_trasferta.png',width=16.5*cm,height=6.2*cm),
 P('Resa per stagione puntando sempre sulla squadra ospite quando è favorita (quota 1,30-2,50), alla quota media di mercato.',SM)]))
st.append(P('<b>Perché è interessante:</b> l\'avevamo già notato a dicembre su altri dati (handicap asiatico sulla favorita in trasferta). È il profilo che cerchi, 58% di vincite a quota circa 1,90. Nelle stagioni recenti è positiva quasi sempre. '
 '<b>Perché non ci credo ancora:</b> fra 38 campionati la Serie A è proprio il migliore, e il migliore su 38 è sempre un po\' "fortunato". Prima del 2019 la stessa regola dava zero. Il margine d\'errore è di circa ±6 punti. '
 'Una spiegazione possibile c\'è: le stagioni senza pubblico e un fattore campo in calo in Italia, che il mercato forse sconta in ritardo. Va però provata su partite che non abbiamo ancora visto.'))
st.append(P('Cosa faccio adesso',H1))
st.append(tbl([['Filone','Prossimo passo','Quando'],
 ['Giocatori NBA','Censimento ogni settimana; fonte gratuita delle statistiche dei giocatori con termini che lo permettono; primo modello su minuti e ruolo','Questa settimana'],
 ['Favorita in trasferta Serie A','Verifica dal vivo da questo weekend: registro ogni partita prima del calcio d\'inizio, con le quote dei tuoi siti. Mi serve una fonte gratuita dei risultati 2026-27','Da sabato'],
 ['Pareggio equilibrato','Stessa verifica, con le quote migliori dei tuoi 18 siti','Da sabato'],
 ['Seconda tornata del catalogo','Quote maggiorate e promozioni, sport minori (freccette, tennis tavolo, calcio femminile), F1, bet builder','Prossimi giorni']],[4.2*cm,9.6*cm,3.6*cm]))
def foot(c,d):
    c.setFont('Helvetica',8); c.setFillColor(colors.grey); c.drawString(2*cm,1.2*cm,'Progetto inefficienze bookmaker ADM - Catalogo dei metodi'); c.drawRightString(19*cm,1.2*cm,f'pag. {d.page}')
SimpleDocTemplate('catalogo_metodi_prima_tornata.pdf',pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.8*cm,title='Catalogo dei metodi: prima tornata').build(st,onFirstPage=foot,onLaterPages=foot)
