import pathlib,json,re,requests,concurrent.futures,sys
sys.stdout.reconfigure(encoding='utf-8')
root=pathlib.Path(__file__).parent
index=json.loads((root/'folder-index.json').read_text(encoding='utf-8'))
jobs=[]
for entries in index.values():
 for key,val in entries.items():
  if not isinstance(val,dict): continue
  m=re.search(r'\.(pdf|docx)\b',val['name'],re.I)
  if not val['folder'] and m: jobs.append((key,val['name'],'.'+m[1].lower()))
def run(job):
 key,name,ext=job
 try:
  r=requests.get('https://drive.google.com/uc',params={'export':'download','id':key},timeout=90);r.raise_for_status()
  p=root/(key+ext);p.write_bytes(r.content)
  return dict(id=key,name=name,file=p.name,bytes=len(r.content),type=r.headers.get('Content-Type'))
 except Exception as e:return dict(id=key,name=name,error=str(e))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 results=list(pool.map(run,jobs))
(root/'downloads.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(results,ensure_ascii=False))
