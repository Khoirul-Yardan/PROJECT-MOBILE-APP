import docx,re,io
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_TAB_ALIGNMENT,WD_TAB_LEADER
k=docx.Document('kp.docx')
d=docx.Document('ref.docx')
D=docx.Document()
s=D.sections[0]
s.page_width=Cm(21);s.page_height=Cm(29.7)
s.left_margin=Cm(4);s.right_margin=s.top_margin=s.bottom_margin=Cm(3);s.footer_distance=Cm(1.6)
for n in ['Normal','Heading 1','Heading 2','Heading 3']:
 st=D.styles[n];st.font.name='Times New Roman';st.font.size=Pt(12);st.font.color.rgb=RGBColor.from_string('000000')
def tag(t,**kw):
 a=OxmlElement('w:'+t)
 for n,v in kw.items():a.set(qn('w:'+n),str(v))
 return a
def fmt(p,t,z=12,b=False,a=0,l=1.15,pre=0,post=5):
 f=p.paragraph_format;f.alignment=a;f.line_spacing=l;f.space_before=Pt(pre);f.space_after=Pt(post)
 r=p.add_run(t);r.font.name='Times New Roman';r.font.size=Pt(z);r.bold=b
 return p
def P(*args,**kw):return fmt(D.add_paragraph(),*args,**kw)
def C(t='',z=12,b=False,pre=0,post=5):return P(t,z,b,1,1.12,pre,post)
def pic(i,w,p=None):
 if p==None:p=C()
 p.alignment=1;p.paragraph_format.keep_with_next=True
 p.add_run().add_picture(io.BytesIO(d.part.rels['rId'+str(i)].target_part.blob),width=Cm(w))
def page(p):
 p.paragraph_format.page_break_before=True
 return p
def field(p,code):
 p._p.append(tag('fldSimple',instr=code))
def section(roman):
 s=D.add_section();s.footer.is_linked_to_previous=False
 s._sectPr.append(tag('pgNumType',fmt='lowerRoman' if roman else 'decimal',start=1))
 f=s.footer.paragraphs[0];f.alignment=1;field(f,'PAGE')
def people():
 t=D.add_table(rows=3,cols=2);t.autofit=False
 for c,w in zip(t.columns,[9,5]):c.width=Cm(w)
 for j,c in enumerate(k.tables[0].rows[0].cells):
  for i,v in enumerate(c.text.splitlines()):
   x=t.cell(i,j);x.width=Cm([9,5][j]);fmt(x.paragraphs[0],v.strip(),12,True,j*2,1,0,3)
title=k.paragraphs[5].text.strip()
sup='Amma Liesvarastranta Haz, S.Tr.T., M.T.'
nip='NIP. 199804102025061011'
lead='Mohammad Robihul Mufid, S.ST., M.Tr.Kom.'
ln='NIP. 199408222020121002'
for i in range(2):
 q=C('LAPORAN KERJA PRAKTIK',16,True,0,22)
 if i:page(q)
 pic(10,4.1)
 C(title,15,True,18,22)
 C('Disusun oleh',12,False,0,8);people()
 C('Dosen Pembimbing',12,False,23);C(sup,12,True);C(nip)
 if i:C(k.paragraphs[15].text.strip(),10,False,14)
 C('PROGRAM STUDI D3 TEKNIK INFORMATIKA\nPSDKU LAMONGAN\nDEPARTEMEN TEKNIK INFORMATIKA DAN KOMPUTER\nPOLITEKNIK ELEKTRONIKA NEGERI SURABAYA\n2026',12,True,40 if i else 60)
