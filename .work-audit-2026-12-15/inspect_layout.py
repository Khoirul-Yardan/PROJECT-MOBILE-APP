import sys,re,pathlib,collections,json
sys.stdout.reconfigure(encoding="utf-8");sys.path.insert(0,"docs/.work-speech/lib")
from docx import Document
import pymupdf
R=pathlib.Path(__file__).parent;name=sys.argv[1];d=Document(R/(name+".docx"));pdf=pymupdf.open(R/(name+".pdf"))
norm=lambda s:re.sub(r"\s+","",s.replace("\u200b",""))
texts=[norm(p.get_text()) for p in pdf];meta=[];last=""
for e in d.element.body:
 if e.tag.endswith("}tbl"):
  t=next(t for t in d.tables if t._element is e);meta.append({"cells":[[c.text for c in row.cells] for row in t.rows],"element":e})
for i,m in enumerate(meta):
 pages=[]
 for row in m["cells"]:
  candidates=sorted(row,key=len,reverse=True)
  for c in candidates:
   if len(c)<5:continue
   hits=[k+1 for k,tx in enumerate(texts) if k>14 and norm(c) in tx]
   if len(hits)==1:pages+=hits;break
 label=" / ".join(m["cells"][0])
 print(i,sorted(set(pages)),label[:90])
print("PAGES",len(pdf))
for i,tx in enumerate(texts):
 if re.match(r"BAB[1-5]",tx):print("CHAPTER",i+1,tx[:65])
print("UNICODE_BARS",sum(p.text.count("\u25b0") for p in d.paragraphs)+sum(c.text.count("\u25b0") for t in d.tables for row in t.rows for c in row.cells))
