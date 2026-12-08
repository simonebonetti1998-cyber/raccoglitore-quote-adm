import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether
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
st=[P('Rapporto R0 - Aggiornamento 2',ParagraphStyle('t',parent=H1,fontSize=20,leading=24)),P('6 dicembre 2026, mattina',SM),Spacer(1,6)]
st.append(P('<b>In sintesi.</b> (1) La raccolta automatica funziona: storico di Serie A completo (327 partite, 14,6 milioni di variazioni di quota) e, da oggi, anche il <b>tennis</b> (453 partite, quasi tutte Challenger e ITF). '
 '(2) Il modello Elo <b>non batte</b> i bookmaker nel tennis ATP principale: risultato negativo ma chiaro. '
 '(3) Nel tennis minore i tuoi 16 listini sono in <b>disaccordo il doppio</b> che nel calcio: è il terreno giusto per la tua ipotesi. '
 '(4) Per sapere chi ha ragione esiste una scorciatoia che può dare una risposta <b>in giorni, non in mesi</b> (sezione 5).',BOX))

st.append(P('1. Stato della raccolta',H1))
st.append(tbl([['Fonte','Cosa raccoglie','Quando','Stato'],
 ['OddsPapi (storico)','Ogni variazione di quota di 9 listini ADM + Pinnacle, Serie A, gen-dic 2026','Ogni notte le partite appena giocate','OK - 327 partite, 14,6 mln righe, 115 MB'],
 ['odss-api (correnti)','Calcio (1X2, O/U, GG/NG, handicap, doppia chance) e tennis (testa a testa, game, set), 46 bookmaker ADM','Una volta al giorno, 17:17','OK - Ultima raccolta: 1.730 partite di calcio + 453 di tennis'],
 ['Budget gratuito odss-api','500 richieste/mese, tetto prudente 460','~13 a raccolta','55 usate; stima fine mese ~380']],
 [3.2*cm,6.8*cm,3.4*cm,4.2*cm]))
st.append(P('Problemi trovati e risolti stanotte: la fonte permette di scaricare solo le variazioni per 10 minuti (ora si scarica tutto una volta al giorno); il piano gratuito di OddsPapi arriva indietro di circa un anno (le partite di agosto-dicembre 2025 non ci sono).',SM))

st.append(P('2. Test tennis: un modello Elo batte i bookmaker?',H1))
st.append(P('<b>Dati:</b> 47.671 partite ATP 2000-2018 (manca il 2014) con risultati e quote Bet365 e Pinnacle. <b>Modello:</b> punteggio Elo generale + Elo per superficie. Scelte fatte solo sul periodo 2003-10, verifica sul 2011-13, giudizio finale sul 2015-18, mai toccato prima. Ritiri e walkover esclusi dalle scommesse.'))
st.append(Image('report2/fig_tennis.png',width=16.5*cm,height=6.4*cm))
st.append(P('<b>Risultato:</b> l\'Elo sbaglia più delle quote e non aggiunge nulla a Pinnacle (peso statistico praticamente zero in tutti i periodi). Puntare dove l\'Elo "vede valore" perde il 10,5% sul test, perché si finisce proprio sulle partite in cui il modello sbaglia. <b>Da sapere:</b> nel tennis puntare sempre sullo sfavorito costa il 13%, sempre sul favorito solo il 3,4%: le quote alte sono molto più care per lo scommettitore.'))
st.append(P('<b>Cosa non dimostra:</b> che il tennis minore sia efficiente. Challenger e ITF non sono nei dati gratuiti, quindi la tua ipotesi è ancora aperta.',SM))

st.append(P('3. Dove i tuoi 16 listini non sono d\'accordo',H1))
st.append(Image('report2/fig_disaccordi.png',width=16.5*cm,height=8*cm))
st.append(P('Per ogni partita confronto la probabilità che ciascuno dei tuoi listini dà allo stesso esito, dopo aver tolto il margine. Nel <b>tennis Challenger quasi 1 partita su 3</b> ha siti che differiscono di oltre 5 punti percentuali; nel calcio succede soprattutto in <b>Serie D e Serie C</b>, mai in Serie A o Champions. Esempi di oggi: Malacarne-Aguilar Cardozo (Challenger Brasile, 9 punti di differenza), Seravezza Pozzi-Scandicci (Serie D, 9 punti).'))
st.append(P('<b>Attenzione:</b> disaccordo non vuol dire guadagno. Vuol dire che <i>almeno un sito sbaglia</i>; il passo successivo è capire <i>quale</i>.',SM))

