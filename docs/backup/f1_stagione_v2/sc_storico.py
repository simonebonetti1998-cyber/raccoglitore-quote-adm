import json,glob,os,pandas as pd
rows=[]
for y,base in [(2022,'ti2022'),(2023,'ti2023'),(2024,'ti2024'),(2025,'ti2025'),(2026,'ti26')]:
    for gpdir in sorted(glob.glob(f'/tmp/{base}/*/Race')):
        gp=gpdir.split('/')[-2]; st=set()
        for f in glob.glob(gpdir+'/*/laptimes.json'):
            d=json.load(open(f))
            for s in d.get('status',[]) or []:
                if s is not None: st.update(str(s))
        if not st: continue
        rows.append(dict(anno=y,gp=gp,sc=int('4' in st),vsc=int('6' in st),rossa=int('5' in st)))
S=pd.DataFrame(rows); S.to_csv('/home/claude/f1/metodo_driver/sc_storico.csv',index=False)
print(S.groupby('anno')[['sc','vsc','rossa']].agg(['mean','size']))
print(S[S.anno==2026].to_string())
