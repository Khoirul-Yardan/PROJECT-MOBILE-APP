from pathlib import Path
import re,sys
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from docx.shared import Pt,Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH as A,WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
d=Path('.work-kp26')
doc=Document(d/'0.docx')
P,T=doc.paragraphs,doc.tables
def tag(el,name,**attrs):
 child=OxmlElement('w:'+name)
 for k,v in attrs.items():child.set(qn('w:'+k),str(v))
 el.append(child)
 return child
def rm(elem):elem.getparent().remove(elem)
def font(r,sz=12,b=False):
 r.font.name='Times New Roman';r.font.size=Pt(sz);r.bold=b
 return r
def fmt(p,align=A.JUSTIFY,pre=0,post=5,indent=.635,keep=False,line=1.15):
 p.alignment=align;f=p.paragraph_format
 f.left_indent=Cm(0);f.right_indent=Cm(0);f.first_line_indent=Cm(indent)
 f.space_before=Pt(pre);f.space_after=Pt(post);f.line_spacing=line
 f.keep_with_next=keep;f.keep_together=False;f.widow_control=True
 return p
def cap(p,s):
 p.clear();fmt(p,A.CENTER,5,12,0,line=1)
 font(p.add_run(s),11,True);p.paragraph_format.keep_together=True
def picture(p,n,w):
 p.clear();fmt(p,A.CENTER,10,0,0,True,1)
 im=p.add_run().add_picture(str(d/f'{n}.png'),width=Cm(w))
 im._inline.docPr.set('descr',titles[n])
def addprev(i,text,page=False):
 p=fmt(P[i].insert_paragraph_before(),keep=True);font(p.add_run(text));p.paragraph_format.page_break_before=page
 return p
titles={4:'Relasi akun perawat, sesi percakapan, dan hasil pengkajian',5:'Halaman masuk',6:'Beranda perawat',7:'Pilihan alat perawat',8:'Daftar dokumentasi',9:'Contoh laporan pengkajian',10:'Halaman informasi NAWALA',11:'Dasbor administrasi NAWALA'}
def label(n):return f'Gambar 3.{n} '+titles[n]
for i in [15,16,63,115,117,128,141,152,173,179,208,209]:rm(P[i]._p)
for i,p in enumerate(P):
 if i<17 or p._p.getparent() is None:continue
 s=p.text.strip()
 if i in [17,64,118,180]:
  fmt(p,A.CENTER,0,16,0,True);p.paragraph_format.page_break_before=True
  tag(p._p.get_or_add_pPr(),'outlineLvl',val='0')
 elif re.match(r'^[123]\.\d+ ',s) or re.match(r'^[23]\.\d+\.\d+ ',s) or i==32:
  fmt(p,A.LEFT,10,6,0,True)
  tag(p._p.get_or_add_pPr(),'outlineLvl',val='2' if s.count('.')>1 or i==32 else '1')
 elif i in [134,137,145,149]:
  fmt(p,A.CENTER,12,0,0,True,1);continue
 elif i in [135,138,146,150]:
  cap(p,s);continue
 elif i in [116,129,142,160,174]:continue
 elif i>=181:
  fmt(p,A.LEFT,0,6,-.85);p.paragraph_format.left_indent=Cm(.85);p.paragraph_format.keep_together=True
 elif re.match(r'^\d+\. ',s):
  fmt(p,A.JUSTIFY,0,4,-.64);p.paragraph_format.left_indent=Cm(.64)
 elif i in [56,58,60]:
  fmt(p,A.LEFT,5,2,0,True)
 else:fmt(p,keep=i in [26,41,48,55,67,90,93,96,99,101,104,133,136,144,148,154,157])
 for r in p.runs:
  r.font.name='Times New Roman';r.font.size=Pt(12)
