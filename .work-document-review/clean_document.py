import sys,pathlib,re,io,copy,json
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from docx.text.paragraph import Paragraph
from docx.text.run import Run
from docx.table import Table
from docx.shared import Cm,Pt,Inches,RGBColor
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
root=pathlib.Path('Revisi-PA-2026-12-12');src=Document(root/'PROYEK-AKHIR-Revisi.docx');d=Document()
mapfile=pathlib.Path('.work-document-review/page-map.json');page_map=json.loads(mapfile.read_text(encoding='utf-8')) if mapfile.exists() else {}
s=d.sections[0];s.page_width=Cm(21);s.page_height=Cm(29.7);s.top_margin=s.bottom_margin=Cm(3);s.left_margin=Cm(4);s.right_margin=Cm(3)
for name in ['Normal','Heading 1','Heading 2','Heading 3','Caption']:
 st=d.styles[name];st.font.name='Times New Roman';st.font.size=Pt(12 if name!='Heading 1' else 14);st.font.color.rgb=RGBColor(0,0,0)
d.styles['Normal'].paragraph_format.line_spacing=1.15;d.styles['Normal'].paragraph_format.space_after=Pt(6)
for name in ['DaftarGambar','DaftarTabel']:
 st=d.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH);st.base_style=d.styles['Caption'];st.font.size=Pt(10)
d.styles['DaftarTabel'].paragraph_format.keep_with_next=True
for name in ['Heading 1','Heading 2','Heading 3']:d.styles[name].paragraph_format.keep_with_next=True
d.styles['Heading 1'].paragraph_format.page_break_before=True
def copypara(sp,dp):
 name=sp.style.name
 dp.style=d.styles[name] if name in d.styles else d.styles['Normal']
 dp.alignment=sp.alignment
 if sp.paragraph_format.keep_with_next:dp.paragraph_format.keep_with_next=True
 for child in sp._p:
  if child.tag==qn('w:fldSimple'):
   fld=copy.deepcopy(child)
   instr=fld.get(qn('w:instr'),'')
   if 'DaftarGambar' in instr:fld.set(qn('w:instr'),'TOC \\f G \\h \\z')
   if 'DaftarTabel' in instr:fld.set(qn('w:instr'),'TOC \\f T \\h \\z')
   dp._p.append(fld);continue
  if child.tag==qn('w:hyperlink'):
   dp.add_run(''.join(child.xpath('.//w:t/text()')));continue
  if child.tag!=qn('w:r'):continue
  text=Run(child,sp).text
  if text:
   text=text.replace('\u2014',', ').replace('35, 50, 60, atau 65 dB','35, 50, atau 60 dB')
   rr=dp.add_run(text)
   rr.bold=bool(child.xpath('./w:rPr/w:b'));rr.italic=bool(child.xpath('./w:rPr/w:i'))
  for drawing in child.xpath('.//wp:inline'):
   blips=drawing.xpath('.//a:blip')
   if not blips:continue
   rid=blips[0].get(qn('r:embed'));blob=src.part.related_parts[rid].blob
   extent=drawing.find(qn('wp:extent'));w=int(extent.get('cx'));h=int(extent.get('cy'));scale=min(1,Inches(5.3)/w,Inches(6.8)/h)
   dp.add_run().add_picture(io.BytesIO(blob),width=int(w*scale),height=int(h*scale))
   dp.alignment=WD_ALIGN_PARAGRAPH.CENTER;dp.paragraph_format.keep_with_next=True
 # Give the unnumbered original section titles explicit numbering only where needed.
 if dp.text.startswith('Tabel 3.1 Keberadaan fungsi'):dp.text='Keberadaan fungsi pada kode belum membuktikan bahwa fungsi telah lulus pengujian perangkat atau layak digunakan pada pelayanan nyata.';dp.style=d.styles['Normal']
 if name=='Heading 1':dp.alignment=WD_ALIGN_PARAGRAPH.CENTER
