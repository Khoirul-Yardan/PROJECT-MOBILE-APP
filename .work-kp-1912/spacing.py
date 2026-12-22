from pathlib import Path
import re
paths=[*[f'part{i}' for i in range(15)],'design0','design1','design2',*[f'part{i}' for i in range(15,20)]]
s=''
for i,x in enumerate(paths):
 v=Path(x+'.html').read_text(encoding='utf8')
 if i==7:v=v.replace('font-size:10pt','font-size:9pt').replace('margin-bottom:3pt','margin-bottom:1pt')
 if i in [0,1,2,3,4,5,6,7,8,9,10,12,13,14,15,16,17,18,19,20,21]:
  pos=v.rfind('<p ')
  if pos>0:
   v=v[:pos]+v[pos:].replace('text-align:', 'margin-bottom:480pt;text-align:',1)
 s+=v
Path('whole.html').write_text(s.encode('ascii','xmlcharrefreplace').decode(),encoding='ascii')
f=Path('restore.ps1');v=f.read_text(encoding='utf-8-sig')
v=v[:v.index("if(!$txt.Contains('Maulana Chandra')")]+"""if($txt.Contains('Maulana Chandra') -and $txt.Contains('LAMPIRAN B')){"""+v[v.index("\n Send-KeysSafe '^a'\n Paste-File 'whole'"):]
v=v.replace('Start-Sleep -Seconds 14','Start-Sleep -Seconds 55')
f.write_text(v,encoding='utf-8-sig')
