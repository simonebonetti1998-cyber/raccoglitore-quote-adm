import pandas as pd, json, sys
sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/report3')
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
from nomi import nome
NAVY=colors.HexColor('#1F3A5F'); LIGHT=colors.HexColor('#EEF3F8'); GREEN=colors.HexColor('#E6F2E6'); RED=colors.HexColor('#FDECEA'); AMB=colors.HexColor('#FFF4D6')
ss=getSampleStyleSheet()
B=ParagraphStyle('b',parent=ss['BodyText'],fontName='Helvetica',fontSize=10.5,leading=14.5,spaceAfter=6)
H1=ParagraphStyle('h1',parent=ss['Heading1'],fontName='Helvetica-Bold',fontSize=15,textColor=NAVY,spaceBefore=10,spaceAfter=6)
SM=ParagraphStyle('sm',parent=B,fontSize=8.5,leading=11)
HW=ParagraphStyle('hw',parent=SM,textColor=colors.white,fontName='Helvetica-Bold')
BOX=ParagraphStyle('box',parent=B,backColor=LIGHT,borderPadding=8,borderColor=NAVY,borderWidth=0.6,spaceBefore=6,spaceAfter=10)
P=lambda t,s=B: Paragraph(t,s)
def tbl(data,w,fills=None):
    t=Table([[Paragraph(str(c),HW if i==0 else SM) for c in r] for i,r in enumerate(data)],colWidths=w,repeatRows=1)
    st=[('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#BBBBBB')),('BACKGROUND',(0,0),(-1,0),NAVY),('VALIGN',(0,0),(-1,-1),'TOP')]
    for (r,c) in (fills or []): st.append(('BACKGROUND',(0,r),(-1,r),c))
    t.setStyle(TableStyle(st)); return t
pc=lambda x,d=1: (f'{x*100:+.{d}f}%' if pd.notna(x) else '-').replace('.',',')
pp=lambda x,d=1: (f'{x*100:.{d}f}%' if pd.notna(x) else '-').replace('.',',')
t=pd.read_csv('/home/claude/mercati/out_cens/classifica_mercati.csv')
R=json.load(open('/home/claude/mercati/out_cens/riepilogo.json'))
A=json.load(open('/home/claude/angoli/out/angoli_vs_quote.json'))

st=[P('Classifica dei mercati',ParagraphStyle('t',parent=H1,fontSize=21,leading=25)),
    P('Serie A, gennaio-dicembre 2026: tutti i tipi di scommessa offerti dai tuoi siti, confrontati con il prezzo giusto. 7 dicembre 2026',SM),Spacer(1,6)]
st.append(P('<b>In sintesi.</b> Ho passato al setaccio <b>102 tipi di scommessa</b> (mercato + tempo di gioco) offerti dai tuoi siti su <b>331 partite</b> di Serie A. '
 '(1) <b>Nessun tipo di scommessa conviene "a occhi chiusi"</b>: anche prendendo sempre la quota migliore fra 7 dei tuoi siti, si perde dal 2,4% (1X2 finale, il meno caro) al 9% (doppia chance primo tempo, 1X2 cartellini). '
 'Angoli, cartellini e mercati speciali costano più dei mercati sui gol. '
 '(2) <b>L\'unica cosa che regge è una regola di selezione</b>: giocare solo quando la quota del tuo sito, 3 ore prima, supera di almeno l\'1% il prezzo giusto di Pinnacle. Rende circa <b>+1,2%</b> su 128 casi in 11 mesi: reale ma piccolo, e più debole nella seconda metà dell\'anno. '
 '(3) <b>Angoli:</b> il nostro modello e le quote dicono quasi la stessa cosa; nei mesi con risultati gli angoli sono stati meno di quelli previsti dalle quote, ma il campione è troppo piccolo per farne un sistema.',BOX))

st.append(P('1. Come ho misurato',H1))
st.append(P('Per ogni partita ho preso, per ciascuno dei tuoi siti presenti nei dati (Sisal, Goldbet, AdmiralBet, NetBet, LeoVegas, Eurobet, Quigioco), la quota <b>3 ore prima del calcio d\'inizio</b>, e come riferimento il <b>prezzo giusto di Pinnacle alla chiusura</b> (quota senza margine, il miglior stimatore disponibile della probabilità vera). '
 'Il confronto si chiama CLV: se è positivo, a lungo andare si guadagna anche se la singola scommessa perde.'))
st.append(tbl([['Regola di pulizia','Perché'],
 ['Solo quote fra 1,30 e 2,50','Le tue preferenze: niente sfavoriti a quota alta'],
 ['Una sola scommessa per esito: la quota migliore fra i 7 siti','Come giocheresti davvero; evita di contare 7 volte la stessa occasione'],
 ['Scarto del "mercato sbagliato": se un sito si discosta da Pinnacle di oltre 5 punti su un esito qualsiasi, quel mercato si butta','Linee o segni scambiati (era il caso Perth Glory). Scartati in totale circa 3.600 mercati'],
 ['In classifica solo se ci sono almeno 30 partite e 100 quote','Sotto, i numeri sono rumore'],
 ['Intervalli di confidenza raggruppati per partita','Le scommesse sulla stessa partita non sono indipendenti']],[7.5*cm,10.1*cm]))
