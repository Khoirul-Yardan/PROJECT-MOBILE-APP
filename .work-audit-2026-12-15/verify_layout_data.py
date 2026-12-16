import pathlib,sys,json,hashlib,zipfile
sys.stdout.reconfigure(encoding="utf-8");sys.path.insert(0,"docs/.work-speech/lib")
from docx import Document
R=pathlib.Path(__file__).parent;d=Document(R/(sys.argv[1]+".docx"));old=Document(R/"before-layout-16des.docx")
def rows(t):return [[c.text for c in r.cells] for r in t.rows]
current=[rows(t) for t in d.tables];original=[rows(t) for i,t in enumerate(old.tables) if i not in [13,14]]
print("UNCHANGED_DATA_TABLES",sum(t in current for t in original),"/",len(original))
assert all(t in current for t in original)
with zipfile.ZipFile(R/(sys.argv[1]+".docx")) as z:
 hashes={hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith("word/media/")}
 for name in ["grafik-praproses-16des.png","grafik-sumber-16des.png"]:
  present=hashlib.sha256((R/name).read_bytes()).hexdigest() in hashes;print(name,present);assert present
