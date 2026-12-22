import docx,html,base64,io,re
from PIL import Image
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph
d=docx.Document('laporan.docx')
parts=[];i=j=-1
starts=[0,8,17,32,47,56,61,66,119,133,149,171,198,222,224,244,279,288,320,323]
def image(p):
 s=''
 for e in p._p.xpath('.//wp:inline'):
  im=Image.open(io.BytesIO(d.part.rels[e.xpath('.//*[local-name()="blip"]')[0].get(qn('r:embed'))].target_part.blob))
  b=io.BytesIO()
  im.convert('RGB').save(b,format='JPEG',quality=93,subsampling=0)
  w=min(442,int(int(e[0].get('cx'))/9525*.86))
  if i<17:w=107
  s+=f'<img src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}" width="{w}" height="{round(w*im.height/im.width)}">'
 return s
def par(p,cell=False):
 t=p.text.strip();img=image(p)
 if not t and not img:return ''
 tag='h'+p.style.name[-1] if p.style.name.startswith('Heading') else 'p'
 a={0:'left',1:'center',2:'right',3:'justify'}.get(p.alignment,'left')
 bold=any(r.bold for r in p.runs)
 size=next((r.font.size.pt for r in p.runs if r.font.size),12)
 pre,post,line,indent=0,4,1.22,0
 if cell:
  size=8 if j==17 else 9 if j>4 else 9.5
  line=1.05;post=1
 elif i<56:
  size=min(size,13) if i<17 else min(size,11)
  pre=min(16,(p.paragraph_format.space_before or 0)/12700);post=min(13,(p.paragraph_format.space_after or 0)/12700)
  if 17<=i<=46:
   size=9.5 if size<12 else 10
   pre=2;post=28 if i in [23,26,29,38,41,44] else 1
  if i==54:pre=55
  line=1.08
 elif 67<=i<149 and tag=='p':
  t=t.split('\t')[0];size=10;post=3;line=1.1
  if i<119 and re.match(r'^\d+\.\d+\.',t):return ''
  if i<119 and not bold:indent=12
 elif tag!='p':
  pre=7 if tag!='h1' else 0;post=9 if tag=='h1' else 5
  size=13 if tag=='h1' else 11
 elif img:post=1
 elif a=='center':size=10
 elif i>=289 and i<320:size=9.5;line=1.12
 elif a=='justify':size=11;indent=18 if not re.match(r'^\d+\.',t) else 0
 else:size=11
 t=html.escape(t).replace('\n','<br>').replace('\t','  ').replace('; hasilnya','. Hasilnya')
 if i==15:size=8
 style=f'font-family:"Times New Roman";font-size:{size}pt;font-weight:{700 if bold else 400};color:#000000'
 return f"""<{tag} style='margin-top:{pre}pt;margin-bottom:{post}pt;text-align:{a};text-indent:{indent}pt;line-height:{line};{style}'><span style='{style}'>{img}{t}</span></{tag}>"""
for el in d.element.body:
 if el.tag==qn('w:p'):
  i+=1
  if i in starts:parts.append('')
  parts[-1]+=par(Paragraph(el,d))
 if el.tag==qn('w:tbl'):
  j+=1;t=Table(el,d)
  widths=[int(c.width.cm/14*443) for c in t.columns]
  if j<5:
   parts[-1]+=''.join('<p style="text-align:center;margin:0pt;line-height:1.08"><span style="font-family:Times New Roman;font-size:9.5pt;font-weight:bold">'+r.cells[0].text+' · '+r.cells[1].text+'</span></p>' for r in t.rows)
   continue
  if j==8:
   for row in t.rows:
    cells=list({c.text:c for c in row.cells}.values())
    parts[-1]+='<p style="text-align:center;margin:0pt">'+''.join(image(c.paragraphs[0]) for c in cells)+'</p><p style="text-align:center;margin:4pt"><span style="font-family:Times New Roman;font-size:9pt;font-weight:bold">'+' ? '.join(c.text.strip() for c in cells)+'</span></p>'
   continue
  out='<table style="border-collapse:collapse;width:443px"><colgroup>'+''.join(f'<col width="{w}">' for w in widths)+'</colgroup>'
  for y,row in enumerate(t.rows):
   out+='<tr>'
   for x,c in enumerate(row.cells):
    bg=['#ffffff','#f4f6f8'][y%2] if y else '#dce5ed'
    out+=f'<td style="width:{widths[x]}px;padding:2pt;border:0.5pt solid #99aaba;background-color:{bg};vertical-align:middle">'+''.join(par(p,True) for p in c.paragraphs)+'</td>'
   out+='</tr>'
  parts[-1]+=out+'</table>'
for n,s in enumerate(parts):
 print(n,len(s),s.count('<img'),s.count('<table'))
 open('part%d.html'%n,'w',encoding='utf8').write(s)
