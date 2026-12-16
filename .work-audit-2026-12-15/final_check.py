import pathlib,sys,re,json,hashlib
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import pymupdf as fitz
from PIL import Image,ImageDraw
O=pathlib.Path('Audit-PA-2026-12-15');R=pathlib.Path(__file__).parent
d=Document(O/'NAWALA-D3-Revisi-Audit.docx')
for f in d._element.xpath('.//w:fldChar'):
 if f.get(qn('w:fldCharType'))=='begin':f.set(qn('w:dirty'),'true')
settings=d.settings.element
for old in settings.xpath('./w:updateFields'):settings.remove(old)
u=OxmlElement('w:updateFields');u.set(qn('w:val'),'true');settings.append(u)
d.save(O/'NAWALA-D3-Revisi-Audit.docx')
p=d.paragraphs;refstart=next(i for i,x in enumerate(p) if x.text.strip()=='DAFTAR PUSTAKA')
refs={int(m[1]) for x in p[refstart:] if (m:=re.match(r'^\[(\d+)\]',x.text))}
body='\n'.join(x.text for x in p[:refstart] if not x.style.name.lower().startswith('toc'))+'\n'+'\n'.join(c.text for t in d.tables for row in t.rows for c in row.cells)
cites={int(n) for m in re.findall(r'\[(\d+(?:, \d+)*)\]',body) for n in m.split(', ')}
pdf=fitz.open(O/'NAWALA-D3-Revisi-Audit.pdf');pages=json.loads((R/'pdf-pages.json').read_text(encoding='utf-8'));chapters=[x for x in pages if x['text'].startswith('BAB ')]
text='\n'.join(x.get_text() for x in pdf)
outside=[]
for i,pg in enumerate(pdf):
 for b in pg.get_text('blocks'):
  if b[0]<-1 or b[1]<-1 or b[2]>pg.rect.width+1 or b[3]>pg.rect.height+1:outside.append(i+1)
abstracts=[x.text for x in p if x.text.startswith(('Dokumentasi percakapan perawat-pasien memerlukan','Documenting nurse-patient conversations requires'))]
qa={'pdf_pages':len(pdf),'audit_pdf_pages':len(fitz.open(O/'Catatan-Audit.pdf')),'reference_count':len(refs),'missing_citations':sorted(cites-refs),'uncited_references':sorted(refs-cites),'figures_docx':len(d.inline_shapes),'abstract_word_counts':[len(x.split()) for x in abstracts],'chapter_pages':chapters,'all_chapters_odd':all(x['physical_page']%2==1 for x in chapters),'chapter_one_starts_at_1':chapters[0]['label']=='1','out_of_page_text':sorted(set(outside)),'pdf_has_expected_results':all(s in text for s in ['12,43%','11,76%','4,62%','2,23%']),'pdf_has_wrong_degree':'SARJANA TERAPAN' in text,'pdf_blank_index_placeholder':'Placeholder for table of contents' in text,'arxiv_author_correction':'Khatim' in text,'local_data_check':json.loads((O/'Verifikasi-data-lokal.json').read_text())['mismatches'],'renderer':'PDF mandiri; DOCX field ditandai perlu pembaruan saat dibuka.'}
assert not qa['missing_citations'] and not qa['uncited_references']
assert qa['all_chapters_odd'] and qa['chapter_one_starts_at_1'] and not qa['out_of_page_text']
assert qa['figures_docx']==13 and qa['reference_count']==33 and all(300<=n<=500 for n in qa['abstract_word_counts'])
assert qa['pdf_has_expected_results'] and not qa['pdf_has_wrong_degree'] and not qa['pdf_blank_index_placeholder']
(O/'Pemeriksaan.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf-8')
picks=[0,5,6]+[x['physical_page']-1 for x in pages if x['text'].startswith(('BAB ','Gambar 3.9','Tabel A.1','DAFTAR PUSTAKA'))]
picks=list(dict.fromkeys(picks));sheet=Image.new('RGB',(4*300,((len(picks)+3)//4)*440),'#ddd');draw=ImageDraw.Draw(sheet)
for k,i in enumerate(picks):
 pm=pdf[i].get_pixmap(matrix=fitz.Matrix(.6,.6),alpha=False);img=Image.frombytes('RGB',[pm.width,pm.height],pm.samples);img.thumbnail((290,410));sheet.paste(img,((k%4)*300,(k//4)*440+20));draw.text(((k%4)*300+5,(k//4)*440+3),'Halaman '+str(i+1),fill='black')
sheet.save(R/'final-contact.png')
readme=(O/'BACA-DULU.txt').read_text(encoding='utf-8')
if 'PDF menggunakan tata letak mandiri' not in readme:readme+='\nPDF menggunakan tata letak mandiri dan menjadi acuan pagination. Word dapat disunting; perbarui field daftar isi sebelum dipakai. Nomor halaman Word dapat berubah menurut aplikasi.\n'
(O/'BACA-DULU.txt').write_text(readme,encoding='utf-8')
manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in O.iterdir() if p.is_file() and p.name!='Hash-hasil.json'}
(O/'Hash-hasil.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(qa,ensure_ascii=False,indent=2))
