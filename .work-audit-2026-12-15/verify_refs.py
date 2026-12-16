import requests,pathlib,json,re,concurrent.futures,sys
from bs4 import BeautifulSoup
sys.stdout.reconfigure(encoding='utf-8');root=pathlib.Path(__file__).parent
text=pathlib.Path('Revisi-PA-2026-12-12/Daftar-pustaka-tetap.txt').read_text(encoding='utf-8')
dois=re.findall(r'doi:\s*(10\.\S+?)\.(?:\s|$)',text)
dois+=['10.1561/1500000019','10.2307/3001968','10.1214/aos/1176344552','10.1037/h0026256']
urls=['https://arxiv.org/abs/'+x for x in ['2511.16544v3','2409.17054v2','2512.17562v1','2306.05685v4','2312.10997v5']]
urls+=['https://proceedings.mlr.press/v202/radford23a.html','https://pmc.ncbi.nlm.nih.gov/articles/PMC10148344/','https://www.assemblyai.com/docs/pre-recorded-audio/label-speakers','https://ai.google.dev/gemini-api/docs/models','https://satusehat.kemkes.go.id/platform/docs/id/interoperability/klaim-bpjs/','https://raw.githubusercontent.com/mastra-ai/mastra/main/docs/src/content/en/docs/agents/overview.mdx','https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf','https://jdih.kemkes.go.id/storage/documents/pdfs/2022permenkes024.pdf']
jobs=[('doi',x,'https://api.crossref.org/works/'+x) for x in dois]+[('url',str(i),u) for i,u in enumerate(urls)]
def run(job):
 kind,key,url=job;name=kind+'-'+key.replace('/','_')
 try:
  r=requests.get(url,timeout=35);r.raise_for_status()
  if kind=='doi':
   data=r.json()['message'];(root/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
   return dict(kind=kind,key=key,url=url,title=data.get('title'),author=data.get('author'),published=data.get('published'),container=data.get('container-title'),volume=data.get('volume'),issue=data.get('issue'),page=data.get('page'),status='retrieved')
  ext='.pdf' if r.content[:4]==b'%PDF' else '.html';(root/(name+ext)).write_bytes(r.content)
  plain=BeautifulSoup(r.text,'html.parser').get_text(' ',strip=True) if ext!='.pdf' else 'PDF saved'
  (root/(name+'.txt')).write_text(plain,encoding='utf-8')
  return dict(kind=kind,key=key,url=url,status='retrieved',bytes=len(r.content),intro=plain[:150])
 except Exception as e:return dict(kind=kind,key=key,url=url,status='error',error=str(e))
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:out=list(pool.map(run,jobs))
(root/'reference-checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8'); print(json.dumps(out,ensure_ascii=False))
