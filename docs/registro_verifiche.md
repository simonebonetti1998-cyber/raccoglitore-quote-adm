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
