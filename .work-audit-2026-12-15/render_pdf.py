import pathlib,sys,re,io,json,html
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from docx.text.paragraph import Paragraph as DP
from docx.table import Table as DT
from docx.oxml.ns import qn
from reportlab.pdfgen import canvas
from reportlab.platypus import BaseDocTemplate,PageTemplate,Frame,Paragraph,Spacer,PageBreak,Image,Table,TableStyle,ActionFlowable,KeepTogether
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY,TA_CENTER,TA_LEFT
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
O=pathlib.Path('Audit-PA-2026-12-15');R=pathlib.Path(__file__).parent
for name,file in [('TimesAudit','times.ttf'),('TimesAudit-Bold','timesbd.ttf'),('TimesAudit-Italic','timesi.ttf'),('TimesAudit-BoldItalic','timesbi.ttf')]:pdfmetrics.registerFont(TTFont(name,'C:/Windows/Fonts/'+file))
pdfmetrics.registerFontFamily('TimesAudit',normal='TimesAudit',bold='TimesAudit-Bold',italic='TimesAudit-Italic',boldItalic='TimesAudit-BoldItalic')
styles={
 'body':ParagraphStyle('body',fontName='TimesAudit',fontSize=12,leading=18,alignment=TA_JUSTIFY,spaceAfter=5),
 'h1':ParagraphStyle('h1',fontName='TimesAudit-Bold',fontSize=14,leading=19,alignment=TA_CENTER,spaceAfter=18,keepWithNext=True),
 'h2':ParagraphStyle('h2',fontName='TimesAudit-Bold',fontSize=12,leading=17,spaceBefore=10,spaceAfter=7,keepWithNext=True),
 'h3':ParagraphStyle('h3',fontName='TimesAudit-Bold',fontSize=12,leading=17,spaceBefore=8,spaceAfter=5,keepWithNext=True),
 'caption':ParagraphStyle('caption',fontName='TimesAudit',fontSize=11,leading=14,alignment=TA_CENTER,spaceBefore=5,spaceAfter=7),
 'cell':ParagraphStyle('cell',fontName='TimesAudit',fontSize=12,leading=18,spaceAfter=2,splitLongWords=True),
 'ref':ParagraphStyle('ref',fontName='TimesAudit',fontSize=12,leading=18,spaceAfter=9,leftIndent=20,firstLineIndent=-20,splitLongWords=True),
 'cover':ParagraphStyle('cover',fontName='TimesAudit',fontSize=16,leading=19,alignment=TA_CENTER,spaceAfter=6),
 'coverTitle':ParagraphStyle('coverTitle',fontName='TimesAudit-Bold',fontSize=18,leading=21,alignment=TA_CENTER,spaceAfter=16),
 'coverTop':ParagraphStyle('coverTop',fontName='TimesAudit-Bold',fontSize=20,leading=24,alignment=TA_CENTER,spaceAfter=20),
}
def esc(s):return html.escape(s).replace('\n','<br/>').replace('\t',' ')
def roman(n):
 out=''
 for v,t in [(1000,'m'),(900,'cm'),(500,'d'),(400,'cd'),(100,'c'),(90,'xc'),(50,'l'),(40,'xl'),(10,'x'),(9,'ix'),(5,'v'),(4,'iv'),(1,'i')]:
  while n>=v:out+=t;n-=v
 return out
class OddStart(ActionFlowable):
 def apply(self,doc):
  if doc.page%2==0:
   doc.canv.setFont('TimesAudit',11);doc.canv.drawCentredString(A4[0]/2,A4[1]/2,'Halaman ini sengaja dikosongkan');doc.handle_pageBreak()
