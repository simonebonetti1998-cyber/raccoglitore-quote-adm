from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
NAVY=colors.HexColor('#1F3A5F'); LIGHT=colors.HexColor('#EEF3F8'); GREEN=colors.HexColor('#E6F2E6'); RED=colors.HexColor('#FDECEA'); AMB=colors.HexColor('#FFF4D6')
ss=getSampleStyleSheet()
B=ParagraphStyle('b',parent=ss['BodyText'],fontName='Helvetica',fontSize=10,leading=13.5,spaceAfter=5)
H1=ParagraphStyle('h1',parent=ss['Heading1'],fontName='Helvetica-Bold',fontSize=14,textColor=NAVY,spaceBefore=8,spaceAfter=5)
SM=ParagraphStyle('sm',parent=B,fontSize=8.2,leading=10.4)
HW=ParagraphStyle('hw',parent=SM,textColor=colors.white,fontName='Helvetica-Bold')
BOX=ParagraphStyle('box',parent=B,backColor=LIGHT,borderPadding=7,borderColor=NAVY,borderWidth=0.6,spaceBefore=4,spaceAfter=8)
P=lambda t,s=B: Paragraph(t,s)
def tbl(data,w,fills):
    t=Table([[Paragraph(str(c),HW if i==0 else SM) for c in r] for i,r in enumerate(data)],colWidths=w,repeatRows=1)
    st=[('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#BBBBBB')),('BACKGROUND',(0,0),(-1,0),NAVY),('VALIGN',(0,0),(-1,-1),'TOP')]
    for r,c in fills: st.append(('BACKGROUND',(0,r),(-1,r),c))
    t.setStyle(TableStyle(st)); return t
S={'SBAGLIATA':RED,'INCOMPLETA':AMB,'CONFERMATA':GREEN,'NUOVO':GREEN}
rows=[
('Fonti quote','OddsPapi non copre i motori','SBAGLIATA','Il mio programma leggeva solo i primi 60 sport su 75. La F1 c\'è (sport 82), ma il piano gratuito la blocca. Il prezzo del piano a pagamento non è pubblicato: va chiesto a OddsPapi','Ti preparo la richiesta; nessuna spesa senza il tuo via'),
('Fonti quote','Per la F1 nessuna fonte di quote','INCOMPLETA','odss-api: nessun motore (verificato oggi, 39 sport). odds-api.io: nessun motore. OddsPapi: sì, a pagamento','Decidere su OddsPapi a pagamento (anche per lo storico 2026, utile a ricostruire il tipster)'),
('Fonti quote','I tuoi 18 siti non sono tutti coperti: OddsPapi ne ha 7','NUOVO','odds-api.io ha <b>tutti e 18</b> i tuoi siti (Sunbet, Betitaly, Bgame, DAZN Bet compresi). Mai controllato prima','Verifico piano gratuito e limiti, poi rifaccio surebet e quote migliori con tutti i siti'),
('Fonti quote','odss-api: elenco sport','INCOMPLETA','Il file con l\'elenco non veniva mai salvato (errore mio). Salvato oggi','Fatto'),
('Risultati','Risultati tennis non raggiungibili (tennis-data, archivio Sackmann)','INCOMPLETA','Erano irraggiungibili solo dalla mia macchina di lavoro: il sistema automatico su GitHub li raggiunge, come oggi con football-data','Scaricarli e rifare il tennis con i risultati veri'),
('Risultati','Nessuna fonte di risultati basket','SBAGLIATA','Trovati oggi i tabellini NBA gratuiti (sportsdataverse), aggiornati a ogni partita','Rifare l\'ipotesi "Under NBA a inizio stagione" con i punteggi veri'),
('Risultati','CSV sporting-events.org non scaricabile','INCOMPLETA','Stesso errore: provato solo dalla mia macchina','Riprovare dal sistema automatico'),
('Risultati','Risultati calcio 2026-27 assenti (archivio fermo ad agosto)','SBAGLIATA','football-data.co.uk è raggiungibile dal sistema automatico: ora scarica 16 campionati ogni martedì e venerdì','Fatto'),
('Metodi','Cartellini e arbitro: nessuna fonte','INCOMPLETA','football-data.co.uk ha l\'arbitro per Inghilterra e Scozia e i cartellini per tutti i campionati','Test sui campionati inglesi; per la Serie A cercare le designazioni'),
('Metodi','Bet builder non misurabile','INCOMPLETA','Controllato solo su OddsPapi','Verificare su odds-api.io'),
('Metodi','Angoli: test solo gen-ago 2026','INCOMPLETA','football-data 2026-27 ha gli angoli reali di set-dic','Estendere il test (Under angoli)'),
('Metodi','Giocatori NBA: nomi mancanti','SBAGLIATA','Risolto oggi: nomi dei giocatori da OddsPapi e scommesse abbinate ai punteggi veri','Fatto'),
('Metodi','F1: nessuno storico di quote, quindi niente ricostruzione del tipster','INCOMPLETA','Lo storico c\'è su OddsPapi (a pagamento)','Ricostruire la stagione 2026 se approvi la spesa'),
('Metodi','Regola "quota sopra il giusto"; quote appena pubblicate; trading; squadre popolari; fine stagione; quarti di linea','CONFERMATA','Verdetti basati su dati completi',''),
('Metodi','Favorita in trasferta Serie A; pareggio equilibrato','CONFERMATA','Ricontrollati oggi sulla stagione 2026-27',''),
('Metodi','Tennis Challenger: i tuoi siti non superano mai Pinnacle','CONFERMATA','Basato sulle quote di 3 tuoi siti su 18; con odds-api.io si possono controllare tutti','Ricontrollare con tutti i 18 siti'),
]
data=[['Area','Cosa avevo concluso','Esito del ricontrollo','Cosa ho trovato','Prossimo passo']]
fills=[]
for i,r in enumerate(rows,1): data.append(list(r)); fills.append((i,S[r[2]]))
st=[P('Registro delle verifiche',ParagraphStyle('t',parent=H1,fontSize=20,leading=24)),P('Ricontrollo di tutte le conclusioni negative del progetto. 8 dicembre 2026',SM),Spacer(1,4)]
st.append(P('<b>Perché questo registro.</b> Due errori si sono ripetuti. (1) Ho preso per definitivi controlli fatti in modo parziale: per esempio leggevo solo i primi 60 sport su 75. (2) Ho detto "non raggiungibile" per siti che lo erano solo dalla mia macchina di lavoro, non dal sistema automatico su GitHub. '
 '<b>Su 16 conclusioni ricontrollate, 4 erano sbagliate e 8 incomplete.</b> La scoperta più importante: <b>odds-api.io ha tutti e 18 i tuoi siti</b>, e <b>OddsPapi ha la F1</b> (a pagamento).',BOX))
