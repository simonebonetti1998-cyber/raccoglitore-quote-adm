import json, pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
NAVY=colors.HexColor('#1F3A5F'); LIGHT=colors.HexColor('#EEF3F8'); WARN=colors.HexColor('#FDECEA')
ss=getSampleStyleSheet()
B=ParagraphStyle('b',parent=ss['BodyText'],fontName='Helvetica',fontSize=10.5,leading=14.5,spaceAfter=6)
H1=ParagraphStyle('h1',parent=ss['Heading1'],fontName='Helvetica-Bold',fontSize=15,textColor=NAVY,spaceBefore=10,spaceAfter=6)
SM=ParagraphStyle('sm',parent=B,fontSize=8.5,leading=11)
HW=ParagraphStyle('hw',parent=SM,textColor=colors.white,fontName='Helvetica-Bold')
BOX=ParagraphStyle('box',parent=B,backColor=LIGHT,borderPadding=8,borderColor=NAVY,borderWidth=0.6,spaceBefore=6,spaceAfter=10)
WBOX=ParagraphStyle('wb',parent=BOX,backColor=WARN,borderColor=colors.HexColor('#C0504D'))
P=lambda t,s=B: Paragraph(t,s)
def tbl(data,w):
    t=Table([[Paragraph(str(c),HW if i==0 else SM) for c in r] for i,r in enumerate(data)],colWidths=w)
    t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#BBBBBB')),('BACKGROUND',(0,0),(-1,0),NAVY),('VALIGN',(0,0),(-1,-1),'TOP')])); return t
S=json.load(open('out2/r0a2_riepilogo.json')); r=pd.read_csv('out2/r0a2_risultati.csv')
st=[P('Rapporto R0 - Aggiornamento 1',ParagraphStyle('t',parent=H1,fontSize=20,leading=24)),P('5 dicembre 2026, pomeriggio',SM),Spacer(1,6)]
st.append(P('<b>In sintesi.</b> (1) Il raccoglitore automatico di quote ADM è pronto: manca solo l\'attivazione con le tue chiavi. (2) Nuovo esperimento R0-A2, coerenza tra 1X2 + Over/Under e handicap asiatico: <b>nessun vantaggio</b>. (3) Lungo la strada è comparso un falso +10% di ROI, stabile su tutti i periodi. Era un difetto dei dati, non un\'inefficienza del mercato. È la lezione più importante di oggi.',BOX))
st.append(P('1. Il falso positivo: perché è importante',H1))
st.append(P('La prima esecuzione di R0-A2 dava <b>+8/+11% di ROI in sviluppo, validazione e test</b>, con intervalli di confidenza lontani dallo zero. Un risultato del genere supera tutti i controlli statistici che ci eravamo dati, eppure era falso.'))
st.append(P('<b>Causa.</b> Il dataset registra le linee di handicap a quarto di gol arrotondate a un decimale: -0,75 diventa -0,8 e -0,25 diventa -0,3. Il programma le trattava come linee "normali", quindi liquidava come vinta per intero una scommessa che in realtà sarebbe stata vinta a metà. Il guadagno nasceva da una regola di liquidazione sbagliata, non dal mercato.',B))
st.append(P('<b>Lezione per il progetto:</b> un ROI positivo, stabile e statisticamente significativo può comunque essere falso. Prima di credere a un risultato bisogna verificare le <b>regole di liquidazione</b> e il <b>formato dei dati</b>: il documento di avvio lo elencava tra i rischi, e qui si è visto in pratica. D\'ora in poi ogni risultato positivo verrà sottoposto a un controllo dedicato sui dati prima di essere riportato.',WBOX))
st.append(P('Ho corretto anche l\'archivio consegnato stamattina: le linee di handicap ora sono sui quarti giusti.',B))
st.append(P('2. R0-A2 dopo la correzione',H1))
st.append(P(f'<b>Metodo.</b> Per ognuna delle {S["n_partite"]:,} partite adatto un modello Dixon-Coles a 1X2 e Over/Under 2.5. Il modello ha tre parametri: gol attesi della squadra di casa, dell\'ospite e una correzione per i risultati bassi (0-0, 1-0, 0-1, 1-1). L\'adattamento è esatto, con errore mediano praticamente nullo. Dalla distribuzione dei risultati calcolo il valore atteso (EV) delle due puntate di handicap asiatico Bet365, con i quarti di gol liquidati correttamente. La regola punta il lato con EV superiore alla soglia.'.replace(',','.',1)))
rows=[['Soglia EV','Sviluppo ROI %','Validazione ROI %','Test ROI % (IC 95%)','Scommesse test']]
for t in [0.0,0.02,0.04,0.06]:
    g=lambda sp: r[(r.insieme==sp)&(r.soglia_EV==t)].iloc[0]
    a,b,c=g('sviluppo'),g('validazione'),g('test')
    rows.append([f'{t*100:.0f}%',f'{a.roi:.1f}',f'{b.roi:.1f}',f'{c.roi:.1f} [{c.ic_lo:.1f}; {c.ic_hi:.1f}]',str(int(c.n))])
