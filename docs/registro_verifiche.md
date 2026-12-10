# Registro delle verifiche

| Area | Conclusione | Esito | Trovato | Prossimo passo |
|---|---|---|---|---|
| Fonti quote | OddsPapi non copre i motori | SBAGLIATA | Il mio programma leggeva solo i primi 60 sport su 75. La F1 c'è (sport 82), ma il piano gratuito la blocca. Il prezzo del piano a pagamento non è pubblicato: va chiesto a OddsPapi | Ti preparo la richiesta; nessuna spesa senza il tuo via |
| Fonti quote | Per la F1 nessuna fonte di quote | INCOMPLETA | odss-api: nessun motore (verificato oggi, 39 sport). odds-api.io: nessun motore. OddsPapi: sì, a pagamento | Decidere su OddsPapi a pagamento (anche per lo storico 2026, utile a ricostruire il tipster) |
| Fonti quote | I tuoi 18 siti non sono tutti coperti: OddsPapi ne ha 7 | NUOVO | odds-api.io ha **tutti e 18** i tuoi siti (Sunbet, Betitaly, Bgame, DAZN Bet compresi). Mai controllato prima | Verifico piano gratuito e limiti, poi rifaccio surebet e quote migliori con tutti i siti |
| Fonti quote | odss-api: elenco sport | INCOMPLETA | Il file con l'elenco non veniva mai salvato (errore mio). Salvato oggi | Fatto |
| Risultati | Risultati tennis non raggiungibili (tennis-data, archivio Sackmann) | INCOMPLETA | Erano irraggiungibili solo dalla mia macchina di lavoro: il sistema automatico su GitHub li raggiunge, come oggi con football-data | Scaricarli e rifare il tennis con i risultati veri |
| Risultati | Nessuna fonte di risultati basket | SBAGLIATA | Trovati oggi i tabellini NBA gratuiti (sportsdataverse), aggiornati a ogni partita | Rifare l'ipotesi "Under NBA a inizio stagione" con i punteggi veri |
| Risultati | CSV sporting-events.org non scaricabile | INCOMPLETA | Stesso errore: provato solo dalla mia macchina | Riprovare dal sistema automatico |
| Risultati | Risultati calcio 2026-27 assenti (archivio fermo ad agosto) | SBAGLIATA | football-data.co.uk è raggiungibile dal sistema automatico: ora scarica 16 campionati ogni martedì e venerdì | Fatto |
| Metodi | Cartellini e arbitro: nessuna fonte | INCOMPLETA | football-data.co.uk ha l'arbitro per Inghilterra e Scozia e i cartellini per tutti i campionati | Test sui campionati inglesi; per la Serie A cercare le designazioni |
| Metodi | Bet builder non misurabile | INCOMPLETA | Controllato solo su OddsPapi | Verificare su odds-api.io |
| Metodi | Angoli: test solo gen-ago 2026 | INCOMPLETA | football-data 2026-27 ha gli angoli reali di set-dic | Estendere il test (Under angoli) |
| Metodi | Giocatori NBA: nomi mancanti | SBAGLIATA | Risolto oggi: nomi dei giocatori da OddsPapi e scommesse abbinate ai punteggi veri | Fatto |
| Metodi | F1: nessuno storico di quote, quindi niente ricostruzione del tipster | INCOMPLETA | Lo storico c'è su OddsPapi (a pagamento) | Ricostruire la stagione 2026 se approvi la spesa |
| Metodi | Regola "quota sopra il giusto"; quote appena pubblicate; trading; squadre popolari; fine stagione; quarti di linea | CONFERMATA | Verdetti basati su dati completi |  |
| Metodi | Favorita in trasferta Serie A; pareggio equilibrato | CONFERMATA | Ricontrollati oggi sulla stagione 2026-27 |  |
| Metodi | Tennis Challenger: i tuoi siti non superano mai Pinnacle | CONFERMATA | Basato sulle quote di 3 tuoi siti su 18; con odds-api.io si possono controllare tutti | Ricontrollare con tutti i 18 siti |
| Fonti quote F1 | Nessuno storico gratuito di quote F1 | SBAGLIATA | Kalshi (mercato di previsione USA, API pubblica gratuita) ha vincente, podio, testa a testa, pole, top 5/10, ritiri, con prezzi orari. Raccoglitore collector/kalshi_f1.py attivo | Analisi tipster e regole |
| Tipster | Il Driver: giocate passate non trovabili | INCOMPLETA | Ingegnere, Instagram @il__driver, canale pubblico Telegram solo su invito, VIP a pagamento, strumento DriverTech (90+ grafici), pubblica dal giovedì. Archivio pubblico web non leggibile (robots) | Esportazione chat Telegram dall'utente, se ancora iscritto |
| F1 metodo Driver | Passo delle libere non predice meglio della forma (7/12) | SBAGLIATA in parte | Con usura gomme, giro teorico e velocità: dopo le libere 77,7% vs 74,0% testa a testa; dopo le qualifiche 79,9% vs 79,0% griglia. Kalshi: prezzi post-qualifica si muovono verso il modello in 8 GP su 8 (CLV +27%, IC 18-39%); resa sui risultati +21% non significativa | Polymarket per più gare; verifica dal vivo da marzo 2027 |
| F1 metodo Driver | Dopo le qualifiche i prezzi si muovono verso il modello: +27% (Kalshi) | CORRETTA AL RIBASSO | Effetto del prezzo orario letto a +2h. A +4/6h: Polymarket 19 GP +4/5% (n.s.), Kalshi 8 GP +11/13%. La finestra esiste ma dura 2-3 ore | Raccolta minuto per minuto dal vivo da marzo 2027 |
| Polymarket | Storia prezzi solo ultimo mese | SBAGLIATA (errore mio) | La richiesta con interval=max non restituisce eventi vecchi; con finestre di date sì: 25 GP podio | Fatto |
| F1 modello | Esito delle gare ricavato dai tempi sul giro | SBAGLIATA (errore mio) | Penalità ignorate (es. Lawson Abu Dhabi 10° invece di 13°): ora classifica ufficiale f1db | Fatto, modelli rifatti |
| F1 modello | Abbinamento dei GP per nome | SBAGLIATA (errore mio) | "Qatar Airways" nel titolo dell'Australia: Qatar confuso con l'Australia; Canada, Italia, Spagna esclusi. Ora codice grandPrixId | Fatto; numeri aggiornati 77,4/73,7 e 78,9/78,6 |
| F1 stagione 2026 | Ricostruzione onesta gara per gara | NUOVO | 22 GP, 31 singole (18 vinte, quota 1,96), 9 multiple (3 vinte), capitale 100 -> 103,4; primi 5/10 meglio del podio | Aggiungere testa a testa; stagione 2025 |

