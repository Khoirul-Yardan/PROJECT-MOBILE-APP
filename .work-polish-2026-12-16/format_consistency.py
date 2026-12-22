import sys,pathlib,json,html
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from queue import put
R=pathlib.Path(__file__).parent;d=Document('.work-audit-2026-12-15/consistency-before.docx')
M=json.loads((R/'consistency-map.json').read_text(encoding='utf-8'))
def text(i):return M.get(str(i),d.paragraphs[i].text).replace('konsistensi fakta','konsistensi faktual')
def p(s,listing=False,source=False):
 style='font-family:Times New Roman;font-size:'+('11' if source else '12')+'pt;font-style:normal;font-weight:normal;line-height:150%;text-align:'+('center' if source else 'justify')+';margin:0 0 4pt '+('21.6pt' if listing else '0')+';text-indent:'+('-21.6pt' if listing else ('0' if source else '28.35pt'))
 return '<p style="'+style+'">'+html.escape(s)+'</p>'
n=777
for i in [357,365]:
 put(n,'find',text=text(i),exact=True);put(n+1,'keys',keys=['ArrowRight','Control+ArrowDown','Control+Shift+ArrowDown']);put(n+2,'delete_blank_selection');n+=3
for i in [366,368,370,380,385,386,390,394,398,408,409,410]:
 s=text(i);br=bool(d.paragraphs[i]._p.xpath('.//w:br[@w:type="page"]'))
 file=f'formatted-prose-{i}.html';(R/file).write_text('<html><body>'+p(s)+'</body></html>',encoding='utf-8')
 put(n,'find',text=s,exact=not br);n+=1
 if not br:put(n,'keys',keys=['ArrowLeft','Home','Control+Shift+ArrowDown']);n+=1
 put(n,'clipboard',file='../.work-polish-2026-12-16/'+file);n+=1
 if not br:
  put(n,'find',text=s,exact=True);put(n+1,'keys',keys=['ArrowRight','Control+ArrowDown','Control+Shift+ArrowDown']);put(n+2,'delete_blank_selection');n+=3
put(n,'find',text=text(415),exact=True);put(n+1,'keys',keys=['ArrowLeft','Home']+['Control+Shift+ArrowDown']*5);put(n+2,'copy_selection',name='conclusion-format-selection');n+=3
for name,indices in [('conclusions',range(415,420)),('recommendations',range(421,426))]:
 (R/(name+'-format.html')).write_text('<html><body>'+''.join(p(text(i),listing=True) for i in indices)+'</body></html>',encoding='utf-8')
print('NEXT',n)
