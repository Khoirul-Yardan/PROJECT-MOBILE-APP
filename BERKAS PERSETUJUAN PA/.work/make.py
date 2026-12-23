import sys,io,zipfile,glob
sys.path.append('../docs/.work-speech/lib')
from docx import Document
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path
logo=zipfile.ZipFile(glob.glob('.work/Form M*.docx')[0]).read('word/media/image1.png')
name='Khoirul Yardan Mauluddin Zhorif'
nrp='3124521022'
major='D3 Teknik Informatika PSDKU Lamongan'
title='Pengembangan Aplikasi Mobile untuk Otomatisasi Dokumentasi Percakapan Perawat-Pasien sebagai Pendukung Verifikasi Diagnosis Pasien Menggunakan Speech-to-Text dan Large Language Model'
people=['Amma Liesvarastranta Haz, S.Tr.T., M.T.','Sritrusta Sukaridhoto, S.T., Ph.D.']
nip=['199804102025061011','197903062002121002']
source=Path('.work/pa.txt').read_text(encoding='utf-8-sig')
for s in [name,nrp,title.upper(),*people,*nip]:assert s in source
def tag(parent,key,**atts):
 el=OxmlElement('w:'+key)
 for k,v in atts.items():el.set(qn('w:'+k),str(v))
 parent.append(el)
 return el
def para(p,s='',size=11,b=False,a=0,before=0,lh=None):
 p.alignment=a
 pf=p.paragraph_format
 pf.space_before=Pt(before);pf.space_after=Pt(0);pf.line_spacing=Pt(lh or size+3)
 r=p.add_run(s);r.font.name='Calibri';r.font.size=Pt(size);r.bold=b
 return r
def line(*args,**kw):return para(d.add_paragraph(),*args,**kw)
def table(ws,grid=True,pad=5):
 t=d.add_table(rows=0,cols=len(ws));t.autofit=False;t.alignment=1
 for c,w in zip(t.columns,ws):c.width=Pt(w)
 prop=t._tbl.tblPr
 borders=tag(prop,'tblBorders')
 for k in ['top','bottom','left','right','insideH','insideV']:tag(borders,k,val='single' if grid else 'nil',sz=6,color='000000')
 m=tag(prop,'tblCellMar')
 for k in ['top','bottom','left','right']:tag(m,k,w=20*(pad if k in ('left','right') else 0),type='dxa')
 return t
def row(t,ss,h,size=11,a=(),bold=False,lh=None):
 r=t.add_row();r.height=Pt(h);r.height_rule=1
 tag(r._tr.get_or_add_trPr(),'cantSplit')
 for i,(c,s) in enumerate(zip(r.cells,ss)):
  c.vertical_alignment=1
  para(c.paragraphs[0],s,size,bold,int(i in a),lh=lh)
 return r
def start(mon):
 global d,W
 d=Document();sec=d.sections[0];W=514 if mon else 505
 sec.page_width=Pt(612 if mon else 595);sec.page_height=Pt(1008 if mon else 842)
 sec.left_margin=Pt(56 if mon else 51);sec.right_margin=Pt(42 if mon else 39);sec.top_margin=Pt(48 if mon else 34);sec.bottom_margin=Pt(30)
 t=table([101,W-101])
 for s,h,z in zip(['CHECKSHEET 11' if mon else 'FORM 09','Politeknik Elektronika Negeri Surabaya','Monitoring KP/SPPA/PA' if mon else 'LEMBAR PERSETUJUAN\nDOSEN PEMBIMBING PA','CS-BAK.11-Rev.00' if mon else 'FM-BAK.09-Rev.00'],[21,15,24 if mon else 32,18],[14,11,12,11]):
  row(t,['',s],h,z,[1],True)
 c=t.cell(0,0).merge(t.cell(3,0));c.text='';para(c.paragraphs[0],a=1,lh=74).add_picture(io.BytesIO(logo),width=Pt(64),height=Pt(58))
 p=line('',1,lh=7)._parent
 tag(tag(p._p.get_or_add_pPr(),'pBdr'),'bottom',val='single',sz=22,space=4,color='575757')
