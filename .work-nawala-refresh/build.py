import sys,pathlib
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from docx.shared import Inches,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from content import INTRO,FIGURES
root=pathlib.Path(__file__).parent
d=Document(root/'original.docx')
p=next(p for p in d.paragraphs if p.text.startswith('Gambar 3.5 sampai Gambar 3.11 mempertahankan'))
p.text=INTRO
table=d.tables[5]
anchor=table._element
for n,(file,title,description) in enumerate(FIGURES,5):
    for kind,text in [('image',file),('caption',f'Gambar 3.{n} {title}'),('body',description)]:
        element=OxmlElement('w:p');anchor.addprevious(element);new=Paragraph(element,p._parent)
        new.paragraph_format.space_after=Pt(6)
        if kind=='image':
            new.alignment=WD_ALIGN_PARAGRAPH.CENTER
            new.paragraph_format.keep_with_next=True
            new.add_run().add_picture(str(root/text),width=Inches(2.9 if n in [6,7,8] else 5.5))
        else:
            run=new.add_run(text);run.font.name='Times New Roman';run.font.size=Pt(11 if kind=='caption' else 12)
            if kind=='caption':new.alignment=WD_ALIGN_PARAGRAPH.CENTER;new.paragraph_format.keep_with_next=True
            else:new.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
anchor.getparent().remove(anchor)
# Keep the figure list consistent; pagination must be refreshed after opening.
for p in d.paragraphs:
    if p.text.startswith('Gambar 3.') and '...' in p.text:
        import re
        m=re.match(r'Gambar 3\.(\d+)\b',p.text)
        if m and 5<=int(m[1])<=11:p.text=f'Gambar 3.{m[1]} {FIGURES[int(m[1])-5][1]}'
out=root/'NAWALA-Pembaruan-Tampilan-2026-12-13.docx'
d.save(out)
print(out, len(d.inline_shapes), 'gambar')
