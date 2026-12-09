import json,pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
NAVY=colors.HexColor('#1F3A5F'); LIGHT=colors.HexColor('#EEF3F8'); GREEN=colors.HexColor('#E6F2E6'); RED=colors.HexColor('#FDECEA'); AMB=colors.HexColor('#FFF4D6')
ss=getSampleStyleSheet()
B=ParagraphStyle('b',parent=ss['BodyText'],fontName='Helvetica',fontSize=10.2,leading=13.8,spaceAfter=6)
H1=ParagraphStyle('h1',parent=ss['Heading1'],fontName='Helvetica-Bold',fontSize=14.5,textColor=NAVY,spaceBefore=9,spaceAfter=5)
SM=ParagraphStyle('sm',parent=B,fontSize=8.2,leading=10.4)
HW=ParagraphStyle('hw',parent=SM,textColor=colors.white,fontName='Helvetica-Bold')
BOX=ParagraphStyle('box',parent=B,backColor=LIGHT,borderPadding=8,borderColor=NAVY,borderWidth=0.6,spaceBefore=6,spaceAfter=10)
P=lambda t,s=B: Paragraph(t,s)
def tbl(data,w,fills=()):
    t=Table([[Paragraph(str(c),HW if i==0 else SM) for c in r] for i,r in enumerate(data)],colWidths=w,repeatRows=1)
    st=[('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#BBBBBB')),('BACKGROUND',(0,0),(-1,0),NAVY),('VALIGN',(0,0),(-1,-1),'TOP')]
    for r,c in fills: st.append(('BACKGROUND',(0,r),(-1,r),c))
    t.setStyle(TableStyle(st)); return t
R=json.load(open('stagione2026_riepilogo.json')); G=pd.read_csv('stagione2026_giocate.csv'); Dg=pd.read_json('stagione2026_diario.json')
it=lambda x: f'{x:.2f}'.replace('.',','); pc=lambda x: f'{x*100:+.1f}%'.replace('.',',')
st=[P('F1: la nostra stagione 2026, gara per gara',ParagraphStyle('t',parent=H1,fontSize=20,leading=24)),
    P('Come avrebbe giocato il "nostro Driver" nel 2026, usando solo le informazioni disponibili il sabato sera. 9 dicembre 2026',SM),Spacer(1,5)]
st.append(P(f'<b>In sintesi.</b> Ho rifatto la stagione 2026 gara per gara: 22 Gran Premi con prezzi disponibili. Le regole erano fissate prima e le probabilità calcolate con un modello costruito solo sul 2025. '
 f'Risultato: <b>{R["singole"]} singole</b> (vinte {R["vinte"]}, quota media {it(R["quota_media"])}) e <b>{R["multiple"]} multiple</b> (vinte {R["multiple_vinte"]}). '
 f'Il capitale passa da <b>100 a {it(R["capitale_finale"])}</b>, cioè +{it(R["capitale_finale"]-100)}%. Rendimento delle singole: {pc(R["resa_singole"])}. '
 'In pratica è un <b>pareggio leggermente positivo</b>, non ancora un metodo. Le quote erano quelle dei mercati di previsione (Polymarket e Kalshi): sui siti italiani, con margini più alti, il risultato sarebbe stato peggiore.',BOX))
st.append(P('Le regole (fissate prima di guardare i risultati)',H1))
st.append(tbl([['Regola','Scelta'],
 ['Momento','Sabato, 4 ore dopo l\'inizio delle qualifiche: solo dati fino a quel momento'],
 ['Probabilità','Simulatore: 10.000 gare per GP, con passo, usura, giro teorico, velocità massima, forma, griglia, ritiri della squadra e difficoltà di sorpasso della pista. Costruito solo sul 2025'],
 ['Mercati','Vincente e podio (Polymarket, quasi tutte le gare); primi 5 e primi 10 (Kalshi, solo da Bahrain in poi)'],
 ['Singole','Quota fra 1,30 e 3,00 e probabilità del modello almeno il 5% sopra quella della quota. Puntata 1/4 di Kelly, al massimo 3% del capitale'],
 ['Multipla del giorno','Le 2-3 singole con più valore, su piloti diversi, con lo 0,5% del capitale (come faceva lui)']],[3.4*cm,14.2*cm]))
st.append(Image('fig_stagione.png',width=16.6*cm,height=6.3*cm))
st.append(PageBreak())
st.append(P('Tutte le giocate della stagione',H1))
rows=[['GP','Mercato','Pilota','Quota','Prob. modello','Puntata','Esito']]; fills=[]
for i,r in enumerate(G.itertuples(),1):
    rows.append([r.gp.replace(' Grand Prix',''),r.mercato,r.pilota,it(r.quota),f'{r.prob_modello*100:.0f}%',it(r.puntata),'vinta' if r.vinta else 'persa']); fills.append((i,GREEN if r.vinta else RED))
