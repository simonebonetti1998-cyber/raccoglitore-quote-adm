import json,glob,numpy as np,pandas as pd
def num(v):
    try: return float(v)
    except: return np.nan
K=['time','lap','compound','stint','s1','s2','s3','life','pin','pout','vi1','vi2','vfl','vst','team','wTT','wAT','wR']
rows=[]
for y,base in ((2025,'/tmp/ti2025'),(2026,'/tmp/ti26')):
    for f in glob.glob(f'{base}/*/*/*/laptimes.json'):
        gp,ses,drv=f.split('/')[-4:-1]
        if 'Testing' in gp or ses not in ('Practice 1','Practice 2','Practice 3','Qualifying','Race','Sprint','Sprint Qualifying'): continue
        d=json.load(open(f)); n=len(d.get('lap',[]))
        g=lambda k,i: (d.get(k) or [None]*n)[i] if i < len(d.get(k) or []) else None
        for i in range(n):
            rows.append((y,gp,ses,drv,g('team',i),num(g('lap',i)),num(g('time',i)),g('compound',i),num(g('stint',i)),num(g('life',i)),
                         g('pin',i) not in (None,'None'),g('pout',i) not in (None,'None'),num(g('s1',i)),num(g('s2',i)),num(g('s3',i)),
                         num(g('vi1',i)),num(g('vi2',i)),num(g('vfl',i)),num(g('vst',i)),num(g('wTT',i)),num(g('wAT',i)),g('wR',i)))
L=pd.DataFrame(rows,columns=['anno','gp','ses','drv','team','lap','t','comp','stint','life','pin','pout','s1','s2','s3','vi1','vi2','vfl','vst','t_asfalto','t_aria','pioggia'])
L.to_pickle('/home/claude/f1/metodo_driver/giri_completi.pkl'); print(len(L), L.groupby('anno').gp.nunique().to_dict(), L.ses.value_counts().to_dict())
