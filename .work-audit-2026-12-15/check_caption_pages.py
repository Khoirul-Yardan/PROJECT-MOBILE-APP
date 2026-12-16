import pathlib,sys,re
sys.stdout.reconfigure(encoding="utf-8");sys.path.insert(0,"docs/.work-speech/lib")
from docx import Document
import pymupdf
R=pathlib.Path(__file__).parent;name=sys.argv[1];d=Document(R/(name+".docx"));pdf=pymupdf.open(R/(name+".pdf"));norm=lambda s:re.sub(r"\s+","",s.replace("\u200b",""));texts=[norm(p.get_text()) for p in pdf];els=list(d.element.body);errors=[]
for idx,e in enumerate(els):
 if not e.tag.endswith("}tbl"):continue
 cap="".join(els[idx+1].xpath('.//*[local-name()="t"]/text()'))
 if not re.match(r"Tabel [\dAB]\.\d+ ",cap):continue
 pat=r"(?m)^"+r"\s+".join(re.escape(w) for w in cap.split());cp=[i+1 for i,p in enumerate(pdf) if i>13 and re.search(pat,p.get_text())];t=next(t for t in d.tables if t._element is e);pages=[]
 for row in t.rows:
  for cell in sorted(row.cells,key=lambda c:len(c.text),reverse=True):
   if len(cell.text)<5:continue
   hits=[i+1 for i,tx in enumerate(texts) if i>13 and norm(cell.text) in tx]
   if len(hits)==1:pages+=hits;break
 good=len(cp)==1 and set(pages)==set(cp);print("OK" if good else "FAIL",cap,sorted(set(pages)),cp)
 if not good:errors.append(cap)
assert not errors,errors
