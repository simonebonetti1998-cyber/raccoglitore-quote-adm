# Procedura dal vivo — ogni weekend di gara (da marzo 2027)

Simulazione su carta finché i risultati non confermano il metodo. Nessun soldo vero.

| Quando | Cosa | Chi |
|---|---|---|
| Venerdì sera / sabato | Scaricamento automatico di libere, qualifiche sprint e sprint (GitHub Actions) | automatico |
| Sabato sera, dopo le qualifiche | 1. Pacchetto del weekend (griglia, long run, sprint, meteo, forma, storico) | Claude |
| | 2. Muretto v7 su agente separato → giocate candidate | Claude |
| | 3. Modello matematico (6.000 gare simulate) → probabilità | Claude |
| | 4. Filtro: modello ≥ 60% | Claude |
| Domenica mattina | 5. Quote dei bookmaker italiani sulle giocate rimaste (raccolta ADM o inserite a mano) | Claude / utente |
| | 6. Schedina finale: solo quote ≥ 1/p del modello + 5% | Claude |
| Domenica sera | 7. Esiti, saldo, aggiornamento cruscotto e registro | Claude |

## Da preparare prima di marzo
- Scaricamento automatico dei dati 2027 (libere, sprint, qualifiche) appena esce il calendario.
- Modello matematico aggiornato con la stagione 2026 completa.
- Raccolta quote dei bookmaker italiani su testa a testa tra compagni e primi 10.
- Archivio Betfair (se l'utente riattiva il conto): verificare il valore reale del metodo sul 2022-2025.
- Registro delle giocate su carta, per misurare a fine stagione se il Muretto e il modello battono le quote.