for idx,i in enumerate([91,94,97,100,102,105],1):
 p=P[i];expr=''.join(p._p.xpath('.//w:t/text()')).split(r'\t')[0]
 p.clear();fmt(p,A.LEFT,10,10,0,True,1)
 f=p.paragraph_format;f.left_indent=Cm(1);f.tab_stops.clear_all()
 f.tab_stops.add_tab_stop(Cm(15.85),WD_TAB_ALIGNMENT.RIGHT)
 for k in re.split(r'(makro,m|i,LLM|i,[123m]|mesin|keluaran diterima|masukan dikirim|membaik|(?<=WER)m)',expr):
  r=font(p.add_run(k))
  if re.fullmatch(r'makro,m|i,LLM|i,[123m]|mesin|keluaran diterima|masukan dikirim|membaik|m',k):r.font.subscript=True
 font(p.add_run(f'\t(2.{idx})'),12,True)
 pre=P[i-1];pre.text=pre.text.rstrip('. ')+f' (Persamaan 2.{idx}).';font(pre.runs[0])
for i,tidx in zip([116,129,142,160,174],[0,1,2,6,7]):
 t=T[tidx];t.alignment=WD_TABLE_ALIGNMENT.CENTER
 p=P[i];cap(p,p.text);t._tbl.addnext(p._p)
 for j,row in enumerate(t.rows):
  tag(row._tr.get_or_add_trPr(),'cantSplit')
  for c in row.cells:
   if not j:
    pr=c._tc.get_or_add_tcPr()
    for sh in pr.xpath('./w:shd'):rm(sh)
    tag(pr,'shd',fill='D5E2EC')
   for q in c.paragraphs:
    fmt(q,A.CENTER if not j or (tidx==2 and c==row.cells[0]) else A.LEFT,4,4,0,True,1)
    for r in q.runs:font(r,10.5,not j)
for i,s in {
 148:'Gambar 3.4 menunjukkan bahwa satu akun perawat dapat memiliki beberapa konfigurasi layanan dan membuat beberapa sesi percakapan. Kolom perawat_id pada sesi dan user_id pada konfigurasi merujuk ke id akun yang sama.',
 151:'Setiap segmen transkrip dan draf pengkajian merujuk ke satu sesi melalui session_id. Sesi yang baru dibuat dapat belum memiliki segmen atau draf. Kebijakan keamanan tingkat baris (row level security) membatasi akses berdasarkan akun perawat pemilik sesi. Nama dokter dicatat sebagai tujuan pengiriman. Dokter meninjau dokumentasi di luar aplikasi.',
 154:'Perawat masuk dengan alamat Gmail dan kata sandi (Gambar 3.5). Beranda menampilkan jumlah sesi yang siap dikirim serta akses ke perekaman (Gambar 3.6). Perawat dapat memilih Bot BPJS, Papan Komunikasi, atau Anamnesis Terpandu sesuai kebutuhan komunikasi (Gambar 3.7).',
 155:'Perawat dapat mencari catatan berdasarkan nama atau kode pasien dan menyaringnya menurut sumber dokumentasi (Gambar 3.8). Contoh laporan pada Gambar 3.9 memperlihatkan susunan identitas pasien dan bagian pengkajian. Seluruh data pada tangkapan layar merupakan data simulasi.',
 157:'Halaman informasi menjelaskan fungsi NAWALA dan cara menggunakan aplikasi (Gambar 3.10). Dasbor administrasi menyajikan ringkasan akun, penggunaan layanan, dan aktivitas sistem (Gambar 3.11).',
 159:'Tabel 3.3 merinci isi draf pengkajian. Perawat membandingkan draf dengan transkrip asli dan memperbaiki isinya sebelum membagikan catatan. Penetapan diagnosis dan pengodean ICD-10 dilakukan di luar NAWALA.'
}.items():
 p=P[i];p.clear();font(p.add_run(s));fmt(p,keep=i in [148,154,155,157])
