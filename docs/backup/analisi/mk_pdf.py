import json, pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
S=json.load(open('out/riepilogo.json'))
cal=pd.read_csv('out/calibrazione_metodi.csv'); flb=pd.read_csv('out/favorite_longshot.csv'); r0=pd.read_csv('out/R0A_risultati.csv')
NAVY=colors.HexColor('#1F3A5F'); LIGHT=colors.HexColor('#EEF3F8')
ss=getSampleStyleSheet()
B=ParagraphStyle('b',parent=ss['BodyText'],fontName='Helvetica',fontSize=10.5,leading=14.5,spaceAfter=6)
H1=ParagraphStyle('h1',parent=ss['Heading1'],fontName='Helvetica-Bold',fontSize=15,textColor=NAVY,spaceBefore=10,spaceAfter=6)
H2=ParagraphStyle('h2',parent=ss['Heading2'],fontName='Helvetica-Bold',fontSize=12,textColor=NAVY,spaceBefore=8,spaceAfter=4)
SM=ParagraphStyle('sm',parent=B,fontSize=8.5,leading=11)
BOX=ParagraphStyle('box',parent=B,backColor=LIGHT,borderPadding=8,borderColor=NAVY,borderWidth=0.6,spaceBefore=6,spaceAfter=10)
def P(t,s=B): return Paragraph(t,s)
def tbl(data,widths,head=True):
    HW=ParagraphStyle('hw',parent=SM,textColor=colors.white,fontName='Helvetica-Bold')
    t=Table([[Paragraph(str(c),HW if (i==0 and head) else SM) for c in r] for i,r in enumerate(data)],colWidths=widths,repeatRows=1)
    st=[('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#BBBBBB')),('VALIGN',(0,0),(-1,-1),'TOP')]
    if head: st+= [('BACKGROUND',(0,0),(-1,0),NAVY),('TEXTCOLOR',(0,0),(-1,0),colors.white)]
    t.setStyle(TableStyle(st)); return t
def head_white(t): return t
st=[]
st.append(P('Rapporto R0 - Inefficienze dei bookmaker ADM',ParagraphStyle('t',parent=H1,fontSize=20,leading=24)))
st.append(P('Fasi A-E del documento di avvio  |  versione 1.0  |  5 dicembre 2026',SM))
st.append(Spacer(1,8))
st.append(P('<b>In sintesi.</b> (1) Esiste una fonte gratuita, da testare, con <b>storico di quote di bookmaker ADM</b> (OddsPapi); odss-api copre molti più operatori ADM ma per ora senza storico. '
 '(2) Non sono riuscito a scaricare quote ADM reali: serve una chiave API (registrazione gratuita a tuo nome). '
 f'(3) Ho quindi testato i metodi su <b>{format(S["partite_totali_6_campionati"],",").replace(",",".")} partite reali</b> (6 campionati, 2005-2026) con quote Bet365 internazionali e miglior quota europea: dati veri, ma <b>non prezzi ADM</b>. '
 '(4) Primo test di R0-A: <b>nessun vantaggio stabile</b>. La soglia che sembrava redditizia nel periodo di sviluppo perde nel periodo di validazione e nel test. '
 '(5) Il <i>favorite-longshot bias</i> è netto: le quote alte rendono molto peggio di quelle basse.',BOX))

st.append(P('1. Fonti verificate (Fase A)',H1))
st.append(P('Il confronto completo è in <b>fonti_quote.xlsx</b>. Qui il quadro essenziale, verificato oggi sulle pagine dei fornitori (senza creare account).'))
st.append(tbl([['Fonte','ADM','Storico','Gratis','Giudizio'],
 ['OddsPapi','14 marchi italiani (circa 9 listini indipendenti: Snai e PokerStars = Sisal; Lottomatica, BetFlag, Planetwin365 = Goldbet)','Sì, ogni variazione, gratuito','250 richieste/mese','Da testare per primo'],
 ['odss-api','Dichiara 46 bookmaker in area Italia; elenco visibile solo con chiave','No (non ancora attivo)','500 richieste/mese; poi da €19/mese + IVA','Migliore per la raccolta futura'],
 ['The Odds API','Nessuna regione Italia','Solo a pagamento, dal 2020','500 crediti, no storico','Solo benchmark Pinnacle/Betfair'],
 ['BetArchives','?','?','?','Non verificabile: sito non leggibile dallo strumento'],
 ['football-data.co.uk','No (Bet365 internazionale + max europeo)','Dal 2000','Sì','Usato come banco di prova']],
 [2.6*cm,5.6*cm,3*cm,3.2*cm,3.2*cm]))
