import pymupdf as fitz
from pathlib import Path
import sys
d=Path('.work-kp26')
doc=fitz.open(d/'Proposal-NAWALA.pdf')
for i,p in enumerate(doc):
 t=p.get_text().splitlines()
 if not sys.argv[1:]:print(i+1,len(t),t[0][:35] if t else '-',t[-2][:37] if len(t)>1 else '-',len(p.get_images()))
 elif str(i+1) in sys.argv[1:]:p.get_pixmap(matrix=fitz.Matrix(.77,.77)).save(f'.work-landing-review/doc{i+1}.png')
