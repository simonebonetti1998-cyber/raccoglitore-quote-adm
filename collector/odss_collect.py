"""Raccolta PROSPETTICA da odss-api: quote correnti dei soli bookmaker ADM (playable_it=true).

Strategia per stare nel piano gratuito (500 richieste/mese):
  - prima esecuzione: sincronizzazione completa (changed_since vuoto);
  - esecuzioni successive: solo le VARIAZIONI (delta_token), cioe' esattamente
    le nuove osservazioni di prezzo che vogliamo archiviare;
  - un'esecuzione ogni 3 ore = ~240 esecuzioni/mese, di norma 1 pagina ciascuna.
Variabili d'ambiente: ODSS_API_KEY (obbligatoria), ODSS_LEAGUES (default sotto),
ODSS_MARKETS (default 1x2,ou,btts,ah,eh,dc), ODSS_MAX_PAGES (default 12).
"""
import os, sys, time
from common import http_get, write_rows, load_state, save_state, log_run, now_utc

BASE = "https://odss-api.com/api/v1"
MOCK = os.environ.get("ODSS_MOCK") == "1"          # usa la sandbox pubblica per i test
KEY = os.environ.get("ODSS_API_KEY", "")
MARKETS = os.environ.get("ODSS_MARKETS", "1x2,ou,btts,ah,eh,dc")
MAX_PAGES = int(os.environ.get("ODSS_MAX_PAGES", "16"))


def parse(payload, ts):
    rows = []
    for ev in payload.get("odds", []):
        for bk in ev.get("bookmakers", []):
            susp = set(bk.get("suspended") or [])
            for sel, price in (bk.get("outcomes") or {}).items():
                rows.append({
                    "fonte_id": "ODSS_API" + ("_MOCK" if MOCK else ""),
                    "event_id_fonte": ev.get("event_id"), "sport": ev.get("sport"),
                    "campionato": ev.get("league"), "data_ora_evento_utc": ev.get("commence_time"),
                    "squadra_casa": ev.get("home_team"), "squadra_ospite": ev.get("away_team"),
                    "bookmaker": bk.get("key"), "famiglia_listino": bk.get("family", ""),
                    "mercato": ev.get("market"), "periodo": ev.get("period"),
                    "linea": "" if ev.get("line") is None else ev.get("line"),
                    "selezione": sel, "quota": price, "sospesa": int(sel in susp),
                    "attiva": "", "limite_puntata": "",
                    "ts_fornitore_utc": bk.get("last_update"), "ts_rilevazione_utc": ts,
                    "tipo_dato": "SIMULATO_SANDBOX" if MOCK else "REALE_ADM_PROSPETTICO",
                })
    return rows


def main():
    if not KEY and not MOCK:
        sys.exit("Manca ODSS_API_KEY (segreto GitHub).")
    st = load_state("odss", {"delta_token": ""})
    # tetto mensile: il piano gratuito ha 500 richieste/mese, ne teniamo 40 di scorta
    mese = time.strftime("%Y-%m")
    if st.get("mese") != mese:
        st["mese"], st["richieste_mese"] = mese, 0
    budget = int(os.environ.get("ODSS_BUDGET_MESE", "460")) - st["richieste_mese"]
    if budget <= 0:
        log_run("odss", {"saltata": "tetto mensile raggiunto", "richieste_mese": st["richieste_mese"]})
        print("Tetto mensile raggiunto: esecuzione saltata"); return
    params = {"sport": "calcio", "market": MARKETS, "playable_it": "true", "state": "prematch",
              "limit": 5000, "changed_since": st.get("delta_token", "")}
    url = f"{BASE}/mock/odds" if MOCK else f"{BASE}/odds"
    headers = {} if MOCK else {"x-api-key": KEY}
    # se l'esecuzione precedente si era fermata a meta', riprende dallo stesso punto
    if st.get("after_in_sospeso"):
        params["changed_since"] = st.get("since_in_sospeso", "")
    ts, rows, pages, after, token = now_utc(), [], 0, st.get("after_in_sospeso", ""), None
    while pages < min(MAX_PAGES, budget):
        params["after"] = after
        try:
            data = http_get(url, params=params, headers=headers)
        except RuntimeError as e:
            # il delta_token vale solo 10 minuti: se e' scaduto si riparte da una sincronizzazione completa
            if "HTTP 410" not in str(e) or (params["changed_since"] == "" and not after):
                raise
            pages += 1
            params["changed_since"], after = "", ""
            st.pop("after_in_sospeso", None); st.pop("since_in_sospeso", None)
            continue
        pages += 1
        if not data:
            break
        rows += parse(data, ts)
        token = data.get("delta_token") or token
        after = data.get("next_after")
        if not after:
            break
    path = write_rows("odss", rows)
    if after:      # pagine rimaste: le prende la prossima esecuzione
        st["after_in_sospeso"], st["since_in_sospeso"] = after, params["changed_since"]
    else:
        st.pop("after_in_sospeso", None); st.pop("since_in_sospeso", None)
        if token:
            st["delta_token"] = token
    st["richieste_mese"] = st.get("richieste_mese", 0) + pages
    st["ultima_esecuzione"] = ts
    st["richieste_totali"] = st.get("richieste_totali", 0) + pages
    save_state("odss", st)
    log_run("odss", {"pagine": pages, "righe": len(rows), "incompleta": bool(after),
                    "richieste_mese": st["richieste_mese"], "file": path or "-"})
    print(f"odss-api: {pages} richieste, {len(rows)} osservazioni -> {path}")


if __name__ == "__main__":
    main()