st.append(P('<b>Attenzione ai cloni:</b> più marchi ADM condividono lo stesso listino. Contarli come bookmaker separati gonfierebbe artificialmente le osservazioni "indipendenti" e farebbe sembrare più robusti risultati che non lo sono.',B))
st.append(P('<b>Universo ADM:</b> dal 13 novembre 2025 il nuovo regime conta 52 concessioni a 46 operatori (numeri 16000-16051), secondo fonti di stampa. L\'elenco ufficiale va scaricato dal portale ADM per chiudere la verifica.',B))

st.append(P('2. Campione acquisito (Fase B)',H1))
pc=S['partite_per_campionato']; names={'I1':'Serie A','I2':'Serie B','E0':'Premier League','SP1':'La Liga','D1':'Bundesliga','F1':'Ligue 1'}
st.append(tbl([['Voce','Valore']]+[[names[k]+' (partite)',f'{v:,}'.replace(',','.')] for k,v in pc.items()]+
 [['Totale partite (eventi indipendenti)',f'{S["partite_totali_6_campionati"]:,}'.replace(',','.')],
  ['Di cui con Over/Under 2.5',f'{S["partite_con_ou"]:,}'.replace(',','.')],
  ['Periodo',f'{S["periodo"][0]} - {S["periodo"][1]}'],
  ['Bookmaker','Bet365 (prezzo internazionale) + miglior quota su ~17 bookmaker europei'],
  ['Mercati','1X2, Over/Under 2.5, handicap asiatico. GG/NG non disponibile'],
  ['Rilevazioni per partita','Una sola, pre-chiusura (venerdì o martedì pomeriggio secondo la fonte)'],
  ['Tipo dato','REALE STORICO, NON ADM - etichettato così in ogni riga dell\'archivio']],[7*cm,10.6*cm]))
st.append(Spacer(1,6))
st.append(P('Nessun dato è simulato o inventato. La differenza rispetto a quanto chiedeva il documento: questi <b>non sono prezzi dei concessionari ADM</b>. Bet365 è un operatore ADM, ma la quota raccolta da football-data è quella del sito internazionale e non coincide necessariamente con bet365.it. Servono quindi solo a mettere a punto i metodi, non a trarre conclusioni sul mercato italiano.'))

st.append(P('3. Archivio e database (Fase C)',H1))
st.append(P(f'<b>archivio_quote.csv</b>: Serie A e Serie B, {S["partite_italia_archivio"]:,} partite, {S["righe_archivio"]:,} righe (una riga = una osservazione di prezzo, mai sovrascritta). '.replace(',','.')+
 '<b>database_ricerca.sqlite</b>: tabelle <i>fonti</i>, <i>eventi</i>, <i>quote</i>, <i>risultati</i> e una vista con l\'ultima quota disponibile. Ogni quota porta bookmaker, mercato, linea, selezione, timestamp, fuso, fonte e tipo di dato, come chiedeva il documento. Lo stesso schema accoglierà le rilevazioni ADM future senza modifiche: basterà aggiungere una riga in <i>fonti</i> con adm_verificato = 1.'))

