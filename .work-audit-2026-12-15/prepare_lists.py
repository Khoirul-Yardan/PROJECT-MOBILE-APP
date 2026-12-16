import sys,pathlib,json,re,html
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
import pymupdf
R=pathlib.Path(__file__).parent
d=Document(R/'live-ready.docx');pdf=pymupdf.open(R/'live-layout-ready.pdf')
captions={};oldlists={}
for p in d.paragraphs:
 t=p.text.strip();m=re.match(r'^((?:Gambar|Tabel) (?:\d+|[AB])\.\d+)\s+(.+)',t)
 if not m:continue
 if re.search(r'\.{2,}|…',t):oldlists[m[1]]=t
 elif not re.match(r'^(?:menunjukkan|membandingkan|memuat|merangkum)',m[2]):captions[m[1]]=t
changes=[];log=[]
for key,old in oldlists.items():
 cap=captions[key]
 pattern=r'(?m)^'+r'\s+'.join(re.escape(w) for w in cap.split())
 pages=[i+1 for i,p in enumerate(pdf) if i>13 and re.search(pattern,p.get_text().replace('\u200b',''))]
 if not pages:raise ValueError((key,cap))
 num=pages[-1];new=cap+'  …  '+str(num)
 changes.append([old,new]);log.append((key,num))
cap=captions['Tabel B.2'];pat=r'(?m)^'+r'\s+'.join(re.escape(w) for w in cap.split())
num=next(i+1 for i,p in enumerate(pdf) if i>13 and re.search(pat,p.get_text().replace('\u200b','')))
last=next(new for old,new in changes if new.startswith('Tabel B.1'))
newb=cap+'  …  '+str(num)
content='<html><body>'+''.join('<p style="font-family:Times New Roman;font-size:12pt;line-height:150%;margin:0">'+html.escape(s)+'</p>' for s in [last,newb])+'</body></html>'
(R/'list-replacements.json').write_text(json.dumps(changes,ensure_ascii=False),encoding='utf-8')
(R/'list-b2.html').write_text(content,encoding='utf-8')
(R/'list-last.txt').write_text(last,encoding='utf-8')
print('captions',len(captions),'updates',len(changes),'pages',log,'B2',num)
