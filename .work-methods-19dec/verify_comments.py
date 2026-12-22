import pathlib,json,zipfile,hashlib
from lxml import etree
R=pathlib.Path('.work-audit-2026-12-15')
NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
def read(name):
 z=zipfile.ZipFile(R/(name+'.docx'))
 doc=etree.fromstring(z.read('word/document.xml'))
 comments=etree.fromstring(z.read('word/comments.xml'))
 texts=[''.join(c.xpath('.//w:t/text()',namespaces=NS)) for c in comments]
 anchors=[]
 for e in doc.xpath('//w:commentRangeStart',namespaces=NS):
  p=e
  while p is not None and p.tag!='{'+NS['w']+'}p':p=p.getparent()
  anchors.append(''.join(p.xpath('.//w:t/text()',namespaces=NS)))
 media=sorted(hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/'))
 return doc.xpath('//w:body//w:t/text()',namespaces=NS),texts,sorted(anchors),media
before=read('comments-before');after=read('comments-clear')
changes=json.loads(pathlib.Path('.work-methods-19dec/clear-comments.json').read_text(encoding='utf-8'))
assert before[0]==after[0], 'Body changed'
assert before[2]==after[2], 'Comment anchors changed'
assert before[3]==after[3], 'Images changed'
assert len(after[1])==len(after[2])==11
assert set(after[1])=={c['new'] for c in changes}, 'Comment text mismatch'
print('PASS: 11 comments updated; all anchors retained; manuscript text and images unchanged.')
