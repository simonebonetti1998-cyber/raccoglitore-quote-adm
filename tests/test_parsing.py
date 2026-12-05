"""Verifica che il parsing segua la struttura JSON documentata dai fornitori.
Le risposte qui sotto sono ESEMPI costruiti dalla documentazione, non dati reali."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "collector"))
import common
common.DATA = tempfile.mkdtemp(); common.STATE = tempfile.mkdtemp()
import odss_collect, oddspapi_backfill

odss = {"count": 1, "next_after": None, "delta_token": "tok1", "odds": [{
    "event_id": "a3f9", "event": "Home FC - Away FC", "sport": "calcio", "league": "Serie A",
    "home_team": "Home FC", "away_team": "Away FC", "commence_time": "2026-10-10T18:00:00Z",
    "state": "prematch", "market": "ou", "line": 2.5, "scope": "match", "period": "full_time",
    "bookmakers": [{"key": "snai", "country": "IT", "playable_it": True, "family": "platform_a",
                    "outcomes": {"OVER": 1.9, "UNDER": 1.85}, "suspended": ["UNDER"],
                    "last_update": "2026-10-10T17:58:00.000Z"}]}]}
r = odss_collect.parse(odss, "2026-10-10T18:00:00+00:00")
assert len(r) == 2 and r[0]["selezione"] == "OVER" and r[0]["quota"] == 1.9 and r[0]["linea"] == 2.5
assert r[1]["sospesa"] == 1 and r[0]["sospesa"] == 0

hist = {"fixtureId": "id1", "bookmakers": {"sisal.it": {"markets": {"101": {"outcomes": {
    "101": {"players": {"0": [{"id": 1, "createdAt": "2025-04-16T20:16:45+00:00", "price": 1.73,
                                 "limit": 1000, "active": False, "exchangeMeta": None},
                                {"id": 2, "createdAt": "2025-04-17T10:00:00+00:00", "price": 1.70,
                                 "limit": 1000, "active": True, "exchangeMeta": None}]}}}}}}}}
fx = {"fixtureId": "id1", "participant1Name": "A", "participant2Name": "B",
      "startTime": "2025-04-18T18:45:00Z", "tournamentId": "23", "tournamentName": "Serie A"}
h = oddspapi_backfill.parse(fx, hist, "now")
assert len(h) == 2 and h[1]["quota"] == 1.70 and h[0]["tipo_dato"] == "REALE_ADM_STORICO"
p = common.write_rows("test", r + h)
assert p and os.path.exists(p)
print("Tutti i test di parsing superati:", len(r), "+", len(h), "righe ->", p)
