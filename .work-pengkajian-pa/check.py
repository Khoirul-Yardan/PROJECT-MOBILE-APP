from pathlib import Path
import sys,zipfile,json,xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'docs/.work-speech/lib'))
import pymupdf
from PIL import Image,ImageDraw
out=ROOT/'Dokumentasi/Pengkajian-PA'
f=out/'Dialog-Pengkajian-SDKI-dan-Uji-STT-PA.docx'
with zipfile.ZipFile(f) as z:
    assert z.testzip() is None
    for n in z.namelist():
        if n.endswith('.xml'):E.fromstring(z.read(n))
    print('DOCX ZIP/XML valid; images:',len([n for n in z.namelist() if n.startswith('word/media/')]))
pdf=f.with_suffix('.pdf')
if pdf.exists():
    doc=pymupdf.open(pdf);print('PDF pages:',len(doc))
    thumbs=[]
    for i,pg in enumerate(doc):
        txt=pg.get_text();print(i+1,len(txt),txt.splitlines()[1:3])
        pix=pg.get_pixmap(matrix=pymupdf.Matrix(.5,.5));im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
        canvas=Image.new('RGB',(320,460),'#cbd5db');canvas.paste(im,((320-im.width)//2,20));ImageDraw.Draw(canvas).text((8,3),str(i+1),fill='black');thumbs.append(canvas)
    for k in range(0,len(thumbs),12):
        sheet=Image.new('RGB',(1280,460*3),'white')
        for j,im in enumerate(thumbs[k:k+12]):sheet.paste(im,((j%4)*320,(j//4)*460))
        sheet.save(ROOT/f'.work-pengkajian-pa/contact-{k//12+1}.jpg')
    (ROOT/'.work-pengkajian-pa/pdf-text.txt').write_text('\n\n'.join(pg.get_text() for pg in doc),encoding='utf8')
