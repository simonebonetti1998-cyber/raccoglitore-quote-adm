"""1 richiesta: elenco degli sport e dei mercati disponibili su odss-api, salvato in state/odss_sports.json."""
import os, json
from common import http_get, save_state, load_state
BASE = "https://odss-api.com/api/v1"
h = {"x-api-key": os.environ["ODSS_API_KEY"]}
try:
    r = http_get(f"{BASE}/sports", headers=h)
except Exception as e:
    r = {"errore": str(e)}
save_state("odss_sports", r)
st = load_state("odss", {}); st["richieste_mese"] = st.get("richieste_mese", 0) + 1; save_state("odss", st)
print(json.dumps(r)[:3000])
