import json
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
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
st=[P('F1: passo gara e testa a testa',ParagraphStyle('t',parent=H1,fontSize=20,leading=24)),
    P('Ogni giro delle libere, delle qualifiche e della gara del 2025 e del 2026 (126.000 giri, 47 Gran Premi). Fonte: archivio TracingInsights su GitHub, licenza Apache 2.0. 8 dicembre 2026',SM),Spacer(1,6)]
st.append(P('<b>In sintesi.</b> Ho calcolato il passo gara di ogni pilota dai giri lunghi delle libere, corretti per gomma e usura, e ho verificato quanto predice i testa a testa. Il modello l\'ho costruito sul 2025 e l\'ho controllato sul 2026, su 3.703 coppie. '
 '<b>Risultato onesto:</b> il passo delle libere, calcolato in modo semplice, <b>non batte la "reputazione"</b>, cioè la forma delle ultime 3 gare, e dopo le qualifiche <b>non aggiunge nulla</b> alla griglia. '
 'Il tipster quindi non vinceva con un calcolo meccanico del passo: o leggeva cose che i numeri grezzi non mostrano (carico di benzina, programmi dei team, aggiornamenti), o sfruttava quote pubblicate o aggiornate male.',BOX))
st.append(P('Quanto indovina ogni indicatore (coppie di piloti, stagione 2026)',H1))
st.append(tbl([['Quando','Indicatore','Testa a testa indovinati','Note'],
 ['Prima del weekend','Forma: arrivo medio nelle 3 gare precedenti','76,6%','Quello che "sanno tutti"'],
 ['Dopo le libere','Passo gara dai giri lunghi delle libere','72,8%','Peggio della forma; quando non sono d\'accordo, il passo ha ragione solo il 43% delle volte'],
 ['Dopo le qualifiche','Posizione in qualifica','80,0%','Il migliore'],
 ['Dopo le qualifiche','Qualifica + passo delle libere','80,0%','Il passo non aggiunge nulla'],
 ['Dopo le qualifiche, piloti vicini (meno di 0,3% di distacco)','Qualifica + passo','59,9% contro 58,8%','+1 punto: troppo poco']],[4.2*cm,5.6*cm,3.2*cm,4.6*cm],fills=[(2,RED),(3,GREEN)]))
st.append(P('Una cosa utile in più',H1))
st.append(P('Il modello è <b>troppo sicuro agli estremi</b>: quando dà il 94%, nella realtà succede l\'86%. La differenza sono ritiri e incidenti. È la conferma del listino di ieri: nei testa a testa <b>un favorito non vale mai più dell\'85% circa</b>, cioè una quota giusta di 1,18. Le quote dei bookmaker sotto 1,15-1,20 vanno quindi evitate, e lo sfavorito "certo perdente" a quota 5-6 può essere sottopagato meno di quanto si pensi.'))
st.append(P('Cosa ne ricavo e prossimi passi',H1))
st.append(P('(1) Un vantaggio stile tipster <b>non si ottiene con un calcolo grezzo del passo</b>: servirebbero stima della benzina, confronto fra stint con lo stesso programma e dati su aggiornamenti e penalità. Lo tengo come lavoro invernale, senza illusioni. '
 '(2) Il vantaggio <b>più concreto</b> è il confronto, gara per gara, fra il listino dei prezzi giusti (dopo le qualifiche: 80% di testa a testa indovinati) e le quote dei tuoi siti, soprattutto quelle <b>non aggiornate subito dopo le qualifiche</b>. '
 '(3) Senza quote storiche non posso dirlo oggi. Da marzo, con gli screenshot dei tuoi siti o una fonte automatica, lo misuriamo dal primo Gran Premio.'))
def foot(c,d):
    c.setFont('Helvetica',8); c.setFillColor(colors.grey); c.drawString(2*cm,1.2*cm,'Progetto inefficienze bookmaker ADM - F1 passo gara'); c.drawRightString(19*cm,1.2*cm,f'pag. {d.page}')
SimpleDocTemplate('f1_passo_gara_testa_a_testa.pdf',pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.8*cm,title='F1: passo gara e testa a testa').build(st,onFirstPage=foot,onLaterPages=foot)
