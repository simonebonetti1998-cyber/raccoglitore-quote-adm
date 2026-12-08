"""Scarica i file CSV gratuiti di football-data.co.uk (risultati, statistiche e quote di chiusura)
per la stagione in corso e la precedente. Il sito mette a disposizione i file per l'analisi delle scommesse.
Salva in data/football_data/<stagione>/<lega>.csv (sovrascrive: sono file ufficiali aggiornati dal sito)."""
import os, time, urllib.request
LEGHE = ["I1", "I2", "E0", "E1", "D1", "D2", "SP1", "SP2", "F1", "F2", "N1", "B1", "P1", "T1", "G1", "SC0"]
STAGIONI = os.environ.get("FD_STAGIONI", "2627,2526").split(",")
for st in STAGIONI:
    os.makedirs(f"data/football_data/{st}", exist_ok=True)
    for l in LEGHE:
        url = f"https://www.football-data.co.uk/mmz4281/{st}/{l}.csv"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ricerca-quote/1.0"})
            b = urllib.request.urlopen(req, timeout=60).read()
            open(f"data/football_data/{st}/{l}.csv", "wb").write(b)
            print(st, l, len(b))
        except Exception as e:
            print(st, l, "errore", e)
        time.sleep(2)