## 2026-12-09 - Stagione F1 2026 rifatta (metodo "da ingegnere")
- Principio: il modello non usa mai le quote; la quota serve solo da controllo finale (quota minima = max(1,50; 1/p)). Basi da 1,25 a 1,49 solo nelle doppie.
- Modelli costruiti sul 2025 e verificati sul 2026: qualifica (Ridge + simulazione; il favorito fa la pole solo nel 22% dei casi, H2H di qualifica fra compagni 65%, 77% quando il modello è sicuro); gara (simulatore 10.000 gare: scuderia vincente e più punti, H2H fra qualsiasi coppia).
- Safety car e bandiera rossa ricostruite dal campo "status" dei giri TracingInsights 2022-2026. Lo storico per circuito prevede il 2026 PEGGIO della media semplice (Brier 0,292 contro 0,255). NON si giocano.
- Prezzi: Polymarket all'ultimo prezzo + 2 centesimi, esclusi i mercati fermi a 0,50; Kalshi al prezzo "ask" con bid presente e spread ≤ 0,12. Decisione: qualifiche a Q−1h, gara a Q+4h. Esiti verificati contro i risultati ufficiali f1db (0 discordanze su 1.350).
- Errori trovati e corretti in questa sessione: (1) gli H2H Polymarket fermi a 0,50 facevano sembrare una resa del +50% → esclusi; (2) un bug azzerava gli esiti di Kalshi; (3) i nomi Catalunya, Mexican e Brazil non venivano abbinati al GP; (4) le gambe di qualifica dentro le multiple usavano informazioni successive → escluse dalle multiple.
- Risultato: 68 singole (40 vinte), 8 multiple (3 vinte), 4 doppie (2 vinte). Capitale 100 → 122,2. Forchetta 95% della resa (bootstrap sui weekend): da −4,5% a +46%. Le stelle sono monotone: le previsioni si avverano il 53% con 1 stella e il 95% con 5 stelle.
- Regole scelte dopo aver visto il 2026: −1 stella a pole e podio; massimo 3 H2H per weekend. Da confermare in diretta nel 2027.
- Ancora aperto: 7 GP su 24 senza i prezzi di pole e scuderia su Polymarket (si può rilanciare il download).

