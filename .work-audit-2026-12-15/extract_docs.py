import pathlib,sys,json,fitz,re,collections
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
sys.stdout.reconfigure(encoding='utf-8');root=pathlib.Path(__file__).parent
out=[]
for p in root.iterdir():
 if p.suffix not in ['.pdf','.docx']:continue
 try:
  if p.suffix=='.pdf':
   d=fitz.open(p);txt='\n'.join(f'\nPAGE {i+1}\n'+pg.get_text() for i,pg in enumerate(d));meta={'pages':len(d)}
  else:
   d=Document(p);txt='\n'.join(f'P{i}: '+p.text for i,p in enumerate(d.paragraphs))+'\n'+'\n'.join(f'T{j}: '+' | '.join(c.text for row in t.rows for c in row.cells) for j,t in enumerate(d.tables));meta={'paragraphs':len(d.paragraphs),'tables':len(d.tables),'sections':[{'size_cm':[s.page_width.cm,s.page_height.cm],'margins_cm':[s.top_margin.cm,s.bottom_margin.cm,s.left_margin.cm,s.right_margin.cm]} for s in d.sections]}
  (root/(p.name+'.txt')).write_text(txt,encoding='utf-8');out.append({'file':p.name,'chars':len(txt),'intro':txt[:230],**meta})
 except Exception as e:out.append({'file':p.name,'error':str(e)})
(root/'extracted.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False))