class AuditPDF(BaseDocTemplate):
 def __init__(self,path,main=False):
  super().__init__(str(path),pagesize=A4,topMargin=3*cm,bottomMargin=3*cm,leftMargin=4*cm,rightMargin=3*cm,title='NAWALA — revisi audit 15 Desember 2026' if main else 'Catatan audit NAWALA',author='Khoirul Yardan Mauluddin Zhorif')
  self.main=main;self.main_start=None;self.front_start=None;self.entries=[]
  frame=Frame(4*cm,3*cm,14*cm,23.7*cm,id='content',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)
  def start(c,d):
   if d.main and d.page==1:c.setFillColor(colors.HexColor('#002FA7'));c.rect(0,0,A4[0],A4[1],fill=1,stroke=0)
   frame._x1=(4 if d.page%2 else 3)*cm;frame._geom()
  def end(c,d):
   if not d.main:label=str(d.page)
   elif d.main_start:label=str(d.page-d.main_start+1)
   elif d.front_start:label=roman(d.page-d.front_start+1)
   else:return
   c.saveState();c.setFont('TimesAudit',10);c.drawCentredString(A4[0]/2,1.7*cm,label);c.restoreState()
  self.addPageTemplates([PageTemplate(id='main',frames=[frame],onPage=start,onPageEnd=end)])
 def beforeDocument(self):self.main_start=None;self.front_start=None;self.entries=[]
 def afterFlowable(self,f):
  if isinstance(f,Paragraph) and hasattr(f,'audit_level'):
   text=re.sub(r'^(BAB \d)(?=[A-Z])',r'\1 ',f.getPlainText());key='entry-'+str(len(self.entries))
   if text.startswith('BAB 1'):self.main_start=self.page
   if text=='PERNYATAAN ORISINALITAS':self.front_start=self.page
   label=str(self.page-self.main_start+1) if self.main_start else roman(self.page-(self.front_start or 1)+1)
   self.canv.bookmarkPage(key);self.entries.append({'text':text,'physical_page':self.page,'label':label,'level':f.audit_level})
   num=self.page-self.main_start+1 if self.main_start else -(self.page-(self.front_start or 1)+1)
   self.notify('TOCEntry',(f.audit_level,text,num,key))
  if isinstance(f,Paragraph) and hasattr(f,'audit_caption'):
   text=f.getPlainText();key='caption-'+str(len(self.entries));label=str(self.page-self.main_start+1) if self.main_start else roman(self.page)
   self.canv.bookmarkPage(key);self.entries.append({'text':text,'physical_page':self.page,'label':label,'level':9})
   self.notify('FIGEntry' if f.audit_caption=='Gambar' else 'TABEntry',(0,text,int(label),key))
class CaptionTOC(TableOfContents):
 def __init__(self,event):super().__init__();self.event=event
 def notify(self,kind,stuff):
  if kind==self.event:self.addEntry(*stuff)
def toc(event='TOCEntry'):
 t=TableOfContents() if event=='TOCEntry' else CaptionTOC(event)
 t.levelStyles=[ParagraphStyle('toc'+str(n),fontName='TimesAudit',fontSize=11,leading=15,leftIndent=n*12,firstLineIndent=0,spaceBefore=4) for n in range(3)]
 t.dotsMinLevel=0;t.formatter=lambda n:roman(-n) if n<0 else str(n);return t
def markup(pp):
 out=[]
 for run in pp.runs:
  t=esc(run.text)
  if run.italic:t='<i>'+t+'</i>'
  if run.bold:t='<b>'+t+'</b>'
  out.append(t)
 return ''.join(out) or esc(pp.text)
