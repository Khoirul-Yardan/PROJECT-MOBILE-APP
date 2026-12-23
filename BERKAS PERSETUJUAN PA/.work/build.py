from pathlib import Path
s=Path('.work/make.py').read_text(encoding='utf-8-sig')
s=s[:s.index('def start(mon)')]+r'''
def start(mon):
 global d
 d=Document(glob.glob('.work/Form M*docx' if mon else '.work/Form-*docx')[0])
 body=d._element.body
 keep=d.tables[0]._tbl
 for x in list(body):
  if x is not keep and x.tag!=qn('w:sectPr'):body.remove(x)
 sec=d.sections[0]
 sec.bottom_margin=Pt(23)
def save(mask):d.save('.work/new/'+Path(glob.glob(mask)[0]).name)
def write(c,s,z=11.5,a=0,lh=15):
 c.text=''
 para(c.paragraphs[0],s,z,a=a,lh=lh)
start(True)
p=line('',1,lh=8)._parent
tag(tag(p._p.get_or_add_pPr(),'pBdr'),'bottom',val='double',sz=6,space=4,color='404040')
line('',1,lh=18)
t=table([113,292,108])
for h in [22,22,22,62,53]:row(t,['','',''],h)
photo=t.cell(0,2).merge(t.cell(3,2))
write(photo,'Photo\n3×4',12,1,20)
sub=t.cell(4,1).merge(t.cell(4,2))
for i,k in enumerate(['Nama','NRP','Jurusan/Kelas','Dosen Pembimbing','Judul Proyek Akhir']):write(t.cell(i,0),k)
for i,v in enumerate([name,nrp,major,'1. '+people[0]+'\n2. '+people[1]+'\n3. ',title]):write(t.cell(i,1),v,11.5,0,18 if i==3 else 15)
line('',1,lh=19)
t=table([77,94,261,81])
row(t,['MINGGU KE-','HARI/TANGGAL','MATERI PEMBAHASAN','PARAF\nPEMBIMBING'],42,11,range(4),lh=17)
entries=[
('Rabu','21 Okt','Uji awal STT dan pemisahan pembicara di ruang sunyi. Pembimbing meminta pengujian dalam kondisi nyata dengan variasi kalimat, bahasa, durasi, dan intonasi.'),
('Rabu','11 Nov','Uji tiga rekaman dengan dialog yang sama. Rata-rata akurasi koreksi LLM 89,8% dan fuzzy 89,1%. Fuzzy lebih unggul pada rekaman suara pelan dari jarak jauh.'),
('Rabu','18 Nov','Arahan penambahan RAG dan perbaikan peredaman bising. Uji ponsel dirancang untuk 20 peserta dengan pengukuran tingkat kebisingan dalam desibel.'),
('Jumat','27 Nov','Pelaporan uji 10 remaja dan 10 dewasa serta penerapan RAG. Bot BPJS dapat memisahkan suara perawat dan pasien. Ringkasan AI terkendala kuota token.'),
('Rabu','2 Des','Revisi naskah PA sesuai hasil uji 20 peserta pada tingkat kebisingan yang berbeda. Pembahasan peredaman bising dan metode pembanding untuk LLM.'),
('Rabu','9 Des','Rencana perbandingan LLM dengan lima metode. Uji RAG pada alur medis, uji antarmuka oleh lima pengguna, serta pembaruan server dan panel admin.'),
('Rabu','16 Des','Revisi evaluasi kesalahan kata, pemisahan tampilan umum dan medis, serta tutorial pengguna baru. Arahan penggunaan domain hcm-lab.id dan tampilan ICD-10.')]
for i,(day,date,s) in enumerate(entries,1):
 row(t,[str(i),day+',\n'+date+' 2026',s,''],76,11.5,[0,1],lh=14)
r=line('PERHATIAN: ',11.5,True,before=15)
r._parent.add_run('Lembar ini harus dibawa pada saat bimbingan & diparaf oleh dosen pembimbing').font.size=Pt(11)
save('Form M*docx')
start(False)
line('LEMBAR PERSETUJUAN DOSEN PEMBIMBING PA',16,True,1,25)
line('Yang bertanda tangan di bawah ini :',12,before=33)
line('',1,lh=19)
t=table([128,12,202,153],False,0)
for i in range(3):
 row(t,['Nama Pembimbing '+str(i+1),':',people[i] if i<2 else '........................................................','NIP.  '+(nip[i] if i<2 else '................................')],21,11)
line('Sebagai Dosen Pembimbing dari mahasiswa :',12,before=3)
t=table([128,12,202,153],False,0)
row(t,['Nama',':',name,'NRP.  '+nrp],21,11.5)
for k,v,h in [('Jurusan',major,21),('Judul Proyek Akhir',title,59)]:
 r=row(t,[k,':','',''],h,11.5)
 c=r.cells[2].merge(r.cells[3])
 write(c,v,11.5,0,14)
 if h>25:
  pr=c._tc.get_or_add_tcPr()
  b=tag(pr,'tcBorders')
  for edge in ['left','right','top','bottom']:tag(b,edge,val='single',sz=5)
  m=tag(pr,'tcMar')
  for edge in ['left','right']:tag(m,edge,w=90,type='dxa')
  for cell in r.cells[:2]:cell.vertical_alignment=0
line('Dengan ini menyatakan :',12,before=7)
line('Menyetujui mahasiswa tersebut di atas untuk mengikuti Ujian Seminar Proyek Akhir periode wisuda bulan September 2027.',12,lh=19)
line('Dan bersedia mendampingi mahasiswa tersebut di atas dalam Seminar Proyek Akhir.',12,lh=19)
line('Demikian untuk diketahui.',12,lh=19)
line('Lamongan, 24 Desember 2026',12,a=1,before=9)
line('Mengetahui / Menyetujui,',12,a=1,before=5)
line('',1,lh=24)
t=table([173,169,153],False,0)
row(t,['Dosen Pembimbing 1','Dosen Pembimbing 2','Dosen Pembimbing 3'],21,11.5,[0,1,2])
row(t,['','',''],76)
row(t,['('+people[0]+')','('+people[1]+')','(...........................................)'],17,9.5,[0,1,2])
row(t,['NIP. '+n for n in nip]+['NIP. ..................................'],15,10,[0,1,2])
line('',1,lh=1)
save('Form-*docx')
'''
Path('.work/revisi.py').write_text(s,encoding='utf8')