## 2026-12-09 pomeriggio - Mercati migliori su più stagioni (finestra mobile)
- Dati 2022-2026 (TracingInsights e f1db). Ogni anno 2023-2026 è previsto solo con gli anni precedenti.
- Stelle monotone e calibrate in TUTTI e 4 gli anni. 5★ avverate 90-93%, 1★ 54-58%.
- Mercati verdi (3★+ giuste 74-88%): H2H scuderie, H2H piloti/compagni, H2H qualifica compagni, primi 6/10, Q3, primi 6 in qualifica, doppio arrivo a punti.
- Mercati rossi: vincente, pole, giro veloce, pilota classificato, poleman vince (nessuna previsione 3★ o nessun vantaggio). SC, VSC e rossa esclusi.
- Dopo le qualifiche il modello di gara rende quanto la sola griglia (skill ≈ 0). Il vantaggio vero sta PRIMA delle qualifiche: il modello sulle libere batte la forma del 5-10%.
- Soldi (schema nuovo, 5.000 €, solo mercati verdi con quote vere):
  - 2026: +910 € su 5.650 € giocati (+16%), 17 GP, forchetta da −400 a +2.419 €;
  - 2025: +474 € su 3 GP soltanto;
  - 2024: nessuna quota vera.
  Il vecchio +1.489 € (v2) era gonfiato da regole scelte sul 2026 e dai mercati delle scuderie.
- Vincente gruppo: trovati solo 5 gruppi veri, 1 previsione giusta su 5. Da raccogliere in diretta.
- Tentativo di scaricare articoli di news.bet365.com via Actions: negato dal sistema; non ripetuto.
- Da fare: anni 2019-2022 (clonare TracingInsights 2018-2021), opzioni per le quote ADM in diretta (Betfair Exchange .it, OddsPapi a pagamento), registrazione dei gruppi veri da marzo.
- AGGIORNAMENTO (stessa sera): esteso a 8 stagioni, 2019-2026, con dati TracingInsights dal 2018.
  - Finestra di allenamento scelta SOLO sul 2019-2023: "tutti gli anni prima" (Brier 0,1716), contro "ultimi 3 anni" (0,1721) e "solo l'anno prima" (0,1728).
  - Stelle monotone in tutti gli 8 anni: 5★ avverate 88-95%, 1★ 51-60%.
  - Mercati verdi confermati: 3★+ giuste 74-87% sull'insieme.
  - Soldi con i modelli nuovi (schema nuovo, 5.000 €, dopo le qualifiche): 2026 +744 € (+13%), forchetta da −574 a +2.182 €; 2025 +472 € su 3 GP.
  - Decidere dopo le libere: 2026 +731 €, ma 2025 −260 € (3 GP).
  - Il +910 € del PDF intermedio usava il modello allenato solo dal 2022: sostituito da questa versione.
  - Quote ADM in diretta: Betfair Exchange .it ha licenza ADM e chiave API "ritardata" gratuita (ritardo 1-180 s), per uso personale; serve un conto betfair.it verificato. Da verificare quali mercati F1 offre.

