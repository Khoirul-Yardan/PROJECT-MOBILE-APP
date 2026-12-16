import pathlib,sys,re,json
sys.path.insert(0,"docs/.work-speech/lib")
from docx import Document
import pymupdf
R=pathlib.Path(__file__).parent;name=sys.argv[1];d=Document(R/(name+".docx"));pdf=pymupdf.open(R/(name+".pdf"))
old={};caps={}
paragraphs=list(d.paragraphs)+[p for t in d.tables for row in t.rows for c in row.cells for p in c.paragraphs]
for p in paragraphs:
 t=p.text.strip();m=re.match(r"^((?:Gambar|Tabel) (?:\d+|[AB])\.\d+)\s+(.+)",t)
 if not m:continue
 if "\u2026" in t or re.search(r"\.{2,}",t):old[m[1]]=t
 elif not re.match(r"(?:menunjukkan|membandingkan|memuat|merangkum|memetakan|menghubungkan)",m[2]):caps[m[1]]=t
changes=[]
for key,prev in old.items():
 cap=caps[key];pat=r"(?m)^"+r"\s+".join(re.escape(w) for w in cap.split())
 hits=[(i,pg) for i,pg in enumerate(pdf) if i>13 and re.search(pat,pg.get_text().replace("\u200b",""))]
 assert len(hits)==1,(key,len(hits));i,pg=hits[0];footer=pg.get_text().strip().splitlines()[-1].strip();assert footer.isdigit(),(key,footer)
 changes.append([prev,cap+"  \u2026  "+footer]);print(key,footer)
(R/"layout-list-replacements.json").write_text(json.dumps(changes,ensure_ascii=False),encoding="utf-8")
print("UPDATED",len(changes))
