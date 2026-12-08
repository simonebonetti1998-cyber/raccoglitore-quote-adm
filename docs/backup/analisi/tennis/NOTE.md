# Test tennis – 6 dicembre 2026, mattina

## Dati trovati
- **Usati:** file annuali tennis-data.co.uk ATP 2000–2018 dal mirror GitHub `edouardthom/ATPBetting` (cartella Data). **Manca il 2014.** In tutto 47.671 partite, con quote Bet365 e Pinnacle e i risultati.
- **Non trovati gratis:** quote dei Challenger e degli ITF, quote WTA complete e anni dopo il 2018. Il repository originale di Sackmann non è accessibile da questa sessione. Il mirror `Aneeshers/tennis-sackmann-archive` funziona (risultati Challenger 2024 compresi), ma senza quote. Il pacchetto R `skoval/deuce` ha le quote solo per gli Slam fino al 2023.
- **Scelta:** test sul circuito ATP principale 2003–2018. La parte "tornei minori" dell'ipotesi resta **non testata** per mancanza di quote gratuite.

## Metodo (elo_tennis.py)
- Elo generale + Elo per superficie, con K = 250/(n+5)^0,4. Combinazione 50/50, peso scelto sul solo sviluppo.
- Split temporale: riscaldamento 2000–02, sviluppo 2003–10, validazione 2011–13, test 2015–18 (mai usato per scegliere).
- Ritiri, walkover e squalifiche (1.767) esclusi dalle scommesse perché le regole di liquidazione cambiano da bookmaker a bookmaker. Escluse anche le partite in cui un giocatore aveva meno di 10 partite alle spalle.
- Quote senza margine con metodo proporzionale (mercato a 2 esiti).

## Risultati
1. **L'Elo è peggiore del mercato in tutti i periodi.** Log-loss sul test: Elo 0,603, Pinnacle 0,569, Bet365 0,570.
2. **L'Elo non aggiunge informazione a Pinnacle.** In una regressione con entrambi, il peso dell'Elo è circa 0 in sviluppo (−0,07), validazione (+0,03) e test (−0,02).
3. **Puntare dove l'Elo vede valore fa perdere sempre**, con intervalli di confidenza tutti sotto zero. La soglia scelta sullo sviluppo è 0%: in sviluppo il ROI è −12,7% con Bet365, sul test −10,5% con Bet365 e −6,1% con Pinnacle. Alzando la soglia va peggio, perché si selezionano proprio le partite in cui il modello sbaglia di più.
4. **Il bias favorito/sfavorito nel tennis è forte e costante.** Puntare sempre sul favorito con Bet365 dà da −2,4% a −4,0%; sempre sullo sfavorito da −13% a −17%. Il margine medio di Bet365 è circa il 7%, quello di Pinnacle circa il 2,4%.
5. **Partite tra giocatori oltre il 100° posto** (come approssimazione di "poco seguite"): solo 200–460 per periodo, troppo poche. Il ROI nel test è +4% ma con intervallo tra −14% e +24%: **nessuna prova**.

## Conclusione
Un Elo "da manuale" non batte i bookmaker nel tennis ATP principale, nemmeno da lontano: era il risultato atteso, ma ora è misurato. Restano aperte due strade:
- **I tornei minori** (Challenger/ITF), dove la tesi dell'utente ha più senso. Servono quote: il raccoglitore ADM (odss-api) può accumularle in avanti. Lo storico OddsPapi copre il tennis? Da verificare.
- **Modelli più ricchi del solo Elo**: stanchezza (minuti giocati nei giorni prima), ritorno da infortunio, cambio di superficie, partite al meglio dei 5 set. Ma la soglia da superare è il mercato Pinnacle, molto preciso.

Uso pratico immediato: nel tennis le quote basse (favoriti) costano molto meno di quelle alte. Se un giorno si gioca, conviene stare sui favoriti, dove il bookmaker trattiene meno.
