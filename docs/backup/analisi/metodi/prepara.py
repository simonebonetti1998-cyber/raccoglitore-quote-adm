import glob, pandas as pd, numpy as np
ADM={"sisal.it","goldbet.it","admiralbet.it","netbet.it","leovegas.it","eurobet.it","quigioco.it"}
fr=[]
for f in sorted(glob.glob('/home/claude/raccoglitore-quote-adm/data/oddspapi/**/*.csv.gz',recursive=True)):
    d=pd.read_csv(f,dtype=str,usecols=['event_id_fonte','data_ora_evento_utc','squadra_casa','squadra_ospite','bookmaker','mercato','linea','selezione','quota','ts_fornitore_utc'])
    d=d[d.mercato.isin(['1x2','totals','bothteamsscore'])&(d.bookmaker.isin(ADM)|(d.bookmaker=='pinnacle'))]
    fr.append(d)
d=pd.concat(fr,ignore_index=True)
d['quota']=d.quota.astype(float); d['ts']=pd.to_datetime(d.ts_fornitore_utc,utc=True,format='mixed'); d['k']=pd.to_datetime(d.data_ora_evento_utc,utc=True,format='mixed')
d['linea']=d.linea.fillna('').astype(str)
d=d.drop(columns=['ts_fornitore_utc','data_ora_evento_utc']).drop_duplicates()
d=d[d.ts<=d.k]
d.to_pickle('/home/claude/metodi/serie.pkl')
print(len(d), d.event_id_fonte.nunique(), d.groupby('bookmaker').size())
print(d.groupby(['mercato']).linea.unique().map(lambda x: sorted(x)[:12]))