st.append(P('4. Prime elaborazioni (Fase D)',H1))
st.append(P('4.1 Margine del bookmaker',H2))
o=[r for r in S['overround_I1_ultime']]
st.append(P(f'Il margine medio Bet365 sulla Serie A è sceso da circa il 9% (2005) a circa il {str(round(o[-2]["over_1x2"],1)).replace(".",",")}% sul 1X2 nella stagione 2025/26. Il mercato è diventato più efficiente: qualsiasi vantaggio deve superare un costo intorno al 5%.'.replace('.',',',1) if False else f'Il margine medio Bet365 sulla Serie A è sceso da circa il 9% nel 2005 a circa il {str(round(o[-2]["over_1x2"],1)).replace(".",",")}% sul 1X2 nella stagione 2025/26. Un vantaggio, per esistere, deve superare un costo di circa il 5% per scommessa.'))
st.append(Image('out/fig_overround.png',width=16*cm,height=6.9*cm))
st.append(P('4.2 Quale metodo per togliere il margine',H2))
st.append(P('Ho confrontato tre metodi misurando quanto bene le probabilità ottenute prevedono i risultati reali (log-loss e Brier: più basso è meglio).'))
st.append(tbl([['Metodo','Log-loss 1X2','Brier 1X2','Log-loss O/U','Brier O/U']]+[[r.metodo,f'{r.logloss_1x2:.5f}',f'{r.brier_1x2:.5f}',f'{r.logloss_ou:.5f}',f'{r.brier_ou:.5f}'] for r in cal.itertuples()],[4*cm]+[3.4*cm]*4))
st.append(P('Il metodo <b>power</b> è il migliore, Shin quasi identico, il proporzionale leggermente peggiore. Le differenze sono minime: la scelta del metodo non crea né distrugge un vantaggio, ma il proporzionale sovrastima sistematicamente le probabilità delle quote alte. Per R0-A ho usato power.'))
st.append(PageBreak())
st.append(P('4.3 Favorite-longshot bias',H2))
st.append(P('Test semplice: puntare 1 euro su ogni esito in una certa fascia di quota. Gli intervalli di confidenza al 95% sono calcolati ricampionando le partite (non le singole scommesse), per tener conto che i tre esiti della stessa partita non sono indipendenti.'))
st.append(Image('out/fig_flb.png',width=16*cm,height=6.9*cm))
f=flb[flb.ambito=='6 campionati']
st.append(tbl([['Fascia','Scommesse','Vinte %','ROI Bet365 % (IC 95%)','ROI miglior quota % (IC 95%)']]+[[r.fascia_quota,f'{r.n:,}'.replace(',','.'),f'{r.win_rate:.1f}',f'{r.roi_b365:.1f} {r.ic_b365}',f'{r.roi_max:.1f} {r.ic_max}'] for r in f.itertuples()],[2.6*cm,2.4*cm,2*cm,5.2*cm,5.4*cm]))
st.append(P('<b>Lettura.</b> Più la quota è alta, più si perde: oltre quota 10 la perdita supera il 25% con Bet365. Il dato apparentemente positivo dei favoriti sotto 1,50 "alla miglior quota" (+2,4%) <b>non è un vantaggio dimostrato</b>: la miglior quota tra 17 bookmaker raccoglie anche prezzi vecchi o errati, non accessibili dall\'Italia e spesso con limiti di puntata. È però un\'ipotesi concreta da ritestare sulle quote ADM: la miglior quota tra i soli listini italiani indipendenti.'))
st.append(P('4.4 R0-A - Prima versione della ricostruzione incrociata',H2))
st.append(P('<b>Idea.</b> Dalle quote 1X2 (senza margine) ricavo una distribuzione dei risultati esatti con un modello di Poisson: due numeri, i gol attesi della squadra di casa e dell\'ospite. Da quella distribuzione calcolo la probabilità di Over 2.5 "secondo il mercato 1X2" e la confronto con la probabilità di Over 2.5 "secondo il mercato Over/Under". La differenza è l\'<b>indice di incoerenza</b>. Se i due mercati si contraddicono, uno dei due potrebbe essere sbagliato.'))
st.append(P('<b>Correzione di un difetto noto.</b> Il Poisson indipendente sottostima i pareggi, quindi la probabilità di Over ricavata dal 1X2 risulta in media 7-13 punti più bassa di quella quotata. Ho tolto questa distorsione sottraendo la media calcolata <i>solo</i> sul periodo di sviluppo, per non usare informazioni future.'))
st.append(P('<b>Regola testata.</b> Se l\'indice supera una soglia t, punta Over; se è sotto -t, punta Under. Periodi: sviluppo 2005-2014, validazione 2014-2019, test 2019-2026, mai usato per scegliere nulla.'))
st.append(Image('out/fig_r0a.png',width=16*cm,height=6.9*cm))
rows=[['Soglia','Prezzo','Sviluppo ROI %','Validazione ROI %','Test ROI % (IC 95%)','Scommesse test']]
for t in [0.0,0.04,0.06,0.08]:
    for pr in ['b365','max']:
        g=lambda sp: r0[(r0.insieme==sp)&(r0.soglia==t)&(r0.prezzo==pr)].iloc[0]
        a,b,c=g('sviluppo'),g('validazione'),g('test')
        rows.append([f'{t:.2f}','Bet365' if pr=='b365' else 'Miglior quota',f'{a.roi:.1f}',f'{b.roi:.1f}',f'{c.roi:.1f} [{c.ic95_lo:.1f}; {c.ic95_hi:.1f}]',f'{int(c.n_scommesse):,}'.replace(',','.')])