for i in range(3):
 page(C(['LEMBAR PENGESAHAN','HALAMAN PENGESAHAN','LEMBAR PENGESAHAN PROYEK NAWALA'][i],14,True))
 C('LAPORAN KERJA PRAKTIK' if i<2 else 'TAHUN AKADEMIK 2026',12,True)
 C(title,13,True,12,15);C('Disusun oleh');people()
 C('Program Studi Diploma III Teknik Informatika PSDKU Lamongan\nPoliteknik Elektronika Negeri Surabaya',12,False,14,12)
 if i==2:
  C('Menyetujui,',12,False,32);C('Tim Penelaah Proyek Aplikasi NAWALA',12,True);C('Naufal Adi Satrio',12,True,80);continue
 C(['Disetujui dan disahkan pada 9 Desember 2026','Surabaya, 22 Desember 2026'][i])
 for role,name,num in [('Dosen Pembimbing',sup,nip),[('Dosen Penguji','................................................','NIP. ....................................'),('Koordinator Kerja Praktik','Saniyatul Mawaddah, S.ST., M.Kom.','NIP. ....................................')][i],('Mengetahui,\n'+['Koordinator','Ketua'][i]+' Program Studi Diploma III Teknik Informatika',lead,ln)]:
  C(role,12,False,10,38);C(name,12,True,0,1);C(num,11)
section(True)
entries=[];lists=[]
def mark(p,t,kind=0,level=1):
 n='kp'+str(len(entries));entries.append((n,t,kind,level))
 p._p.insert(1,tag('bookmarkStart',id=len(entries),name=n));p._p.append(tag('bookmarkEnd',id=len(entries)))
def H(t,br=False):
 level=1 if not t[0].isdigit() else min(3,t.split()[0].count('.')+1)
 p=fmt(D.add_paragraph(style='Heading '+str(level)),t,14 if level==1 else 12,True,int(level==1),1.15,0 if level==1 else 10,12 if level==1 else 6)
 if br:page(p)
 mark(p,t.replace('\n','  '),0,level)
def B(t):
 p=P(t.replace('; ','. ' ) if False else t,12,False,3,1.5,0,4);p.paragraph_format.first_line_indent=Cm(1)
def R(*ids):
 for i in ids:B(d.paragraphs[i].text.strip().replace('; ', ', ' ) if False else d.paragraphs[i].text.strip())
H('ABSTRAK')
B('Kerja praktik ini menghasilkan prototipe NAWALA untuk membantu perawat menyusun catatan pengkajian dari percakapan dengan pasien. Tantangan utamanya ialah menjaga hubungan antara ucapan asli, hasil transkripsi, dan draf yang dapat disunting. Aplikasi menggunakan Flutter untuk mengakses mikrofon Android dan WebView untuk menyajikan antarmuka. Kontainer Nginx menyajikan berkas web. Perawat dapat memeriksa peran pembicara, membandingkan draf dengan transkrip asli, lalu membagikan catatan kepada dokter untuk ditelaah di luar aplikasi.')
B('Evaluasi menggunakan delapan rekaman simulasi oleh manusia dan dua belas audio sintetis. Lima metode koreksi menerima transkrip awal yang sama. Rata-rata tingkat kesalahan kata (WER) turun dari 7,75% tanpa koreksi menjadi 6,04% setelah koreksi dengan model bahasa besar (LLM). Pada tiga dari delapan rekaman manusia, WER justru meningkat. Enam acuan masih berupa draf sehingga hasil ini bersifat eksploratif. Pengujian mengukur kesalahan kata dan waktu koreksi. Mutu catatan akhir masih perlu dinilai secara terpisah.')
P('Kata kunci',12,True,pre=14);P('NAWALA, dokumentasi keperawatan, pengenalan suara, model bahasa besar, kontainer.')
H('ABSTRACT',True)
B('This internship project developed NAWALA, an Android prototype that helps nurses draft assessment notes from nurse–patient conversations. The main design challenge was to keep each draft traceable to the original transcript. Flutter provides microphone access, while a WebView displays the interface served by an Nginx container. Nurses can check speaker roles, compare the draft with the original transcript, and edit the notes before sharing them with a physician for review outside the application.')
B('The evaluation used eight recordings of simulated conversations and twelve synthetic audio samples. Five correction methods received identical speech recognition output. Mean word error rate (WER) fell from 7.75% without correction to 6.04% with a large language model (LLM). However, WER increased for three of the eight human recordings. Six reference transcripts were still drafts, so the findings are exploratory. The evaluation measured transcription errors and correction time. The quality of the final notes requires separate assessment.')
P('Keywords',12,True,pre=14);P('NAWALA, nursing documentation, speech recognition, large language models, containers.')
for t in ['DAFTAR ISI','DAFTAR GAMBAR','DAFTAR TABEL']:
 H(t,True);lists.append(D.paragraphs[-1])
