import sys,pathlib,json,re
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
import pymupdf as fitz
root=pathlib.Path('Revisi-PA-2026-12-12');d=Document(root/'NAWALA-Revisi.docx');pdf=fitz.open(root/'NAWALA-Revisi.pdf')
labels=[]
for p in d.paragraphs:
 if p.style.name.startswith('Heading') or p.style.name in ['DaftarGambar','DaftarTabel']:
  label=' '.join(p.text.split())
  if label and label not in ['DAFTAR ISI','DAFTAR GAMBAR','DAFTAR TABEL']:labels.append(label)
mapping={};pages=[]
for i,page in enumerate(pdf):
 text=' '.join(page.get_text().split())
 foot=page.get_text(clip=fitz.Rect(0,page.rect.height-65,page.rect.width,page.rect.height)).strip()
 page_num=foot if re.fullmatch('[ivxlcdm]+|[0-9]+',foot) else str(i+1)
 pages.append({'physical':i+1,'number':page_num,'chars':len(text),'start':text[:90]})
 for label in labels:
  if label in text:mapping[label]=page_num
pathlib.Path('.work-document-review/page-map.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8')
pathlib.Path('.work-document-review/final-pages.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8')
print('pages',len(pdf),'labels',len(labels),'mapped',len(mapping),'missing',[x for x in labels if x not in mapping])
