import requests,sys,io
sys.path.insert(0,str(root.parent/'docs/.work-speech/lib'))
import fitz
from docx import Document
url='https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/export?format='
for fmt in ['docx','pdf']:
    r=requests.get(url+fmt,timeout=90)
    r.raise_for_status()
    (root/f'google-current.{fmt}').write_bytes(r.content)
pdf=fitz.open(root/'google-current.pdf')
for i,page in enumerate(pdf):
    t=page.get_text()
    if any(f'Gambar 3.{n} {title}' in t.replace('\n',' ') for n,(_,title,_) in enumerate(FIGURES,5)):
        print('FIGURE PAGE',i+1,'FOOTER',t.strip().splitlines()[-1],flush=True)
        page.get_pixmap(matrix=fitz.Matrix(0.9,0.9)).save(root/f'preview-page-{i+1}.png')
d=Document(root/'google-current.docx')
print('IMAGES',len(d.inline_shapes),'MARKERS',sum('NAWALA_GAMBAR_' in p.text for p in d.paragraphs),flush=True)
print('NEW CAPTIONS',sum(p.text.startswith('Gambar 3.') and any(title in p.text for _,title,_ in FIGURES) for p in d.paragraphs),flush=True)
