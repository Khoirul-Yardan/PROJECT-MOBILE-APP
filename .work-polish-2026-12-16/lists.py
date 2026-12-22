import sys,pathlib,re,json,html
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
import pymupdf
R=pathlib.Path('.work-audit-2026-12-15');O=pathlib.Path(__file__).parent
name=sys.argv[1];d=Document(R/(name+'.docx'));pdf=pymupdf.open(R/(name+'.pdf'))
norm=lambda s:re.sub(r'\s+','',s.replace('\u200b',''))
caps={}
for p in list(d.paragraphs)+[p for t in d.tables for row in t.rows for c in row.cells for p in c.paragraphs]:
 s=p.text.strip();m=re.match(r'^((Gambar|Tabel) ([0-9AB]+)\.(\d+)) (.+)',s)
 if m and '\u2026' not in s and m[5][0].isupper():caps[m[1]]=(m[2],m[3],int(m[4]),m[5],s)
rows={k:[] for k in ['Gambar','Tabel']}
for key,(kind,ch,no,title,cap) in sorted(caps.items(),key=lambda z:(z[1][0],z[1][1],z[1][2])):
 hits=[(i,p) for i,p in enumerate(pdf) if i>=12 and norm(cap) in norm(p.get_text())]
 assert len(hits)==1,(cap,len(hits))
 i,p=hits[0];num=p.get_text().strip().splitlines()[-1].strip();assert num.isdigit(),(cap,num)
 rows[kind].append([key,title,num]);print(key,num)
assert len(rows['Gambar'])==13 and len(rows['Tabel'])==14,rows
for kind,data in rows.items():
 s='<html><body><table style="width:520px;border-collapse:collapse;border:0">'
 for row in [['','','Halaman']]+data:
  s+='<tr>'
  for i,v in enumerate(row):
   s+=f'<td style="width:{[90,370,60][i]}px;border:0;padding:2px 0;vertical-align:top"><p style="font-family:Times New Roman;font-size:12pt;font-style:normal;font-weight:normal;line-height:150%;margin:0;text-align:{"right" if i==2 else "left"}">'+html.escape(v)+'</p></td>'
  s+='</tr>'
 s+='</table></body></html>'
 (O/('list-'+kind.lower()+'.html')).write_text(s,encoding='utf-8')
(O/'list-values.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
