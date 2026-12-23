import glob,pymupdf as p,zipfile,re,xml.etree.ElementTree as ET,collections,pathlib
for i,f in enumerate(sorted(glob.glob('.work/new/*.pdf'))):
 d=p.open(f)
 s=' '.join(a.get_text() for a in d)
 doc=pathlib.Path(f).with_suffix('.docx')
 x=ET.fromstring(zipfile.ZipFile(doc).read('word/document.xml'))
 t=' '.join(a.text or '' for a in x.findall('.//{*}t'))
 words=lambda a:collections.Counter(re.findall(r'\w+',a))
 print(f,len(d),s[-270:],words(t)-words(s))
 d[0].get_pixmap(matrix=p.Matrix(.77,.77)).save('.work/'+str(i)+'.png')
