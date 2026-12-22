import sys,pathlib,re,json
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from docx.text.paragraph import Paragraph
import pymupdf
R=pathlib.Path('.work-audit-2026-12-15');O=pathlib.Path(__file__).parent
name=sys.argv[1];d=Document(R/(name+'.docx'));pdf=pymupdf.open(R/(name+'.pdf'))
norm=lambda s:re.sub(r'\s+','',s.replace('\u200b',''))
changes=[];mapping=[]
for e in d.element.body.xpath('./w:sdt//w:p'):
 p=Paragraph(e,d);s=p.text
 if '\t' not in s:continue
 title,oldnum=s.rsplit('\t',1)
 if len(mapping)<8:
  hits=[i for i,pg in enumerate(pdf) if norm(pg.get_text()).startswith(norm(title))]
 elif title=='LAMPIRAN':
  hits=[i for i,pg in enumerate(pdf) if re.search(r'(?m)^LAMPIRAN\s*$',pg.get_text())]
 else:hits=[i for i,pg in enumerate(pdf) if i>=12 and norm(title) in norm(pg.get_text())]
 assert len(hits)==1,(title,hits)
 i=hits[0];num=str(i+1) if len(mapping)<8 else pdf[i].get_text().strip().splitlines()[-1].strip()
 assert num.isdigit(),(title,num)
 mapping.append([title,num])
 if num!=oldnum:
  old=s;new=title+'\t'+num
  if '\n' in s:old=old.split('\n')[-1];new=new.split('\n')[-1]
  changes.append([old,new])
assert len(mapping)==56,len(mapping)
(O/'toc-replacements.json').write_text(json.dumps(changes,ensure_ascii=False),encoding='utf-8')
(O/'toc-values.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8')
print('TOC',len(mapping),'CHANGES',len(changes))
print('CHAPTERS',[x for x in mapping if x[0].startswith('BAB ')])