st.append(tbl(data,[2.2*cm,5.6*cm,2.6*cm,9.6*cm,6.6*cm],fills))
st.append(P('Come lavoro da ora',H1))
st.append(P('(1) Prima di scrivere "non esiste" o "non raggiungibile" faccio sempre un secondo controllo: elenco completo, e strada alternativa dal sistema automatico. '
 '(2) Ogni rapporto avrà in fondo la sezione "cosa non ho potuto verificare e perché". '
 '(3) Questo registro vive nel repository (docs/registro_verifiche.md) e lo aggiorno a ogni sessione. '
 '(4) Il backup completo di analisi, risultati e rapporti è nel file allegato, e da oggi anche nel repository.'))
def foot(c,d):
    c.setFont('Helvetica',8); c.setFillColor(colors.grey); c.drawString(2*cm,1.1*cm,'Progetto inefficienze bookmaker ADM - Registro delle verifiche'); c.drawRightString(27.7*cm,1.1*cm,f'pag. {d.page}')
SimpleDocTemplate('registro_verifiche.pdf',pagesize=landscape(A4),leftMargin=1.5*cm,rightMargin=1.5*cm,topMargin=1.3*cm,bottomMargin=1.6*cm,title='Registro delle verifiche').build(st,onFirstPage=foot,onLaterPages=foot)
import csv
with open('registro_verifiche.md','w') as f:
    f.write('# Registro delle verifiche\n\n| Area | Conclusione | Esito | Trovato | Prossimo passo |\n|---|---|---|---|---|\n')
    for r in rows: f.write('| '+' | '.join(x.replace('<b>','**').replace('</b>','**').replace('|','/') for x in r)+' |\n')