section(False)
def cap(t,kind):
 p=C(t,11,True,6,6);mark(p,t,kind);p.paragraph_format.keep_with_next=kind==2
def F(i,t,w=13.9):
 pic(i,w);cap('Gambar '+t,1)
def T(i,title,widths):
 cap('Tabel '+title,2)
 data=[[c.text.strip().replace('ringkasan','Ringkasan') if c.text.strip()=='ringkasan' else c.text.strip() for c in row.cells] for row in d.tables[i].rows]
 t=D.add_table(rows=len(data),cols=len(widths));t.autofit=False
 for col,w in zip(t.columns,widths):col.width=Cm(w)
 for j,row in enumerate(t.rows):
  tr=row._tr.get_or_add_trPr();tr.append(tag('cantSplit'))
  if not j:tr.append(tag('tblHeader'))
  for h,c in enumerate(row.cells):
   c.width=Cm(widths[h]);c.vertical_alignment=1
   tc=c._tc.get_or_add_tcPr()
   if j%2==0:tc.append(tag('shd',fill='DCE5ED' if not j else 'F1F4F7'))
   edges=tag('tcBorders')
   for edge in ['top','bottom']:edges.append(tag(edge,val='single',sz=5 if not j else 3,color='8899AA' if not j else 'CDD6DF'))
   tc.append(edges)
   v=data[j][h].replace('; ','. ').replace('STT 4 mesin','STT empat mesin')
   v=re.sub(r'\. ([a-z])',lambda m:'. '+m[1].upper(),v) if '; ' in data[j][h] else v
   fmt(c.paragraphs[0],v,9 if i==16 else 10.5,j==0,1 if not j or i==16 or (i in [12,13,14,15] and h>0) else 0,1.05,3,3)
def items(*ts):
 for j,t in enumerate(ts):
  p=P(str(j+1)+'.\t'+t,12,False,3,1.4);f=p.paragraph_format;f.left_indent=Cm(.8);f.first_line_indent=Cm(-.8);f.tab_stops.add_tab_stop(Cm(.8))
