# Meteo per ogni GP (Open-Meteo, archivio gratuito): previsioni storiche ('prev') e dati osservati ('oss')
import csv,requests,time,json,os,sys
F='data/meteo/meteo_gare.json'
out=json.load(open(F)) if os.path.exists(F) else []
fatti={(x['anno'],x['gpid']) for x in out if 'errore' not in (x.get('prev') or {})}
out=[x for x in out if (x['anno'],x['gpid']) in fatti]
righe=list(csv.DictReader(open('data/meteo/gare_input.csv')))
t0=time.time()
for i,r in enumerate(righe):
    if (r['anno'],r['gpid']) in fatti: continue
    if time.time()-t0>50*60: print('tempo finito, riprendere'); break
    res={'anno':r['anno'],'gpid':r['gpid']}
    for nome,url in [('prev','https://historical-forecast-api.open-meteo.com/v1/forecast'),('oss','https://archive-api.open-meteo.com/v1/archive')]:
        for tentativo in range(3):
            try:
                q=requests.get(url,params={'latitude':r['lat'],'longitude':r['lon'],'start_date':r['data_q'] or r['data'],'end_date':r['data'],
                    'hourly':'precipitation,temperature_2m','timezone':'UTC'},timeout=15)
                res[nome]=q.json().get('hourly') if q.ok else {'errore':q.status_code,'testo':q.text[:200]}
                break
            except Exception as e:
                res[nome]={'errore':str(e)[:200]}; time.sleep(3)
    res.update({k:r[k] for k in ('data','ora_gara','data_q','ora_q')}); out.append(res)
    print(i,r['anno'],r['gpid'],'prev ok' if 'errore' not in (res.get('prev') or {}) else res['prev'],flush=True)
    if i%10==0: json.dump(out,open(F,'w'))
    time.sleep(0.3)
json.dump(out,open(F,'w'))
print('ok',len(out))
