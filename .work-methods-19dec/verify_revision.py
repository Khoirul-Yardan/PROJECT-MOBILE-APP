import sys,pathlib,json,re,zipfile
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
import pymupdf
from lxml import etree
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path('.work-audit-2026-12-15'); name=sys.argv[1]
d=Document(R/(name+'.docx')); old=Document(R/'methods-before.docx')
txt='\n'.join(d.element.body.xpath('.//w:t/text()'))
for path in ['replacements.json','appendix-text.json']:
 pairs=json.loads((pathlib.Path('.work-methods-19dec')/path).read_text(encoding='utf-8'))
 for a,b in pairs:
  if b.replace('antar-metode','antarmetode') not in txt:print('MISSING_REVISION',b[:90])
for phrase in ['STT saja dengan STT + LLM','STT saja dan STT + LLM','dua tahap: pengujian','Tahap kedua membandingkan','Koreksi transkrip menjadi uji pendukung.','WER menurut jenis sumber audio']:
 assert phrase not in txt,phrase
refs=lambda x:[p.text for p in x.paragraphs if re.match(r'^\[\d+\]',p.text)]
assert refs(d)==refs(old)
print('REFERENCES_UNCHANGED',len(refs(d)))
raw=json.loads(pathlib.Path('data-penelitian/uji20-aai-20261202/analisis.json').read_text(encoding='utf-8'))
t=next(t for t in d.tables if len(t.rows)==21)
for r,p in zip(t.rows[1:],raw['peserta']):
 cells=[c.text for c in r.cells]
 vals=[p['stt']['wer']]+[p['met'][m]['wer'] for m in ['regex','exact','csc','fuzzy','llm']]
 assert cells[0]==str(p['no'])
 assert cells[2:]==[f'{v:.2f}'.replace('.',',') for v in vals],cells
print('APPENDIX_ALL_120_WER_VALUES_MATCH')
pdf=pymupdf.open(R/(name+'.pdf'))
norm=lambda s:re.sub(r'\s+','',s.replace('\u200b',''))
pages=[norm(p.get_text()) for p in pdf]
for i,t in enumerate(d.tables):
 if i<3 or i in [6,7]:continue
 cells=[norm(c.text) for row in t.rows for c in row.cells if c.text.strip()]
 hits=[j+1 for j,s in enumerate(pages) if all(c in s for c in cells)]
 print('WHOLE_TABLE',i,hits)
assert len(d.inline_shapes)==13
print('IMAGES',len(d.inline_shapes),'TABLES',len(d.tables),'PAGES',len(pdf))
for i,p in enumerate(d.paragraphs):
 if p.text in ['ABSTRAK','ABSTRACT']:print(p.text,len(next(q.text for q in d.paragraphs[i+1:] if q.text.strip()).split()))
z=zipfile.ZipFile(R/(name+'.docx'));ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
co=etree.fromstring(z.read('word/comments.xml'));xml=etree.fromstring(z.read('word/document.xml'))
print('COMMENTS',len(co),'ANCHORS',len(xml.xpath('//w:commentRangeStart',namespaces=ns)))
for i,p in enumerate(pdf):
 if len(p.get_text().split())<15:print('SPARSE_PAGE',i+1)
