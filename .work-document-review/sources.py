import sys,pathlib,json,urllib.request,re,concurrent.futures
sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,'docs/.work-speech/lib')
root=pathlib.Path(__file__).parent
index=json.loads((root/'folder-index.json').read_text(encoding='utf-8'))
def fetch(item):
 name,url=item
 if (root/name).exists():return name,'cached'
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'AcademicBibliographyAudit/1.0'})
  data=urllib.request.urlopen(req,timeout=35).read();(root/name).write_bytes(data)
  return name,len(data)
 except Exception as e:return name,str(e)
items=[]
items += [('reference-16.html','https://satusehat.kemkes.go.id/platform/docs/id/interoperability/klaim-bpjs/'),('reference-17.html','https://www.assemblyai.com/docs/pre-recorded-audio/label-speakers'),('reference-22.txt','https://raw.githubusercontent.com/mastra-ai/mastra/main/docs/src/content/en/docs/agents/overview.mdx'),('reference-27.html','https://ai.google.dev/gemini-api/docs/models')]
for fid,label in index['core'].items():items.append(('support-'+fid+'.pdf','https://drive.google.com/uc?export=download&id='+fid))
dois=re.findall(r'doi: (10\.[^\s]+)',(root/'original.txt').read_text(encoding='utf-8'))
for i,doi in enumerate(dois):items.append(('doi-'+str(i)+'.json','https://api.crossref.org/works/'+doi.rstrip('.')))
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
 for result in pool.map(fetch,items):print(result)
for file in root.glob('doi-*.json'):
 try:
  m=json.loads(file.read_text(encoding='utf-8'))['message'];print(m.get('DOI'),m.get('title'),m.get('published'),[(a.get('given'),a.get('family')) for a in m.get('author',[])][:4])
 except Exception as e:print(file.name,str(e))
try:
 import fitz
 for file in root.glob('support-*.pdf'):
  d=fitz.open(file);txt='\n'.join(p.get_text() for p in d);file.with_suffix('.txt').write_text(txt,encoding='utf-8');print(file.name,len(d),len(txt))
except ImportError:print('No PDF reader')