def numbered_section(fmt):
 sec=d.add_section(WD_SECTION.NEW_PAGE);sec.footer.is_linked_to_previous=False
 for old in list(sec._sectPr.findall(qn('w:pgNumType'))):sec._sectPr.remove(old)
 pg=OxmlElement('w:pgNumType');pg.set(qn('w:fmt'),fmt);pg.set(qn('w:start'),'1');sec._sectPr.insert_element_before(pg,'w:cols','w:docGrid')
 footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
 f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'PAGE');footer._p.append(f)
before_main=True;blank_count=0;cover_count=0
for el in src.element.body:
 if el.tag==qn('w:p'):
  sp=Paragraph(el,src._body)
  instructions=' '.join(n.get(qn('w:instr'),'') for n in el.xpath('.//w:fldSimple'))
  if 'TOC ' in instructions:
   if 'DaftarGambar' in instructions:items=[p.text for p in src.paragraphs if p.style.name=='DaftarGambar']
   elif 'DaftarTabel' in instructions:items=[p.text for p in src.paragraphs if p.style.name=='DaftarTabel' and not p.text.startswith('Tabel 3.1 Keberadaan')]
   else:items=[p.text for p in src.paragraphs if p.style.name.startswith('Heading') and p.text.strip() not in ['DAFTAR ISI','DAFTAR GAMBAR','DAFTAR TABEL']]
   for item in items:
    label=' '.join(item.split());p=d.add_paragraph(label+'\t'+page_map.get(label,''));p.paragraph_format.space_after=Pt(3);p.paragraph_format.line_spacing=1
    for run in p.runs:run.font.size=Pt(10)
   continue
  if sp.text.startswith('BAB 1'):before_main=False
  hasimage=bool(el.xpath('.//w:drawing'));hasfield=bool(el.xpath('.//w:fldSimple'))
  if not sp.text.strip() and not hasimage and not hasfield:
   blank_count+=1
   if blank_count>1 or not before_main:continue
  else:blank_count=0
  newsection=sp.text.strip()=='HALAMAN PENGESAHAN' or sp.text.startswith('BAB 1')
  if newsection:numbered_section('decimal' if sp.text.startswith('BAB 1') else 'lowerRoman')
  dp=d.add_paragraph();copypara(sp,dp)
  if before_main:
   dp.paragraph_format.space_after=Pt(3);dp.paragraph_format.line_spacing=1.0
   if sp.text.strip() not in ['ABSTRAK','ABSTRACT','KATA PENGANTAR'] and not sp.style.name.startswith('Heading'):
    for run in dp.runs:
     if not sp._p.xpath('.//w:drawing'):run.font.size=Pt(11)
  if sp.text.strip()=='PROYEK AKHIR':
   cover_count+=1
   if cover_count>1:dp.paragraph_format.page_break_before=True
  if newsection:dp.paragraph_format.page_break_before=False
 elif el.tag==qn('w:tbl'):
  st=Table(el,src._body);t=d.add_table(rows=0,cols=len(st.columns));t.style='Table Grid'
  for ri,row in enumerate(st.rows):
   cells=t.add_row().cells
   if ri==0:
    header=OxmlElement('w:tblHeader');t.rows[-1]._tr.get_or_add_trPr().append(header)
   for sc,dc in zip(row.cells,cells):
    for pi,sp in enumerate(sc.paragraphs):copypara(sp,dc.paragraphs[0] if pi==0 else dc.add_paragraph())
    for p in dc.paragraphs:
     p.paragraph_format.space_after=Pt(3);p.paragraph_format.line_spacing=1
     for r in p.runs:r.font.size=Pt(10)
   cant=OxmlElement('w:cantSplit');t.rows[-1]._tr.get_or_add_trPr().append(cant)
# Disable automatic fields on open; the renderer updates them deliberately.
f=OxmlElement('w:updateFields');f.set(qn('w:val'),'false');d.settings.element.append(f)
d.save(root/'NAWALA-Revisi.docx');print('Dokumen standar dibuat:',len(d.paragraphs),'paragraf',len(d.inline_shapes),'gambar')