## 2026-12-09 sera - Penalità, meteo, fasce (richiesta dell'utente 17:58)
- Griglia vera con penalità al posto della qualifica: Brier gara 2024-26 da 0,1510 a 0,1529 (peggio); con qualifica più penalità 0,1511 (uguale). Non adottata.
- Meteo Open-Meteo (archivio di previsioni storiche, scaricato via Actions; 179 GP su 196): pioggia prevista e abilità sul bagnato dentro il modello. Nessun miglioramento (gara 0,1725 contro 0,1733). Il rumore extra per la pioggia in gara viene calibrato a 0.
- QUALIFICA BAGNATA (gomme intermedie/da bagnato più del 20% dei giri): previsioni 3★+ di qualifica giuste al 68% contro 84% all'asciutto, 17 GP; 2019-23 66%, 2024-26 74%. Nuova regola: niente giocate di qualifica se è prevista pioggia.
- Il sensore di pioggia dei dati (wR) dà falsi allarmi (Spagna 2018, Monaco 2019): si usa la quota di gomme da bagnato.
- Fasce (regole decise sul 2019-23): confermate sul 2024-26 le +1 (H2H scuderie in fondo, H2H qualifica compagni in fondo, H2H compagni in testa); smentite le −1 (Q3 a metà gruppo, primi 6 in qualifica). Effetto sui soldi con le quote disponibili: 2026 +746 € (prima +744), 2025 +272 € (prima +472, solo 3 GP).
- Analisi a tagli (scan.py): nel 2024-26 il modello è troppo prudente di circa 4 punti; metà e fondo gruppo hanno uno scarto positivo solido.
- Nota: le "previsioni storiche" Open-Meteo usano le prime ore di ogni corsa del modello, quindi sono più precise di una previsione vera del sabato.

## 2026-12-09 notte - Schedine 2019-2026 senza quote (esito giusto/sbagliato)
- Regole attuali più le stelle per fascia; niente qualifica se bagnata. Giocate solo dove la previsione ingenua (griglia per la gara, forma per la qualifica) fa pensare a una quota di almeno 1,50 e il nostro studio vede almeno il 5% in più.
- 964 giocate, 75% giuste (dal 67% del 2023 all'80% del 2026); 57 multiple vinte su 145.
- Limite: nel 2026 questa selezione dà l'80% di giuste, mentre le singole giocate con quote vere sono state giuste il 58%. La previsione ingenua è più ingenua del vero mercato: questi numeri sono ottimisti di 10-20 punti.
- "Due auto a punti" dà il 56% in questa selezione: spostato a giallo.
- Simulazione 2026 "per guadagnare di più" (7 varianti, 5.000 €):
  - base +796 €;
  - più giocate a weekend: +395 € (peggio);
  - giocare anche dopo le libere: +1.250 €;
  - libere più margine del 5% sulla quota minima: +1.450 € (+18%).
  Variante scelta sul 2026, quindi ottimistica. Sul 2025 (3 GP) perde 318 € contro i +279 € della base. Da provare su carta a marzo accanto alla base.
- Nota: la stessa variante gioca spesso lo stesso pilota in più testa a testa nello stesso GP: giocate legate fra loro.

## 2026-12-09 — Quote pubbliche (sportsbettingdime)
- 2020-22, 24 GP, quote inizio settimana: modello onesto -926 EUR, tetto -107 EUR. Margini: top10 10%, top6 17%, top3 18%, vincente 22%.
- 2025, 13 GP, quote dopo qualifiche (tabelle parziali): 10 giocate, 7 prese, +354 EUR. Brier modello 0.125 vs bookmaker 0.131.
- Esclusa riga Hamilton Singapore 2025 (incoerente).

## 2026-12-10 — Muretto, prova su 92 GP anonimi
- 2022-23 (44 GP, regole v5): 76% singole prese. 2024-25 (48 GP, regole v6, prova vera): 59%.
- Regge in entrambi: ingegnere + modello d accordo (modello >=60%) 81% / 70%; compagni + modello d accordo 78% / 77%.
- v6 scartata. Muretto v7 = ingegnere sceglie, modello filtra (>=60%), mercato principale testa a testa tra compagni.
