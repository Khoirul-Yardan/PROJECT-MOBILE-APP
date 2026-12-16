import sys,pathlib,re,json,hashlib,copy,csv
sys.path.insert(0,'docs/.work-speech/lib');sys.stdout.reconfigure(encoding='utf-8')
from docx import Document
from docx.shared import Inches,Pt,Cm,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE
R=pathlib.Path(__file__).parent;O=pathlib.Path('Revisi-PA-2026-12-12');O.mkdir(exist_ok=True)
d=Document(R/'original.docx');ps=list(d.paragraphs);ts=list(d.tables)
for el in d._element.xpath('.//w:pgMar | .//w:pgSz'):
 for k,v in list(el.attrib.items()):
  if re.fullmatch(r'-?\d+\.\d+',v):el.set(k,str(round(float(v))))
for name in ['Caption','Heading 1','Heading 2','Heading 3']:
 if name not in d.styles:d.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
if 'Table Grid' not in d.styles:
 style=d.styles.add_style('Table Grid',WD_STYLE_TYPE.TABLE)
 pr=OxmlElement('w:tblPr');borders=OxmlElement('w:tblBorders')
 for side in ['top','left','bottom','right','insideH','insideV']:
  edge=OxmlElement('w:'+side);edge.set(qn('w:val'),'single');edge.set(qn('w:sz'),'4');edge.set(qn('w:color'),'B8BEC4');borders.append(edge)
 pr.append(borders);style.element.append(pr)
def setp(i,text):ps[i].text=text
def remove_range(a,b):
 first,last=ps[a]._p,ps[b]._p
 node=first
 while node is not last:
  nex=node.getnext();node.getparent().remove(node);node=nex
def before(i,text='',style=None):return ps[i].insert_paragraph_before(text,style)
def para(text,style=None):return before(448,text,style)
def table_before(anchor,headers,rows):
 t=d.add_table(rows=1,cols=len(headers));t.style='Table Grid'
 for c,x in zip(t.rows[0].cells,headers):c.text=str(x)
 for row in rows:
  for c,x in zip(t.add_row().cells,row):c.text=str(x)
 ps[anchor]._p.addprevious(t._tbl)
 return t
def caption(anchor,text):return before(anchor,text,'Caption')
def figure(anchor,path,label,width=6.0):
 from PIL import Image
 iw,ih=Image.open(path).size;width=min(width,5.3,7.0*iw/ih)
 p=before(anchor);p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(str(path),width=Inches(width));p.paragraph_format.keep_with_next=True
 caption(anchor,label)
def field(p,instruction):
 r=p.add_run();f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),instruction);r._r.addnext(f)
def clean(text):return text.replace('\u2014',', ').replace('Irfan et al.','Khatim et al.').replace('proposal proyek akhir','proyek akhir')

