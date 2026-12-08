"""Riunisce gli ID evento che rappresentano la stessa partita (nomi squadra in lingue diverse).
Regola: stesso orario di inizio (al minuto) + somiglianza dei nomi + probabilita' 1X2 quasi uguali."""
import re, unicodedata, difflib, numpy as np, pandas as pd

STOP = {"fc","cf","ac","as","sc","ssc","us","cd","ud","afc","club","calcio","de","del","the","sk","fk","bk","if",
        "asd","ssd","gsd","srl","real","atletico","sporting","city","united","u17","u18","u19","u20","u21","u23",
        "women","w","fem","femminile","b","ii","reserves","polisportiva","sv","vfb","vfl","rb","cultura","deporte","y"}
def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return [t for t in re.findall(r"[a-z]+", s) if t not in STOP and len(t) >= 3]
def sim(a, b):
    ta, tb = norm(a), norm(b)
    if not ta or not tb: return 0.0
    if set(ta) & set(tb): return 1.0
    return difflib.SequenceMatcher(None, " ".join(ta), " ".join(tb)).ratio()

def unisci(d):
    """d: osservazioni grezze. Ritorna mappa event_id_fonte -> partita_id."""
    x = d[(d.mercato == "1x2") & (d.periodo == "full_time")]
    pr = x.pivot_table(index="event_id_fonte", columns="selezione", values="quota", aggfunc="median")
    pr = pr.div(pr.rdiv(1).sum(axis=1), axis=0).rdiv(1)   # prob. normalizzate dalla quota mediana
    pr = pr.reindex(columns=["HOME", "DRAW", "AWAY"])
    ev = d.drop_duplicates("event_id_fonte").set_index("event_id_fonte")[["data_ora_evento_utc", "squadra_casa", "squadra_ospite"]].copy()
    ev["t"] = pd.to_datetime(ev.data_ora_evento_utc, utc=True, format="mixed").dt.floor("min")
    ev = ev.join(pr)
    mapping = {}
    for t, g in ev.groupby("t"):
        reps = []          # un rappresentante per partita: niente concatenazioni a catena
        for i in g.index:
            A = g.loc[i]; found = None
            for r in reps:
                Bb = g.loc[r]
                sh, sa = sim(A.squadra_casa, Bb.squadra_casa), sim(A.squadra_ospite, Bb.squadra_ospite)
                if max(sh, sa) < 0.8 or min(sh, sa) < 0.5:
                    continue
                if np.isfinite(A.HOME) and np.isfinite(Bb.HOME) and (abs(A.HOME - Bb.HOME) > 0.05 or abs(A.AWAY - Bb.AWAY) > 0.05):
                    continue    # quote troppo diverse: probabilmente non e' la stessa partita
                found = r; break
            if found is None:
                reps.append(i); found = i
            mapping[i] = found
    return pd.Series(mapping, name="partita_id")
