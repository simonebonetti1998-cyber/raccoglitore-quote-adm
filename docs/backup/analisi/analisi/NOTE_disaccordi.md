# Mappa dei disaccordi e raccolta tennis – 6 dicembre 2026, mattina

## A) Raccoglitore
- **Tennis aggiunto.** Esecuzione manuale alle 10:16 UTC riuscita: calcio in 12 pagine (1.072.551 righe, completa), tennis in 1 pagina (17.859 righe: **453 partite, 46 bookmaker**). Tornei: soprattutto **Challenger** (Monastir, Trnava, Rio, La Paz, Copenaghen, Angers, Quito) e tornei che la fonte etichetta col nome del paese (Thailandia, Brasile, Cile, Colombia: probabilmente ITF o Challenger). Mercati: testa a testa (moneyline), Over/Under game, handicap game, set betting, risultato esatto in set.
- **Nuova logica:** il delta_token scade dopo 10 minuti, quindi ogni esecuzione è una sincronizzazione completa per sport, con ripresa se si ferma a metà. Per il tennis si escludono le scommesse sui giocatori e le statistiche (scope=match).
- **Conti del budget:** circa 13 richieste per esecuzione (calcio 12 + tennis 1), più la ripresa quando serve. Il cron è una volta al giorno alle 17:17 ora italiana: circa 13 × 25 giorni = 325, più le 55 già usate = **circa 380 su 460** a dicembre. Margine per qualche esecuzione manuale.
- **Storico OddsPapi:** 522 partite di Serie A su 522 elaborate (327 con dati, le altre 404 = oltre la profondità del piano gratuito), 14,6 milioni di variazioni di quota, 115 MB. Dati odss: 22 MB.

## B) Disaccordi tra i 16 listini dell'utente (ultima fotografia, 1X2 calcio e testa a testa tennis)
Metodo: per ogni partita con almeno 4 dei suoi listini, probabilità senza margine (metodo power) dell'esito 1 (calcio) o del primo giocatore (tennis). Disaccordo = deviazione standard tra listini; forbice = massima − minima. Partite unite tra nomi diversi con `unisci_eventi.py` (nel tennis si usa il gruppo della fonte, perché l'ordine dei giocatori può cambiare tra listini). Scartati come "probabile partita sbagliata" i listini lontani dal consenso di oltre 6 punti: 8 nel calcio, 4 nel tennis.

| Sport / gruppo | Partite | Disaccordo medio | Forbice media | Partite con forbice > 5 punti |
|---|---|---|---|---|
| Tennis Challenger | 51 | 1,30 pp | 3,5 pp | **29%** |
| Tennis, tornei col nome del paese | 27 | 1,29 pp | 3,0 pp | 22% |
| Tennis ITF | 11 | 1,23 pp | 3,3 pp | 18% |
| Calcio Serie D | 73 | 0,81 pp | 2,9 pp | 14% |
| Calcio Serie C | 16 | 0,78 pp | 3,2 pp | 13% |
| Calcio, altri campionati | 525 | 0,64 pp | 2,1 pp | 4% |
| Calcio Serie A | 15 | 0,64 pp | 2,2 pp | 0% |
| Calcio Champions | 40 | 0,63 pp | 2,2 pp | 0% |
| Calcio, top europei | 138 | 0,56 pp | 1,9 pp | 1% |

**Lettura:**
- **Nel tennis minore i listini sono in disaccordo circa il doppio che nel calcio.** Quasi una partita Challenger su tre ha una forbice oltre 5 punti percentuali tra i siti dell'utente. Nel calcio questo succede quasi solo in Serie D e Serie C.
- **È coerente con l'intuizione dell'utente:** dove c'è meno traffico, i bookmaker sono meno sicuri delle probabilità.
- **Attenzione:** disaccordo non significa guadagno. Dice solo che **almeno un listino** sbaglia. Per sapere quale, servono i **risultati** e un modello (o la quota di chiusura). È il prossimo dato da procurarsi per il tennis Challenger: i risultati non arrivano dalla fonte delle quote.
- Esempi delle forbici più ampie: Seravezza Pozzi–Scandicci (Serie D, 9 punti), Malacarne–Aguilar Cardozo (Challenger Brasile, 9 punti), Gagliardo–Paez (Challenger Rio, 7 punti).

## Prossimi passi proposti
1. Accumulare ogni giorno le quote tennis Challenger/ITF e calcio Serie C/D dei 16 listini.
2. Trovare una fonte di **risultati** del tennis Challenger/ITF: OddsPapi (fixture con punteggio?) oppure il mirror GitHub dei dati Sackmann, che però non è aggiornato in tempo reale.
3. Primo test dopo 2–3 settimane: il listino "fuori dal coro" nelle partite con forbice ampia ha torto o ragione? Si misura con risultati e quota di chiusura.