st.append(tbl(rows,[2.4*cm,3*cm,3.2*cm,5*cm,3*cm]))
st.append(Spacer(1,6)); st.append(Image('out2/fig_r0a2.png',width=16*cm,height=7.3*cm))
st.append(P('<b>Lettura.</b> Le puntate che il modello giudica più convenienti perdono come le altre, o di più. Se il modello fosse migliore del mercato, i punti del grafico salirebbero lungo la diagonale; invece restano piatti e negativi. I tre mercati di Bet365 sono <b>coerenti tra loro</b>, a meno di differenze più piccole del margine (circa 4% sull\'handicap asiatico). Insieme al primo test, è la seconda conferma che, sui prezzi di un singolo bookmaker internazionale, la ricostruzione incrociata non trova errori sfruttabili.'))
st.append(P('<b>Implicazione per R0-A.</b> L\'incoerenza va cercata <b>tra bookmaker diversi</b> (un listino ADM che aggiorna l\'handicap ma non l\'1X2) e <b>nel tempo</b> (quote rimaste ferme dopo un movimento del mercato), non dentro il listino di un singolo operatore. È esattamente ciò che lo storico ADM di OddsPapi ci permetterà di misurare.'))
st.append(P('3. Raccoglitore automatico',H1))
st.append(tbl([['Componente','Stato'],
 ['Raccolta quote correnti ADM (odss-api), ogni 3 ore, solo variazioni','Scritto e testato sul parsing; da collaudare con la chiave'],
 ['Recupero storico ADM (OddsPapi), con ripresa automatica','Scritto e testato sul parsing; da collaudare con la chiave'],
 ['Automazione GitHub Actions (2 flussi) + registro esecuzioni','Pronta'],
 ['Unione dei dati in un database SQLite','Pronta'],
 ['Attivazione','Servono le 2 chiavi + GitHub collegato a Claude']],[10*cm,6.6*cm]))
st.append(P('Il mio ambiente di lavoro non raggiunge i server delle API: per questo la raccolta deve girare su GitHub, ed è anche il modo per non tenere acceso il tuo computer. La prima esecuzione sarà il vero collaudo.',SM))
def foot(c,d):
    c.setFont('Helvetica',8); c.setFillColor(colors.grey); c.drawString(2*cm,1.2*cm,'Progetto inefficienze bookmaker ADM - Aggiornamento 1'); c.drawRightString(19*cm,1.2*cm,f'pag. {d.page}')
SimpleDocTemplate('deliver/rapporto_R0_aggiornamento1.pdf',pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.8*cm,title='Rapporto R0 - Aggiornamento 1').build(st,onFirstPage=foot,onLaterPages=foot)
