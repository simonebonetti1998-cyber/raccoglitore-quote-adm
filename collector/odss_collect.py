"""Raccolta PROSPETTICA da odss-api: quote correnti dei soli bookmaker ADM (playable_it=true).

Il delta_token di odss-api scade dopo 10 minuti, quindi con una raccolta al giorno ogni esecuzione
e' una sincronizzazione completa. Conti del piano gratuito (500 richieste/mese, tetto prudente 460):
  calcio ~13 pagine + tennis ~1-3 pagine = ~15 richieste al giorno -> ~450 al mese.
Una pagina = fino a 5000 righe (partita x mercato x linea).

Variabili d'ambiente: ODSS_API_KEY (obbligatoria), ODSS_SPORTS (default "calcio,tennis"),
ODSS_MARKETS_CALCIO (default 1x2,ou,btts,ah,eh,dc), ODSS_MAX_PAGES (per sport, default 16),
ODSS_BUDGET_MESE (default 460).
"""
import os, sys, time
from common import http_get, write_rows, load_state, save_state, log_run, now_utc

BASE = "https://odss-api.com/api/v1"
MOCK = os.environ.get("ODSS_MOCK") == "1"          # usa la sandbox pubblica per i test
KEY = os.environ.get("ODSS_API_KEY", "")
SPORTS = [s.strip() for s in os.environ.get("ODSS_SPORTS", "calcio,tennis").split(",") if s.strip()]
# per il calcio filtriamo i mercati della fase 1; per gli altri sport prendiamo tutti i mercati partita
MARKETS = {"calcio": os.environ.get("ODSS_MARKETS_CALCIO", "1x2,ou,btts,ah,eh,dc")}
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


def sport_keys(headers, st):
    """Una volta sola (1 richiesta): elenco degli sport validi, salvato in state/odss_sports.json."""
    known = load_state("odss_sports", None)
    if known is None and not MOCK:
        try:
            known = http_get(f"{BASE}/sports", headers=headers)
            save_state("odss_sports", known)
        except Exception as e:
            print("elenco sport non disponibile:", e); known = {}
        st["richieste_mese"] = st.get("richieste_mese", 0) + 1
    text = str(known).lower()
    out = []
    for s in SPORTS:
        if not known or s in text:
            out.append(s)
        else:   # nome diverso (es. "tennis-atp"): prendo le chiavi che lo contengono
            items = known if isinstance(known, list) else known.get("sports", known.get("data", []))
            keys = [str(i.get("key", i.get("sport", i)) if isinstance(i, dict) else i) for i in items]
            out += [k for k in keys if s in k.lower()] or [s]
    return out


def sync_sport(sport, st, budget, headers, ts):
    """Sincronizzazione completa di uno sport, con ripresa se si era fermata a meta'."""
    url = f"{BASE}/mock/odds" if MOCK else f"{BASE}/odds"
    params = {"sport": sport, "playable_it": "true", "state": "prematch", "limit": 5000, "changed_since": ""}
    if MARKETS.get(sport):
        params["market"] = MARKETS[sport]
    if sport == "tennis" or sport not in MARKETS:
        params["scope"] = "match"           # niente scommesse sui singoli giocatori/statistiche
        params["content"] = "match"
    pend = st.setdefault("in_sospeso", {})
    after, rows, pages = pend.get(sport, ""), [], 0
    while pages < min(MAX_PAGES, budget):
        params["after"] = after
        try:
            data = http_get(url, params=params, headers=headers)
        except RuntimeError as e:
            if ("HTTP 410" in str(e) or "HTTP 400" in str(e)) and after:   # cursore scaduto: si riparte
                pages += 1; after = ""; continue
            raise
        pages += 1
        if not data:
            break
        rows += parse(data, ts)
        after = data.get("next_after")
        if not after:
            break
    if after:
        pend[sport] = after
    else:
        pend.pop(sport, None)
    path = write_rows(f"odss/{sport}" if sport != "calcio" else "odss", rows)
    return pages, len(rows), bool(after), path


def main():
    if not KEY and not MOCK:
        sys.exit("Manca ODSS_API_KEY (segreto GitHub).")
    st = load_state("odss", {})
    for k in ["delta_token", "after_in_sospeso", "since_in_sospeso"]:
        st.pop(k, None)                      # vecchio schema a delta, non piu' usato
    mese = time.strftime("%Y-%m")
    if st.get("mese") != mese:
        st["mese"], st["richieste_mese"] = mese, 0
    limit = int(os.environ.get("ODSS_BUDGET_MESE", "460"))
    headers = {} if MOCK else {"x-api-key": KEY}
    ts = now_utc()
    if limit - st["richieste_mese"] <= 0:
        log_run("odss", {"saltata": "tetto mensile raggiunto", "richieste_mese": st["richieste_mese"]})
        save_state("odss", st); print("Tetto mensile raggiunto: esecuzione saltata"); return
    sports = sport_keys(headers, st)
    report = {}
    for sp in sports:
        budget = limit - st["richieste_mese"]
        if budget <= 0:
            report[sp] = "saltato: tetto mensile"; continue
        try:
            pages, n, incompleta, path = sync_sport(sp, st, budget, headers, ts)
        except RuntimeError as e:
            report[sp] = f"errore: {str(e)[:120]}"; continue      # uno sport che fallisce non ferma gli altri
        st["richieste_mese"] += pages
        st["richieste_totali"] = st.get("richieste_totali", 0) + pages
        report[sp] = {"pagine": pages, "righe": n, "incompleta": incompleta, "file": path or "-"}
    st["ultima_esecuzione"] = ts
    save_state("odss", st)
    log_run("odss", {"sport": report, "richieste_mese": st["richieste_mese"]})
    print("odss-api:", report, "| richieste del mese:", st["richieste_mese"])


if __name__ == "__main__":
    main()