st.append(P('4. Lezioni di ieri sera',H1))
st.append(tbl([['Errore','Causa','Contromisura'],
 ['Perth Glory a 4,20 indicata come anomalia','La fonte ha messo la quota della partita femminile sotto quella maschile','Scarto automatico dei listini lontani dal consenso su tutti gli esiti (9 casi nel calcio)'],
 ['Stessa partita con nomi diversi (Stoccarda/Stuttgart)','La fonte non unisce sempre gli eventi','Unione per orario, nomi e quote: da 3 a 7 listini confrontabili per partita'],
 ['Hoffenheim-Bayern a 6,00','Verificato da te: la partita c\'è, ma è su un sito che non userai','Analisi filtrate sui tuoi 16 listini']],[5*cm,6*cm,6.6*cm]))

st.append(P('5. Come accorciare i tempi: il piano a 4 settimane',H1))
st.append(P('Hai ragione che il tempo conta: meglio scoprire in un mese se la strada è sbagliata che in sei. La chiave è <b>non aspettare i risultati delle partite</b> per giudicare. Esiste un metro più veloce, usato dai professionisti: la <b>quota di chiusura di Pinnacle</b> (CLV, Closing Line Value). Se il prezzo che avresti preso su un tuo sito è più alto della quota con cui Pinnacle chiude la partita, sei dalla parte giusta, anche se quella singola scommessa poi perde. Bastano poche centinaia di casi per avere una risposta, invece di migliaia di risultati.'))
st.append(tbl([['Quando','Cosa','Decisione'],
 ['Settimana 1','Verifico se lo storico gratuito di OddsPapi copre il tennis Challenger con i tuoi listini e Pinnacle. Se sì, test CLV subito sui mesi passati','Prima risposta in pochi giorni'],
 ['Settimane 1-2','Ogni giorno: quote tennis e calcio minore dei tuoi siti + chiusura Pinnacle. Registro di "scommesse finte" sui casi di forte disaccordo','-'],
 ['Fine settimana 2','<b>Primo punto di decisione</b>: i prezzi "fuori dal coro" dei tuoi siti battono la chiusura di Pinnacle?','Se chiaramente no: si cambia strada'],
 ['Settimane 3-4','Se il segnale c\'è: regole precise (quali tornei, quali siti, che soglia) e test su dati mai usati','-'],
 ['Fine settimana 4','<b>Decisione finale</b>: proseguire con prove dal vivo con importi minimi, oppure cambiare approccio','Vai / non vai']],
 [3*cm,9.6*cm,5*cm],fills=[(3,AMB),(5,AMB)]))

st.append(P('6. Decisioni che servono da te',H1))
st.append(tbl([['Tema','Opzioni','Mio consiglio'],
 ['Piano odss-api','Gratuito: 1 raccolta al giorno. Hobby: €19/mese + IVA (10.000 richieste), raccolta ogni ora e movimenti delle quote visibili','<b>Per ora gratuito.</b> Prima vediamo se OddsPapi gratis basta per il test CLV; il piano a pagamento solo se il segnale c\'è'],
 ['Risultati tennis','Servono per il controllo finale (CLV basta per le prime 2 settimane)','Li cerco io; nessuna azione da parte tua']],[3.3*cm,8*cm,6.3*cm]))
def foot(c,d):
    c.setFont('Helvetica',8); c.setFillColor(colors.grey); c.drawString(2*cm,1.2*cm,'Progetto inefficienze bookmaker ADM - Aggiornamento 2'); c.drawRightString(19*cm,1.2*cm,f'pag. {d.page}')
SimpleDocTemplate('report2/rapporto_R0_aggiornamento2.pdf',pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.8*cm,title='Rapporto R0 - Aggiornamento 2').build(st,onFirstPage=foot,onLaterPages=foot)