d=Document(O/'NAWALA-D3-Revisi-Audit.docx');story=[];pi=0;chapter=False;mode='cover';skip_index=False;figures=0;cover_count=0
for block in d.element.body:
 if block.tag==qn('w:p'):
  pp=DP(block,d);text=pp.text.strip();style=pp.style.name;current=pi;pi+=1
  if style.lower().startswith('toc'):continue
  if text=='PROYEK AKHIR' and current>0:story.append(PageBreak());cover_count+=1
  if text=='HALAMAN PENGESAHAN':story.append(PageBreak());mode='approval'
  if style=='Heading 1':
   mode='body';skip_index=False
   if story:story.append(PageBreak())
   if text.startswith('BAB '):story.append(OddStart())
   h=Paragraph(esc(text),styles['h1'])
   if text not in ['DAFTAR ISI','DAFTAR GAMBAR','DAFTAR TABEL']:h.audit_level=0
   story.append(h)
   if text=='DAFTAR ISI':story.append(toc());skip_index=True
   elif text=='DAFTAR GAMBAR':story.append(toc('FIGEntry'));skip_index=True
   elif text=='DAFTAR TABEL':story.append(toc('TABEntry'));skip_index=True
   continue
  if skip_index:continue
  for blip in block.xpath('.//a:blip'):
   part=d.part.related_parts.get(blip.get(qn('r:embed')))
   if part:
    img=Image(io.BytesIO(part.blob));ratio=min(14*cm/img.imageWidth,17.5*cm/img.imageHeight);img.drawWidth=img.imageWidth*ratio;img.drawHeight=img.imageHeight*ratio;story.append(img);figures+=1
  if not text:continue
  if mode=='cover':
   st=styles['coverTop'] if text=='PROYEK AKHIR' else styles['coverTitle'] if text.startswith('PENGEMBANGAN APLIKASI') else styles['cover']
   st=ParagraphStyle('cover-color',parent=st,textColor=colors.white if cover_count==0 else colors.black)
   story.append(Paragraph(esc(text),st))
   if text=='PROYEK AKHIR':story.extend([Image(str(R/'logo-10.png'),width=2.3*cm,height=2.3*cm),Spacer(1,10)])
   continue
  if style in ['Heading 2','Heading 3']:
   h=Paragraph(esc(text),styles['h2' if style=='Heading 2' else 'h3']);h.audit_level=1 if style=='Heading 2' else 2;story.append(h);continue
  cap=re.match(r'^(Gambar|Tabel)\s+[\dAB]+\.\d+ [A-Z]',text)
  if cap:
   h=Paragraph(esc(text),styles['caption']);h.audit_caption=cap[1];h.keepWithNext=cap[1]=='Tabel';story.append(h);continue
  st=styles['ref'] if re.match(r'^\[\d+\]',text) else styles['body']
  if mode=='approval':st=ParagraphStyle('approval',parent=st,fontSize=11,leading=15,spaceAfter=5)
  story.append(Paragraph(markup(pp),st))
 elif block.tag==qn('w:tbl'):
  t=DT(block,d);rows=[[Paragraph(esc(c.text),styles['cell']) for c in row.cells] for row in t.rows];n=len(rows[0]);widths=[14*cm/n]*n
  tb=Table(rows,colWidths=widths,repeatRows=1,hAlign='LEFT');tb.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9EEF3')),('GRID',(0,0),(-1,-1),.4,colors.HexColor('#A0A8B0')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]));story.extend([tb,Spacer(1,8)])
pdf=AuditPDF(O/'NAWALA-D3-Revisi-Audit.pdf',True);pdf.multiBuild(story,maxPasses=5)
(R/'pdf-pages.json').write_text(json.dumps(pdf.entries,ensure_ascii=False,indent=2),encoding='utf-8')
# Audit report: readable PDF generated independently of Microsoft Word automation.
md=(O/'Catatan-Audit.md').read_text(encoding='utf-8');lines=md.splitlines();st=[];i=0
small=ParagraphStyle('auditBody',parent=styles['body'],fontSize=10,leading=14,spaceAfter=8)
while i<len(lines):
 line=lines[i]
 if line.startswith('|'):
  rows=[]
  while i<len(lines) and lines[i].startswith('|'):
   if not re.match(r'^\|[-| ]+\|$',lines[i]):rows.append([Paragraph(esc(x.strip()),styles['cell']) for x in lines[i].strip('|').split('|')])
   i+=1
  widths=[1.2*cm,1.2*cm,11.6*cm] if 'Lama' in rows[0][0].getPlainText() else [6*cm,4*cm,4*cm]
  tb=Table(rows,colWidths=widths,repeatRows=1,hAlign='LEFT');tb.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E9EEF3')),('GRID',(0,0),(-1,-1),.35,colors.lightgrey),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]));st.extend([tb,Spacer(1,10)]);continue
 if line.startswith('# '):st.append(Paragraph(esc(line[2:]),styles['h1']))
 elif line.startswith('## '):st.append(Paragraph(esc(line[3:]),styles['h2']))
 elif line.strip():st.append(Paragraph(esc(line.replace('**','').replace('`','')),small))
 i+=1
AuditPDF(O/'Catatan-Audit.pdf').build(st)
print(json.dumps({'figures':figures,'headings_and_captions':len(pdf.entries),'outputs':['NAWALA-D3-Revisi-Audit.pdf','Catatan-Audit.pdf']}))
