import yaml,glob,os,pandas as pd
try: L=yaml.CSafeLoader
except: L=yaml.SafeLoader
rows=[];qrows=[];fp=[]
for y in range(2010,2027):
    for rd in sorted(glob.glob(f'/tmp/f1db/src/data/seasons/{y}/races/*')):
        rn=os.path.basename(rd); k=int(rn[:2])
        def ld(n):
            f=f'{rd}/{n}.yml'
            return yaml.load(open(f),Loader=L) or [] if os.path.exists(f) else []
        for r in ld('race-results'):
            rows.append(dict(anno=y,gp=k,gara=rn,pilota=r['driverId'],team=r['constructorId'],pos=r.get('position'),griglia=r.get('gridPosition'),giri=r.get('laps'),ritiro=r.get('reasonRetired'),punti=r.get('points')))
        for r in ld('qualifying-results'):
            qrows.append(dict(anno=y,gp=k,pilota=r['driverId'],team=r['constructorId'],qpos=r.get('position'),q1=r.get('q1'),q2=r.get('q2'),q3=r.get('q3')))
        for s in ['free-practice-1-results','free-practice-2-results','free-practice-3-results']:
            for r in ld(s): fp.append(dict(anno=y,gp=k,sessione=s[14:15],pilota=r['driverId'],fpos=r.get('position'),tempo=r.get('time')))
pd.DataFrame(rows).to_pickle('/home/claude/f1/gare.pkl'); pd.DataFrame(qrows).to_pickle('/home/claude/f1/qualifiche.pkl'); pd.DataFrame(fp).to_pickle('/home/claude/f1/libere.pkl')
print(len(rows),len(qrows),len(fp))