# Revise the existing manuscript, retaining the identity pages and diagrams.
setp(129,'Penelitian ini mengembangkan NAWALA, aplikasi Android untuk membantu dokumentasi percakapan perawat-pasien berbahasa Indonesia. Speech-to-Text (STT) menghasilkan transkrip, sedangkan Large Language Model (LLM) membantu koreksi dan penyusunan draf yang diperiksa perawat sebelum dibagikan kepada dokter. Sistem tidak menetapkan diagnosis dan tetap mempertahankan transkrip asli. Evaluasi terbaru menggunakan 20 peserta dengan dialog fiktif serta membandingkan lima metode koreksi pada transkrip yang sama. Berdasarkan laporan 2 Desember 2026, rata-rata kesalahan kata turun dari 9,5% pada STT tanpa koreksi menjadi 7,7% setelah koreksi LLM. LLM menghasilkan rata-rata terendah dibandingkan regex (9,6%), exact matching (10,2%), koreksi ejaan kontekstual sederhana (9,5%), dan fuzzy matching (9,6%). Tabel peserta menunjukkan 13 peserta membaik, tiga tetap, dan empat memburuk. Praproses meningkatkan estimasi rasio sinyal terhadap derau dari 19,5 menjadi 26,9 dB, tetapi kesalahan STT berubah dari 9,5% menjadi 9,9%. Temuan ini mendukung koreksi LLM sebagai bantuan yang tetap memerlukan pemeriksaan manusia. Hasil belum membuktikan peningkatan kualitas dokumentasi akhir, ketepatan atribusi pembicara, atau penghematan waktu kerja perawat. Evaluasi langsung pada perangkat dan validasi dokumentasi oleh tenaga kesehatan masih diperlukan.')
setp(134,'This study develops NAWALA, an Android application that supports documentation of Indonesian nurse-patient conversations. Speech-to-text (STT) produces transcripts, while a large language model (LLM) assists correction and draft preparation. Nurses review the output before sharing it with physicians. The system does not establish diagnoses and retains the original transcript. The latest evaluation uses fictional dialogues from 20 participants and compares five correction methods on identical STT inputs. The report dated 2 December 2026 shows that mean word error decreased from 9.5% without correction to 7.7% with LLM correction. The LLM achieved the lowest mean compared with regex (9.6%), exact matching (10.2%), simplified contextual spelling correction (9.5%), and fuzzy matching (9.6%). Participant-level results indicate improvement for 13 participants, no change for three, and deterioration for four. Audio preprocessing increased estimated signal-to-noise ratio from 19.5 to 26.9 dB, while STT error changed from 9.5% to 9.9%. These findings support LLM-assisted correction with human review. They do not yet demonstrate better final documentation, accurate speaker-role attribution, or reduced nursing workload. Device-level evaluation and professional validation of the generated documentation remain necessary.')
setp(185,'Informasi hasil pengkajian menjadi bagian dokumentasi keperawatan dan tidak otomatis merupakan diagnosis medis. Standar Profesi Perawat mengatur kompetensi profesi [2], sedangkan ketentuan pengelolaan tenaga kesehatan menjadi konteks kewenangan pelayanan [3]. Pada penelitian ini, AI hanya menyusun informasi yang dinyatakan dalam percakapan; keputusan klinis tetap berada pada tenaga kesehatan yang berwenang.')
setp(191,'Penelitian ini mengembangkan modul dokumentasi pada NAWALA berbasis Flutter dan WebView. Perawat merekam percakapan, STT menghasilkan transkrip berlabel, lalu draf diperiksa sebelum dibagikan. Mastra dibahas sebagai rancangan pengelolaan proses LLM; pengujian koreksi transkrip pada Bab 4 tidak membuktikan bahwa integrasi Mastra pada modul dokumentasi telah selesai.') if ps[191].text.startswith('Penelitian ini mengembangkan') else None
setp(215,'Penelitian bertujuan mengembangkan dokumentasi percakapan perawat-pasien berbahasa Indonesia yang dapat ditelusuri ke transkrip asli. Kontribusinya adalah integrasi alur perekaman dan pemeriksaan perawat, serta evaluasi koreksi LLM terhadap metode pembanding pada transkrip yang sama. Penelitian tidak mengklaim sebagai yang pertama menggabungkan STT dan LLM. Evaluasi dokumentasi akhir tetap diperlukan karena penurunan kesalahan transkrip belum membuktikan bahwa draf lebih lengkap, benar, atau cepat diselesaikan [11], [15].')
setp(269,'Whisper merupakan contoh perkembangan STT multibahasa [18], sedangkan prototipe ini menggunakan AssemblyAI. Konfigurasi eksperimen menetapkan bahasa Indonesia dan perkiraan dua pembicara [17]. Nama serta versi model yang benar-benar dipakai harus dicatat dari pelaksanaan uji, bukan disimpulkan dari nama penyedianya.')
setp(279,'LLM memperbaiki salah dengar dengan mempertimbangkan konteks [12], [13]. Instruksinya membatasi perubahan fakta, negasi, dan angka. Pengaturan metode ditetapkan dari data pengembangan sebelum pengujian; contoh pada instruksi tidak sama dengan pelatihan ulang bobot model. LLM dijalankan tiga kali untuk melihat variasi hasil. Penilaian dokumentasi dengan model lain dapat menjadi pemeriksaan tambahan, tetapi tetap perlu dibandingkan dengan penilaian manusia [24].')
setp(299,'Bab 4 menggunakan hasil laporan 2 Desember 2026 [28], yang mendefinisikan WER berdasarkan substitusi, penghapusan, dan sisipan. Laporan sebelumnya menggunakan ukuran kata bermakna yang berbeda dan tidak digabungkan dengan hasil terbaru. Agar hasil dapat direproduksi, transkrip acuan, aturan normalisasi, penyebut jumlah kata, dan kode penilaian harus disertakan. Estimasi rasio sinyal terhadap derau (SNR) dari rekaman juga dibedakan dari pengukuran tingkat bunyi lingkungan dalam dB SPL.')
setp(302,'Retrieval-Augmented Generation (RAG) mencari rujukan sebelum LLM menyusun jawaban [25]. Dokumentasi implementasi memuat pencarian BM25 pada ringkasan panduan yang tersedia di aplikasi. Fitur ini bersifat pendukung dan bukan sumber data pasien untuk eksperimen koreksi transkrip. Jumlah sumber, pengaturan pencarian, dan kualitas jawaban perlu diperiksa pada versi yang diuji; keberadaan RAG tidak membuktikan jawaban selalu benar.')
setp(313,'Bab ini menjelaskan rancangan NAWALA, alur dokumentasi, penyimpanan, serta pengujiannya. Fungsi yang tersedia pada prototipe dibedakan dari rencana integrasi dan kemampuan yang belum diuji.')
setp(319,'3. Transkrip asli dipertahankan sebagai sumber pemeriksaan. Koreksi LLM dan fuzzy dibandingkan sebagai metode pengolahan teks; hasil koreksi tidak boleh dianggap selalu benar. Mastra direncanakan untuk mengelola penyusunan draf pengkajian, sedangkan diagnosis dan saran obat tidak menjadi keluaran AI. Jika layanan gagal, perawat tetap dapat menggunakan transkrip yang tersedia.')
setp(331,'Gambar 3.1 menggambarkan rancangan Android, layanan STT, pengolahan LLM, dan Supabase. Flutter menangani fungsi perangkat, sedangkan WebView menyajikan antarmuka. Mastra merupakan bagian rancangan pengelolaan proses LLM dan belum dibuktikan oleh eksperimen koreksi pada Bab 4. Perawat tetap memeriksa hasil sebelum berbagi kepada dokter.')
setp(332,'Alur inti adalah merekam percakapan, menghasilkan transkrip, menyusun draf, lalu memeriksa dan membagikannya. Praproses audio pada laporan eksperimen tidak otomatis membuktikan bahwa langkah yang sama berjalan pada Android. Chat umum, RAG, Papan Komunikasi, dan Anamnesis Terpandu merupakan fitur pendukung. Pada Anamnesis Terpandu, pertanyaan dibacakan dengan TTS dan bukan rekaman ucapan perawat. Verifikasi dokter dilakukan di luar aplikasi.')
setp(335,'Gambar 3.2 menunjukkan rancangan urutan pemrosesan. Langkah praproses dan pengelolaan draf melalui Mastra harus dibuktikan pada perangkat sebelum dinyatakan sebagai alur yang telah teruji. Transkrip asli tetap menjadi sumber pemeriksaan, draf tidak menetapkan diagnosis, dan akses sesi dibatasi pada pemiliknya.')
setp(356,'Gambar 3.5 sampai Gambar 3.11 diperbarui dari situs yang diberikan pada 12 Desember 2026. Landing page menjelaskan tujuan dan alur produk; ilustrasi percakapannya memakai data fiktif. Tangkapan layar browser mendokumentasikan tampilan web, bukan bukti uji mikrofon Android, STT, atau keberhasilan integrasi seluruh alur. Identitas akun dan daftar sesi disamarkan bila terlihat.')
setp(359,'Struktur dasar draf memuat ringkasan, keluhan utama, durasi gejala, riwayat kesehatan, dan hasil anamnesis. Tampilan web terbaru juga menyediakan format laporan asuhan keperawatan sembilan lembar. Bagian yang diambil dari percakapan ditandai dan wajib diperiksa; diagnosis, pemeriksaan fisik, dan perencanaan tetap kosong untuk dilengkapi tenaga kesehatan. Keberadaan format sembilan lembar tidak berarti AI menghasilkan rekam medis lengkap. Tabel 3.4 menjelaskan struktur dasar, sedangkan Gambar 3.11 memperlihatkan lembar pertama contoh fiktif pada format terbaru.')
setp(368,'Pengujian menggunakan dialog perawat-pasien fiktif yang dibawakan 20 peserta berbeda. Pembagian kelompok dan topik mengikuti arsip terbaru pada Lampiran A. Jumlah pemeran dalam setiap rekaman serta label perannya perlu dipastikan dari arsip audio sebelum hasil digunakan untuk menilai pemisahan pembicara.')
setp(369,'Kondisi akustik mengikuti catatan per rekaman pada laporan 2 Desember [28]. Dua belas rekaman memiliki label lingkungan 35, 50, atau 60 dB; delapan lainnya tidak memiliki pengukuran langsung. Label tersebut tidak boleh diganti dengan estimasi SNR atau dianggap sebagai percobaan silang seluruh peserta pada empat tingkat derau.')
setp(370,'Laporan terbaru memakai data pengembangan sebanyak 60 transkrip lama dengan skenario uji dikeluarkan. Aturan, kamus, ambang, dan contoh instruksi ditetapkan sebelum 20 peserta dinilai. Semua metode menerima transkrip STT yang sama; LLM dijalankan tiga kali dan dirata-rata. Daftar pembagian data dan versi pengaturan diperlukan untuk memeriksa pemisahan data pengembangan dan data uji [28].')
setp(373,'Variabel bebas adalah metode koreksi transkrip. Variabel hasil meliputi kesalahan kata, perubahan kata penting, dan waktu koreksi. Audio, transkrip masukan, acuan, dan aturan penilaian dibuat sama untuk perbandingan metode. Tingkat derau serta kelompok peserta dilaporkan sebagai konteks, bukan bukti sebab-akibat. Evaluasi inti dokumentasi membandingkan STT saja dengan STT dan LLM pada kelengkapan, kesesuaian isi, konsistensi faktual, dan waktu kerja perawat. Bagian ini belum selesai pada laporan terbaru.')
setp(379,'Data berasal dari simulasi dan belum mewakili pelayanan rumah sakit. Skenario, usia, suara, dan kondisi akustik tidak sepenuhnya seimbang. Perbedaan hasil antarkelompok tidak dapat langsung dikaitkan dengan usia atau jenis kelamin. Jumlah 20 peserta diperlakukan sebagai pengujian awal, bukan bukti kecukupan statistik untuk semua tujuan.')
setp(380,'Rujukan hasil utama adalah laporan 2 Desember [28]. Versi acuan, normalisasi, pembagian data pengembangan, serta keluaran mentah tiap panggilan perlu diarsipkan agar WER dan uji statistik dapat dihitung ulang. Angka laporan 25 November memakai protokol berbeda dan tidak dicampurkan. CSC yang diuji merupakan pendekatan sederhana dan tidak mewakili seluruh model CSC neural.')

