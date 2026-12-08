import json,glob,os,numpy as np,pandas as pd,itertools
def num(v):
    try: return float(v)
    except: return np.nan
rows=[]
for y,base in ((2025,'/tmp/ti2025'),(2026,'/tmp/ti26')):
    for f in glob.glob(f'{base}/*/*/*/laptimes.json'):
        gp,ses,drv=f.split('/')[-4:-1]
        if 'Testing' in gp: continue
        d=json.load(open(f)); n=len(d.get('lap',[]))
        for i in range(n):
            rows.append((y,gp,ses,drv,d['lap'][i],num(d['time'][i]),d['compound'][i],num(d['stint'][i]),num(d['life'][i]),d['pin'][i] not in (None,'None'),d['pout'][i] not in (None,'None'),num(d['pos'][i])))
L=pd.DataFrame(rows,columns=['anno','gp','ses','drv','lap','t','comp','stint','life','pin','pout','pos'])
L.to_pickle('/home/claude/f1/giri.pkl'); print(len(L), L.groupby(['anno']).gp.nunique().to_dict(), L.ses.value_counts().to_dict())
