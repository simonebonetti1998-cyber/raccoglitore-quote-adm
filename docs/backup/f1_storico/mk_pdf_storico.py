import pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')); pdfmetrics.registerFont(TTFont('DVB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
cm=28.35; BLU=colors.HexColor('#1f3b63'); VER=colors.HexColor('#1e7d4f'); ROS=colors.HexColor('#b03a2e'); GRI=colors.HexColor('#f1f3f6')
T=ParagraphStyle('t',fontName='DVB',fontSize=21,leading=26,textColor=BLU,spaceAfter=4); H=ParagraphStyle('h',fontName='DVB',fontSize=15,leading=19,textColor=BLU,spaceBefore=6,spaceAfter=5)
H3=ParagraphStyle('h3',fontName='DVB',fontSize=10.5,leading=13,textColor=BLU,spaceBefore=5,spaceAfter=2)
N=ParagraphStyle('n',fontName='DV',fontSize=10,leading=14,spaceAfter=5); NB=ParagraphStyle('nb',parent=N,backColor=GRI,borderPadding=7,spaceBefore=4,spaceAfter=9)
SM=ParagraphStyle('s',fontName='DV',fontSize=7.4,leading=9.2); SMB=ParagraphStyle('sb',fontName='DVB',fontSize=7.4,leading=9.2,textColor=colors.white)
CAP=ParagraphStyle('c',fontName='DV',fontSize=8.5,leading=11.3,textColor=colors.HexColor('#444444'),spaceAfter=7)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
G=pd.read_pickle('schedine_storiche.pkl'); MU=pd.read_pickle('multiple_storiche.pkl'); SC=pd.read_csv('scan_tutti.csv')
IT={'australia':'Australia','china':'Cina','japan':'Giappone','bahrain':'Bahrain','saudi-arabia':'Arabia Saudita','miami':'Miami','emilia-romagna':'Imola','monaco':'Monaco',
 'spain':'Spagna','barcelona-catalunya':'Barcellona','canada':'Canada','austria':'Austria','great-britain':'Gran Bretagna','belgium':'Belgio','hungary':'Ungheria','netherlands':'Olanda',
 'italy':'Monza','azerbaijan':'Baku','singapore':'Singapore','united-states':'Austin','mexico':'Messico','sao-paulo':'Brasile','brazil':'Brasile','las-vegas':'Las Vegas','qatar':'Qatar','abu-dhabi':'Abu Dhabi',
 'france':'Francia','portugal':'Portogallo','styria':'Stiria','70th-anniversary':'70° Anniversario','tuscany':'Mugello','eifel':'Eifel','turkey':'Turchia','russia':'Russia','sakhir':'Sakhir','germany':'Germania'}
def gpn(a,g): return 'Madrid' if (a==2026 and g=='spain') else IT.get(g,g)
MN={'h2h_gara':'Testa a testa','h2h_compagni':'Testa a testa compagni','h2h_scuderie':'Testa a testa scuderie','top6':'Primi 6','top10':'Primi 10','q3':'Entra in Q3','q_top6':'Primi 6 in qualifica','h2h_quali_compagni':'Compagni in qualifica','doppio_punti':'Due auto a punti'}
def pc(x): return f"{x*100:.0f}%"
def e2(x): return f"{x:.2f}".replace('.',',')
def stelle(s): return '★'*int(s)+'☆'*(5-int(s))
def scelta(m,s):
    if '>' in s: a,b=s.split('>'); return f"{a} davanti a {b}"
    if m in ('top6','top10','q3','q_top6'): return s
    return s