H('BAB 1\nPENDAHULUAN')
H('1.1 Latar Belakang')
B('Ketika perawat bertanya “Apakah masih demam?” dan pasien menjawab “Tidak”, catatan pengkajian harus mempertahankan jawaban pasien. Jika sistem menghilangkan kata “tidak” atau menukar label pembicara, pertanyaan dapat terbaca sebagai keluhan. Contoh ini menunjukkan mengapa perawat memerlukan akses ke percakapan asal ketika memeriksa catatan [5], [27].')
R(162,163)
B('Dalam kerja praktik ini, tim mengembangkan NAWALA sebagai aplikasi Android yang menghubungkan perekaman, transkripsi, dan penyuntingan draf. Fungsi yang memerlukan akses mikrofon berjalan di perangkat. Antarmuka disajikan oleh layanan web dalam kontainer sehingga perubahan tampilan dapat dikelola terpisah dari kode Android [28].')
B('Studi tentang percakapan kesehatan berbahasa Indonesia [14] menjadi salah satu dasar pemilihan tugas transkripsi. Untuk mengukur dampak koreksi, tim membandingkan tingkat kesalahan kata atau word error rate (WER) pada transkrip awal dan lima keluaran koreksi. Pengukuran tersebut melengkapi pembahasan arsitektur aplikasi.')
H('1.2 Permasalahan')
items('Bagaimana menghubungkan perekaman Android dengan antarmuka web dalam kontainer dan menjaga ketersediaan sumber ketika pemrosesan gagal?','Bagaimana perawat dapat memeriksa label pembicara dan menyunting draf tanpa menimpa transkrip asli?','Bagaimana perubahan WER dan waktu pemrosesan pada setiap metode koreksi?')
H('1.3 Batasan Masalah')
B('Objek perekaman dibatasi pada percakapan perawat dan pasien. Dokter menerima catatan yang sudah ditinjau untuk mendukung verifikasi diagnosis di luar aplikasi. Model hanya membantu pengolahan teks dan penyusunan draf. Penetapan diagnosis, saran obat, pengodean, serta verifikasi klaim berada di luar fungsi NAWALA.')
B('Rumah Sakit Ahmad Yani Surabaya menjadi konteks studi kasus [29]. Evaluasi menggunakan percakapan simulasi dan audio sintetis. Lingkup infrastruktur mencakup konfigurasi layanan web lokal dan hubungan antarkomponen. Pengujian beban produksi dan penerapan pada pelayanan pasien belum tercakup.')
H('1.4 Tujuan')
items('Mengintegrasikan perekaman di perangkat dengan antarmuka web yang dijalankan melalui Docker Compose.','Menyediakan transkrip asli, pemeriksaan peran pembicara, dan penyuntingan draf sebelum catatan dibagikan.','Membandingkan lima metode koreksi terhadap transkrip awal dengan acuan yang sama serta mengidentifikasi kondisi ketika koreksi merugikan.')
H('1.5 Manfaat')
B('Perawat dapat menelusuri sumber suatu pernyataan sebelum membagikan catatan. Tim pengembang memperoleh konfigurasi layanan yang dapat dijalankan ulang dan contoh kesalahan untuk pengujian berikutnya. Manfaat terhadap waktu kerja perawat masih memerlukan pengukuran langsung.')
H('1.6 Sistematika Penulisan')
B('Bab 1 menjelaskan tujuan dan batas kerja praktik. Bab 2 membahas dasar transkripsi serta koreksi teks. Bab 3 menguraikan implementasi aplikasi, kontainer, dan prosedur evaluasi. Bab 4 menyajikan hasil pengujian beserta keterbatasannya. Bab 5 merangkum hasil dan langkah pengembangan berikutnya.')
H('BAB 2\nKAJIAN PUSTAKA',True)
H('2.1 Deskripsi Permasalahan')
B('Kesalahan dapat terjadi pada tiga tahap. Rekaman dapat gagal diproses, ujaran dapat dikaitkan dengan pembicara yang salah, dan ringkasan dapat menghilangkan keterangan penting. Setiap tahap membutuhkan bahan pemeriksaan yang berbeda. Rekaman diperlukan untuk memeriksa transkripsi, sedangkan transkrip dan identitas pembicara diperlukan untuk menilai draf.')
H('2.2 Teori Penunjang')
H('2.2.1 Dokumentasi pengkajian')
B('Dalam rancangan NAWALA, perawat memeriksa isi pengkajian dan dokter menelaah catatan di luar aplikasi [4], [9], [11], [12]. Standar Diagnosis Keperawatan Indonesia (SDKI) digunakan untuk memilih variasi topik simulasi. Aplikasi tidak menghasilkan diagnosis atau kode ICD-10. Proses pengodean dan verifikasi klaim dibahas terpisah dalam pedoman pelayanan [10], [13].')
H('2.2.2 Pengenalan suara')
R(222,223)
H('2.2.3 Pemisahan pembicara dan penentuan peran')
B('Pemisahan pembicara (speaker diarization) mengelompokkan segmen audio menurut suara [1]. Label A dan B belum menjelaskan siapa yang bertanya. Penentuan peran menggunakan konteks percakapan, lalu perawat memeriksa hasilnya [27]. Sistem tidak memerlukan pencocokan identitas biometrik.')
H('2.2.4 Model bahasa untuk penyusunan draf')
B('Model bahasa besar atau large language model (LLM) menyusun informasi dari transkrip ke dalam kolom pengkajian. Perawat memeriksa apakah setiap pernyataan memiliki dasar dalam percakapan [3], [23]. Mastra menyediakan kerangka pengelolaan agen [17] dan dibahas sebagai opsi integrasi pada Bab 3.')
H('2.2.5 Metode koreksi transkrip')
B('Regex memperbaiki pola teks yang sudah ditentukan. Exact matching mengganti kata yang cocok persis dengan entri kamus. Fuzzy matching menggunakan kemiripan bentuk kata. Contextual spelling correction (CSC) sederhana mempertimbangkan ejaan dan konteks secara terbatas [25]. LLM menggunakan konteks kalimat yang lebih luas [15], [19]. Penilaian keluaran dengan model lain [26] tetap memerlukan pembandingan terhadap acuan.')
H('2.2.6 Metrik evaluasi')
B('WER menghitung jumlah penggantian kata (S), penghapusan (D), dan penyisipan (I) terhadap jumlah kata dalam acuan (N).')
C('WER = ((S + D + I) / N) × 100%                         (2.1)',12,True)
B('Sebagai ilustrasi, satu kata hilang dan dua kata terganti pada acuan 50 kata menghasilkan WER sebesar 6%. Kesalahan pada kata “tidak” mendapat bobot yang sama dengan kesalahan kata lainnya. Karena itu, pemeriksaan makna diperlukan secara terpisah [5].')
R(235,241)
H('2.2.7 Pencarian rujukan dan layanan web')
R(253)
B('Kontainer mengemas aplikasi web beserta lingkungan yang dibutuhkan untuk menjalankannya. Pada NAWALA, Dockerfile menetapkan isi citra web, sedangkan Docker Compose menentukan hubungan layanan dan pemetaan port. WebView memuat halaman yang disajikan Nginx [28].')
H('2.3 Penelitian Terkait')
R(256)
T(3,'2.1 Kaitan penelitian terdahulu dengan NAWALA',[3.3,5.3,5.4])
H('BAB 3\nDESAIN DAN IMPLEMENTASI SISTEM',True)
H('3.1 Deskripsi Solusi')
B('NAWALA mempertahankan dua bentuk informasi dalam satu sesi. Transkrip asli menunjukkan urutan ujaran, sedangkan draf mengelompokkan informasi menurut kebutuhan pengkajian. Jika keduanya berbeda, perawat dapat merujuk kembali pada ujaran yang mendasari catatan. Tabel 3.1 memisahkan fungsi aplikasi dan aspek yang perlu diperiksa.')
T(4,'3.1 Fungsi komponen dan aspek pengujian',[3.4,6.2,4.4])
H('3.2 Perancangan Sistem')
H('3.2.1 Arsitektur aplikasi dan kontainer')
R(280)
F(15,'3.1 Arsitektur sistem NAWALA')
B('Pada konfigurasi lokal, Docker Compose memetakan port 8090 pada komputer ke port 80 pada kontainer web. Citra berbasis nginx:1.27-alpine memuat berkas antarmuka dari direktori web/public. Konfigurasi Nginx mengarahkan permintaan yang memerlukan relay ke layanan pada jaringan internal [28].')
B('Profil Mastra dapat diaktifkan secara terpisah. Keberadaan profil ini tidak membuktikan bahwa seluruh panggilan model pada pengujian melewati Mastra. Paket uji mengidentifikasi model yang dipanggil dan keluaran tiap metode [29].')
F(16,'3.2 Alur dari perekaman hingga pembagian catatan')
H('3.2.2 Kebutuhan sistem')
R(287)
T(5,'3.2 Kebutuhan fungsional dan nonfungsional',[1.2,4.6,8.2])
H('3.2.3 Alur pemrosesan dan pemulihan')
R(292)
F(17,'3.3 Aktivitas perawat dan penanganan kegagalan')
H('3.2.4 Rancangan basis data')
R(296)
F(18,'3.4 Relasi logis data sesi dan dokumentasi')
H('3.2.5 Antarmuka prototipe',True)
B('Setelah masuk, perawat membuka beranda dan memilih alat pendamping melalui Bot Hub. Halaman dokumentasi menampilkan catatan yang tersedia. Contoh laporan menggunakan informasi fiktif [29].')
for ids,names,start,w in [([19,20,21],['Halaman masuk','Beranda','Bot Hub'],5,4),([22,23],['Dokumentasi','Contoh laporan'],8,4.1)]:
 t=D.add_table(rows=1,cols=len(ids))
 for j,(i,name) in enumerate(zip(ids,names)):
  c=t.cell(0,j);pic(i,w if i!=23 else 6.1,c.paragraphs[0]);txt='Gambar 3.'+str(j+start)+' '+name;mark(fmt(c.add_paragraph(),txt,10,True,1,1,3,5),txt,1)
