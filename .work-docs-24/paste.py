import sys,base64,html,re
from pathlib import Path
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table
d=Path('.work-docs-24')
a=Document(d/'sempro_PA_A4.docx')
def pt(v,default=0):return v.pt if v else default
def par(p,i=-1):
 f=p.paragraph_format
 align={1:'center',2:'right',3:'justify'}.get(p.alignment,'left')
 style=f'text-align:{align};margin:{pt(f.space_before)}pt 0pt {pt(f.space_after)}pt {pt(f.left_indent)}pt;text-indent:{pt(f.first_line_indent)}pt;line-height:115%;'
 if i in (2,3,5,10):style=style.replace('margin:'+str(pt(f.space_before))+'pt','margin:'+str(round(pt(f.space_before)*0.7))+'pt')
 if f.page_break_before:style+='page-break-before:always;break-before:page;'
 if f.keep_with_next:style+='page-break-after:avoid;'
 body=''
 for r in p.runs:
  img=r._r.find('.//'+qn('a:blip'))
  if img is not None:
   ref=a.part.related_parts[img.get(qn('r:embed'))]
   size=r._r.find('.//'+qn('wp:extent'))
   x,y=[round(int(size.get(n))/9525) for n in ('cx','cy')]
   tag=f'<img width="{x}" height="{y}" src="data:{ref.content_type};base64,{base64.b64encode(ref.blob).decode()}">'
   if i==0:body=tag+'&nbsp;'*46+body
   else:body+=tag
  if not r.text:continue
  face=r.font.name or 'Times New Roman'
  size=pt(r.font.size,12)
  val=html.escape(r.text).replace('\n','<br>').replace('\t','&nbsp;'*8)
  if r.bold:val='<b>'+val+'</b>'
  if r.font.subscript:val='<sub>'+val+'</sub>'
  body+=f'<span style="font-family:{face};font-size:{size}pt;color:#000000">{val}</span>'
 return f'<p style="{style}">{body}</p>'
out=''
for i,e in enumerate(a._element.body):
 if e.tag==qn('w:p'):out+=par(Paragraph(e,a),i)
 if e.tag==qn('w:tbl'):
  tab=Table(e,a)
  pics=bool(list(e.iter(qn('a:blip'))))
  out+='<table style="border-collapse:collapse;width:590px">'
  for j,row in enumerate(tab.rows):
   out+='<tr>'
   for c in row.cells:
    border='0px solid white' if pics else '1px solid #777777'
    bg='#e3e3e3' if not j and not pics else 'white'
    out+=f'<td style="width:{pt(c.width)}pt;vertical-align:top;padding:3pt;background-color:{bg};border:{border}">'+''.join(par(p) for p in c.paragraphs)+'</td>'
   out+='</tr>'
  out+='</table>'
out=out.encode('ascii','xmlcharrefreplace').decode('ascii')
head='Version:0.9\r\nStartHTML:%010d\r\nEndHTML:%010d\r\nStartFragment:%010d\r\nEndFragment:%010d\r\n'
prefix='<html><head><meta charset="utf-8"></head><body><!--StartFragment-->'
suffix='<!--EndFragment--></body></html>'
n=len(head%(0,0,0,0));x=n+len(prefix);y=x+len(out.encode())
(d/'paste.txt').write_bytes(((head%(n,y+len(suffix),x,y))+prefix+out+suffix).encode())
print(len(out),out.count('<img'),out.count('<table'))
