# Basket – 7 dicembre 2026

## Fatto alle 10:43
- Catalogo OddsPapi del basket scaricato: 8.892 mercati, 59 tipi (totali, handicap, totali di squadra per partita, tempi e quarti, supplementari). Tornei: NBA (132), EuroLeague (138), LBA Serie A (262), Serie A2 (1520), più gli altri.
- Le fixture di OddsPapi **non hanno il punteggio** (campi: stato, orari, partecipanti). Per i risultati serve un'altra fonte.
- Avviato il **censimento di tutti i mercati** (sport 11) per NBA, EuroLeague, Serie A e Serie A2 degli ultimi 120 giorni: per ogni listino (Pinnacle + 8 ADM) la quota a 24h, a 3h e alla chiusura. È in coda dietro il censimento del calcio, durata stimata 3–4 ore.
- Analisi programmata alle 15:13.

## Ipotesi da testare
1. Totali NBA nelle prime settimane: Under sottovalutato (letteratura 2007–2013, forse riassorbito dal mercato).
2. Serie A2 (meno seguita) contro NBA: i listini ADM sono più lontani da Pinnacle?
3. Classifica di tutti i mercati (quarti, tempi, totali di squadra) come per il calcio.

## Censimento basket – 7 dicembre 2026 pomeriggio
Dati: OddsPapi storico, 695 partite finite (NBA 336, EuroLeague 150, LBA Serie A 79, Serie A2 130), set-dic 2026; 7 listini dell'utente + Pinnacle. Script: /home/claude/mercati/classifica.py con TORNEO=..., uscite in /home/claude/mercati/out_basket_*.
- Quota migliore ADM giocata sempre: sempre negativa. Testa a testa circa -4%, totali e handicap -5%, mercati dei tempi da -6% a -9%. Serie A2 la piu' cara (margini 10-11%) e la piu' allineata (la regola vi trova 3 casi).
- REPLICA della regola fissata sul calcio (quota ADM a 3h > giusto Pinnacle 3h di oltre l'1%): basket +1,26% CLV su 792 selezioni / 364 partite (IC 0,9-1,6%); calcio +1,2% su 128. Curva per soglia quasi identica (0%: +0,4; 1%: +1,3; 2%: +2,4). Valore medio a 3h +1,7%, ne resta circa il 75% alla chiusura.
- Calo nel tempo: ott +1,5%, nov +1,1%, dic +0,6% (62 casi). Lo stesso andamento si vede nel calcio.
- Totali partita (incl. supplementari), soglia 1%: +1,9% su 268 (Over e Under simili).
- Under NBA a inizio stagione: nessun segnale nei prezzi; CLV Over e Under circa -5% in tutte le settimane 1-7, p Under Pinnacle 0,49-0,51. Per una distorsione presente anche nella chiusura servono punteggi: sporting-events.org ha un CSV gratuito, ma non e' raggiungibile dalla shell (non aggirato).
- Prossimo: paper trading notturno della regola (soglia 1%) su calcio e basket; se regge 4 settimane, avviso automatico pre-partita (costi da presentare all'utente prima).