st.append(P(f'Su 102 tipi, Pinnacle quota lo stesso mercato in 40 casi; 36 hanno abbastanza dati per la classifica. Per gli altri 62 si può misurare solo il costo (margine), non se il prezzo sia giusto (sezione 4).',SM))

st.append(PageBreak())
st.append(P('2. La classifica: quanto costa ogni tipo di scommessa',H1))
st.append(P('Barre: guadagno atteso per 100 euro giocati prendendo <b>sempre</b> la quota migliore fra i tuoi 7 siti. Tutte le barre sono sotto zero e nessun intervallo (le lineette) tocca lo zero.',SM))
st.append(Image('fig_classifica.png',width=12.8*cm,height=13.4*cm))
r=t[t.in_classifica].sort_values('clv',ascending=False)
rows=[['Tipo di scommessa','Margine tuoi siti','Margine Pinnacle','Guadagno atteso','Volte sopra il giusto','Casi']]
for _,x in r.head(8).iterrows():
    rows.append([nome(x.tipo,x.periodo),pp(x.margine_adm),pp(x.margine_pin),pc(x.clv),pp(x.pct_sopra_giusto,0),f'{int(x.quote)}'])
st.append(KeepTogether([P('<b>Gli 8 meno cari</b>',SM),tbl(rows,[5.6*cm,2.4*cm,2.4*cm,2.4*cm,2.6*cm,1.6*cm],fills=[(1,GREEN)])]))
st.append(P('<b>Come leggerla.</b> Il margine dei tuoi siti va dal 5,5% (1X2) all\'11-13% (handicap europeo, cartellini, 1X2 angoli): più il mercato è "di nicchia", più è caro. Pinnacle sugli stessi mercati chiede la metà. '
 'L\'idea che nei mercati nuovi o meno seguiti i bookmaker sbaglino di più per ora <b>non trova conferma</b> in Serie A: i mercati di nicchia non hanno prezzi più "sbagliati", hanno solo margini più alti.'))

st.append(P('Nota sul rigore: confrontando 36 tipi di scommessa, 1 o 2 sembrerebbero buoni per puro caso. Per questo non segnalo come "trovato" nessun singolo mercato con pochi casi positivi (es. Under/Over gol con la regola: +1,1% su 26 casi).',SM))
st.append(PageBreak())
st.append(P('3. L\'unica regola che regge: "quota sopra il prezzo giusto"',H1))
st.append(P('Invece di scegliere un tipo di scommessa, si sceglie <b>il singolo prezzo</b>: si gioca solo quando, 3 ore prima, la quota di uno dei tuoi siti è più alta del prezzo giusto calcolato da Pinnacle nello stesso momento. Più alta è la soglia, meglio va, in modo regolare:'))
st.append(Image('fig_soglie.png',width=16.5*cm,height=6.6*cm))
st.append(tbl([['Soglia 1%','Casi','Partite','Guadagno atteso','IC 95%','Quota media','Vinte attese'],
 ['Gennaio-agosto','76','-','+1,5%','da +0,8% a +2,1%','1,69','circa 61%'],
 ['Settembre-dicembre','52','-','+0,7%','da -0,5% a +1,7%','1,69','circa 61%'],
 ['Tutto l\'anno','128','79','+1,2%','da +0,6% a +1,7%','1,69','circa 61%']],[3.6*cm,1.5*cm,1.7*cm,2.6*cm,3.4*cm,2.2*cm,2.6*cm],fills=[(3,GREEN)]))
st.append(P('<b>Il lato positivo:</b> è proprio il profilo che cerchi, quote intorno a 1,70 che vincono circa 6 volte su 10, e il segnale cresce con la soglia (un buon segno contro il caso).'))
st.append(P('<b>Il lato critico, da partner onesto:</b> '
 '(a) <b>è piccolo</b>: circa 12 giocate al mese a +1,2%; con 20 euro a giocata sono circa 3 euro di guadagno atteso al mese, contro oscillazioni di decine di euro. '
 '(b) <b>Si sta indebolendo</b>: da +1,5% a +0,7% nella seconda metà dell\'anno. '
 '(c) <b>Ridimensiona il risultato di ieri</b> (+2,4%): misurato in modo più severo (una sola scommessa per esito, la quota migliore), senza soglia vale +0,3%. '
 '(d) <b>Non è "battere il bookmaker con la statistica"</b>: usa Pinnacle come riferimento, quindi assomiglia alla strada "seguire chi sa di più" che avevi scartato. Non serve però stare al telefono: 3 ore prima, controllo automatico. '
 '(e) I siti tendono a limitare chi vince così.',B))

