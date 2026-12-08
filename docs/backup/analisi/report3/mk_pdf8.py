from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
NAVY=colors.HexColor('#1F3A5F'); LIGHT=colors.HexColor('#EEF3F8'); GREEN=colors.HexColor('#E6F2E6'); AMB=colors.HexColor('#FFF4D6')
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
st=[P('F1: primo studio sulle stagioni passate',ParagraphStyle('t',parent=H1,fontSize=20,leading=24)),
    P('Tutte le gare dal 2010 al 2026 (352 Gran Premi): qualifiche, libere, griglia e arrivi. Fonte: F1DB, archivio pubblico su GitHub. 8 dicembre 2026, notte',SM),Spacer(1,6)]
st.append(P('<b>In sintesi.</b> Ho costruito il <b>listino dei prezzi giusti</b> per i mercati del "driver": testa a testa, podio, vincente. È la base di ogni metodo, perché a ogni Gran Premio basta confrontarlo con le quote dei tuoi siti. '
 '<b>Cosa manca:</b> uno storico gratuito delle quote F1 non l\'ho trovato, e OddsPapi non copre i motori. Quindi oggi posso dire quanto vale una scommessa, ma non ancora se i bookmaker la pagano di più. '
 'La verifica si fa da marzo, gara per gara, con le quote vere.',BOX))
st.append(Image('/home/claude/f1/fig_f1.png',width=16.8*cm,height=6.4*cm))
st.append(P('Sopra le barre di sinistra: probabilità e quota giusta. Esempio: chi parte 3 posizioni davanti a un pilota di un altro team finisce davanti nel 67% dei casi, quindi la quota giusta è 1,49. Se un tuo sito paga 1,65, c\'è valore.',SM))
st.append(P('Listino dei prezzi giusti (era 2022-2026)',H1))
st.append(tbl([['Situazione','Probabilità','Quota giusta','Casi'],
 ['Testa a testa fra compagni: chi è davanti in qualifica finisce davanti in gara','65-70%','1,45-1,55','1.119'],
 ['   ... se è davanti di 1 sola posizione in qualifica','53%','1,88','286'],
 ['   ... se è davanti di 4-6 posizioni','77%','1,31','222'],
 ['   ... se è davanti di 7 o più','83%','1,20','241'],
 ['Testa a testa fra team diversi, 1 posizione di vantaggio in griglia','57%','1,75','1.836'],
 ['   ... 4-5 posizioni di vantaggio','74%','1,36','3.252'],
 ['Qualifica fra compagni: chi ha vinto il 90-100% delle qualifiche precedenti','84%','1,19','452'],
 ['   ... chi ha vinto il 70-80%','67%','1,48','631'],
 ['Qualifica fra compagni: chi è davanti nelle libere 3','68%','1,48','867'],
 ['Vittoria partendo dalla pole','57%','1,74','115'],
 ['Podio partendo dalla pole / 2° / 3° / 4°','81% / 72% / 45% / 42%','1,24 / 1,39 / 2,21 / 2,40','115 cad.']],[8.6*cm,3*cm,3.4*cm,2.6*cm],fills=[(1,GREEN),(7,GREEN)]))
st.append(P('Prima osservazione utile: chi parte 3° e chi parte 4° salgono sul podio quasi con la stessa frequenza (45% e 42%), mentre spesso i bookmaker li quotano diversi. È da verificare da marzo.',SM))
st.append(P('Le prime idee di metodo (da provare con le quote vere)',H1))
st.append(P('(1) <b>Il ritiro è il grande livellatore.</b> Nel 2026 il 16% dei piloti non ha finito la gara (11% nel 2022-25): nessun favorito di un testa a testa può valere più di circa l\'83%. Le quote sotto 1,20 su un testa a testa sono quasi sempre sbagliate per difetto. '
 '(2) <b>La forma fra compagni conta, ma meno di quanto sembra</b>: chi ha vinto il 100% delle qualifiche precedenti vince la prossima "solo" l\'84% delle volte. Il pubblico, e quindi le quote, tende a sopravvalutare le serie. '
 '(3) <b>Dopo le qualifiche si sa molto di più</b>: la differenza in griglia sposta la probabilità dal 57% all\'87%. Le quote pubblicate prima delle qualifiche e non aggiornate subito sono il momento da guardare.'))
st.append(P('Come vinceva il tipster, e come anticiparlo',H1))
st.append(P('Il fatto che la quota crollasse da 1,90 a 1,30 dopo ogni suo consiglio dice due cose. <b>(1)</b> Nei mercati F1 i bookmaker <b>non hanno un modello preciso</b>: fissano le quote dei testa a testa e dei podi a occhio, con limiti bassi, e le correggono solo quando vedono arrivare i soldi. <b>(2)</b> Il suo vantaggio era <b>l\'analisi tecnica fatta prima del mercato</b>: passo gara sui giri lunghi delle libere, settori, curve, aggiornamenti aerodinamici. Il crollo della quota non era il suo segreto, ne era l\'effetto, perché i suoi seguaci spostavano un mercato piccolo.',B))
st.append(P('<b>Anticiparlo</b> vuol dire fare la sua stessa analisi in modo automatico e prima di lui, cioè nelle ore fra le libere 2 e le qualifiche, e dopo le qualifiche prima che le quote si aggiornino. <b>Buona notizia, trovata stanotte:</b> esiste un archivio gratuito su GitHub (TracingInsights) con <b>ogni giro di ogni sessione del 2025 e del 2026</b>: tempi, settori, gomma, giri della gomma, stint e velocità. Sono esattamente i dati che usava lui. In inverno posso costruire il "passo gara delle libere" per ogni pilota e misurare quanto predice la gara meglio della griglia. Se lo fa, abbiamo il suo stesso vantaggio, ma su tutte le gare e su tutti i testa a testa insieme.',B))
st.append(P('Cosa serve per andare avanti',H1))
st.append(tbl([['Passo','Come','Costo'],
 ['Modello completo: qualifiche, libere, circuito, affidabilità, regolamento 2026, passo gara dai giri delle libere','Lo costruisco io in inverno sui dati F1DB e TracingInsights (giro per giro 2025-26)','Gratis'],
 ['Quote vere dei tuoi siti a ogni Gran Premio','Strada 1: verifico se odss-api copre la F1 (1 richiesta del piano gratuito). Strada 2: nei weekend di gara mi mandi gli screenshot dei testa a testa e dei podi dai tuoi siti, e li confronto col listino','Gratis'],
 ['Verifica','Da marzo (Australia) a giugno: ogni scommessa proposta registrata prima del via, senza soldi','Gratis']],[6*cm,8.6*cm,3*cm]))
def foot(c,d):
    c.setFont('Helvetica',8); c.setFillColor(colors.grey); c.drawString(2*cm,1.2*cm,'Progetto inefficienze bookmaker ADM - F1'); c.drawRightString(19*cm,1.2*cm,f'pag. {d.page}')
SimpleDocTemplate('f1_primo_studio.pdf',pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.8*cm,title='F1: primo studio').build(st,onFirstPage=foot,onLaterPages=foot)
