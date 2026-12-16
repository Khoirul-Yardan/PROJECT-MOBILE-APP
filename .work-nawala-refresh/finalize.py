import pathlib,sys,shutil,json,hashlib,zipfile,re
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
import fitz
root=pathlib.Path(__file__).parent
out=root.parent/'Revisi-PA-2026-12-13'
out.mkdir(exist_ok=True)
old=Document(root/'original.docx');new=Document(root/'google-current.docx')
cut=lambda d:next(i for i,p in enumerate(d.paragraphs) if p.text=='Struktur Dokumentasi dan Aturan Pemrosesan')
assert [p.text for p in old.paragraphs[cut(old):]]==[p.text for p in new.paragraphs[cut(new):]]
assert not any('NAWALA_GAMBAR_' in p.text or ' .... 00' in p.text for p in new.paragraphs)
def media(path):
    with zipfile.ZipFile(path) as z:
        return {hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if n.startswith('word/media/')}
a=media(root/'original.docx');b=media(root/'google-current.docx')
assert len(a-b)==7 and len(b-a)==7
pdf=fitz.open(root/'google-current.pdf')
from content import FIGURES
for n,(_,title,_) in enumerate(FIGURES,5):
    assert f'Gambar 3.{n} {title}' in re.sub(r'\s+',' ',pdf[n+34].get_text())
    assert any(p.text==f'Gambar 3.{n} {title} .... {n+35}' for p in new.paragraphs)
for fmt in ['docx','pdf']:
    shutil.copy2(root/f'google-current.{fmt}',out/f'NAWALA-Pembaruan-Tampilan.{fmt}')
(out/'Gambar').mkdir(exist_ok=True)
for n,(file,_,_) in enumerate(FIGURES,5):shutil.copy2(root/file,out/'Gambar'/f'Gambar-3-{n}-{file}')
manifest={'google_doc':'https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit','tanggal':'2026-12-13','gambar_diganti':7,'media_lama_dipertahankan':len(a&b),'isi_setelah_bagian_tampilan_tetap':True,'penanda_sementara':0,'halaman_pdf':len(pdf),'halaman_gambar_baru':list(range(40,47))}
(out/'Pemeriksaan.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(manifest))
