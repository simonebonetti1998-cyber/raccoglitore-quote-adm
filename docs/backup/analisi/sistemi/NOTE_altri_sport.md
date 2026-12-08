# Ricerca basket, Formula 1, MotoGP – notte 6-7 dicembre 2026

## Basket
- **NBA, totali (Over/Under punti):** distorsione a inizio stagione. Baryla et al. 2007: puntare contro la linea di chiusura dei totali nelle prime settimane vince il 56,7%. Girdner et al. 2013 (stagioni 2009-12): nella 1ª settimana il 58,2% delle partite finisce sotto la linea, ROI +11,1% per partita, poi il mercato diventa efficiente. Moore 2021 (dati 2012-19): mercato più efficiente di prima, qualche residuo sui totali molto alti. È **letteratura vecchia**: il mercato potrebbe essersi corretto. Va testato sui dati recenti.
- **NBA, punto spread:** efficiente, tranne gli sfavoriti in casa di 10+ punti (studio 2000-2008).
- **Basket europeo:** De Angelis e Reade 2023 (10 campionati principali dal 2004): i bookmaker hanno prezzato correttamente anche il calo del fattore campo nelle partite a porte chiuse. Non trovano errori di prezzo.
- **Dati disponibili:** OddsPapi ha il basket (sportId 11) con storico gratuito, quindi lo stesso test CLV del tennis e del calcio si può fare subito.

## Formula 1
- Ricerca: le **qualifiche** sono il miglior predittore della gara. I mercati più studiati sono i **testa a testa tra piloti**, soprattutto compagni di squadra. Modelli statistici e fisici arrivano vicino al mercato, ma non lo battono in modo dimostrato.
- **Problema dati:** OddsPapi **non ha** gli sport motoristici (nessun F1/MotoGP nell'elenco di 60 sport). Mancano quindi quote storiche gratuite. Risultati e tempi: API Jolpica (ex Ergast) e FastF1 da verificare.
- Solo 24 gare all'anno, ma tanti testa a testa per gara (circa 10-20 coppie): circa 300-400 scommesse all'anno, comunque poche.

## MotoGP
- Risultati ufficiali: l'API pubblica di motogp.com ha circa 78 stagioni (usata da scraper terzi). Da verificare l'accesso dalla nostra shell.
- Nessuna fonte gratuita di quote storiche trovata. Stessi limiti della F1, con mercati ADM ancora più ristretti.

## Priorità proposte
1. **Basket:** test CLV su OddsPapi per LBA, EuroLeague e NBA. Ipotesi principale: **Under nei totali a inizio stagione** (c'è un motivo plausibile e studi pubblicati).
2. **F1 e MotoGP:** raccolta prospettica delle quote testa a testa dei siti ADM (odss-api, se le offre) + dati di qualifica. Test possibile solo dopo mesi: priorità bassa.
