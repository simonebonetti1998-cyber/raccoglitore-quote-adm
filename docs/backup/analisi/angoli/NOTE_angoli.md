# Angoli – 7 dicembre 2026, mattina

## Dati
football-data (mirror xgabora), 115.011 partite con angoli in 22 campionati (Inghilterra dal 2000, Serie A dal 2005). Media angoli per partita: tra 9,3 e 10,8 secondo il campionato.

## Modello (modello_angoli.py)
Medie esponenziali (emivita 10 partite) di angoli fatti e subiti, separate per casa e trasferta, con ritorno verso la media di lega (K=8) e distribuzione binomiale negativa (r=52,7). Split: sviluppo fino a giugno 2019, validazione 2019–22, test dal luglio 2022.

## Risultati
- **Gli angoli sono quasi tutto caso.** La correlazione tra angoli previsti e reali è solo **0,13–0,16**: la media di una squadra spiega pochissimo di quanti angoli ci saranno nella partita.
- **Il modello "grezzo" è troppo sicuro di sé.** Quando dice 74% di Over 8,5, nel test succede il 68,5%; quando dice 26%, succede il 41%. Così com'è è **peggiore** della semplice media di lega.
- **Con la correzione verso la media di lega** (beta 0,42, cioè credere al modello solo per il 42%) batte di poco la media di lega in tutti e tre i periodi (Brier Over 9,5 nel test: 0,2476 contro 0,2501). Però **le previsioni variano solo di ±0,65 angoli** tra una partita e l'altra.
- **Conseguenza per l'idea dell'utente:** "media 10 angoli → Over 8,5 a 1,90 è valore" vale solo se la media è davvero 10 **per quella partita**. Le medie delle squadre regrediscono fortemente verso la media del campionato. Per trovare valore, il bookmaker dovrebbe sbagliare la linea di più di circa mezzo angolo: da verificare con le quote vere (censimento in corso).
