"""Typeset the working paper. Requires ReportLab, DejaVu fonts and Python."""
import re
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as C
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle

for alias, name in [('Body','DejaVuSerif'),('Bold','DejaVuSerif-Bold'),('Text','DejaVuSans'),('Heavy','DejaVuSans-Bold')]:
    fm.registerFont(TTFont(alias,'/usr/share/fonts/truetype/dejavu/'+name+'.ttf'))
fm.registerFontFamily('Body', normal='Body', bold='Bold')
fm.registerFontFamily('Text', normal='Text', bold='Heavy')
ink,teal,muted,accent='#17283C','#006657','#425871','#A36313'
width,height=612,846
margin=51
avail=width-2*margin
base='https://github.com/apesoft-official/nulladit-pelavium/blob/main/research/N3GPTC/01/'
pdf=canvas.Canvas('N3GPTC-Study-01.pdf',pagesize=(width,height),invariant=True)
pdf.setTitle('When does a second pulse protect a communication relationship?')
pdf.setAuthor('Apesoft Canada | N3GPTC research programme')
pdf.setSubject('Study 01. Synthetic model and reproducible experiments. Working paper.')
blocks=Path('PAPER.md').read_text().strip().split('\n---\n')

def markup(s):
    s=escape(s)
    def anchor(m):
        t,u=m.groups()
        return '<a color="'+teal+'" href="'+(u if u.startswith('https:') else base+u)+'"><b>'+t+'</b></a>'
    s=re.sub(r'\[([^\]]+)\]\(([^\)]+)\)',anchor,s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    return re.sub(r'\*(.+?)\*',r'\1',s)

def label(x,y,txt,size=8,color=muted,font='Text',right=False):
    pdf.setFillColor(C(color))
    pdf.setFont(font,size)
    (pdf.drawRightString if right else pdf.drawString)(x,y,txt)

def crossover(y):
    # Plot the analytic curves on p. 6 from the archived primary entropies.
    import csv
    with open('data/results.csv', encoding='utf-8') as f:
        ent={r['model']:float(r['h_cond']) for r in csv.DictReader(f) if r['scenario']=='primary'}
    x0=margin+22
    w=avail-148
    def val(x,m): return 3-ent[m]*(1-x)**(1 if m=='static' else 2)
    def point(x,z): return x0+x*2*w,y+23+z*28
    label(margin,y+106,'Effect of per-stage disclosure probability on leakage (bits)',9,teal,'Heavy')
    for z in (0,1,2):
        x1,y1=point(0,z)
        pdf.setStrokeColor(C('#C5D4DB'))
        pdf.setLineWidth(.5)
        pdf.line(x1,y1,x1+w,y1)
        label(x1-8,y1-3,str(z),8,muted,'Text',True)
    for i in range(6):
        x1,y1=point(i/10,0)
        label(x1-6,y1-13,f'{10*i}%',7.5)
    pdf.setStrokeColor(C(muted))
    pdf.setDash(2,2)
    r=1-ent['static']/ent['full']
    pdf.line(*point(r,0),*point(r,2.45))
    pdf.setDash()
    label(point(r,0)[0]+4,y+86,'19.34%',8,muted,'Heavy')
    for model,color,name in [('static',accent,'Single pulse'),('full',teal,'Full N3GPTC')]:
        pdf.setStrokeColor(C(color))
        pdf.setLineWidth(1.7)
        p=pdf.beginPath()
        p.moveTo(*point(0,val(0,model)))
        for i in range(1,101): p.lineTo(*point(i/200,val(i/200,model)))
        pdf.drawPath(p)
        x1,y1=point(.5,val(.5,model))
        label(x1+12,y1-2,name,8.1,color,'Heavy')
    pdf.setLineWidth(.5)

def render(b,idx,size,draw):
    y=height-64
    for i,part in enumerate(b.strip().split('\n\n')):
        part=part.strip()
        if not part:
            continue
        if idx==6 and part.startswith('### One known'):
            y-=120
            if draw: crossover(y)
            y-=5
        if part.startswith('|'):
            rows=[r.strip('|').split('|') for r in part.splitlines() if not r.startswith('|---')]
            fontSize=8.6
            mins=[max(fm.stringWidth(r[j].strip(),'Heavy' if a==0 else 'Text',fontSize) for a,r in enumerate(rows))+15 for j in range(len(rows[0]))]
            assert sum(mins)<=avail
            extra=avail-sum(mins)
            cols=[v+extra*(.38 if j==0 else .62/(len(mins)-1)) for j,v in enumerate(mins)]
            for z, row in enumerate(rows):
                h=size*1.93
                y-=h
                if not draw: continue
                pdf.setFillColor(C(ink if z==0 else '#DCF1EA' if z==len(rows)-1 and idx==5 else '#F0F5F7' if z%2 else '#FAFBFC'))
                pdf.rect(margin,y,avail,h,fill=1,stroke=0)
                for j,t in enumerate(row):
                    label(margin+sum(cols[:j])+(cols[j]-7 if j else 7),y+h/2-3,t.strip(),fontSize,'#FFFFFF' if z==0 else ink,'Heavy' if z==0 else 'Text',j>0)
            y-=8
            continue
        font,fs,lead,col,gap,top='Body',size,1.42,ink,8,0
        if part.startswith('# '):
            font,fs,lead,col,gap='Heavy',24,1.18,ink,14
        elif part.startswith('## '):
            font,fs,lead,col,gap,top='Heavy',16 if i else 18,1.2,ink,12,4 if i else 0
        elif part.startswith('### '):
            font,fs,lead,col,gap,top='Heavy',12.2,1.22,teal,6,4
        elif part.startswith('**Table '):
            font,fs,lead,col,gap='Text',size-.65,1.36,muted,10
        elif idx==1 and i in (1,2,3):
            font,fs,lead,col,gap='Text',size+(0 if i==1 else -.85),1.36,teal if i==1 else muted,6 if i!=3 else 16
        elif part.startswith('**W(') or part.startswith('**g('):
            font,fs,col,gap='Body',size+.6,teal,10
        part=re.sub('^#+ ','',part)
        y-=top
        par=Paragraph(markup(part),ParagraphStyle('p',fontName=font,fontSize=fs,leading=fs*lead,textColor=C(col),spaceAfter=0))
        w,h=par.wrap(avail,9999)
        y-=h
        if draw: par.drawOn(pdf,margin,y)
        y-=gap
    return y

for idx,b in enumerate(blocks,1):
    label(margin,height-36,'APESOFT  CANADA',9,teal,'Heavy')
    label(width-margin,height-36,'N3GPTC     /     WORKING PAPER  01',8,muted,'Heavy',True)
    pdf.setStrokeColor(C('#A9B9BE'))
    pdf.setLineWidth(.55)
    for h in (height-46,48): pdf.line(margin,h,width-margin,h)
    pdf.setFillColor(C(accent))
    for b0 in range(3): pdf.circle(margin+114+7*b0,height-33,1.8,stroke=0,fill=1)
    label(margin,30,'15 DECEMBER 2026     /     SYNTHETIC RESEARCH     /     EXTERNAL REVIEW PENDING',7.5,muted)
    label(width-margin,30,f'{idx:02}    /    {len(blocks)}',8,teal,'Heavy',True)
    size=10.5
    while render(b,idx,size,False)<51: size=round(size-.05,2)
    print(idx,size,round(render(b,idx,size,True),2))
    pdf.showPage()
pdf.save()