for i in [147,153,155,157,158]:P[i].paragraph_format.page_break_before=True
picture(P[149],4,15.7);cap(P[150],label(4))
for t,ns,width in [(T[3],[5,6,7],4.87),(T[4],[8,9],7.05)]:
 t.alignment=WD_TABLE_ALIGNMENT.CENTER
 for n,c in zip(ns,t.rows[0].cells):
  p,q=c.paragraphs;picture(p,n,width);cap(q,label(n));font(q.runs[0],10,True)
rm(T[5]._tbl);rm(P[156]._p)
for n in [10,11]:
 picture(P[158].insert_paragraph_before(),n,13.75)
 cap(P[158].insert_paragraph_before(),label(n))
# Kepala sampul memakai tab rata kanan agar tetap sejajar saat font berubah.
p=P[0]
for run in p.runs:
 if not run._r.xpath('.//w:drawing'):rm(run._r)
fmt(p,A.LEFT,0,0,0,line=1)
p.paragraph_format.tab_stops.add_tab_stop(Cm(15.89),WD_TAB_ALIGNMENT.RIGHT)
r=p.add_run('\tPROPOSAL');r.font.name='Arial';r.font.size=Pt(20);r.bold=True
for i,pre in [(2,45),(3,38),(5,28),(10,45)]:P[i].paragraph_format.space_before=Pt(pre)
for i in [133,136,144,148,154,155,157]:P[i].paragraph_format.keep_together=True
for sh in doc.inline_shapes:
 if 10.9<sh.width.cm<11.1:
  sh.height=int(sh.height*14.6/sh.width.cm);sh.width=Cm(14.6)
for i,text in {
90:"Persamaan (2.1) menghitung Word Error Rate (WER) dengan membagi jumlah kesalahan kata dengan jumlah kata dalam transkrip acuan.",
93:"Persamaan (2.2) memberikan bobot yang sama kepada setiap unit audio. Dengan cara ini, rekaman panjang tidak mendominasi WER makro.",
96:"Persamaan (2.3) mengukur rata-rata selisih WER antara metode pembanding dan LLM pada unit yang sama. Satuan selisih ini adalah poin persentase.",
99:"Persamaan (2.4) mengukur waktu koreksi sejak masukan dikirim hingga keluaran diterima. Waktu pemrosesan lokal dan layanan LLM dilaporkan terpisah.",
101:"Untuk setiap unit audio, LLM dijalankan tiga kali. Persamaan (2.5) menghitung rata-rata WER ketiga keluaran agar setiap unit tetap dihitung satu kali.",
104:"Persamaan (2.6) menghitung persentase unit audio yang memiliki WER lebih rendah setelah koreksi LLM dibandingkan dengan metode pembanding.",
151:"Setiap segmen transkrip dan draf pengkajian merujuk ke satu sesi melalui session_id. Sesi baru dapat belum memiliki segmen atau draf. Kebijakan keamanan tingkat baris (row level security) membatasi akses berdasarkan akun perawat pemilik sesi. Dokter tujuan meninjau catatan di luar aplikasi. Audio dan hasil mentah penelitian diarsipkan terpisah untuk evaluasi."
}.items():
 P[i].clear();font(P[i].add_run(text))
sec=doc.sections[0];sec.footer_distance=Cm(1.27);sec.different_first_page_header_footer=True
f=sec.footer
for p in f.paragraphs[1:]:rm(p._p)
p=f.paragraphs[0];p.clear();fmt(p,A.CENTER,0,0,0,line=1)
tag(p._p,'fldSimple',instr='PAGE')
for rel in list(doc.part.rels.values()):
 if rel.reltype.endswith('/image') and not doc._element.xpath(f'.//a:blip[@r:embed="{rel.rId}"]') and not doc._element.xpath(f'.//*[@r:id="{rel.rId}"]'):doc.part.drop_rel(rel.rId)
doc.save(d/'Proposal-NAWALA.docx')
