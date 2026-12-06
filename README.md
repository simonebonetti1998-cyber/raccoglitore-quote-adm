# Raccoglitore quote ADM

Raccolta automatica e gratuita delle quote dei bookmaker con concessione ADM per il progetto di ricerca sulle inefficienze. Gira su GitHub Actions, quindi il tuo computer può restare spento.

| Flusso | Fonte | Cosa raccoglie | Frequenza | Quota gratuita |
|---|---|---|---|---|
| `raccolta.yml` | odss-api | Quote **correnti** pre-match dei soli bookmaker ADM (`playable_it=true`): calcio (1X2, O/U, GG/NG, handicap asiatico ed europeo, doppia chance) e tennis (mercati della partita) | una volta al giorno, 17:17 | 500 richieste/mese: ogni raccolta completa ne usa ~15 (calcio ~13, tennis ~1-3), tetto prudente a 460 |
| `storico.yml` | OddsPapi | **Storico** di ogni variazione di prezzo sulle partite già giocate, listini ADM indipendenti + Pinnacle come riferimento | ogni notte, finché non ha finito | lo storico non consuma quota; circa 5 richieste per l'avvio |

## Attivazione (una volta sola)

1. Crea un repository **privato** su GitHub e carica questi file. Se colleghi GitHub a Claude, lo faccio io.
2. Nel repository vai su **Settings → Secrets and variables → Actions → New repository secret** e aggiungi:
   - `ODSS_API_KEY` = la chiave di odss-api.com
   - `ODDSPAPI_API_KEY` = la chiave di oddspapi.io
3. Vai su **Actions**, apri "Storico quote ADM" e premi **Run workflow** (le date si possono lasciare come sono). Poi apri "Raccolta quote ADM" e premi **Run workflow** per una prima prova.
4. Controlla il file `state/registro_odss.csv e state/registro_oddspapi.csv`: c'è una riga per ogni esecuzione. È la prova che la raccolta è attiva.

## Dove finiscono i dati

- `data/odss/AAAA/MM/GG/HHMMSS.csv.gz` e `data/oddspapi/...`: un nuovo file per ogni esecuzione, mai sovrascritto.
- `python collector/carica_database.py` unisce tutto in `quote_adm.sqlite` per le analisi.
- Ogni riga ha il campo `tipo_dato`: `REALE_ADM_PROSPETTICO`, `REALE_ADM_STORICO`, `REALE_RIFERIMENTO_ESTERO` (Pinnacle) oppure `SIMULATO_SANDBOX` (solo nei test).

## Avvertenze

- **Il codice non è ancora stato provato con le API vere**: dal mio ambiente non posso raggiungerle. Il parsing è testato su risposte costruite a partire dalla documentazione (`tests/test_parsing.py`). La prima esecuzione su GitHub è il vero collaudo: se qualcosa non torna, lo correggo leggendo il log.
- **Il repository deve restare privato**: i termini di odss-api vietano di ridistribuire i dati.
- **Cloni**: il recupero dello storico scarta automaticamente i marchi segnalati come `cloneOf` (per esempio Snai, che usa il listino Sisal), così le osservazioni non vengono contate due volte.
