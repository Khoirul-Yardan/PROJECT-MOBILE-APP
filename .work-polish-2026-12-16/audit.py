import sys,pathlib,re,json
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
import pymupdf
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path('.work-audit-2026-12-15'); name=sys.argv[1]
d=Document(R/(name+'.docx'))
lines=[]
for i,p in enumerate(d.paragraphs):
 br=len(p._p.xpath('.//w:br[@w:type="page"]'))
 section=bool(p._p.xpath('./w:pPr/w:sectPr'))
 lines.append(f'{i} [{p.style.name}] br={br} sec={section} before={p.paragraph_format.page_break_before} keep={p.paragraph_format.keep_with_next} '+p.text.replace('\n','\\n'))
(R/(name+'-paras.txt')).write_text('\n'.join(lines),encoding='utf-8')
print('PARAGRAPHS',len(d.paragraphs),'TABLES',len(d.tables),'IMAGES',len(d.inline_shapes))
pdf=pymupdf.open(R/(name+'.pdf')) if (R/(name+'.pdf')).exists() else []
for i,p in enumerate(pdf):
 t=p.get_text();ls=t.splitlines()
 print('PAGE',i+1,'WORDS',len(t.split()),'START',' | '.join(ls[:2]),'END',' | '.join(ls[-2:]))
