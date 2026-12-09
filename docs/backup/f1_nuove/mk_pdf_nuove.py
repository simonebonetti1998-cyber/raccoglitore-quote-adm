import json,pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')); pdfmetrics.registerFont(TTFont('DVB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
cm=28.35; BLU=colors.HexColor('#1f3b63'); VER=colors.HexColor('#1e7d4f'); ROS=colors.HexColor('#b03a2e'); GIA=colors.HexColor('#d4a017'); GRI=colors.HexColor('#f1f3f6')
T=ParagraphStyle('t',fontName='DVB',fontSize=21,leading=26,textColor=BLU,spaceAfter=4); H=ParagraphStyle('h',fontName='DVB',fontSize=14.5,leading=18,textColor=BLU,spaceBefore=8,spaceAfter=5)
N=ParagraphStyle('n',fontName='DV',fontSize=10.2,leading=14.5,spaceAfter=5); NB=ParagraphStyle('nb',parent=N,backColor=GRI,borderPadding=7,spaceBefore=4,spaceAfter=9)
SM=ParagraphStyle('s',fontName='DV',fontSize=7.8,leading=9.8); SMB=ParagraphStyle('sb',fontName='DVB',fontSize=7.8,leading=9.8,textColor=colors.white)
CAP=ParagraphStyle('c',fontName='DV',fontSize=8.6,leading=11.5,textColor=colors.HexColor('#444444'),spaceAfter=8)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
def pc(x): return f"{x*100:.0f}%"
def tbl(data,w,sty=None):
    t=Table([[Paragraph(str(c),SMB if i==0 else SM) for c in r] for i,r in enumerate(data)],colWidths=[x*cm for x in w],repeatRows=1)
    s=[('BACKGROUND',(0,0),(-1,0),BLU),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#c8ccd2')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,GRI]),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]
    t.setStyle(TableStyle(s+(sty or []))); return t
# grafico 1: qualifica bagnata vs asciutta
fig,ax=plt.subplots(figsize=(6.5,2.8)); lab=['2019-2023','2024-2026','tutti']
asc=[0.83,0.854,0.839]; bag=[0.657,0.739,0.679]; x=np.arange(3)
ax.bar(x-0.2,np.array(asc)*100,0.4,color='#1e7d4f',label='qualifica asciutta'); ax.bar(x+0.2,np.array(bag)*100,0.4,color='#b03a2e',label='qualifica bagnata')
for i in range(3): ax.text(i-0.2,asc[i]*100+1,pc(asc[i]),ha='center',fontsize=8); ax.text(i+0.2,bag[i]*100+1,pc(bag[i]),ha='center',fontsize=8)
ax.set_xticks(x); ax.set_xticklabels(lab); ax.set_ylim(0,100); ax.set_ylabel('previsioni 3★+ giuste (%)'); ax.legend(frameon=False,fontsize=8,loc='lower right'); ax.spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig('n_pioggia.png',dpi=170); plt.close()
# grafico 2: regole fasce, previsto vs giusto 2024-26
reg=[('Scuderie, fondo gruppo',0.709,0.821,'+1'),('Qualifica compagni, fondo',0.665,0.795,'+1'),('Compagni, testa',0.687,0.732,'+1'),('Q3, metà gruppo',0.78,0.787,'−1 (scartata)'),('Primi 6 qualifica, metà',0.707,0.794,'−1 (scartata)'),('Primi 6 qualifica, testa',0.775,0.791,'−1 (scartata)')]
fig,ax=plt.subplots(figsize=(7.5,3.5)); y=np.arange(len(reg))
ax.barh(y+0.2,[r[1]*100 for r in reg],0.4,color='#9fb3cf',label='previsto'); ax.barh(y-0.2,[r[2]*100 for r in reg],0.4,color='#1f3b63',label='successo davvero (2024-26)')
ax.set_yticks(y); ax.set_yticklabels([f"{r[0]}  [{r[3]}]" for r in reg],fontsize=8); ax.set_xlim(50,90); ax.invert_yaxis(); ax.legend(frameon=False,fontsize=8,loc='upper center',bbox_to_anchor=(0.5,-0.18),ncol=2); ax.set_xlabel('%'); ax.spines[['top','right']].set_visible(False)
fig.tight_layout(); fig.savefig('n_fasce.png',dpi=170); plt.close()
SC=pd.read_csv('scan_tutti.csv')
R=json.load(open('risultati_schedine_tutti_r.json')); R0=json.load(open('risultati_schedine_multi.json'))
st=[Paragraph('F1: le nuove prove (penalità, meteo, fasce)',T),Paragraph('Cosa cambia aggiungendo le idee di oggi. Ogni regola è decisa sul 2019-2023 e controllata sul 2024-2026, per non ingannarci.',N)]
rows=[['Idea','Risultato','Cosa facciamo'],
 ['Griglia vera con le penalità','Nessun miglioramento: chi è penalizzato di solito ha una macchina veloce e recupera.','Nel modello resta la posizione in qualifica.'],
 ['Pioggia prevista dentro il modello di gara','Nessun miglioramento. Sul bagnato il modello azzecca il 77% come previsto, quindi non serve correggerlo.','Nessuna modifica.'],
 ['QUALIFICA BAGNATA','Previsioni giuste solo 68% contro 84% con l\'asciutto. Succede in tutti e due i periodi (66% e 74%).','NUOVA REGOLA: se è prevista pioggia in qualifica, niente giocate sulla qualifica.'],
 ['Fasce di piloti','3 correzioni confermate sugli anni nuovi, 3 smentite.','+1 stella: scuderie in fondo, compagni in qualifica in fondo, compagni in testa.'],
 ['Pilota con penalità in griglia','Previsioni un po\' meno affidabili (74% contro 80%), ma solo negli anni 2019-2023.','Da tenere d\'occhio, nessuna regola per ora.']]
st.append(tbl(rows,[4,7.6,6.2],sty=[('TEXTCOLOR',(0,3),(-1,3),VER)]))
st.append(Paragraph(f"<b>In soldi</b> (schema nuovo, 5.000 €, solo dove ci sono quote vere): con le nuove stelle il 2026 resta a <b>+746 €</b> (prima +744). Il 2025 scende da +472 a +272 €, ma conta solo 3 GP. Il motivo: le regole nuove toccano soprattutto mercati (scuderie, qualifica) di cui non abbiamo quote storiche. Il loro effetto lo misureremo da marzo.",NB))
st.append(Paragraph('La scoperta più utile: la qualifica bagnata',H))
st.append(Image('n_pioggia.png',width=14.5*cm,height=6.2*cm))
st.append(Paragraph("Quando la qualifica è bagnata le nostre previsioni sulla qualifica cadono di 16 punti: con la pioggia contano coraggio, scelta delle gomme e il momento in cui si fa il giro, cose che le libere all'asciutto non dicono. La previsione meteo del sabato mattina è affidabile: se dà pioggia, la qualifica non si gioca.",CAP))
st.append(KeepTogether([Paragraph('Le correzioni per fasce: quali reggono',H),Image('n_fasce.png',width=16*cm,height=7.5*cm)]))
st.append(Paragraph("Barre chiare: quanto il modello prevedeva. Barre scure: quanto è successo nel 2024-2026, anni mai usati per decidere le regole. Le prime tre (+1 stella) sono confermate con scarti di 5-13 punti. Le ultime tre (−1 stella) non reggono: le scartiamo.",CAP))
st.append(PageBreak())
st.append(Paragraph('Cose che non mi hai chiesto',H))
st.append(Paragraph("Ho tagliato tutte le previsioni da 3 stelle in su (mercati verdi, 2019-2026) in 10 modi diversi. \"Scarto\" = quanto si è avverato in più (+) o in meno (−) rispetto a quanto il modello prevedeva. \"Solido\" = scarto netto e nella stessa direzione in tutti e due i periodi.",N))
rows=[['Taglio','Valore','N.','Giuste','Prev.','Scarto','19-23','24-26','Solido']]
sty=[]
for i,(_,r) in enumerate(SC.iterrows(),1):
    rows.append([r.taglio,r.valore,int(r.n),pc(r.giuste),pc(r.previste),f"{r.scarto*100:+.1f}",f"{r.scarto_2019_23*100:+.1f}" if pd.notna(r.scarto_2019_23) else '—',f"{r.scarto_2024_26*100:+.1f}" if pd.notna(r.scarto_2024_26) else '—','sì' if r.solido else 'no'])
    if r.solido: sty.append(('TEXTCOLOR',(8,i),(8,i),VER))
st.append(tbl(rows,[3.7,3.3,1.6,1.3,1.4,1.3,1.4,1.4,1.2],sty=sty))
st.append(Paragraph('Cosa dicono, in parole semplici',H))
for t in ["<b>Negli ultimi tre anni il modello è troppo prudente:</b> le previsioni si sono avverate in media 4 punti più del previsto (82% contro 78%). La F1 recente è più prevedibile. Se il 2027 è come il 2026 (stesse regole tecniche), le stelle potrebbero essere un po' più generose. Ma è una cosa da verificare in diretta, non da dare per scontata.",
          "<b>Metà e fondo gruppo:</b> scarto positivo in entrambi i periodi. È il dato che mi avevi fatto notare, ora verificato bene.",
          "<b>Pioggia in libere o in qualifica:</b> −5 punti. Il peso maggiore viene dalle qualifiche bagnate (vedi pagina 1).",
          "<b>Debuttanti:</b> nessuno svantaggio misurabile. <b>Piste cittadine:</b> nessuna differenza. <b>Asfalto freddo:</b> leggermente peggio, ma non in modo stabile.",
          "<b>Inizio stagione:</b> le previsioni vanno bene anche nelle prime 6 gare. Utile per marzo: non serve aspettare metà stagione per fidarsi."]:
    st.append(Paragraph('• '+t,N))
st.append(Paragraph("Nota sul meteo: abbiamo usato l'archivio gratuito Open-Meteo. Le sue \"previsioni storiche\" sono ricostruite con le prime ore di ogni previsione, quindi sono un po' più precise di quella che si avrebbe davvero il sabato sera. Per questo la regola usa solo la pioggia in qualifica, che il sabato mattina si prevede bene.",CAP))
def foot(c,d): c.saveState(); c.setFont('DV',7.5); c.setFillColor(colors.grey); c.drawString(28,18,'Ricerca F1 - simulazione su carta'); c.drawRightString(A4[0]-28,18,f'pag. {d.page}'); c.restoreState()
SimpleDocTemplate('f1_nuove_prove_penalita_meteo_fasce.pdf',pagesize=A4,leftMargin=1.6*cm,rightMargin=1.6*cm,topMargin=1.4*cm,bottomMargin=1.4*cm,title='F1: le nuove prove').build(st,onFirstPage=foot,onLaterPages=foot); print('ok')