# Replace the old screenshot table with current website evidence.
old=ts[5]._tbl;old.getparent().remove(old)
shots=[('landing-section-0.png','Gambar 3.5 Landing page NAWALA dan tujuan dokumentasi',5.7),('landing-section-1.png','Gambar 3.6 Fitur utama pada landing page',5.7),('landing-section-2.png','Gambar 3.7 Alur dokumentasi pada landing page',5.7),('app-login.png','Gambar 3.8 Halaman masuk aplikasi web',2.8),('app-home.png','Gambar 3.9 Beranda aplikasi; identitas dan riwayat disamarkan',2.8),('app-bots.png','Gambar 3.10 Bot Hub pada aplikasi web',2.8),('app-sample.png','Gambar 3.11 Lembar pertama contoh laporan perawat, data fiktif',4.5)]
fallback=[('app-onboarding.png','Gambar 3.9 Pengenalan asisten pada aplikasi web',2.8),('app-onboarding-2.png','Gambar 3.10 Pengenalan dokumentasi percakapan',2.8),('app-onboarding-3.png','Gambar 3.11 Pengenalan pilihan ruang kerja',2.8)]
for j,(f,label,w) in enumerate(shots):
 if not (R/f).exists() and j>=4:f,label,w=fallback[j-4]
 figure(358,R/f,label,w)
before(358,'Sumber gambar: tangkapan situs landing page dan aplikasi web yang diberikan pengguna, 12 Desember 2026. Gambar 3.9 dan 3.10 diambil dari ruang kerja medis; Gambar 3.11 berasal dari menu contoh laporan dengan data fiktif.','Caption')

