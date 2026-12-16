import sys,pathlib,re,json,hashlib
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
import pymupdf
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).parent
name=sys.argv[1] if len(sys.argv)>1 else 'live-final'
d=Document(R/(name+'.docx'))
def alltext(doc):
 text=[]
 for el in doc.element.body:
  if el.tag.endswith('}p') or el.tag.endswith('}tbl'):text.append(''.join(el.xpath('.//*[local-name()="t"]/text()')))
 return '\n'.join(text)
t=alltext(d)
refidx=t.rfind('\nDAFTAR PUSTAKA')
assert refidx!=-1
body=t[:refidx];refs=re.findall(r'^\[(\d+)\] (.+)$',t[refidx:],re.M)
cited=set(map(int,re.findall(r'\[(\d+)\]',body)))
result={'paragraphs':len(d.paragraphs),'tables':len(d.tables),'images':len(d.inline_shapes),'references':len(refs),'reference_numbers':[int(n) for n,_ in refs],'uncited':sorted(set(range(1,34))-cited),'undefined':sorted(cited-set(range(1,34))),'unresolved_tokens':re.findall(r'NAWALA_REF_\d+|BAR_NAWALA_\d+|NAWALA_UJI_FORMAT_1512',t),'legacy_result_occurrences':{s:t.count(s) for s in ['18,1%','13,8%','19 dari 20','98 kata','2 kata dirusak']},'all_images_real':all(len(d.part.related_parts[s._inline.xpath('.//a:blip')[0].get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')].blob)>100 for s in d.inline_shapes)}
if (R/(name+'.pdf')).exists():
 pdf=pymupdf.open(R/(name+'.pdf'));result['pages']=len(pdf)
 result['chapters']=[{'page':i+1,'start':p.get_text()[:140]} for i,p in enumerate(pdf) if i>13 and re.search(r'BAB [1-5]',p.get_text()[:100])]
 result['charts']=[{'page':i+1,'full_human_values':('12,43%' in p.get_text() and '11,76%' in p.get_text())} for i,p in enumerate(pdf) if 'Manusia —' in p.get_text()]
(R/'live-final-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