page(P('Halaman informasi memperkenalkan fungsi aplikasi. Panel administrasi berada di lingkungan terpisah dari halaman dokumentasi perawat.',12,False,3,1.5))
F(24,'3.10 Halaman informasi NAWALA',12.6)
F(25,'3.11 Panel administrasi',12.6)
C('Sumber gambar Bab 3 disadur dari dokumentasi rancangan dan prototipe NAWALA [29].',10)
H('3.2.6 Struktur dan pemeriksaan draf')
R(316)
T(8,'3.3 Isi draf dan kriteria pemeriksaan',[3.7,5.2,5.1])
H('3.2.7 Keamanan dan privasi')
B('Akun perawat hanya boleh mengakses sesi miliknya. Kebijakan akses per baris pada basis data membatasi pembacaan berdasarkan pemilik sesi. Kunci layanan dan isi percakapan harus dikecualikan dari log aplikasi. Pemakaian data pasien nyata memerlukan penilaian etik dan izin institusi [11], [22].')
H('3.2.8 Rancangan pengujian')
R(320,321,323)
H('3.2.9 Variabel dan analisis')
R(326)
T(9,'3.4 Pemetaan masalah, solusi, dan pengujian',[3.8,6,4.2])
H('3.2.10 Batas rancangan')
B('Enam acuan masih berupa draf dan 14 berasal dari naskah. Naskah dapat berbeda dari tuturan yang benar-benar diucapkan. Seluruh acuan perlu dicocokkan dengan audio. Kelengkapan draf, kesesuaian isi, konsistensi faktual, dan waktu pemeriksaan perawat merupakan sasaran evaluasi lanjutan.')
H('BAB 4\nPENGUJIAN DAN ANALISIS',True)
H('4.1 Parameter Pengujian')
B('Tabel 4.1 merangkum paket uji yang dapat ditelusuri hingga baris per audio pada Lampiran A [29]. Laporan uji awal menggunakan tiga rekaman dengan enam masukan [30]. Hasilnya dibahas terpisah karena jumlah masukan dan acuannya berbeda.')
T(10,'4.1 Parameter pengujian transkripsi',[5,9])
H('4.2 Karakteristik Data dan Kondisi Akustik')
R(322)
B('Dokumen jalur penelitian menyebut 20 peserta [31]. Rincian pada Lampiran A mengidentifikasi delapan rekaman manusia dan 12 audio sintetis [29]. Analisis ini mengikuti identitas setiap berkas dan menggunakan unit audio sebagai penyebut. Jumlah peserta unik belum dapat ditetapkan dari tabel tersebut.')
H('4.3 Lingkungan Uji')
B('Uji menggunakan percakapan simulasi berbahasa Indonesia. Arsip yang digunakan tidak cukup untuk menetapkan lokasi fisik perekaman atau mengaitkan hasil dengan kondisi bangsal tertentu.')
H('4.4 Waktu Uji')
R(348)
H('4.5 Perangkat dan Layanan')
T(11,'4.2 Perangkat dan layanan pengujian',[4.4,9.6])
H('4.6 Hasil Pengujian')
H('4.6.1 Praproses audio')
B('Rasio sinyal terhadap derau (SNR) meningkat 7,500 dB setelah praproses. WER turun 0,1904 poin persentase. Delapan unit membaik, tujuh tetap, dan lima memburuk [29]. Gambar 4.1 menggunakan sumbu terpisah untuk kedua ukuran.')
T(12,'4.3 Pengaruh praproses terhadap SNR dan WER',[4.2,3.2,3.2,3.4])
F(26,'4.1 SNR dan WER sebelum dan sesudah praproses')
H('4.6.2 Perbandingan metode koreksi')
B('Pada uji awal, WER rata-rata turun dari 14,66% menjadi 11,82% dengan fuzzy matching dan 10,34% dengan LLM [30]. Kesalahan angka dan negasi masih ditemukan. Tabel 4.4 menggunakan paket 20 unit audio [29] untuk membandingkan kelima metode dengan masukan yang sama.')
T(13,'4.4 Rata-rata WER pada 20 unit audio',[5,3,6])
B('Perubahan dihitung dari nilai sebelum pembulatan. Tanda negatif menunjukkan penurunan WER terhadap STT awal. Praproses pada Tabel 4.3 dianalisis tersendiri sehingga penurunannya tidak dijumlahkan dengan hasil koreksi teks.')
F(27,'4.2 Rata-rata WER menurut metode koreksi')
C('Sumber grafik dan tabel hasil pengujian Bab 4 berasal dari paket uji NAWALA [29].',10)
T(14,'4.5 Perbandingan berpasangan terhadap LLM',[4.1,3.9,6])
B('Selisih dihitung dengan mengurangi WER pembanding dengan WER LLM. Fuzzy matching memiliki selisih terkecil, yaitu 1,63 poin persentase. Dibandingkan dengan metode tersebut, LLM menghasilkan lebih sedikit kesalahan pada 17 unit dan lebih banyak kesalahan pada tiga unit.')
T(15,'4.6 Waktu rata-rata koreksi transkrip',[4.1,3.5,6.4])
B('Koreksi lokal memerlukan 0,07–2,91 milidetik. Waktu rata-rata LLM mencapai 2,89 detik dan mencakup komunikasi dengan layanan eksternal. Hasil ini tidak mengukur durasi perekaman, transkripsi, atau penyuntingan oleh perawat.')
H('4.7 Analisis Hasil')
B('Pada rekaman manusia, WER turun pada empat unit, tetap pada satu unit, dan meningkat pada tiga unit. Unit 11 memperlihatkan kenaikan dari 4,88% menjadi 7,93%. Sebaliknya, pada unit 16, WER turun dari 29,80% menjadi 24,24%. Perbedaan ini menjelaskan mengapa aplikasi perlu menyimpan transkrip asli meskipun rata-rata WER setelah koreksi lebih rendah.')
B('Seluruh 12 audio sintetis membaik. Karena kelompok ini menyumbang 60% unit, rata-rata gabungan banyak dipengaruhi oleh suara sintetis. Penurunan rata-rata mencapai sekitar 2,39 poin pada audio sintetis dan 0,67 poin pada rekaman manusia [29].')
R(388,389)
H('BAB 5\nPENUTUP',True)
H('5.1 Kesimpulan')
items('NAWALA menggabungkan perekaman pada Android dengan antarmuka WebView yang disajikan Nginx dalam kontainer. Pemetaan port pada Docker Compose memungkinkan pengujian antarmuka lokal melalui port 8090.','Perawat dapat memeriksa sumber ujaran, memperbaiki atribusi pembicara, dan menyunting draf sebelum berbagi. Dokter menelaah hasil di luar aplikasi.','Pada 20 unit audio, WER rata-rata LLM sebesar 6,04%, dibandingkan dengan 7,75% pada STT awal dan 7,67% pada fuzzy matching. Koreksi LLM memerlukan rata-rata 2,89 detik. Tiga rekaman manusia mengalami kenaikan WER, sehingga pemeriksaan sumber tetap diperlukan.')
H('5.2 Saran')
items('Validasi acuan terhadap rekaman dan pisahkan pelaporan suara manusia dari audio sintetis. Catat perangkat, kondisi jaringan, dan versi setiap layanan.','Uji kegagalan koneksi saat unggah dan penyimpanan. Pastikan pengguna dapat melanjutkan dari tahap terakhir tanpa membuat sesi ganda.','Bandingkan STT saja dengan STT disertai LLM menggunakan rubrik kelengkapan, kesesuaian isi, konsistensi faktual, serta waktu kerja perawat. Periksa angka, satuan, dan negasi secara khusus.')
H('DAFTAR PUSTAKA',True)
refs=[p.text.strip() for p in d.paragraphs[404:431]]+['[28] Tim NAWALA. PROJECT-MOBILE-APP. Konfigurasi web/Dockerfile, web/docker-compose.yml dan web/nginx.conf.template. '+k.paragraphs[15].text.split()[-1],'[29] K. Y. M. Zhorif. '+d.paragraphs[3].text.strip().capitalize()+'. Proyek Akhir, PENS, 2026. Bab 3–4 dan Lampiran A–B. https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit','[30] Tim NAWALA. Uji metode koreksi pembanding. Dokumen Inti, PA Mobile App. https://drive.google.com/file/d/1fqIKaWkDKm3CcuzGQhribxgLGxXDChfy/view','[31] Pengujian 20 Peserta, Alasan, Hasil, dan Jalur Penelitian. Dokumen Inti, 2 Desember 2026. https://drive.google.com/file/d/1MW7lnPYJaxeUJTCyeVxH9vCnC5mX4XM2/view']
for t in refs:
 p=P(t,11,False,0,1.1,0,7);f=p.paragraph_format;f.left_indent=Cm(1);f.first_line_indent=Cm(-1);f.keep_together=True
