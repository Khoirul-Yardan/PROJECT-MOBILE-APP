import sys,io,zipfile,re
from pathlib import Path
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from docx.shared import Pt,Cm
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.enum.table import WD_TABLE_ALIGNMENT
d=Path('.work-docs-24')
out=Document(d/'0.docx')
src=Document(d/'1.docx')
body=out._element.body
s=src._element.body
def source(j):return ''.join(n.text or '' for n in s[j].iter(qn('w:t'))).strip()
for e in list(body)[2:-1]:body.remove(e)
for p in out.paragraphs:
 for r in p.runs:r.font.name='Arial'
def para(t,sz=12,bold=False,align=A.JUSTIFY,before=0,after=5,keep=False,indent=.635,page=False,font='Times New Roman'):
 p=out.add_paragraph()
 p.alignment=align
 f=p.paragraph_format
 f.space_before=Pt(before);f.space_after=Pt(after);f.line_spacing=1.15;f.first_line_indent=Cm(indent)
 f.keep_with_next=keep;f.widow_control=True;f.page_break_before=page
 r=p.add_run(t);r.bold=bold;r.font.size=Pt(sz);r.font.name=font
 return p
def cover(t,sz,gap):return para(t,sz,True,A.CENTER,gap,0,False,0,font='Arial')
cover(source(3),16,46)
cover(source(4),16,37)
cover(source(5),15,0)
cover('DOSEN PEMBIMBING',15,32)
for j in (12,15):
 cover(source(j),15,14)
 cover(source(j+1),14,0)
cover(source(22),14,55)
cover(source(23),14,0)
cover(source(24),14,0)
cover(source(26),14,9)
cover(source(27),14,0)
sec=out.sections[-1]
sec.different_first_page_header_footer=True
footer=sec.footer.paragraphs[0]
footer.clear();footer.alignment=A.CENTER
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');footer._p.append(fld)
def chapter(t):para(t,12,True,A.CENTER,0,16,True,0,True)
def head(t):para(t,12,True,A.LEFT,10,6,True,0)
def items(ts):
 for i,t in enumerate(ts,1):
  p=para(str(i)+'.  '+t,indent=-.62);p.paragraph_format.left_indent=Cm(.62)
def table(title,rows,widths):
 para(title,11,True,A.CENTER,7,6,True,0,page=title.startswith(("Tabel 2.1","Tabel 3.4")))
 tab=out.add_table(rows=0,cols=len(widths));tab.alignment=WD_TABLE_ALIGNMENT.CENTER
 tab.autofit=False
 for col,width in zip(tab.columns,widths):col.width=Cm(width)
 bor=OxmlElement('w:tblBorders')
 for name in ['top','left','bottom','right','insideH','insideV']:
  el=OxmlElement('w:'+name)
  for k,v in [('val','single'),('sz','5'),('color','666666')]:el.set(qn('w:'+k),v)
  bor.append(el)
 tab._tbl.tblPr.append(bor)
 for i,row in enumerate(rows):
  tr=tab.add_row();pr=tr._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
  if i==0:pr.append(OxmlElement('w:tblHeader'))
  for c,t,width in zip(tr.cells,row,widths):
   t=re.sub(r"; ([a-z])",lambda m:". "+m[1].upper(),t)
   c.width=Cm(width)
   if i==0:
    sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E3E3E3');c._tc.get_or_add_tcPr().append(sh)
   p=c.paragraphs[0];p.alignment=A.CENTER if not i else A.LEFT
   f=p.paragraph_format;f.space_before=Pt(4);f.space_after=Pt(4);f.line_spacing=1.05;f.keep_with_next=i==0
   r=p.add_run(t);r.font.name='Times New Roman';r.font.size=Pt(11);r.bold=i==0
def fig(j,title,width):
 rel=next(s[j].iter(qn('a:blip'))).get(qn('r:embed'))
 p=para('',align=A.CENTER,keep=True,indent=0,before=6)
 p.add_run().add_picture(io.BytesIO(src.part.related_parts[rel].blob),width=Cm(width))
 para(title,11,False,A.CENTER,0,8,False,0)
from copy import deepcopy
def rows(j):
 return [[' '.join(''.join(n.text or '' for n in p.iter(qn('w:t'))).strip() for p in c.findall(qn('w:p'))).strip().replace('ringkasan','Ringkasan') if j==323 else ' '.join(''.join(n.text or '' for n in p.iter(qn('w:t'))).strip() for p in c.findall(qn('w:p'))).strip() for c in row.findall(qn('w:tc'))] for row in s[j].findall(qn('w:tr'))]