# Latest evaluation, transcribed from the participant table in the supplied report.
rows=[
 [1,'Nyeri haid',16.1,11.9,11.9,12.5,11.9,11.9,11.3], [2,'Demam',14.6,9.6,9.6,12.2,9.6,10.9,9.6],
 [3,'Diare',17.0,10.4,10.4,13.2,10.4,11.1,13.0], [4,'Cemas ujian',17.2,3.8,4.9,5.5,3.8,4.4,6.6],
 [5,'Batuk berdahak',16.7,5.7,5.7,6.4,5.7,6.4,3.6], [6,'Batuk',14.4,23.3,23.3,23.3,23.3,23.3,17.8],
 [7,'Nyeri perut',31.6,.6,1.7,.6,.6,.6,.6], [8,'Obat dan rokok',18.9,6.3,6.9,6.3,6.3,5.7,2.9],
 [9,'Menarik diri',12.6,0,0,0,.6,0,0], [10,'Jatuh dan cedera',18.8,8.3,8.3,8.3,8.3,8.3,1.8],
 [11,'Mual saat hamil',16,4.9,4.9,4.9,4.9,5.5,7.9], [12,'Sulit tidur',12.9,17.4,17.4,19.3,17.4,17.4,14.1],
 [13,'Nyeri lutut',31.8,9,9,11,9,9,6], [14,'Mudah lelah',19.4,6.5,6.5,8.7,6.5,8.7,7.6],
 [15,'Kontrol gula darah',12.6,23.6,23.6,23.6,23.6,23.6,17.9], [16,'Batuk',25.2,29.8,29.8,29.8,29.8,28.8,24.2],
 [17,'Nyeri perut',31.2,3,3,3,3,2,1], [18,'Obat dan rokok',17.9,4.5,4.5,4.5,4.5,4.5,3],
 [19,'Menarik diri',12.2,4.9,4.9,4.9,4.9,4.9,2.7], [20,'Jatuh dan cedera',33.1,5.5,5.5,5.5,5.5,5.5,2.2]]
