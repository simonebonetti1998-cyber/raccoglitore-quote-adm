# Meteo per ogni GP (Open-Meteo, archivio gratuito di previsioni storiche e dati osservati)
import csv,requests,time,json,os
out=[]
for r in csv.DictReader(open('data/meteo/gare_input.csv')):
    res={'anno':r['anno'],'gpid':r['gpid']}
    for nome,url in [('prev','https://historical-forecast-api.open-meteo.com/v1/forecast'),('oss','https://archive-api.open-meteo.com/v1/archive')]:
        try:
            q=requests.get(url,params={'latitude':r['lat'],'longitude':r['lon'],'start_date':r['data_q'] or r['data'],'end_date':r['data'],
                'hourly':'precipitation,rain,temperature_2m,cloud_cover,wind_speed_10m','timezone':'UTC'},timeout=40)
            res[nome]=q.json().get('hourly') if q.ok else {'errore':q.status_code,'testo':q.text[:200]}
        except Exception as e: res[nome]={'errore':str(e)}
        time.sleep(0.4)
    res.update({k:r[k] for k in ('data','ora_gara','data_q','ora_q')}); out.append(res)
json.dump(out,open('data/meteo/meteo_gare.json','w'))
print('ok',len(out),sum(1 for x in out if 'errore' in (x.get('prev') or {})))
