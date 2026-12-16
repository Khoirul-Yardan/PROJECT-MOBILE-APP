import requests, pathlib, json, sys, concurrent.futures, base64, re
from bs4 import BeautifulSoup
sys.stdout.reconfigure(encoding='utf-8')
root=pathlib.Path(__file__).parent
s=requests.Session()
def folder(fid):
 r=s.get('https://drive.google.com/drive/folders/'+fid,timeout=40); r.raise_for_status()
 (root/(fid+'.html')).write_text(r.text,encoding='utf-8')
 soup=BeautifulSoup(r.text,'html.parser'); found={}
 for e in soup.select('tr[data-id]'):
  k=e.get('data-id'); t=e.get_text(' ',strip=True)
  if k!='_gd' and t:
   log=e.get('jslog',''); match=re.search(r'o2HKfe:([^;]+)',log)
   decoded=base64.b64decode(match[1]+'===').decode('utf-8') if match else ''
   found[k]={'name':t,'folder':'application/vnd.google-apps.folder' in decoded}
 return found
index={}; queue=['1ixe66yaAqCGxh3TUnGXnXTcFlqQuiuiw']
while queue:
 fid=queue.pop(0)
 if fid in index: continue
 try:
  entries=folder(fid); index[fid]=entries
  for k,v in entries.items():
   if v['folder'] and k not in index and v['name'] not in ['APK','RECORD AUDIO','video']: queue.append(k)
 except Exception as e: index[fid]={'error':str(e)}
 print(fid,json.dumps(index[fid],ensure_ascii=False),flush=True)
(root/'folder-index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2),encoding='utf-8')
for fmt in []:
 r=s.get('https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/export',params={'format':fmt},timeout=90); r.raise_for_status(); (root/('naskah-online.'+fmt)).write_bytes(r.content)
 print(fmt,len(r.content),flush=True)
jobs=[]
for fid,entries in index.items():
 for key,val in entries.items():
  if isinstance(val,dict) and not val['folder'] and val['name'].lower().endswith(('.pdf','.docx')):
   jobs.append((key,val['name']))
def download(job):
 key,name=job
 try:
  r=requests.get('https://drive.google.com/uc',params={'export':'download','id':key},timeout=90); r.raise_for_status()
  (root/(key+pathlib.Path(name).suffix.lower())).write_bytes(r.content)
  return {'id':key,'name':name,'bytes':len(r.content),'type':r.headers.get('Content-Type')}
 except Exception as e: return {'id':key,'name':name,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 results=list(pool.map(download,jobs))
(root/'downloads.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(results,ensure_ascii=False),flush=True)