H('LAMPIRAN A\nHASIL PER UNIT AUDIO',True)
T(16,'A.1 WER per unit audio dalam persen',[1,3.55,1.55,1.65,1.6,1.55,1.55,1.55])
B('Nomor mengikuti urutan arsip [29]. Kolom kedua menunjukkan sumber suara dan status acuan. Nilai LLM merupakan rata-rata tiga pengulangan. Angka per baris telah dibulatkan sehingga rata-rata yang dihitung ulang dapat berbeda pada digit terakhir.')
H('LAMPIRAN B\nCATATAN EVALUASI DAN CONTOH DRAF',True)
T(17,'B.1 Isian catatan evaluasi',[4.6,9.4])
B('Contoh fiktif berikut memperlihatkan batas ekstraksi. Perawat menanyakan kapan keluhan mulai dirasakan. Pasien menjawab, “Saya mual sejak pagi.” Informasi yang belum disampaikan tetap ditandai untuk dikonfirmasi.')
T(18,'B.2 Contoh draf pengkajian dari percakapan fiktif',[4.6,9.4])
B('Perawat dapat mengecek kembali ungkapan “sejak pagi” pada transkrip. Draf tidak mengubahnya menjadi jumlah jam karena waktu mulai yang tepat belum diketahui.')
for n,t,kind,level in entries:
 p=P(t+'\t',11,level==1 and kind==0,0,1.05,3 if kind==0 and level==1 else 0,4 if kind==0 else 8);f=p.paragraph_format;f.left_indent=Cm((level-1)*.52);f.right_indent=Cm(.85);f.tab_stops.add_tab_stop(Cm(13.95),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS);field(p,'PAGEREF '+n+' \\h')
 lists[kind]._p.addnext(p._p);lists[kind]=p
D.core_properties.title=title;D.core_properties.author='Tim Kerja Praktik NAWALA'
D.save('laporan.docx')