st.append(P('4. Mercati senza riferimento Pinnacle: solo il costo',H1))
nr=t[t.quote.isna() & (t.partite_adm>=100)].sort_values('margine_adm')
rows=[['Tipo di scommessa','Margine tuoi siti','Siti che lo offrono','Partite']]
for _,x in pd.concat([nr.head(6),nr.tail(4)]).iterrows():
    rows.append([nome(x.tipo,x.periodo),pp(x.margine_adm),f'{int(x.listini_adm)}',f'{int(x.partite_adm)}'])
st.append(tbl(rows,[8*cm,3*cm,3.3*cm,3.3*cm],fills=[(i,RED) for i in range(7,11)]))
st.append(P('In questi mercati (secondo tempo, vince entrambi i tempi, ultimo gol, 1X2 angoli...) non c\'è un prezzo "esperto" con cui confrontarsi. I tuoi siti sono quasi sempre d\'accordo tra loro (in media meno dell\'1% delle quote è sopra il consenso degli altri). Costano dall\'8% al 18%: per giocarli servirebbe un modello nostro molto preciso, e quello sugli angoli mostra quanto sia difficile.',SM))

st.append(P('5. Angoli: il modello contro le quote',H1))
st.append(P(f'Ho ricavato dalle quote Pinnacle il numero di angoli "atteso" dal mercato per {A["partite_con_linee"]} partite e l\'ho confrontato con il nostro modello (media corretta verso quella di lega) e con gli angoli reali, disponibili per {A["partite_con_angoli_reali"]} partite (gennaio-agosto 2026).'))
st.append(Image('fig_angoli.png',width=16.5*cm,height=6.6*cm))
st.append(tbl([['Misura','Quote (mercato)','Nostro modello','Media di lega'],
 ['Correlazione con gli angoli reali','0,12','0,18','0,13'],
 ['Errore medio (angoli)','2,67','2,60','2,61'],
 ['Variazione tra partite (dev. standard)','0,35','0,40','0,05']],[7*cm,3.5*cm,3.5*cm,3.6*cm]))
st.append(P('<b>Cosa dice.</b> (1) Anche i bookmaker fanno variare la previsione di poco (circa ±0,4 angoli): le loro linee <b>non sono più precise del nostro modello</b>, ma gli angoli sono quasi tutto caso per tutti. '
 '(2) Modello e quote sono molto simili (correlazione 0,74); il modello sembra aggiungere un po\' di informazione, ma <b>non in modo statisticamente sicuro</b> (circa 1,8 errori standard, serve almeno 2). '
 f'(3) Le giocate dove il modello vedeva più del 5% di valore: {A["scommesse_modello"]} su {A["partite_scommesse"]} partite, vinte il 55%, guadagno +4,5% sui risultati, ma <b>CLV -3,5%</b>: i risultati sono stati fortunati, il prezzo no. '
 '(4) Nel 2026 le quote hanno previsto più angoli di quelli usciti (9,5 contro 8,8): l\'Under ha vinto il 56% contro il 50% atteso. Però l\'effetto è concentrato a fine stagione; nei mesi gennaio-aprile è 52% contro 50,5%, cioè nulla. <b>Da sorvegliare, non da giocare.</b>'))

st.append(P('6. Conclusioni e prossimi passi',H1))
st.append(tbl([['','Esito'],
 ['Scegliere un tipo di scommessa e giocarlo sempre','<b>No</b> in tutti i 36 tipi misurabili'],
 ['Mercati nuovi/di nicchia più "sbagliati"','<b>Non confermato</b> in Serie A: solo più cari'],
 ['Regola "quota sopra il giusto, soglia 1%"','<b>Si, ma piccola</b> (+1,2%) e in calo: va verificata sulle prossime partite'],
 ['Angoli con il nostro modello','<b>Non ancora</b>: modello simile alle quote, campione piccolo']],[8.5*cm,9.1*cm],fills=[(1,RED),(2,RED),(3,AMB),(4,AMB)]))
st.append(P('<b>Cosa faccio adesso.</b> (1) <b>Basket</b> (NBA, EuroLeague, Serie A, A2): lo stesso censimento parte oggi pomeriggio; lì i mercati sono meno studiati dei nostri. '
 '(2) <b>Verifica dal vivo della regola</b>: ogni notte, sulle partite appena giocate, registro cosa avrebbe scelto la regola usando solo le quote delle 3 ore prima. In 4-6 settimane si vede se il +1,2% resiste o sparisce. '
 '(3) Cerco una fonte gratuita per gli <b>angoli reali di settembre-dicembre</b>, per controllare l\'Under sugli angoli su dati mai visti. '
 '(4) Il censimento si ripete ogni mese, per intercettare i mercati nuovi che i siti aggiungono.'))
def foot(c,d):
    c.setFont('Helvetica',8); c.setFillColor(colors.grey); c.drawString(2*cm,1.2*cm,'Progetto inefficienze bookmaker ADM - Classifica dei mercati'); c.drawRightString(19*cm,1.2*cm,f'pag. {d.page}')
SimpleDocTemplate('classifica_mercati.pdf',pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.8*cm,title='Classifica dei mercati').build(st,onFirstPage=foot,onLaterPages=foot)