def save(mask):d.save('.work/new/'+Path(glob.glob(mask)[0]).name)
start(True)
line('',1,lh=20)
t=table([112,402])
for k,s,h in [('Nama',name,24),('NRP',nrp,24),('Jurusan/Kelas',major,24),('Dosen Pembimbing','1. '+people[0]+'\n2. '+people[1],37),('Judul Proyek Akhir',title,51)]:row(t,[k,s],h,11.5)
line('',1,lh=15)
t=table([67,98,257,92])
row(t,['MINGGU KE-','HARI/TANGGAL','MATERI PEMBAHASAN','PARAF\nPEMBIMBING'],35,10.5,range(4),True)
entries=[
('Kamis','17 Sep','Persetujuan judul PA tentang otomatisasi dokumentasi percakapan perawat dan pasien dengan STT dan LLM untuk mendukung verifikasi diagnosis oleh dokter.'),
('Rabu','21 Okt','Uji awal STT dan pemisahan pembicara di ruang sunyi. Pembimbing meminta uji dalam kondisi nyata dengan variasi kalimat, bahasa, durasi, dan intonasi serta perbaikan instruksi AI agar sesuai dengan tampilan aplikasi.'),
('Rabu','11 Nov','Uji tiga rekaman dengan dialog yang sama. Rata-rata akurasi koreksi LLM 89,8% dan fuzzy 89,1%. Fuzzy lebih unggul pada suara pelan dari jarak jauh. Prapemrosesan audio kadang menurunkan akurasi STT.'),
('Rabu','18 Nov','Arahan revisi meliputi penambahan RAG, perbaikan peredaman bising, dan uji ponsel dengan pengukuran kebisingan (dB). Rancangan uji mencakup 10 remaja dan 10 dewasa, terdiri atas 10 laki-laki dan 10 perempuan.'),
('Jumat','27 Nov','Pelaporan uji 20 peserta dan penerapan RAG pada fitur obrolan. Bot BPJS di ponsel sudah dapat merekam dan memisahkan suara perawat dan pasien. Ringkasan AI belum tersedia karena kuota token habis.'),
('Rabu','2 Des','Pembaruan naskah PA dari uji satu orang dalam tiga skenario menjadi uji 20 peserta dengan pengukuran kebisingan. Pembahasan perbaikan peredaman bising dan pilihan metode pembanding untuk LLM.'),
('Rabu','9 Des','Rencana perbandingan LLM dengan lima metode. Uji RAG untuk alur medis dan uji antarmuka oleh lima pengguna. Pembaruan server sementara, navigasi aplikasi, serta pemantauan token AI di panel admin.'),
('Rabu','16 Des','Revisi metode evaluasi kesalahan kata. Masukan tujuh pengulas menjadi dasar pemisahan tampilan umum dan medis serta tutorial akun baru. Pembimbing meminta penggunaan domain hcm-lab.id dan tampilan ICD-10.')]
for i,(day,date,s) in enumerate(entries,1):row(t,[str(i),day+',\n'+date+' 2026',s,''],55 if i==1 else 68,10.5,[0,1],lh=12)
r=line('PERHATIAN: ',10.5,True,before=11)
r._parent.add_run('Lembar ini harus dibawa pada saat bimbingan dan diparaf oleh dosen pembimbing.').font.size=Pt(10.5)
save('Form M*docx')
start(False)
line('LEMBAR PERSETUJUAN DOSEN PEMBIMBING PA',14,True,1,21)
line('Yang bertanda tangan di bawah ini ialah dosen pembimbing Proyek Akhir berikut.',12,before=21)
line('',1,lh=9)
t=table([114,243,148],False,0)
for i in range(2):row(t,['Pembimbing '+str(i+1),':  '+people[i],'NIP. '+nip[i]],26,11.5)
line('Data mahasiswa yang dibimbing',12,True,before=13)
line('',1,lh=8)
t=table([107,12,386],False,0)
for k,v,h in [('Nama',name,23),('NRP',nrp,23),('Jurusan',major,23),('Judul Proyek Akhir',title,56)]:
 r=row(t,[k,':',v],h,11.5,lh=16)
 for c in r.cells:c.vertical_alignment=0
line('Kami selaku dosen pembimbing menyatakan hal berikut.',12,before=10)
line('',1,lh=7)
t=table([18,487],False,0)
for i,s in enumerate(['Kami menyetujui mahasiswa tersebut di atas untuk mengikuti Ujian Seminar Proyek Akhir pada periode wisuda September 2027.','Kami bersedia mendampingi mahasiswa tersebut dalam Seminar Proyek Akhir.'],1):
 r=row(t,[str(i)+'.',s],40 if i==1 else 23,12,lh=17)
 for c in r.cells:c.vertical_alignment=0
line('Demikian pernyataan ini kami buat untuk digunakan sebagaimana mestinya.',12,before=10)
line('Lamongan, ........................................',12,a=2,before=22)
line('Mengetahui dan menyetujui,',12,a=1,before=13)
line('',1,lh=10)
t=table([252,253],False,0)
row(t,['Dosen Pembimbing 1','Dosen Pembimbing 2'],20,12,[0,1],True)
row(t,['',''],70)
row(t,people,18,11.5,[0,1],True)
row(t,['NIP. '+n for n in nip],18,11,[0,1])
line('',1,lh=1)
save('Form-*docx')