st.append(tbl(rows,[1.6*cm,2.6*cm,2.8*cm,3*cm,4.4*cm,3*cm]))
st.append(P('<b>Risultato.</b> Nel periodo di sviluppo, con soglia 0,06-0,08 e miglior quota, il ROI sembrava positivo (+1,9% / +2,2%). Nella validazione la stessa regola perde dal 5% al 7%; nel test resta negativa. È il classico esempio di <b>overfitting</b> che il documento chiedeva di evitare: senza la separazione dei dati avremmo "trovato" una strategia vincente inesistente. Anche il segno del legame statistico tra indice e gol cambia da un periodo all\'altro. <b>Conclusione:</b> con questi dati e questo modello, l\'incoerenza 1X2 vs Over/Under non contiene informazione sfruttabile.'))
st.append(P('<b>Cosa questo NON dimostra.</b> Che R0-A sia falsa in generale. Il test usa un solo bookmaker internazionale, una sola rilevazione, il Poisson più semplice e due soli mercati. Sui listini ADM, con più mercati (GG/NG, risultato esatto, handicap), più rilevazioni e un modello migliore, la domanda resta aperta.'))

st.append(P('5. Problemi riscontrati e limiti',H1))
for t in ['<b>Nessuna quota ADM acquisita.</b> Tutte le API con operatori italiani richiedono una chiave personale. Il mio ambiente di lavoro inoltre non può contattare direttamente quei server: per ora le chiamate devono partire da un servizio esterno.',
 '<b>Una sola rilevazione per partita</b>, orario non esatto: impossibile misurare movimenti di quota e CLV con questo dataset.',
 '<b>Miglior quota di mercato ottimistica</b>: non eseguibile in pratica; va trattata come limite superiore, non come prezzo reale.',
 '<b>Test multipli</b>: ho provato 6 soglie x 2 prezzi. Con molte varianti, qualche risultato positivo apparirà per caso; per questo conta solo il periodo di test.',
 '<b>BetArchives</b> non verificato.']:
    st.append(P('- '+t))
st.append(P('6. Proposta di automazione',H1))
st.append(P('Soluzione consigliata, costo zero all\'inizio:'))
for t in ['Registri una chiave gratuita su <b>OddsPapi</b> e una su <b>odss-api</b> (2 minuti ciascuna, nessuna carta richiesta).',
 'Un repository GitHub privato con <b>GitHub Actions</b> esegue ogni 30-60 minuti uno script Python che scarica le quote ADM di Serie A e altri campionati e le aggiunge al database. Gratuito per uso moderato, il tuo computer può restare spento.',
 'Con 250 + 500 richieste mensili gratuite la frequenza sarà limitata: stimo prima esattamente il consumo, poi valutiamo se il piano Hobby di odss-api (€19/mese + IVA) serve davvero.',
 'Lo storico gratuito di OddsPapi può darci subito mesi di quote ADM passate, senza aspettare 6-12 mesi.']:
    st.append(P('- '+t))
st.append(P('7. Prossimi esperimenti',H1))
for t in ['<b>E1</b> - Scaricare da OddsPapi lo storico Serie A per i listini ADM indipendenti e rifare 4.2-4.4 su prezzi italiani veri.',
 '<b>E2</b> - "Miglior quota ADM" sui favoriti: il segnale del punto 4.3 sopravvive con soli listini italiani e prezzi eseguibili?',
 '<b>E3</b> - R0-A completa: modello Dixon-Coles o Poisson bivariato vincolato da 1X2, O/U su più linee, GG/NG e risultato esatto insieme; test di coerenza con programmazione lineare e limiti di Fréchet.',
 '<b>E4</b> - Differenze tra listini ADM (Sisal vs Goldbet vs Eurobet vs bet365.it) e quote "stale" dopo un movimento del mercato di riferimento (Pinnacle).',
 '<b>E5</b> - CLV: misurare se la quota ADM al momento della segnalazione batte la quota di chiusura.']:
    st.append(P('- '+t))
st.append(P('8. File consegnati',H1))
st.append(tbl([['File','Contenuto'],['fonti_quote.xlsx','Confronto delle fonti, listini ADM e cloni'],['archivio_quote.zip','archivio_quote.csv - osservazioni reali (Serie A e B)'],['database_ricerca.zip','Database SQLite strutturato e aggiornabile'],['analisi_quote.py','Programma completo: margine, metodi, FLB, R0-A, grafici'],['rapporto_R0.pdf','Questo documento']],[5*cm,12.6*cm]))
st.append(Spacer(1,6))
st.append(P('Tutti i ROI sono teorici, a puntata unitaria, senza denaro reale. Nessun risultato di questo rapporto costituisce un vantaggio dimostrato.',SM))
def foot(c,d):
    c.setFont('Helvetica',8); c.setFillColor(colors.grey); c.drawString(2*cm,1.2*cm,'Progetto inefficienze bookmaker ADM - Rapporto R0'); c.drawRightString(19*cm,1.2*cm,f'pag. {d.page}')
SimpleDocTemplate('deliver/rapporto_R0.pdf',pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.8*cm,title='Rapporto R0').build(st,onFirstPage=foot,onLaterPages=foot)