def tbl(data,w,col=None,sty=None):
    t=Table([[Paragraph(str(c),SMB if i==0 else SM) for c in r] for i,r in enumerate(data)],colWidths=[x*cm for x in w],repeatRows=1)
    s=[('BACKGROUND',(0,0),(-1,0),BLU),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#c8ccd2')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,GRI]),('TOPPADDING',(0,0),(-1,-1),2),('BOTTOMPADDING',(0,0),(-1,-1),2)]
    if col is not None:
        for i,r in enumerate(data[1:],1): s.append(('TEXTCOLOR',(col,i),(col,i),VER if str(r[col]).startswith('GIUST') or str(r[col]).startswith('VINT') else ROS))
    t.setStyle(TableStyle(s+(sty or []))); return t
A=G.groupby('anno').agg(gp=('gp','nunique'),n=('y','size'),giuste=('y','sum'),prob=('p','mean'),qmin=('q_min','mean')); A['pct']=A.giuste/A.n
A['mult']=MU.groupby('anno').size(); A['mult_v']=MU.groupby('anno').y.sum()
# grafici
fig,ax=plt.subplots(figsize=(8,3.4)); x=np.arange(len(A))
ax.bar(x-0.2,A.prob*100,0.4,color='#9fb3cf',label='previsto dal nostro studio'); b=ax.bar(x+0.2,A.pct*100,0.4,color='#1f3b63',label='giuste davvero')
for i,v in enumerate(A.pct): ax.text(i+0.2,v*100+1,pc(v),ha='center',fontsize=8)
ax.axhline(100/A.qmin.mean(),color='#b03a2e',ls='--',lw=1); ax.text(len(A)-0.5,100/A.qmin.mean()+1,'soglia per non perdere',color='#b03a2e',fontsize=7.5,ha='right')
ax.set_xticks(x); ax.set_xticklabels(A.index); ax.set_ylim(0,100); ax.set_ylabel('%'); ax.legend(frameon=False,fontsize=8,loc='upper center',bbox_to_anchor=(0.5,-0.12),ncol=2); ax.spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig('s_anni.png',dpi=170); plt.close()
pm=G.groupby('mercato').y.agg(['size','mean']).sort_values('mean')
fig,ax=plt.subplots(figsize=(7,2.9)); ax.barh([MN[m] for m in pm.index],pm['mean']*100,color=['#b03a2e' if v<0.7 else '#d4a017' if v<0.75 else '#1e7d4f' for v in pm['mean']])
for i,(v,n) in enumerate(zip(pm['mean'],pm['size'])): ax.text(v*100+0.8,i,f"{pc(v)} su {n}",va='center',fontsize=7.5)
ax.set_xlim(40,100); ax.set_xlabel('giocate giuste 2019-2026 (%)'); ax.spines[['top','right']].set_visible(False); fig.tight_layout(); fig.savefig('s_mercati.png',dpi=170); plt.close()
st=[Paragraph('F1: le schedine 2019-2026, stagione per stagione',T),
    Paragraph("Otto stagioni rigiocate con le regole di oggi. Ogni stagione è prevista solo con i dati degli anni prima. Per ogni weekend: le giocate, le stelle, la nostra probabilità, la quota minima e com'è andata.",N)]
st.append(Image('s_anni.png',width=17*cm,height=6.4*cm))
st.append(Paragraph(f"In 8 stagioni: <b>{int(A.n.sum())} giocate, {int(A.giuste.sum())} giuste ({pc(A.giuste.sum()/A.n.sum())})</b>. La linea rossa è la percentuale minima per non perdere con le quote minime medie ({e2(A.qmin.mean())}). Tutte le stagioni stanno sopra. L'anno peggiore è il 2023 ({pc(A.pct[2023])}), il migliore il 2026 ({pc(A.pct[2026])}).",CAP))
rows=[['Anno','GP','Giocate','Giuste','%','Previsto','Quota minima media','Multiple vinte']]
for a,r in A.iterrows(): rows.append([a,int(r.gp),int(r.n),int(r.giuste),pc(r.pct),pc(r.prob),e2(r.qmin),f"{int(r.mult_v)} su {int(r.mult)}"])
rows.append(['TOTALE',int(A.gp.sum()),int(A.n.sum()),int(A.giuste.sum()),pc(A.giuste.sum()/A.n.sum()),pc((A.prob*A.n).sum()/A.n.sum()),e2(A.qmin.mean()),f"{int(A.mult_v.sum())} su {int(A.mult.sum())}"])
st.append(tbl(rows,[1.6,1.2,1.8,1.6,1.4,1.7,3,3]))
st.append(Paragraph("<b>Leggere con attenzione, sono tre cose importanti.</b><br/>"
 "1) <b>Gli euro mancano apposta.</b> Per il 2019-2024 non esistono quote storiche gratuite già scaricate. Il guadagno in euro si calcola appena avremo le quote storiche di Betfair. Per 2025 e 2026 i conti in euro con quote vere sono nel PDF \"F1: i mercati migliori\".<br/>"
 "2) <b>Come scelgo le giocate senza quote.</b> Il sito paga 1,50 o più solo quando pensa che la cosa succeda meno di 2 volte su 3. Come stima del sito uso la previsione \"ingenua\": chi parte davanti per la gara, la forma recente per la qualifica. Gioco solo dove il sito pagherebbe almeno 1,50 e il nostro studio vede almeno il 5% in più.<br/>"
 "3) <b>Questi numeri sono ottimisti.</b> Nel 2026 questo metodo dà l'80% di giocate giuste. Con le quote vere di Polymarket e Kalshi, le singole giocate davvero sono state giuste il 58%. Il bookmaker vero è più furbo della previsione ingenua: dove ci dà ragione, spesso sa qualcosa anche lui. Va considerata una differenza di 10-20 punti.",NB))
st.append(Image('s_mercati.png',width=15*cm,height=6.2*cm))
st.append(Paragraph("Giocate giuste per mercato, su tutte le stagioni. Verde sopra il 75%, giallo 70-75%, rosso sotto il 70%.",CAP))
st.append(PageBreak())
for a in sorted(G.anno.unique()):
    g=G[G.anno==a]; m=MU[MU.anno==a]
    st.append(Paragraph(f'Stagione {a}',H))
    W=g.groupby(['round','gp']).agg(n=('y','size'),y=('y','sum'),p=('p','mean')).reset_index()
    rows=[['GP','Giocate','Giuste','%','Multipla']]
    for _,w in W.iterrows():
        mm=m[m.gp==w.gp]; rows.append([gpn(a,w.gp),int(w.n),int(w.y),pc(w.y/w.n),('VINTA' if mm.y.iloc[0] else 'PERSA') if len(mm) else '—'])
    rows.append(['TOTALE',int(W.n.sum()),int(W.y.sum()),pc(W.y.sum()/W.n.sum()),f"{int(m.y.sum())} su {len(m)}"])
    st.append(tbl(rows,[4.5,2.2,2.2,2,3],col=None,sty=[('TEXTCOLOR',(4,i),(4,i),VER if rows[i][4]=='VINTA' else ROS) for i in range(1,len(rows)-1) if rows[i][4]!='—']))
    st.append(Paragraph(f"Euro: da calcolare con le quote storiche Betfair, appena disponibili." if a<2025 else "Euro con quote vere: vedi il PDF \"F1: i mercati migliori\" (qui le stesse regole senza quote, per confronto).",CAP))
    for _,w in W.iterrows():
        x=g[g.gp==w.gp]; rows=[['Quando','Mercato','Scelta','Stelle','Prob.','Quota min.','Esito']]
        for _,r in x.iterrows(): rows.append(['dopo libere' if r.fase=='qualifica' else 'dopo qualif.',MN[r.mercato],scelta(r.mercato,r.selezione),stelle(r.stelle_n),pc(r.p),e2(r.q_min),'GIUSTA' if r.y else 'SBAGLIATA'])
        mm=m[m.gp==w.gp]
        for _,r in mm.iterrows():
            rows.append(['dopo qualif.','Multipla',' + '.join(f"{scelta(t,s)}" for t,s,q,y,p in r.gambe),'—',pc(r.p),e2(r.q_min),'VINTA' if r.y else 'PERSA'])
        st.append(KeepTogether([Paragraph(f"{gpn(a,w.gp)} {a} — {int(w.y)} giuste su {int(w.n)}",H3),tbl(rows,[1.9,3.1,5.2,1.8,1.1,1.5,2.0],col=6)]))
    st.append(PageBreak())
st.append(Paragraph('Cose che non mi hai chiesto',H))
pm=G.groupby('mercato').y.mean()
for t in [f"<b>\"Due auto a punti\" crolla quando si gioca contro la previsione ingenua:</b> {pc(pm['doppio_punti'])} giuste. Basta un ritiro su due macchine. Lo sposto da verde a giallo.",
          f"<b>Il testa a testa fra scuderie cambia faccia:</b> in generale è il mercato più prevedibile (83%), ma nelle giocate dove il sito pagherebbe 1,50 scende al {pc(pm['h2h_scuderie'])}. Quando la scuderia più forte paga tanto, di solito c'è un motivo.",
          f"<b>Il mercato più forte nelle giocate vere è \"primi 6 in qualifica\":</b> {pc(pm['q_top6'])} giuste. Seguono \"entra in Q3\" ({pc(pm['q3'])}) e \"compagni in qualifica\" ({pc(pm['h2h_quali_compagni'])}). La qualifica, decisa dopo le libere, è dove il nostro studio fa la differenza.",
          f"<b>Le stelle funzionano anche qui:</b> 3 stelle {pc(G[G.stelle_n==3].y.mean())}, 4 stelle {pc(G[G.stelle_n==4].y.mean())}, 5 stelle {pc(G[G.stelle_n==5].y.mean())}.",
          f"<b>Il 2023 è l'anno storto</b> ({pc(A.pct[2023])}): un anno di dominio Red Bull, con pochi testa a testa davvero incerti e molte giocate sui centri gruppo. In un anno così le multiple si vincono raramente ({int(A.mult_v[2023])} su {int(A.mult[2023])}).",
          "<b>Le multiple vincono in media 4-5 volte su 10</b> a quote 5-10 (con le quote minime). Restano allo 0,5%."]:
    st.append(Paragraph('• '+t,N))
def foot(c,d): c.saveState(); c.setFont('DV',7.5); c.setFillColor(colors.grey); c.drawString(28,18,'Ricerca F1 - simulazione su carta'); c.drawRightString(A4[0]-28,18,f'pag. {d.page}'); c.restoreState()
SimpleDocTemplate('f1_schedine_2019_2026.pdf',pagesize=A4,leftMargin=1.5*cm,rightMargin=1.5*cm,topMargin=1.3*cm,bottomMargin=1.3*cm,title='F1: le schedine 2019-2026').build(st,onFirstPage=foot,onLaterPages=foot); print('ok')
