import pandas as pd,numpy as np,json,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
exec(open('massimizza_2026.py').read().split("V=[")[0])
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Image,PageBreak,KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')); pdfmetrics.registerFont(TTFont('DVB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
cm=28.35; BLU=colors.HexColor('#1f3b63'); VER=colors.HexColor('#1e7d4f'); ROS=colors.HexColor('#b03a2e'); GRI=colors.HexColor('#f1f3f6')
T=ParagraphStyle('t',fontName='DVB',fontSize=20,leading=25,textColor=BLU,spaceAfter=4); H=ParagraphStyle('h',fontName='DVB',fontSize=14,leading=18,textColor=BLU,spaceBefore=6,spaceAfter=5)
H3=ParagraphStyle('h3',fontName='DVB',fontSize=10.5,leading=13,textColor=BLU,spaceBefore=5,spaceAfter=2)
N=ParagraphStyle('n',fontName='DV',fontSize=10,leading=14,spaceAfter=5); NB=ParagraphStyle('nb',parent=N,backColor=GRI,borderPadding=7,spaceBefore=4,spaceAfter=9)
SM=ParagraphStyle('s',fontName='DV',fontSize=7.5,leading=9.3); SMB=ParagraphStyle('sb',fontName='DVB',fontSize=7.5,leading=9.3,textColor=colors.white)
CAP=ParagraphStyle('c',fontName='DV',fontSize=8.5,leading=11.3,textColor=colors.HexColor('#444444'),spaceAfter=7)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
IT={'australia':'Australia','china':'Cina','japan':'Giappone','bahrain':'Bahrain','saudi-arabia':'Arabia Saudita','miami':'Miami','monaco':'Monaco','spain':'Madrid','barcelona-catalunya':'Barcellona','canada':'Canada','austria':'Austria','great-britain':'Gran Bretagna','belgium':'Belgio','hungary':'Ungheria','netherlands':'Olanda','italy':'Monza','azerbaijan':'Baku','singapore':'Singapore','united-states':'Austin','mexico':'Messico','sao-paulo':'Brasile','las-vegas':'Las Vegas','qatar':'Qatar','abu-dhabi':'Abu Dhabi'}
def sg(x): return ('+' if x>=0 else '−')+f"{abs(x):,.0f}".replace(',','.')
def e2(x): return f"{x:.2f}".replace('.',',')
def pc(x): return f"{x*100:.0f}%"
def stelle(s): return '★'*int(s)+'☆'*(5-int(s))
def tbl(data,w,col=None):
    t=Table([[Paragraph(str(c),SMB if i==0 else SM) for c in r] for i,r in enumerate(data)],colWidths=[x*cm for x in w],repeatRows=1)
    s=[('BACKGROUND',(0,0),(-1,0),BLU),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#c8ccd2')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,GRI]),('TOPPADDING',(0,0),(-1,-1),2),('BOTTOMPADDING',(0,0),(-1,-1),2)]
    if col is not None:
        for i,r in enumerate(data[1:],1): s.append(('TEXTCOLOR',(col,i),(col,i),VER if str(r[col]).startswith('VINT') else ROS if str(r[col]).startswith('PERS') else colors.black))
    t.setStyle(TableStyle(s)); return t
VAR=[('A','Base (come prima)',C,{}),('B','Più giocate (8 a weekend)',C,dict(cap_s=8,cap_h=6)),('C','Giocare anche dopo le libere',C,dict(momenti=('libere','qualifiche'))),
     ('D','B + C insieme',C,dict(cap_s=8,cap_h=6,momenti=('libere','qualifiche'))),('E','D + puntate sul capitale che cresce',C,dict(cap_s=8,cap_h=6,momenti=('libere','qualifiche'),compone=True)),
     ('G','C + margine di sicurezza 5%',C.assign(q_min=np.maximum(1.5,1.05/C.p)),dict(momenti=('libere','qualifiche'))),('H','C solo 4-5 stelle',C[C.stelle>=4],dict(momenti=('libere','qualifiche')))]
RES={}
for k,nome,cc,kw in VAR: RES[k]=(nome,)+gioca(cc,**kw)
# grafici
fig,ax=plt.subplots(figsize=(8,3)); ks=list(RES); v=[RES[k][1]['saldo'] for k in ks]
b=ax.bar([f"{k}" for k in ks],v,color=['#9fb3cf' if k=='A' else '#1e7d4f' if k=='G' else '#1f3b63' for k in ks])
for bb,x in zip(b,v): ax.text(bb.get_x()+bb.get_width()/2,x+20,sg(x)+' €',ha='center',fontsize=8)
ax.set_ylabel('guadagno 2026 (€, capitale 5.000)'); ax.spines[['top','right']].set_visible(False); fig.tight_layout(); fig.savefig('x_varianti.png',dpi=170); plt.close()
fig,ax=plt.subplots(figsize=(8,3))
for k,c_ in (('A','#9fb3cf'),('G','#1e7d4f')):
    W=RES[k][4]; ax.plot(range(len(W)+1),np.r_[5000,5000+W.saldo.cumsum().values],marker='o',ms=3,lw=2,color=c_,label=f"{k}: {RES[k][0]}")
ax.axhline(5000,color='grey',ls='--',lw=.8); ax.set_xlabel('weekend'); ax.set_ylabel('capitale (€)'); ax.legend(frameon=False,fontsize=8); ax.spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig('x_capitale.png',dpi=170); plt.close()
A_=RES['A'][1]; G_=RES['G'][1]
st=[Paragraph('F1 2026: la stagione giocata per guadagnare di più',T),
    Paragraph("Tutti i GP 2026 con quote vere (Polymarket e Kalshi), capitale 5.000 €, puntate 3★ 2%, 4★ 3%, 5★ 4%, multipla 0,5%. Ho provato 7 modi diversi di giocare e li confronto con quello di prima.",N),
    Image('x_varianti.png',width=17*cm,height=6.4*cm)]
rows=[['','Modo di giocare','Singole (vinte)','Multiple (vinte)','Giocato','Guadagno','Resa','Calo massimo','Forchetta 95%']]
for k in RES:
    n,r=RES[k][0],RES[k][1]; rows.append([k,n,f"{r['singole']} ({r['vinte']})",f"{r['multiple']} ({r['mult_vinte']})",f"{r['giocato']:,}".replace(',','.')+' €',sg(r['saldo'])+' €',f"{r['resa']*100:+.0f}%",'−'+f"{r['calo']}"+' €',f"{sg(r['forchetta'][0])} / {sg(r['forchetta'][1])}"])
st.append(tbl(rows,[0.6,4.6,1.9,1.9,1.7,1.7,1.2,1.7,2.6]))
st.append(Paragraph(f"<b>Cosa funziona:</b> giocare <b>anche subito dopo le libere</b>, quando le quote non hanno ancora visto la qualifica, e chiedere un <b>margine di sicurezza del 5%</b> sulla quota minima. Con questi due accorgimenti (G) il 2026 passa da {sg(A_['saldo'])} € a <b>{sg(G_['saldo'])} €</b>. La resa va da {A_['resa']*100:+.0f}% a {G_['resa']*100:+.0f}% e il calo massimo scende.<br/><b>Cosa NON funziona:</b> giocare di più. Con 8 giocate a weekend (B, D) il guadagno <b>scende</b>: le giocate in più sono quelle meno buone. Nemmeno far crescere la puntata col capitale (E) aiuta in una stagione così corta.",NB))
st.append(Paragraph("<b>Attenzione, la cosa più importante:</b> ho scelto la variante migliore guardando proprio il 2026, quindi il +1.450 € è ottimistico. L'ho provata sull'unico altro anno con quote vere, il 2025, che però ha solo 3 GP: lì la variante G <b>perde 318 €</b>, mentre quella di base guadagna 279 €. Su 3 GP non si può concludere niente, ma è un segnale da non nascondere. Per questo la variante G va provata su carta a marzo accanto a quella di base, prima di metterci soldi.",NB))
st.append(Image('x_capitale.png',width=17*cm,height=6.4*cm)); st.append(Paragraph("Il capitale durante il 2026: base (A) contro la variante migliore (G).",CAP))
st.append(Paragraph('Le schedine della variante G, weekend per weekend',H))
G=RES['G'][2]; M=RES['G'][3]; W=RES['G'][4]
cap=5000
for (r_,gp),g in G.groupby(['round','gp']):
    m=M[M.gp==gp]; sal=g.saldo.sum()+(m.saldo.sum() if len(m) else 0); cap+=sal
    rows=[['Quando','Mercato','Scelta','Stelle','Prob.','Quota','Puntata','Esito','Saldo']]
    for _,r in g.iterrows():
        sc=r.selezione.replace('>',' davanti a ') if r.mercato=='h2h' else r.selezione
        rows.append(['dopo libere' if r.momento=='libere' else 'dopo qualif.',{'h2h':'Testa a testa','top5':'Primi 5','top10':'Primi 10'}[r.mercato],sc,stelle(r.stelle),pc(r.p),e2(r.quota),f"{r.puntata:.0f} €",'VINTA' if r.esito else 'PERSA',sg(r.saldo)])
    for _,r in m.iterrows(): rows.append(['dopo qualif.','Multipla',f"quota {e2(r.quota)}",'—','—',e2(r.quota),f"{r.puntata:.0f} €",'VINTA' if r.esito else 'PERSA',sg(r.saldo)])
    st.append(KeepTogether([Paragraph(f"{IT.get(gp,gp)} — saldo {sg(sal)} € · capitale {cap:,.0f} €".replace(',','.'),H3),tbl(rows,[1.9,2.2,4.4,1.8,1.1,1.1,1.4,1.4,1.4],col=7)]))
def foot(c,d): c.saveState(); c.setFont('DV',7.5); c.setFillColor(colors.grey); c.drawString(28,18,'Ricerca F1 - simulazione su carta'); c.drawRightString(A4[0]-28,18,f'pag. {d.page}'); c.restoreState()
SimpleDocTemplate('f1_2026_massimizzare.pdf',pagesize=A4,leftMargin=1.4*cm,rightMargin=1.4*cm,topMargin=1.3*cm,bottomMargin=1.3*cm,title='F1 2026: giocare per guadagnare di più').build(st,onFirstPage=foot,onLaterPages=foot)
print({k:RES[k][1]['saldo'] for k in RES})
