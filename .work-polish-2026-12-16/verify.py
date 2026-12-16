import sys,pathlib,re,json,zipfile,hashlib
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from lxml import etree
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path('.work-audit-2026-12-15');name=sys.argv[1];d=Document(R/(name+'.docx'))
refs=[p.text for p in d.paragraphs if re.match(r'^\[\d+\]',p.text)]
alltext='\n'.join(d.element.body.xpath('.//w:t/text()'))
body=alltext
for s in refs:body=body.replace(s,'')
nums=set(map(int,re.findall(r'\[(\d+)\]',body)))
print('REFERENCES',len(refs),'CITED',sorted(nums),'UNDEFINED',sorted(nums-set(range(1,28))))
print('PLACEHOLDERS',len(re.findall('NAWALAREF',alltext)),'UNICODE_BARS',alltext.count('\u25b0'),'UI_FILLER','Alur penggunaan' in alltext)
print('INTERNAL_REFERENCE',any('Arsip eksperimen' in s or 'Verifikasi-data-lokal' in s for s in refs))
for i,p in enumerate(d.paragraphs):
 if p.text in ['ABSTRAK','ABSTRACT']:
  q=next(q for q in d.paragraphs[i+1:] if q.text.strip())
  print(p.text,len(q.text.split()),'WORDS','ITALIC',[r.italic for r in q.runs if r.text][:4])
caps=[]
for e in d.element.body:
 if e.tag.endswith('}p'):
  text=''.join(e.xpath('.//w:t/text()'))
  if re.match(r'^Tabel [0-9AB]+\.\d+ ',text) and not '\u2026' in text:caps.append(text)
print('TABLE_CAPTIONS',len(caps),caps)
old=Document(R/'before-second-polish.docx')
for ti,t in enumerate(old.tables):
 if ti in [0,1,2,3,4,5,6,7,8,9,10]:continue
 key='\n'.join(c.text for row in t.rows for c in row.cells)
 matched=any(key=='\n'.join(c.text for row in nt.rows for c in row.cells) for nt in d.tables)
 print('OLD_TABLE_PRESERVED',ti,matched)
for n in ['before-second-polish',name]:
 z=zipfile.ZipFile(R/(n+'.docx')); hashes=sorted(hashlib.sha256(z.read(f)).hexdigest() for f in z.namelist() if f.startswith('word/media/'))
 print('MEDIA',n,len(hashes),hashes[-2:])