def gallery(j):
 pics=list(s[j].iter(qn('a:blip')))
 titles=re.findall('Gambar 3[.]\\d+ .*?(?=Gambar 3[.]|$)',source(j))
 assert len(pics)==len(titles)
 for ids in ([[0,1,2],[3,4]] if j==312 else [[0,1]]):
  tab=out.add_table(rows=1,cols=len(ids));tab.alignment=WD_TABLE_ALIGNMENT.CENTER
  tab.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
  for c,k in zip(tab.rows[0].cells,ids):
   p=c.paragraphs[0];p.alignment=A.CENTER;p.paragraph_format.space_after=Pt(3)
   p.add_run().add_picture(io.BytesIO(src.part.related_parts[pics[k].get(qn('r:embed'))].blob),height=Cm(6.5 if j==312 else 4.6))
   p=c.add_paragraph();p.alignment=A.CENTER
   r=p.add_run(titles[k]);r.font.name='Times New Roman';r.font.size=Pt(10.5)
sections={163:'1.1',171:'1.2',187:'1.3',195:'1.4',203:'1.5',211:'2.1',219:'2.2',259:'2.3',269:'3.1',283:'3.2'}
sections.update({j:'3.2.'+str(i) for i,j in enumerate([285,292,298,302,309,320,327,329,335],1)})
for j in range(162,347):
 t=source(j)
 if j in [162,208,265]:
  chapter({162:'BAB 1\nPENDAHULUAN',208:'BAB 2\nKAJIAN PUSTAKA',265:'BAB 3\nDESAIN SISTEM'}[j]);continue
 if j in [287,290,300,304]:
  fig(j,source(j+1),{287:13.5,290:13.5,300:11,304:14.5}[j]);continue
 if j in [312,317]:gallery(j);continue
 if not t or j in [264,281,288,291,296,301,305,324,341]:continue
 if j in sections:head(sections[j]+'   '+t);continue
 if j in [221,225,228,230,232,235,256,343]:
  head(re.sub(r'^(\d+\.\d+\.\d+)\s*',r'\1   ',t));continue
 if j==179:head('Batasan Masalah');continue
 if j==204:t='Pembahasan proposal disusun dalam tiga bab berikut.'
 if j==206:
  for title,desc in rows(j)[:3]:
   label,detail=desc.split(' Membahas ',1)
   para(title+'  '+label,bold=True,align=A.LEFT,indent=0,keep=True)
   para('Membahas '+detail)
  continue
 if j in [263,280,295,323,340]:
  table(source(j+1),rows(j),{263:[3.5,6.2,6],280:[3.9,5.8,6],295:[1.2,6.1,8.4],323:[4,5.7,6],340:[4.4,5.9,5.4]}[j]);continue
 if j in [237,240,243,246,248,251]:
  p=para('',indent=1,align=A.LEFT,keep=True)
  p.paragraph_format.tab_stops.add_tab_stop(Cm(13.4))
  expr,number=t.rsplit('(',1)
  for part in re.split(r'(makro,m|i,LLM|i,[123m]|mesin|keluaran diterima|masukan dikirim|membaik|(?<=WER)m)',expr.strip()):
   rr=p.add_run(part);rr.font.name='Times New Roman';rr.font.size=Pt(12)
   if re.fullmatch(r'makro,m|i,LLM|i,[123m]|mesin|keluaran diterima|masukan dikirim|membaik|m',part):rr.font.subscript=True
  p.add_run('\\t('+number).font.name='Times New Roman'
  continue
 if j==254:t=t.split(' Identitas')[0]
 if j==289:t=t.replace('Eksperimen Bab 4','Eksperimen')
 if j==331:t=t.replace(' Identitas unit tercantum pada Lampiran A.','')
 if j==334:t=t.split('; cakupan')[0]+'.'
 if j==346:t=t.replace(' pada Bab 4.','.')
 t=t.replace('  ',' ').replace('; ','. ')
 t=re.sub(r'\. ([a-z])',lambda m:'. '+m[1].upper(),t) if '; ' in source(j) else t
 if re.match(r'^\d+\. ',t):
  p=para(t,indent=-.64);p.paragraph_format.left_indent=Cm(.64)
 elif j==314:para(t,10,align=A.CENTER,indent=0)
 else:para(t,keep=j in [172,180,189,196,204,236,239,242,245,247,250,310,315])
chapter('DAFTAR PUSTAKA')
for j in range(421,448):
 t=source(j)
 p=para(t,12,align=A.LEFT,indent=-.85,after=7)
 p.paragraph_format.left_indent=Cm(.85);p.paragraph_format.keep_together=True
out.save(d/'sempro_PA_A4.docx')