fmt=lambda v: f'{v:.1f}'.replace('.',',')
with (O/'Data-peserta-2-Desember.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['peserta','topik','SNR_dB','STT','Regex','Exact','CSC','Fuzzy','LLM']);w.writerows(rows)
stats={'improved':sum(r[-1]<r[3] for r in rows),'same':sum(r[-1]==r[3] for r in rows),'worse':sum(r[-1]>r[3] for r in rows)}
(O/'Pemeriksaan-angka.json').write_text(json.dumps({'source':'Laporan jalur penelitian, 2 Desember 2026, lampiran; angka dibulatkan pada sumber','participant_counts':stats,'means_from_rounded_rows':{k:sum(r[i] for r in rows)/20 for i,k in enumerate(['STT','Regex','Exact','CSC','Fuzzy','LLM'],3)}},indent=2),encoding='utf-8')
remove_range(384,448)
para('BAB 4\nEKSPERIMEN DAN ANALISIS','Heading 1')
para('Bab ini memakai laporan pengujian 2 Desember 2026 sebagai sumber hasil utama [28]. Angka dari laporan 25 November tidak digabungkan karena definisi penilaian, kondisi rekaman, dan beberapa topik peserta berubah. Pemeriksaan ini mencocokkan angka laporan, bukan menjalankan ulang STT atau LLM.')
para('4.1 Parameter eksperimen','Heading 2')
caption(448,'Tabel 4.1 Parameter eksperimen terbaru')
table_before(448,['Komponen','Keterangan'],[
 ['Peserta','20 orang: 10 remaja dan 10 dewasa; masing-masing kelompok terdiri atas lima perempuan dan lima laki-laki.'],
 ['Data','Satu dialog fiktif per peserta; tidak berasal dari pelayanan pasien nyata.'],
 ['STT','AssemblyAI, bahasa Indonesia, perkiraan dua pembicara.'],
 ['Pembanding','STT tanpa koreksi, regex, exact matching, CSC sederhana, fuzzy, dan LLM.'],
 ['Pengembangan metode','60 transkrip lama; skenario uji dikeluarkan. Daftar pemisahan data perlu dilampirkan.'],
 ['Pengulangan LLM','Tiga panggilan per peserta; hasil dirata-rata.'],
 ['Penilaian','Kesalahan kata menurut definisi WER pada laporan terbaru; pengaturan normalisasi dan acuan perlu diarsipkan.'],
 ['Statistik','Perbandingan berpasangan, bootstrap 95%, Wilcoxon, dan koreksi Holm untuk empat perbandingan, sebagaimana dilaporkan sumber.']])
para('4.2 Karakteristik data dan kondisi akustik','Heading 2')
para('Dua belas rekaman memiliki label kondisi lingkungan 35, 50, atau 60 dB. Delapan rekaman lainnya tidak diukur langsung. Estimasi SNR dihitung dari audio dan tidak boleh dianggap sebagai pengukuran dB SPL ruangan. SNR rata-rata audio asli adalah 19,5 dB. Tabel peserta lengkap disajikan pada Lampiran A.')
para('Topik peserta 12 sampai 15 pada laporan terbaru adalah sulit tidur, nyeri lutut, mudah lelah, dan kontrol gula darah. Nama berkas audio di folder Drive masih memuat topik lama. Pemetaan berkas ke peserta dan skenario perlu disahkan sebelum reproduksi eksperimen; nama berkas saja tidak cukup sebagai bukti kesamaan dataset.')
para('4.3 Tempat, waktu, dan perangkat uji','Heading 2')
para('Pengujian berlangsung dalam lingkungan simulasi. Rumah Sakit Ahmad Yani Surabaya menjadi konteks studi kasus dan belum dinyatakan sebagai lokasi pengumpulan data pelayanan nyata. Tanggal 2 Desember 2026 adalah tanggal laporan, bukan bukti tanggal setiap perekaman.')
caption(448,'Tabel 4.2 Informasi perangkat dan bukti yang masih perlu dilengkapi')
table_before(448,['Komponen','Informasi yang tersedia / perlu dilengkapi'],[
 ['Aplikasi','Prototipe Android Flutter dengan antarmuka web. Tangkapan web terbaru bukan versi perangkat uji.'],
 ['Layanan AI','AssemblyAI dan Gemini. ID model serta parameter setiap panggilan harus mengikuti log eksperimen terbaru.'],
 ['Perangkat rekam','Merek, tipe, mikrofon, OS, serta jarak perlu dicantumkan dari catatan pengambilan audio.'],
 ['Praproses','Dilaporkan sebagai pengurangan derau; versi perangkat lunak dan urutan langkah perlu dilampirkan.'],
 ['Jaringan dan waktu','Waktu koreksi dilaporkan sumber; kondisi jaringan dan spesifikasi komputer belum cukup rinci untuk generalisasi.']])
para('4.4 Hasil praproses audio','Heading 2')
para('Estimasi SNR meningkat sebesar 7,4 dB, tetapi kesalahan kata STT berubah dari 9,5% menjadi 9,9%. Dengan demikian, suara yang lebih bersih menurut indikator tersebut belum menghasilkan transkrip yang lebih tepat. Grafik sumber menunjukkan delapan peserta membaik, sembilan memburuk, dan tiga tetap setelah praproses [28].')
caption(448,'Tabel 4.3 Perbandingan audio asli dan hasil praproses')
table_before(448,['Ukuran','Audio asli','Setelah praproses','Perubahan'],[['Estimasi SNR (dB)','19,5','26,9','Naik 7,4 dB'],['Kesalahan kata STT (%)','9,5','9,9','Naik 0,4 poin persentase']])
para('4.5 Hasil perbandingan metode koreksi','Heading 2')
para('Koreksi diuji pada transkrip dari audio asli. LLM menghasilkan kesalahan rata-rata terendah, yaitu 7,7%. Penurunan terhadap STT tanpa koreksi adalah 1,8 poin persentase. Nilai rata-rata berasal dari angka ringkasan laporan; perhitungan ulang dari tabel peserta yang sudah dibulatkan dapat berbeda pada digit terakhir.')
caption(448,'Tabel 4.4 Kesalahan kata menurut metode koreksi')
table_before(448,['Metode','Kesalahan kata (%)','Selisih dari STT (poin)'],[['STT tanpa koreksi','9,5','0,0'],['Regex','9,6','+0,1'],['Exact matching','10,2','+0,7'],['CSC sederhana','9,5','0,0'],['Fuzzy matching','9,6','+0,1'],['LLM','7,7','-1,8']])
para('Laporan sumber menyebut nilai p setelah koreksi Holm sebesar 0,006 sampai 0,022 untuk perbandingan LLM dengan empat metode lain. Pasangan nilai p, rentang kepercayaan, serta keluaran uji lengkap belum disajikan pada naskah sumber yang dibaca. Karena itu, rentang tersebut diperlakukan sebagai hasil yang dilaporkan penulis, belum sebagai statistik yang telah direproduksi dalam revisi ini.')
caption(448,'Tabel 4.5 Perubahan hasil LLM terhadap STT per peserta')
table_before(448,['Hasil','Jumlah','Nomor peserta'],[['Membaik','13','1, 5, 6, 8, 10, 12, 13, 15, 16, 17, 18, 19, 20'],['Tetap','3','2, 7, 9'],['Memburuk','4','3, 4, 11, 14']])
para('Empat peserta mengalami kenaikan kesalahan setelah koreksi LLM: peserta 3 dari 10,4% menjadi 13,0%; peserta 4 dari 3,8% menjadi 6,6%; peserta 11 dari 4,9% menjadi 7,9%; dan peserta 14 dari 6,5% menjadi 7,6%. Temuan ini menegaskan perlunya menampilkan transkrip asli dan memeriksa hasil koreksi.')
caption(448,'Tabel 4.6 Perbandingan waktu dan batas interpretasi')
table_before(448,['Aspek','Fuzzy','LLM'],[['Kesalahan kata rata-rata','9,6%','7,7%'],['Waktu koreksi yang dilaporkan','3,4 milidetik','3,7 detik'],['Kebutuhan jaringan untuk koreksi','Dapat berjalan lokal','Memerlukan layanan model'],['Batas interpretasi','Lebih cepat pada lingkungan uji; bukan bukti lebih akurat dari STT.','Lebih rendah secara rata-rata, tetapi empat peserta memburuk.']])
para('Sumber melaporkan bahwa tidak ada dari 202 kata penting yang dirusak oleh metode koreksi [28]. Hasil ini hanya berlaku pada daftar dan aturan penilaian yang digunakan. Daftar kata, label acuan, dan penilaian manusia diperlukan sebelum menyimpulkan keamanan klinis. Waktu koreksi tidak sama dengan waktu penyelesaian dokumentasi oleh perawat.')

# Scientific figures generated from the documented numerical results.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':11,'font.family':'DejaVu Sans'})
fig,axes=plt.subplots(1,2,figsize=(9,3.3))
for ax,values,title,unit in [(axes[0],[19.5,26.9],'Estimasi kejernihan audio','SNR (dB)'),(axes[1],[9.5,9.9],'Kesalahan transkripsi','Kesalahan kata (%)')]:
 bars=ax.bar(['Audio asli','Praproses'],values,color=['#51637c','#c19735'],width=.55);ax.set_title(title);ax.set_ylabel(unit);ax.set_ylim(0,max(values)*1.3);ax.spines[['top','right']].set_visible(False)
 for bar,val in zip(bars,values):ax.text(bar.get_x()+bar.get_width()/2,val+.3,fmt(val),ha='center')
fig.tight_layout();fig.savefig(O/'Gambar-4-1.png',dpi=180);plt.close(fig)
figure(448,O/'Gambar-4-1.png','Gambar 4.1 Praproses meningkatkan SNR, tetapi tidak menurunkan kesalahan STT')
fig,ax=plt.subplots(figsize=(9,3.4));vals=[9.5,9.6,10.2,9.5,9.6,7.7];bars=ax.bar(['STT','Regex','Exact','CSC','Fuzzy','LLM'],vals,color=['#68788c']*5+['#256458']);ax.set_ylabel('Kesalahan kata (%)');ax.set_ylim(0,12);ax.spines[['top','right']].set_visible(False)
for b,v in zip(bars,vals):ax.text(b.get_x()+b.get_width()/2,v+.15,fmt(v),ha='center')
fig.tight_layout();fig.savefig(O/'Gambar-4-2.png',dpi=180);plt.close(fig)
figure(448,O/'Gambar-4-2.png','Gambar 4.2 Kesalahan kata rata-rata pada transkrip audio asli')
para('Sumber Gambar 4.1 dan 4.2: diolah dari laporan 2 Desember 2026 [28]. Grafik menampilkan nilai ringkasan tanpa batang ketidakpastian karena nilai interval lengkap belum tersedia.','Caption')
para('4.6 Analisis dan celah evaluasi','Heading 2')
para('Koreksi LLM memberikan manfaat rata-rata terbesar di antara metode yang diuji, tetapi perubahan pada empat peserta menunjukkan bahwa koreksi berbasis konteks juga dapat merusak hasil. Fuzzy lebih cepat dan dapat berjalan lokal, namun rata-ratanya tidak lebih baik daripada STT tanpa koreksi. Oleh karena itu, pemilihannya sebagai cadangan perlu mempertimbangkan pemeriksaan perawat dan tidak didasarkan pada klaim bahwa fuzzy selalu aman.')
para('Praproses meningkatkan estimasi SNR tanpa memperbaiki rata-rata transkripsi. Kondisi lingkungan, skenario, dan peserta tidak sepenuhnya terpisah sebagai variabel eksperimen sehingga pengaruh derau tidak dapat disimpulkan secara kausal. Estimasi SNR juga tidak menentukan langsung tingkat bunyi ruangan.')
para('Celah utama yang tersisa adalah kualitas dokumentasi akhir. Perbandingan STT saja dengan STT dan LLM perlu memakai audio, acuan, dan format catatan yang sama, lalu menilai kelengkapan, kesesuaian isi, konsistensi faktual, dan waktu pemeriksaan perawat. Ketepatan peran pembicara, pemulihan kegagalan, akses data, serta isi hasil ekspor juga memerlukan pengujian tersendiri. RAG tidak termasuk hasil eksperimen ini.')
para('BAB 5\nPENUTUP','Heading 1')
para('5.1 Kesimpulan','Heading 2')
for text in [
 '1. NAWALA menyediakan rancangan dokumentasi percakapan perawat-pasien dengan transkrip yang dapat diperiksa. Hasil eksperimen yang tersedia berfokus pada koreksi transkrip, sehingga keberhasilan seluruh alur dokumentasi belum dapat dinyatakan.',
 '2. Pada laporan terbaru, LLM menurunkan kesalahan kata rata-rata dari 9,5% menjadi 7,7%. Rata-rata ini lebih rendah daripada empat metode koreksi lain. Namun, 13 peserta membaik, tiga tetap, dan empat memburuk; pemeriksaan manusia tetap diperlukan.',
 '3. Praproses meningkatkan estimasi SNR dari 19,5 menjadi 26,9 dB, sedangkan kesalahan STT berubah dari 9,5% menjadi 9,9%. Kenaikan kejernihan tidak membuktikan perbaikan transkripsi.',
 '4. Fuzzy lebih cepat pada lingkungan uji, tetapi tidak menunjukkan penurunan rata-rata kesalahan terhadap STT tanpa koreksi. Penggunaan sebagai cadangan merupakan pilihan implementasi yang masih perlu dievaluasi.',
 '5. Kualitas draf akhir, atribusi pembicara, penghematan waktu perawat, integrasi Mastra, serta manfaat klinis belum terbukti oleh eksperimen ini. Hasil simulasi 20 peserta tidak digeneralisasi menjadi keberhasilan pelayanan nyata.']:para(text)
para('5.2 Saran','Heading 2')
for text in [
 '1. Lengkapi arsip audio, transkrip acuan, identitas versi dataset, pembagian data pengembangan, pengaturan metode, dan hasil mentah tiga panggilan LLM agar perhitungan dapat direproduksi.',
 '2. Selesaikan evaluasi dokumentasi STT saja dibandingkan STT dan LLM pada fakta, kelengkapan, kesesuaian isi, serta waktu kerja perawat. Nilai negasi, angka, dan atribusi peran secara terpisah.',
 '3. Uji alur Android dari perekaman sampai ekspor, termasuk kegagalan jaringan, kehilangan data, serta pembatasan akses antarpengguna. Bedakan hasil uji perangkat dari tampilan web.',
 '4. Tambah variasi peserta dan kondisi akustik dengan rancangan yang memisahkan pengaruh skenario, pembicara, jarak, dan derau. Penggunaan data pelayanan nyata dilakukan setelah izin institusi dan penilaian etik terpenuhi.',
 '5. Pertahankan pemeriksaan perawat, transkrip asli, dan telaah dokter di luar aplikasi. Pengujian RAG serta integrasi tambahan dilakukan terpisah dari eksperimen inti.']:para(text)

# Correct bibliography metadata while preserving existing identifiers.
setp(462,'[14] N. A. Khatim, A. A. Irfan, dan M. M. Arief, “Using LLM for Real-Time Transcription and Summarization of Doctor-Patient Interactions into ePuskesmas in Indonesia: A Proof-of-Concept Study,” arXiv:2409.17054v2, 23 Agustus 2025. https://arxiv.org/abs/2409.17054v2. Versi pertama terbit 25 September 2024.')
setp(463,'[15] B. D. Tran, R. Mangu, M. Tai-Seale, J. E. Lafata, dan K. Zheng, “Automatic speech recognition performance for digital scribes: a performance comparison between general-purpose and specialized models tuned for patient-clinician conversations,” AMIA Annual Symposium Proceedings, vol. 2022, hlm. 1072–1080, 29 April 2023. PMID: 37128439. https://pubmed.ncbi.nlm.nih.gov/37128439/.')
setp(459,'[11] Z. Ellis et al., “WER is Unaware: Assessing How ASR Errors Distort Clinical Understanding in Patient Facing Dialogue,” arXiv:2511.16544v3, 19 Januari 2026. https://arxiv.org/abs/2511.16544v3.')
setp(467,ps[467].text.replace('arXiv:2512.17562,','arXiv:2512.17562v1,').replace('https://arxiv.org/abs/2512.17562.','https://arxiv.org/abs/2512.17562v1.'))
setp(473,ps[473].text.replace('arXiv:2312.10997, 2024','arXiv:2312.10997v5, 27 Maret 2024').replace('https://arxiv.org/abs/2312.10997.','https://arxiv.org/abs/2312.10997v5.'))
setp(472,ps[472].text.replace('arXiv:2306.05685.','arXiv:2306.05685v4. https://arxiv.org/abs/2306.05685v4.'))
setp(449,ps[449].text+' https://peraturan.bpk.go.id/Details/245544/permenkes-no-24-tahun-2022.')
setp(474,ps[474].text+' https://peraturan.bpk.go.id/Details/229798/uu-no-27-tahun-2022.')
setp(466,ps[466].text+' https://proceedings.mlr.press/v202/radford23a.html.')
for i in [450,451,452,453,464,465,470,475]:
 text=re.sub(r'Diakses:?\s*\d+\s+\w+\s+\d{4}\.?','Diakses: 12 Desember 2026.',ps[i].text)
 if 'Diakses' not in text:text+=' Diakses: 12 Desember 2026.'
 setp(i,text)
before(476,'[28] K. Y. M. Zhorif, “Pengujian 20 Peserta: Alasan, Hasil, dan Jalur Penelitian,” laporan internal proyek akhir, 2 Desember 2026, berkas “Laporan jalur penelitian.pdf”. https://drive.google.com/file/d/1MW7lnPYJaxeUJTCyeVxH9vCnC5mX4XM2/view. Salinan diperiksa 12 Desember 2026.')

# Replace appendix data and unclear example code with explanatory tables.
setp(479,'Tabel A.1 mengikuti lampiran laporan 2 Desember 2026 [28]. Angka berupa persentase kesalahan kata yang sudah dibulatkan. SNR adalah estimasi dari audio. Topik peserta mengikuti laporan terbaru dan masih perlu dicocokkan dengan nama berkas audio pada arsip Drive.')
ts[14]._tbl.getparent().remove(ts[14]._tbl)
table_before(483,['No.','Topik','SNR dB','STT %','LLM %'],[[r[0],r[1],fmt(r[2]),fmt(r[3]),fmt(r[-1])] for r in rows])
setp(483,'Peserta 1–5 adalah remaja perempuan, 6–10 remaja laki-laki, 11–15 dewasa perempuan, dan 16–20 dewasa laki-laki. Semua dialog bersifat fiktif. Tabel lengkap keenam metode disertakan pada berkas data pendamping revisi.')
setp(485,'Catatan evaluasi memuat kode rekaman, versi dataset, acuan, metode, model, waktu pemrosesan, status kegagalan, dan lokasi hasil mentah. Data ini digunakan untuk menghubungkan setiap angka dengan sumbernya; bukan klaim bahwa semua kolom sudah menjadi tabel produksi.')
setp(488,'Lima bagian draf dijelaskan dengan bahasa biasa pada Tabel B.2. Isinya merupakan contoh fiktif dan bukan hasil baru dari pengujian model. Kolom yang tidak memiliki sumber ditandai belum disebutkan. Perawat memeriksa draf terhadap transkrip asli sebelum membagikannya.')
setp(489,'Tabel B.2 Contoh isi draf pengkajian, seluruh data fiktif')
for i in range(490,497):ps[i]._p.getparent().remove(ps[i]._p)
table_before(497,['Bagian','Contoh isi'],[['Ringkasan','Pasien melaporkan mual sejak pagi.'],['Keluhan utama','Mual.'],['Durasi gejala','Sejak pagi; waktu tepat belum disebutkan.'],['Riwayat kesehatan','Belum disebutkan.'],['Hasil anamnesis','Informasi lain belum disebutkan dan perlu dikonfirmasi.']])

# Rebuild indexes as Word fields and remove obsolete footnote comments.
remove_range(144,180)
for title,instr in [('DAFTAR ISI','TOC \\o "1-3" \\h \\z \\u'),('DAFTAR GAMBAR','TOC \\t "DaftarGambar,1" \\h \\z'),('DAFTAR TABEL','TOC \\t "DaftarTabel,1" \\h \\z')]:
 before(180,title,'Heading 1');field(before(180),instr)
for name in ['DaftarGambar','DaftarTabel']:
 if name not in d.styles:d.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
 d.styles[name].base_style=d.styles['Caption']
for el in d._element.xpath('.//w:footnoteReference | .//w:commentRangeStart | .//w:commentRangeEnd | .//w:commentReference'):
 el.getparent().remove(el)
def allparas():
 yield from d.paragraphs
 for t in d.tables:
  for row in t.rows:
   for c in row.cells:yield from c.paragraphs
for p in allparas():
 for r in p.runs:
  if r.text and clean(r.text)!=r.text:r.text=clean(r.text)
 if re.match(r'^Gambar \d+\.',p.text.strip()) and len(p.text)<165:p.style=d.styles['DaftarGambar'];p.paragraph_format.keep_with_next=False
 if re.match(r'^Tabel [\dAB]+\.',p.text.strip()):p.style=d.styles['DaftarTabel'];p.paragraph_format.keep_with_next=True
 # Strip automatic chapter numbering before supplying clear explicit headings.
 if p.style.name.startswith('Heading'):
  num=p._p.find('w:pPr/w:numPr',p._p.nsmap)
  if num is not None:num.getparent().remove(num)
  p.paragraph_format.keep_with_next=True
  if p.style.name=='Heading 1':p.paragraph_format.page_break_before=True
for idx,title in [(180,'BAB 1\nPENDAHULUAN'),(248,'BAB 2\nKAJIAN PUSTAKA'),(311,'BAB 3\nDESAIN SISTEM')]:setp(idx,title)
headings={182:'1.1 Latar belakang',198:'1.2 Permasalahan',206:'1.3 Batasan masalah',214:'1.4 Tujuan',223:'1.5 Manfaat',244:'1.6 Sistematika penulisan',252:'2.1 Deskripsi permasalahan',260:'2.2 Teori penunjang',304:'2.3 Penelitian terkait',315:'3.1 Deskripsi solusi',328:'3.2 Perancangan sistem',330:'3.2.1 Arsitektur sistem',338:'3.2.2 Kebutuhan sistem',343:'3.2.3 Diagram aktivitas pemrosesan',347:'3.2.4 Rancangan basis data',355:'3.2.5 Tampilan prototipe NAWALA',358:'3.2.6 Struktur dokumentasi dan aturan pemrosesan',364:'3.2.7 Keamanan dan privasi data',366:'3.2.8 Rancangan pengujian',372:'3.2.9 Variabel dan analisis data'}
for i,text in headings.items():
 setp(i,text);ps[i].style=d.styles['Heading 3' if text.count('.')>=2 else 'Heading 2']
for i in [262,267,271,274,277,280,301,377]:ps[i].style=d.styles['Heading 3']
ps[448].style=d.styles['Heading 1'];ps[476].style=d.styles['Heading 1']
for i in [478,484]:ps[i].style=d.styles['Heading 2']
# Condense redundant blank paragraphs in the body without removing drawings or section boundaries.
body_started=False
for p in list(d.paragraphs):
 if p._p is ps[180]._p:body_started=True
 if body_started and not p.text.strip() and not p._p.xpath('.//w:drawing | .//w:sectPr | .//w:fldSimple | .//w:br'):
  p._p.getparent().remove(p._p)
for name in ['Normal','normal']:
 if name in d.styles:
  st=d.styles[name];st.font.name='Times New Roman';st.font.size=Pt(12);st.paragraph_format.line_spacing=1.15;st.paragraph_format.space_after=Pt(6)
for name in ['Heading 1','Heading 2','Heading 3']:
 st=d.styles[name];st.font.name='Times New Roman';st.font.color.rgb=RGBColor(0,0,0);st.font.size=Pt(14 if name=='Heading 1' else 12)
 # Remove numbering inherited from exported Google Docs styles.
 num=st.element.find('w:pPr/w:numPr',st.element.nsmap)
 if num is not None:num.getparent().remove(num)
for t in d.tables:
 for ri,row in enumerate(t.rows):
  if ri==0:
   repeat=OxmlElement('w:tblHeader');row._tr.get_or_add_trPr().append(repeat)
  for c in row.cells:
   for p in c.paragraphs:
    p.paragraph_format.space_after=Pt(4);p.paragraph_format.line_spacing=1.0
    for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(10)
 for row in t.rows:
  trPr=row._tr.get_or_add_trPr();cant=OxmlElement('w:cantSplit');trPr.append(cant)
settings=d.settings.element;up=OxmlElement('w:updateFields');up.set(qn('w:val'),'true');settings.append(up)
# Ensure all inline artwork fits the academic text area.
for shape in d.inline_shapes:
 scale=min(1, Inches(5.3)/shape.width, Inches(7.0)/shape.height)
 if scale<1:shape.width=int(shape.width*scale);shape.height=int(shape.height*scale)
out=O/'PROYEK-AKHIR-Revisi.docx';d.save(out)
refs=[]
for p in d.paragraphs:
 if re.match(r'^\[\d+\]',p.text):refs.append(p.text)
(O/'Daftar-pustaka-tetap.txt').write_text('VERSI TETAP 12 DESEMBER 2026\nNomor 1–27 dipertahankan. Nomor 28 adalah sumber data internal. Koreksi metadata tidak mengganti identitas sumber.\n\n'+'\n\n'.join(refs),encoding='utf-8')
manifest={'version':'2026-12-12','policy':'Pertahankan identitas dan nomor sumber. Ubah hanya jika ada koreksi terverifikasi atau sumber baru yang benar-benar dirujuk; simpan versi sebelumnya.','references':refs,'artifacts':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [R/'original.docx',R/'support-1MW7lnPYJaxeUJTCyeVxH9vCnC5mX4XM2.pdf',O/'Daftar-pustaka-tetap.txt']}}
(O/'Manifest-referensi.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print('Saved',out,'references',len(refs),'participants',stats)
