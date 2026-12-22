import sys,re,pathlib,zipfile,hashlib
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
import pymupdf
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path('.work-audit-2026-12-15'); name=sys.argv[1]
d=Document(R/(name+'.docx')); old=Document(R/'scope-final.docx')
pdf=pymupdf.open(R/(name+'.pdf'))
norm=lambda s:re.sub(r'\s+','',s.replace('\u200b',''))
pages=[norm(p.get_text()) for p in pdf]
for i,t in enumerate(d.tables):
 if i<3 or i in [6,7]:continue
 cells=[norm(c.text) for row in t.rows for c in row.cells if c.text.strip()]
 hits=[j+1 for j,s in enumerate(pages) if all(c in s for c in cells)]
 print('WHOLE_TABLE',i,hits)
refs=lambda x:[p.text for p in x.paragraphs if re.match(r'^\[\d+\]',p.text)]
print('REFERENCES_UNCHANGED',refs(d)==refs(old),'COUNT',len(refs(d)))
rows=lambda t:[[c.text for c in r.cells] for r in t.rows[1:]]
a=next(t for t in d.tables if len(t.rows)==21)
b=next(t for t in old.tables if len(t.rows)==21)
print('ALL_20_WER_PAIRS_UNCHANGED',[r[-2:] for r in rows(a)]==[r[-2:] for r in rows(b)])
text='\n'.join(d.element.body.xpath('.//w:t/text()'))
print('BLANK_NOTE','Halaman ini sengaja dikosongkan' in text,'SDKI',text.count('SDKI'),'ICD10',text.count('ICD-10'))
print('TECHNICAL_AUDIO_CODES',re.findall(r'\b(?:N0[1-6]|P(?:0[2-9]|1[0789]|20)|L0[12])\b',text))
print('IMAGES',len(d.inline_shapes),'PAGES',len(pdf))
z=zipfile.ZipFile(R/(name+'.docx'))
from lxml import etree
if 'word/comments.xml' in z.namelist():
 root=etree.fromstring(z.read('word/comments.xml'))
 print('COMMENTS',len(root))
for i,p in enumerate(pdf):
 t=p.get_text().strip()
 if i<13:print('PAGE_FOOTER',i+1,t.splitlines()[-1])
 if len(t.split())<15:print('SPARSE_PAGE',i+1,len(t.split()))