st.append(tbl(rows,[3.6*cm,2.4*cm,1.6*cm,1.7*cm,2.4*cm,1.9*cm,1.8*cm],fills))
mul=[[d['gp'].replace(' Grand Prix',''),d['multipla']['selezioni'],it(d['multipla']['quota']),'vinta' if d['multipla']['vinta'] else 'persa'] for d in Dg.to_dict('records') if d['multipla']]
st.append(KeepTogether([P('Le multiple (0,5% del capitale)',H1),tbl([['GP','Selezioni','Quota','Esito']]+mul,[3.4*cm,9.6*cm,1.8*cm,2*cm],[(i+1,GREEN if m[3]=='vinta' else RED) for i,m in enumerate(mul)])]))
st.append(P('Esempio: la schedina di Abu Dhabi, sabato sera',H1))
st.append(tbl([['Giocata','Quota','Modello','Perché (in parole semplici)','Com\'è andata'],
 ['Norris nei primi 5','1,87','59%','Parte 7°, ma con il miglior giro teorico del gruppo (pari al più veloce) e un\'usura delle gomme più bassa della media','5°: vinta'],
 ['Russell sul podio','2,22','55%','Parte 3°, è fra i più veloci in rettilineo (+9,5 km/h sulla media) e consuma poco le gomme','4°: persa'],
 ['Hülkenberg nei primi 10','2,63','53%','Parte 12°, ma è fra i migliori del centro gruppo per usura gomme: in gara dovrebbe recuperare','12°: persa'],
 ['Multipla delle tre','10,93','-','0,5% del capitale','persa']],[3.4*cm,1.4*cm,1.6*cm,8*cm,2.4*cm],[(1,GREEN),(2,RED),(3,RED),(4,RED)]))
st.append(P('Da notare: il modello <b>non</b> credeva a Hadjar sul podio pur partendo in pole (usura alta e passo gara debole nelle libere). Il mercato lo dava al 60% e lui ha chiuso 8°. Il modello però sottovalutava Antonelli (39% contro il 70% del mercato), che è arrivato 3°.',SM))
st.append(P('Cosa ci dice la stagione, onestamente',H1))
st.append(P(f'(1) <b>Il metodo regge ma non domina:</b> +3,4% sul capitale in 22 gare, con poche giocate. È compatibile sia con un piccolo vantaggio sia con il caso. '
 f'(2) <b>Primi 5 e primi 10</b> sono andati meglio (rese +32% e +3%) del <b>podio</b> (-28%). Su Kalshi i mercati sono meno seguiti, coerente con l\'idea che il vantaggio stia nei mercati di nicchia. Però sono solo 6 e 14 giocate. '
 '(3) <b>Il prezzo si è mosso a nostro favore</b> fra la nostra giocata e la partenza (+5,6% in media): un segnale, piccolo, che il modello vede qualcosa prima del mercato. '
 '(4) <b>Cautele:</b> alcune scelte (prezzo a +4 ore, insieme delle variabili) le ho fatte dopo aver visto i test sul 2026, quindi il risultato è un po\' ottimistico. Sui siti italiani le quote F1 hanno margini più alti. Mancano i testa a testa, che erano il cuore delle giocate del Driver.'))
st.append(P('Due correzioni fatte oggi, che cambiano i numeri dei rapporti precedenti',H1))
st.append(P('(a) Ora uso la <b>classifica ufficiale</b> di ogni gara, penalità comprese, e non più quella ricavata dai tempi. '
 '(b) Il GP del Qatar veniva confuso con quello d\'Australia, perché il nome dello sponsor "Qatar Airways" compare nel titolo ufficiale, e Canada, Italia e Spagna mancavano. Ora l\'abbinamento usa il codice ufficiale di ogni Gran Premio. '
 'Numeri aggiornati: dopo le libere il modello indovina il <b>77,4%</b> dei testa a testa, contro il 73,7% della sola forma. Dopo le qualifiche il 78,9%, contro il 78,6% della sola griglia.',B))
st.append(P('Prossimi passi',H1))
st.append(tbl([['Passo','Quando'],
 ['Aggiungere i testa a testa (Polymarket e Kalshi li hanno) e "vincente di gruppo" alla stagione ricostruita','Questa settimana'],
 ['Rifare la stagione 2025 con lo stesso metodo (modello costruito sul 2024) per avere il doppio delle gare','Prossimi giorni'],
 ['Raccolta automatica dei prezzi ogni 5-10 minuti nei weekend di gara, per sfruttare le prime ore dopo le qualifiche','Da marzo 2027'],
 ['Quote F1 dei siti italiani (OddsPapi a pagamento: preventivo da chiedere) per giocare dove serve davvero','Quando vuoi'],
 ['Schedine "dal vivo" senza soldi, ogni sabato sera, con il conto dei risultati','Da marzo 2027']],[13*cm,4.6*cm]))
def foot(c,d):
    c.setFont('Helvetica',8); c.setFillColor(colors.grey); c.drawString(2*cm,1.2*cm,'Progetto inefficienze bookmaker ADM - F1 stagione 2026 ricostruita'); c.drawRightString(19*cm,1.2*cm,f'pag. {d.page}')
SimpleDocTemplate('f1_stagione_2026_ricostruita.pdf',pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.5*cm,bottomMargin=1.8*cm,title='F1: la nostra stagione 2026').build(st,onFirstPage=foot,onLaterPages=foot)
