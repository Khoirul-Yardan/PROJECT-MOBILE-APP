import sys,pathlib,re,json,copy,hashlib,csv,io
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from docx.shared import Cm,Pt,Inches
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).parent; O=pathlib.Path('Audit-PA-2026-12-15');O.mkdir(exist_ok=True)
d=Document('Revisi-PA-2026-12-12/NAWALA-Revisi-Final.docx');p=list(d.paragraphs)
def put(i,t):p[i].text=t
def before(i,t,style=None):return p[i].insert_paragraph_before(t,style)
def allparas(doc):
 yield from doc.paragraphs
 for t in doc.tables:
  for row in t.rows:
   for c in row.cells:yield from c.paragraphs
for pp in allparas(d):
 for run in pp.runs:
  if run._r.xpath('.//w:drawing | .//w:pict | .//w:fldChar | .//w:instrText'):continue
  run.text=run.text.replace('PROGRAM STUDI SARJANA TERAPAN','PROGRAM DIPLOMA TIGA').replace('Ketua Program Studi Sarjana Terapan','Ketua Program Studi Diploma Tiga').replace('memperoleh Gelar Sarjana Terapan Komputer (S.Tr.Kom.)','menyelesaikan Program Diploma Tiga Teknik Informatika').replace('memperoleh gelar Sarjana Terapan Komputer','menyelesaikan Program Diploma Tiga Teknik Informatika').replace('Irfan et al.','Khatim et al.').replace('agent Mastra','agen Mastra').replace('proposal proyek akhir','proyek akhir')
abstract='''Dokumentasi percakapan perawat-pasien memerlukan pencatatan informasi yang dapat ditelusuri dan diperiksa sebelum digunakan dalam pelayanan. Transkripsi otomatis dapat mengandung salah dengar, sedangkan pengolahan dengan model bahasa dapat mengubah informasi yang sebenarnya sudah benar. Penelitian ini mengembangkan NAWALA, aplikasi Android berbasis Flutter dan WebView, untuk mendukung otomatisasi dokumentasi percakapan perawat-pasien berbahasa Indonesia. Speech-to-Text (STT) menghasilkan transkrip, kemudian Large Language Model (LLM) membantu koreksi teks dan penyusunan draf pengkajian. Perawat tetap memeriksa serta menyunting draf terhadap transkrip asli sebelum membagikannya kepada dokter. Sistem tidak menetapkan diagnosis, memberikan saran obat, atau merekam ucapan dokter. Telaah dokter berlangsung di luar aplikasi.

Evaluasi yang tersedia mengacu pada laporan internal tanggal 2 Desember 2026 dengan 20 peserta yang membawakan dialog fiktif. Eksperimen membandingkan STT tanpa koreksi dengan lima metode koreksi, yaitu regex, pencocokan persis, koreksi ejaan kontekstual sederhana, pencocokan fuzzy, dan LLM, pada transkrip masukan yang sama. Pengaturan metode dilaporkan ditetapkan menggunakan 60 transkrip pengembangan dengan skenario uji dikeluarkan. LLM dijalankan tiga kali untuk setiap transkrip. Laporan mendefinisikan word error rate (WER) berdasarkan substitusi, penghapusan, dan sisipan; hasil protokol lama yang mengecualikan kata tertentu tidak digabungkan. Dua belas rekaman memiliki label tingkat bunyi lingkungan, sedangkan delapan rekaman lainnya tidak memiliki pengukuran langsung. Estimasi rasio sinyal terhadap derau dari audio dibedakan dari pengukuran bunyi lingkungan.

Rata-rata kesalahan kata yang dilaporkan adalah 9,5% untuk STT tanpa koreksi dan 7,7% untuk LLM, atau turun 1,8 poin persentase. Rata-rata metode regex, pencocokan persis, koreksi ejaan kontekstual sederhana, dan fuzzy masing-masing adalah 9,6%, 10,2%, 9,5%, dan 9,6%. Tabel peserta menunjukkan 13 peserta membaik, tiga tetap, dan empat memburuk setelah koreksi LLM. Praproses meningkatkan estimasi rasio sinyal terhadap derau dari 19,5 menjadi 26,9 dB, tetapi kesalahan STT meningkat dari 9,5% menjadi 9,9%. Dengan demikian, koreksi LLM memberikan hasil rata-rata terendah pada pengujian ini, dengan kebutuhan pemeriksaan manusia yang tetap berlaku. Hasil tersebut belum membuktikan peningkatan kelengkapan, kesesuaian isi, konsistensi faktual, atau efisiensi dokumentasi akhir. Reproduksi WER dan statistik masih memerlukan transkrip acuan, aturan normalisasi, serta keluaran mentah. Temuan simulasi ini belum dapat digeneralisasi sebagai keberhasilan pelayanan klinis.'''
english='''Documenting nurse-patient conversations requires information that can be traced and reviewed before use in care. Automatic transcription may contain recognition errors, while language-model processing may alter information that was already correct. This study develops NAWALA, an Android application based on Flutter and WebView, to support automated documentation of Indonesian nurse-patient conversations. Speech-to-text (STT) produces a transcript, and a large language model (LLM) assists text correction and preparation of an assessment draft. Nurses review and edit the draft against the original transcript before sharing it with physicians. The system does not establish diagnoses, recommend medication, or record physician speech. Physician review takes place outside the application.

The available evaluation follows an internal report dated 2 December 2026 involving 20 participants performing fictional dialogues. The experiment compares uncorrected STT with five correction methods: regular expressions, exact matching, simplified contextual spelling correction, fuzzy matching, and an LLM. All correction methods receive the same input transcripts. Method settings were reportedly established using 60 development transcripts with test scenarios excluded. The LLM was run three times for each transcript. The report defines word error rate (WER) using substitutions, deletions, and insertions; results from the earlier protocol that excluded selected words are not pooled. Twelve recordings have environmental sound-level labels, whereas eight recordings lack direct measurements. Signal-to-noise ratio estimated from audio is distinguished from environmental sound-level measurement.

Reported mean word error is 9.5% for uncorrected STT and 7.7% for LLM correction, a decrease of 1.8 percentage points. Mean errors for regular expressions, exact matching, simplified contextual spelling correction, and fuzzy matching are 9.6%, 10.2%, 9.5%, and 9.6%, respectively. Participant-level results show improvement for 13 participants, no change for three, and deterioration for four after LLM correction. Preprocessing increases estimated signal-to-noise ratio from 19.5 to 26.9 dB, but STT error increases from 9.5% to 9.9%. Thus, LLM correction produces the lowest mean error in this evaluation while still requiring human review. These results do not establish improved completeness, content agreement, factual consistency, or efficiency of final documentation. Reproducing WER and statistical results still requires reference transcripts, normalization rules, and raw outputs. These simulation findings cannot yet be generalized to successful clinical deployment.'''
put(103,abstract.replace('\n\n',' '));put(108,english.replace('\n\n',' '))
put(223,'5. Bagaimana perbedaan kualitas dokumentasi dan waktu penyelesaian antara STT saja dan STT dengan LLM pada sumber serta format catatan yang sama, dan bagaimana hasil perbandingan metode koreksi sebagai eksperimen pendukung?')
put(238,'5. Membandingkan STT saja dengan STT dan LLM berdasarkan WER, kelengkapan, kesesuaian isi, konsistensi faktual, dan waktu proses pada masukan serta acuan yang sama; membandingkan lima metode koreksi sebagai eksperimen pendukung.')
put(236,'3. Mengembangkan koreksi transkrip dan penyusunan draf pengkajian dengan LLM, disertai pengukuran perbaikan maupun kerusakan kata dan pemeriksaan terhadap fakta sumber.')
put(228,p[228].text.replace('seluruh metode tidak boleh menambah, menghapus, atau menyimpulkan isi','instruksi koreksi melarang perubahan fakta, tetapi kepatuhannya tetap harus diukur'))
put(298,'Analisis dirancang berpasangan pada peserta yang sama. Interval kepercayaan 95% diestimasi dengan bootstrap berpasangan [32]; uji peringkat bertanda Wilcoxon [30] digunakan untuk membandingkan pasangan metode, dengan penanganan selisih nol dan nilai sama yang dinyatakan secara eksplisit. Koreksi Holm [31] mengendalikan kesalahan pengujian berganda pada empat perbandingan LLM dengan metode koreksi lainnya. Rincian konfigurasi, nilai p tiap pasangan, interval kepercayaan, dan ukuran efek harus dilampirkan. Laporan 2 Desember hanya memberikan rentang nilai p terkoreksi, sehingga statistik tersebut belum direproduksi pada naskah ini [28].')
put(300,'Retrieval-Augmented Generation (RAG) mengambil rujukan sebelum LLM menyusun jawaban [25]. BM25 merupakan fungsi pemeringkatan berbasis kecocokan istilah [29]. Dokumentasi aplikasi memuat pencarian BM25 pada ringkasan panduan lokal; parameter dan isi indeks harus dicatat untuk versi yang diuji. Fitur ini merupakan pendukung dan tidak menjadi sumber data pasien pada eksperimen koreksi. Keberadaan kutipan tidak menjamin kebenaran jawaban.')
put(314,'5. Evaluasi utama yang dirancang membandingkan dokumentasi STT saja dengan STT dan LLM pada audio serta format akhir yang sama. Kondisi STT saja menggunakan transkrip untuk penyusunan catatan oleh perawat tanpa bantuan LLM; kondisi STT dan LLM menyediakan draf untuk diperiksa perawat. WER dinilai pada lapisan transkrip, sedangkan kelengkapan, kesesuaian isi, konsistensi faktual, dan waktu dinilai pada dokumentasi. Urutan tugas perlu diseimbangkan untuk mengurangi efek belajar. Hasil yang sudah tersedia baru mencakup eksperimen pendukung lima metode koreksi, bukan evaluasi dokumentasi akhir [28].')
put(362,'Data kesehatan termasuk data pribadi spesifik; suara pemeran juga dapat menjadi data pribadi jika orangnya dapat dikenali. Pengolahan memerlukan dasar yang sah, informasi tujuan, serta pengamanan. Untuk peserta anak, persetujuan orang tua atau wali perlu diperhatikan. Sebelum memakai layanan STT/LLM eksternal, peneliti menetapkan peran pengendali dan prosesor, retensi, penghapusan, serta ketentuan transfer lintas negara. Penilaian dampak diperlukan bila pemrosesan termasuk berisiko tinggi. Bukti persetujuan dan pengaturan tersebut belum diverifikasi dalam audit naskah ini [26].')
before(363,'RLS dan enkripsi kredensial merupakan kontrol teknis, bukan bukti kepatuhan menyeluruh. Izin institusi dan penilaian etik diselesaikan sebelum penelitian pelayanan nyata. Draf penelitian bukan otomatis rekam medis resmi; penerapan pada fasilitas pelayanan mengikuti ketentuan pencatatan, hak akses, kerahasiaan, dan integritas rekam medis [1]. Arsip penelitian harus memiliki penanggung jawab serta pembatasan akses, termasuk pada audio simulasi. Durasi retensi penelitian tidak disamakan begitu saja dengan retensi rekam medis fasilitas pelayanan.')
put(368,'Analisis yang tersedia melaporkan rata-rata kesalahan kata, perubahan per peserta, estimasi SNR, dan waktu koreksi. Analisis statistik berpasangan dirancang seperti pada Subbab 2.2.6. Nilai yang belum tersedia tidak diganti dengan perkiraan. Tiga panggilan LLM pada peserta yang sama merupakan pengulangan teknis, bukan tiga peserta independen.')
put(374,'Hasil berikut merupakan evaluasi awal koreksi transkrip. Batas bukti dibedakan dari rencana pengujian dokumentasi akhir.')
before(379,'Jumlah 20 peserta tidak didasarkan pada analisis daya yang terdokumentasi. Naskah dialog tidak otomatis sama dengan ucapan aktual; transkrip acuan perlu diperiksa terhadap audio, termasuk improvisasi, negasi, dan angka. Klaim bahwa skenario uji telah dikeluarkan dari 60 transkrip pengembangan memerlukan manifest pembagian yang dapat diperiksa. Dua puluh pemeran dan tiga pengulangan LLM tidak boleh dihitung sebagai 60 sampel independen.')
# Preserve current online illustrations while using the verified December data revision.
online=Document(R/'naskah-online.docx')
for el in online._element.xpath('.//w:pgMar | .//w:pgSz'):
 for k,v in list(el.attrib.items()):
  if re.fullmatch(r'-?\d+\.\d+',v):el.set(k,str(round(float(v))))
ops=online.paragraphs
captions={}
for i,pp in enumerate(ops):
 m=re.match(r'^Gambar (3\.(?:[5-9]|10|11))\s',pp.text)
 if m and '\t' not in pp.text and not re.search(r'\.{3,}',pp.text):
  prev=ops[i-1]
  if prev._p.xpath('.//a:blip'):captions[m[1]]=(pp.text,prev)
for n in range(5,12):
 key='3.'+str(n); idx=343+2*(n-5)
 if key not in captions:raise ValueError('Missing image '+key)
 title,source=captions[key];target=p[idx-1];target.clear()
 for blip in source._p.xpath('.//a:blip'):
  part=online.part.related_parts[blip.get(qn('r:embed'))]
  from PIL import Image
  im=Image.open(io.BytesIO(part.blob));w,h=im.size
  target.add_run().add_picture(io.BytesIO(part.blob),width=Inches(min(5.3,6.7*w/h)))
 target.alignment=WD_ALIGN_PARAGRAPH.CENTER;target.paragraph_format.keep_with_next=True
 put(idx,title)
put(341,'Gambar 3.5 sampai Gambar 3.11 dipertahankan dari naskah Google yang diunduh pada 15 Desember 2026. Ilustrasi ini menunjukkan tampilan prototipe; keberadaannya tidak membuktikan keberhasilan mikrofon Android, keamanan akses, maupun ketepatan hasil model. Contoh dokumentasi menggunakan data fiktif.')
put(356,'Sumber gambar: naskah Google PROYEK AKHIR, salinan 15 Desember 2026. Bukti gambar dibedakan dari hasil eksperimen dan pengujian fungsional.')
put(358,p[358].text.replace('Gambar 3.11','Gambar 3.9'))
# Restore the chapter-four hierarchy explicitly requested by the supplied book template.
put(387,'4.3 Tempat uji coba');put(388,'Pengujian dilakukan dalam lingkungan simulasi. Rumah Sakit Ahmad Yani Surabaya merupakan konteks rencana studi kasus, bukan lokasi pengambilan data pelayanan nyata yang telah dibuktikan.')
before(389,'4.4 Waktu uji coba','Heading 2');before(389,'Sumber hasil terbaru adalah laporan 2 Desember 2026 [28]. Tanggal laporan dibedakan dari tanggal perekaman dan pemanggilan model; rincian waktu setiap rekaman perlu dilengkapi dari arsip eksperimen.')
before(389,'4.5 Spesifikasi peralatan uji coba','Heading 2')
before(390,'4.6 Hasil eksperimen','Heading 2');put(390,'4.6.1 Hasil praproses audio');p[390].style='Heading 3'
put(393,'4.6.2 Perbandingan metode koreksi');p[393].style='Heading 3';put(406,'4.7 Analisis hasil eksperimen')
before(395,'Tabel menggunakan rata-rata WER per unit (macro-average). Perhitungan ulang STT dari jumlah substitusi, penghapusan, sisipan, dan kata acuan menghasilkan WER gabungan berbobot kata 7,5504%, berbeda dari rata-rata per unit 7,7459%. Perbedaan definisi agregasi ini harus dipertahankan. CSV audit menyediakan pembilang dan penyebut tanpa isi percakapan.')
# The local manifest contradicts the PDF: retain each source's identity and use reproducible
# cached outputs only as exploratory evidence, never as 20 independently recruited humans.
A=json.loads(pathlib.Path('data-penelitian/uji20-aai-20261202/analisis.json').read_text(encoding='utf-8'))
for pp in allparas(d):
 for rr in pp.runs:
  if rr._r.xpath('.//w:drawing | .//w:pict | .//w:fldChar | .//w:instrText'):continue
  rr.text=rr.text.replace('[28]','[33]')
newabs='''Dokumentasi percakapan perawat-pasien memerlukan informasi yang dapat ditelusuri dan diperiksa sebelum digunakan dalam pelayanan. Transkripsi otomatis dapat memuat salah dengar, sedangkan model bahasa dapat mengubah fakta yang sebelumnya benar. Penelitian ini mengembangkan NAWALA, aplikasi Android berbasis Flutter dan WebView, untuk mendukung dokumentasi percakapan perawat-pasien berbahasa Indonesia. Speech-to-Text (STT) menghasilkan transkrip dan Large Language Model (LLM) membantu koreksi serta penyusunan draf. Perawat memeriksa dan menyunting draf terhadap transkrip asli sebelum membagikannya kepada dokter. Sistem tidak menetapkan diagnosis, menyarankan obat, atau merekam ucapan dokter; telaah dokter dilakukan di luar aplikasi.
Audit sumber menemukan perbedaan antara PDF laporan dan arsip eksperimen lokal yang sama-sama bertanggal 2 Desember 2026. Karena hubungan versinya belum dibuktikan, kedua hasil tidak digabungkan. Analisis eksploratif dalam naskah ini memakai arsip lokal yang dapat dihitung ulang, terdiri atas delapan rekaman manusia dan dua belas audio sintetis, sehingga tidak disebut penelitian terhadap dua puluh peserta manusia. Lima metode koreksi dibandingkan pada transkrip STT yang sama: regex, pencocokan persis, koreksi ejaan kontekstual sederhana, pencocokan fuzzy, dan LLM. Pengaturan metode menggunakan data pengembangan dengan pengecualian skenario uji menurut kode eksperimen. Tiga pengulangan LLM diperlakukan sebagai pengulangan teknis, bukan sampel independen. WER dihitung dari substitusi, penghapusan, dan sisipan setelah normalisasi teks. Enam acuan masih berstatus draf dan empat belas berasal dari naskah, sehingga validasi terhadap ucapan aktual belum lengkap.
Pada delapan rekaman manusia, rata-rata WER berubah dari 12,43% menjadi 11,76% setelah koreksi LLM: empat rekaman membaik, satu tetap, dan tiga memburuk. Pada dua belas audio sintetis, rata-rata berubah dari 4,62% menjadi 2,23%. Rata-rata gabungan berubah dari 7,75% menjadi 6,04%, tetapi angka gabungan tidak mewakili dua puluh manusia independen. Praproses mengubah rata-rata WER gabungan dari 7,75% menjadi 7,56%; perbedaan ini tidak menunjukkan bukti kuat perbaikan pada uji yang tersimpan. Penurunan kesalahan transkrip belum membuktikan peningkatan kualitas dokumentasi akhir. Evaluasi utama STT saja dibandingkan STT dan LLM masih memerlukan penilaian kelengkapan, kesesuaian isi, konsistensi faktual, serta waktu kerja perawat dengan format catatan yang setara. Hasil bersifat eksploratif sampai identitas versi data, acuan manual, dan independensi sampel dipastikan.'''
newen='''Documenting nurse-patient conversations requires traceable information that can be reviewed before use in care. Automatic transcription may contain recognition errors, while language models may alter previously correct facts. This study develops NAWALA, an Android application based on Flutter and WebView, to support documentation of Indonesian nurse-patient conversations. Speech-to-text (STT) produces transcripts, and a large language model (LLM) assists correction and draft preparation. Nurses review and edit drafts against the original transcripts before sharing them with physicians. The system does not establish diagnoses, recommend medication, or record physician speech; physician review takes place outside the application.
A source audit identified discrepancies between a PDF report and local experiment files, both dated 2 December 2026. Their version relationship remains unverified, so their results are not pooled. The exploratory analysis presented here uses locally archived outputs that can be recalculated. The dataset comprises eight human recordings and twelve synthetic audio samples, rather than twenty independently recruited human participants. Five correction methods are compared on identical STT transcripts: regular expressions, exact matching, simplified contextual spelling correction, fuzzy matching, and an LLM. According to the experiment code, method settings use development data with test scenarios excluded. Three LLM repetitions are treated as technical replicates, not independent samples. WER is calculated using substitutions, deletions, and insertions after text normalization. Six references retain draft status and fourteen originate from scripts; validation against actual speech is therefore incomplete.
For the eight human recordings, mean WER changes from 12.43% to 11.76% after LLM correction: four recordings improve, one remains unchanged, and three deteriorate. For the twelve synthetic samples, the mean changes from 4.62% to 2.23%. The combined mean changes from 7.75% to 6.04%, but this combined figure does not represent twenty independent people. Preprocessing changes combined mean WER from 7.75% to 7.56%; the archived test does not provide strong evidence of improvement. Reduced transcription error does not establish improved final documentation. The principal comparison of STT alone with STT plus an LLM still requires completeness, content agreement, factual consistency, and nursing-work-time assessments using equivalent note formats. These findings remain exploratory until dataset versions, manual references, and sample independence are established.'''
put(103,newabs.replace('\n',' '));put(108,newen.replace('\n',' '))
put(297,'Hasil pada Bab 4 menggunakan arsip lokal uji20-aai-20261202 yang dapat ditelusuri ke manifest dan keluaran model [33]. PDF laporan 2 Desember [28] menyebut hasil 9,5% menjadi 7,7% dan 20 orang, sedangkan arsip lokal memuat delapan rekaman manusia serta dua belas audio sintetis dengan hasil berbeda. Hubungan versi belum diketahui; angka PDF tidak digabungkan dengan hasil lokal. WER lokal memakai substitusi, penghapusan, dan sisipan setelah normalisasi. Kode mengubah angka menjadi kata, mengabaikan kapitalisasi dan tanda baca, serta membuang daftar tertentu kata pengisi dari kedua sisi. Dampak normalisasi angka desimal, satuan, dan negasi perlu diuji tersendiri.')
put(298,'Analisis berpasangan menggunakan bootstrap 10.000 pengambilan ulang dengan seed 2026 [32], Wilcoxon [30], dan koreksi Holm [31] untuk empat perbandingan LLM terhadap metode koreksi lain. Perhitungan ini mengikuti arsip lokal [33]. Namun, dua belas audio sintetis bukan peserta manusia independen; skenario dan suara dapat saling berkaitan. Nilai p gabungan tidak dipakai sebagai bukti keunggulan klinis atau hasil pada 20 manusia. Unit analisis manusia dan sintetis disajikan terpisah, dan acuan draf harus diverifikasi sebelum inferensi final.')
put(365,'Manifest lokal memuat delapan rekaman manusia dan dua belas audio sintetis [33]. Kode jenis sumber dipertahankan pada Lampiran A. Istilah unit uji dipakai untuk gabungan ini; label kelompok usia dan jenis kelamin pada suara sintetis merupakan label skenario, bukan demografi responden manusia. Jumlah pemeran unik pada delapan rekaman masih perlu dikonfirmasi.')
put(366,'Dua belas audio sintetis memakai kondisi simulasi D35, D50, atau D60; delapan rekaman manusia tidak memiliki pengukuran bunyi lingkungan langsung yang terverifikasi dalam manifest. Kondisi simulasi tidak boleh disajikan sebagai hasil pengukuran ruangan dengan sound level meter. SNR merupakan estimasi dari berkas audio.')
put(367,'Kode menetapkan data pengembangan AssemblyAI dari skenario lama, lalu mengeluarkan skenario tertentu untuk model koreksi yang dipakai pada unit uji. Pengecualian skenario belum membuktikan pemisahan identitas suara sintetis. Model LLM pada arsip adalah gemini-3.1-flash-lite dan model STT yang tercatat adalah universal-2. Ketigapuluh atau enam puluh panggilan teknis tidak menambah jumlah peserta. Tiga keluaran LLM pada setiap unit dirata-rata [33].')
put(375,'Delapan rekaman manusia dan dua belas audio sintetis memiliki distribusi sumber, skenario, dan kondisi berbeda. Rata-rata gabungan tidak dapat digeneralisasi ke populasi perawat-pasien. Perbandingan antarkelompok usia atau jenis kelamin tidak sah sebagai kesimpulan demografis dari label suara sintetis.')
put(376,'Enam referensi berstatus DRAF dan empat belas berstatus NASKAH; belum ada yang berstatus DIVERIFIKASI dalam analisis lokal. Perhitungan ulang dapat konsisten dengan kode tetapi tetap bias jika acuan tidak sesuai ucapan. Verifikasi manual terhadap audio harus mendahului penilaian akurasi final. CSC yang diuji merupakan pendekatan sederhana, bukan keseluruhan keluarga model CSC neural [33].')
put(381,'Bab ini melaporkan analisis eksploratif arsip lokal yang tersedia, bukan hasil rekrutmen 20 peserta manusia. PDF 2 Desember dan arsip lokal berbeda; versi PDF tetap dicatat sebagai sumber historis [28], sedangkan angka tabel berikut mengikuti analisis lokal [33].')
put(385,'Dataset terdiri atas delapan rekaman manusia dan dua belas audio sintetis. Distribusi hasil dipisahkan berdasarkan jenis sumber. Kondisi derau audio sintetis dibentuk pada simulasi dan tidak sama dengan pengukuran dB SPL di ruangan pelayanan.')
put(386,'Kode P02–P05, P07–P10, dan P17–P20 adalah unit sintetis pada manifest lokal. Nama audio di folder Drive tidak cukup untuk membuktikan bahwa berkasnya sama dengan masukan eksperimen. Pemetaan wajib memakai identitas berkas dan hash, bukan mengganti kode atau topik berdasarkan posisi urutan.')
put(388,'Delapan rekaman manusia dan dua belas audio sintetis merupakan data simulasi penelitian. Tidak ada bukti pada arsip yang diperiksa bahwa data berasal dari pelayanan pasien di Rumah Sakit Ahmad Yani Surabaya.')
put(391,'Pada gabungan 20 unit uji, estimasi SNR rata-rata berubah dari 19,615 menjadi 27,115 dB. WER rata-rata berubah dari 7,7459% menjadi 7,5555%, yaitu selisih −0,1904 poin persentase. Arsip memuat interval bootstrap selisih [−0,8012; 0,4094] dan p Wilcoxon 0,5525. Hasil eksploratif ini tidak menunjukkan bukti kuat perbaikan transkripsi; delapan unit membaik, tujuh tetap, dan lima memburuk [33].')
put(394,'Pada gabungan unit, rata-rata WER LLM adalah 6,04%, dibandingkan 7,75% untuk STT tanpa koreksi. Rekaman manusia berubah dari 12,43% menjadi 11,76%, sedangkan audio sintetis dari 4,62% menjadi 2,23%. Hasil sintetis tidak digunakan untuk memperbesar jumlah peserta manusia. Semua angka masih bergantung pada acuan yang belum diverifikasi lengkap [33].')
put(396,'Arsip lokal menyediakan empat perbandingan berpasangan LLM dengan regex, exact, CSC, dan fuzzy. Nilai p Holm berturut-turut adalah 0,02279; 0,00234; 0,02279; dan 0,02279. Angka ini berbeda dari rentang PDF 2 Desember. Statistik gabungan bersifat eksploratif karena independensi sumber sintetis dan validitas acuan belum dipastikan; bukti utama tetap berupa hasil terpisah dan keterbatasannya [33].')
put(398,'Pada delapan rekaman manusia, empat membaik, satu tetap, dan tiga memburuk: N03 (10,42% menjadi 12,96%), N04 (3,85% menjadi 6,59%), serta N06 (4,88% menjadi 7,93%). Dua belas unit sintetis membaik. Pengelompokan membaik/tetap/memburuk pada kode memakai toleransi 0,05 poin persentase [33].')
put(400,'Penilaian kata kritis pada kode menggunakan daftar token negasi dan angka yang terbatas, sehingga tidak menggantikan penilaian makna klinis. Waktu koreksi lokal juga berbeda dari PDF dan tidak sama dengan waktu kerja perawat. Keluaran LLM harus tetap diperiksa terhadap sumber [33].')
put(405,'Sumber Gambar 4.1 dan 4.2: analisis lokal uji20-aai-20261202 [33]. Angka bersifat eksploratif dan memisahkan sumber manusia dari sintetis; belum merupakan hasil tervalidasi pelayanan klinis.')
put(407,'Perbaikan rata-rata LLM lebih besar pada sumber sintetis daripada rekaman manusia. Penggabungan keduanya dapat memberi gambaran yang terlalu optimistis untuk penggunaan nyata. Tiga dari delapan rekaman manusia memburuk. Keunggulan keseluruhan tidak dinyatakan sebelum acuan draf diperiksa dan rancangan sampling dipastikan.')
put(408,'Skenario, suara, jenis sumber, dan kondisi akustik tidak terpisah sebagai variabel eksperimen. Karena itu, pengaruh derau tidak disimpulkan secara kausal. Perubahan SNR tidak langsung menunjukkan perubahan dB SPL lingkungan atau keberhasilan dokumentasi.')
put(413,'2. Analisis eksploratif lokal memakai delapan rekaman manusia dan dua belas audio sintetis. WER rata-rata manusia berubah dari 12,43% menjadi 11,76%, sedangkan sintetis dari 4,62% menjadi 2,23%; angka tersebut belum tervalidasi karena enam acuan masih berstatus draf.')
put(414,'3. Praproses mengubah WER gabungan dari 7,75% menjadi 7,56%, dengan interval selisih yang mencakup nol. Peningkatan estimasi SNR tidak membuktikan peningkatan akurasi yang konsisten.')
put(415,'4. Pada rekaman manusia, empat unit membaik, satu tetap, dan tiga memburuk setelah koreksi LLM. Pengawasan perawat dan penyimpanan transkrip asli tetap diperlukan.')
put(416,'5. Konflik versi antara PDF 2 Desember dan arsip lokal belum terselesaikan. Kualitas dokumentasi akhir, atribusi pembicara, penghematan waktu, integrasi menyeluruh, dan manfaat klinis belum dibuktikan oleh hasil koreksi transkrip ini.')
put(455,'Lampiran mengikuti kode dan jenis sumber pada manifest lokal [33]. Status DRAF berarti acuan belum disahkan; NASKAH juga perlu dicocokkan dengan ucapan aktual. Nomor unit tidak menunjukkan peserta manusia yang berbeda.')
put(457,'N01–N06, L01, dan L02 adalah delapan rekaman manusia; kode P adalah audio sintetis. Jangan menggunakan label usia/jenis kelamin sintetis sebagai demografi manusia. CSV pendamping memuat skor, jumlah kata, S/D/I, jenis sumber, status acuan, dan hash acuan tanpa menyalin isi percakapan.')
def filltable(idx,headers,rows):
 t=d.tables[idx]
 for row in list(t.rows)[1:]:t._tbl.remove(row._tr)
 for c,v in zip(t.rows[0].cells,headers):c.text=v
 for vals in rows:
  for c,v in zip(t.add_row().cells,vals):c.text=str(v)
filltable(7,['Parameter','Keterangan'],[['Sumber','Arsip lokal uji20-aai-20261202; berbeda dari PDF 2 Desember'],['Unit','8 rekaman manusia + 12 audio sintetis'],['Acuan','6 DRAF; 14 NASKAH; belum DIVERIFIKASI'],['STT / LLM','universal-2 / gemini-3.1-flash-lite'],['Pengulangan','3 keluaran LLM per unit; bukan sampel independen']])
filltable(9,['Ukuran','Audio asli','Praproses','Perubahan'],[['Estimasi SNR (dB)','19,615','27,115','+7,500'],['WER gabungan (%)','7,7459','7,5555','−0,1904 poin']])
fmt=lambda x:f'{x:.2f}'.replace('.',',')
base=A['ringkas']['semua']['stt']['rata']
filltable(10,['Metode','WER (%)','Selisih (poin)'],[['STT',fmt(base),'0,00']]+[[m,fmt(v['rata']),fmt(v['rata']-base)] for m,v in A['ringkas']['semua']['met'].items()])
filltable(11,['Sumber','Jumlah unit','Membaik / tetap / memburuk'],[['Manusia','8','4 / 1 / 3'],['Sintetis','12','12 / 0 / 0'],['Gabungan','20','16 / 1 / 3']])
filltable(12,['Aspek','Fuzzy','LLM'],[['Rata-rata waktu koreksi lokal',fmt(A['ringkas']['semua']['met']['fuzzy']['ms'])+' ms',fmt(A['ringkas']['semua']['met']['llm']['ms']/1000)+' detik'],['Interpretasi','Komputasi lokal; bukan waktu kerja perawat','Waktu layanan pada arsip; bukan waktu kerja perawat']])
filltable(13,['No./kode','Jenis sumber','Acuan','STT %','LLM %'],[[str(x['no'])+'/'+x['kode'],x['jenis'],x['status_acuan'],fmt(x['stt']['wer']),fmt(x['met']['llm']['wer'])] for x in A['peserta']])
put(397,'Tabel 4.5 Perubahan hasil LLM menurut jenis sumber');put(456,'Tabel A.1 Identitas unit uji, status acuan, dan WER')
# Replace inherited charts to prevent old numbers surviving inside images.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
for idx in [401,403]:p[idx].clear()
fig,ax=plt.subplots(figsize=(6,3));ax.bar(['Audio asli','Praproses'],[7.7459,7.5555],color=['#476582','#269581']);ax.set_ylabel('WER gabungan (%)');ax.set_ylim(0,10);ax.set_title('Eksploratif: 8 rekaman manusia + 12 sintetis');fig.tight_layout();fig.savefig(R/'praproses-lokal.png',dpi=170);plt.close(fig)
fig,ax=plt.subplots(figsize=(6,3));xx=list(range(2));ax.bar([x-.18 for x in xx],[12.4286,4.6241],width=.36,label='STT');ax.bar([x+.18 for x in xx],[11.7564,2.2320],width=.36,label='STT + koreksi LLM');ax.set_xticks(xx,['8 rekaman manusia','12 audio sintetis']);ax.set_ylabel('WER rata-rata (%)');ax.legend();fig.tight_layout();fig.savefig(R/'sumber-lokal.png',dpi=170);plt.close(fig)
p[401].add_run().add_picture(str(R/'praproses-lokal.png'),width=Inches(5.2));p[403].add_run().add_picture(str(R/'sumber-lokal.png'),width=Inches(5.2));put(402,'Gambar 4.1 WER sebelum dan sesudah praproses, hasil eksploratif');put(404,'Gambar 4.2 WER menurut jenis sumber, hasil eksploratif')
# Remove inherited claim that every unit represents a human, including explanatory tables.
for pp in allparas(d):
 for rr in pp.runs:
  if not rr._r.xpath('.//w:drawing | .//w:pict | .//w:fldChar | .//w:instrText'):
   rr.text=rr.text.replace('20 peserta','20 unit uji').replace('empat peserta','empat unit uji')
   rr.text=rr.text.replace('Dua puluh pemeran dan tiga pengulangan LLM tidak boleh dihitung sebagai 60 sampel independen.','Pengulangan teknis pada unit yang sama tidak boleh dihitung sebagai peserta independen.').replace('bukan hasil rekrutmen 20 unit uji manusia','bukan hasil rekrutmen 20 peserta manusia')
before(378,'Dokumentasi katalog Gemini [27] merupakan rujukan layanan yang dapat berubah. ID model pada hasil penelitian diambil dari arsip pemanggilan, bukan disimpulkan dari daftar model terbaru.')
# References: local guide explicitly asks alphabetical author ordering, despite calling the style IEEE.
refs={int(re.match(r'\[(\d+)\]',pp.text)[1]):re.sub(r'^\[\d+\]\s*','',pp.text) for pp in p[424:452]}
refs[3]=refs[3].replace(', pasal 180–188','')
refs[28]='K. Y. M. Zhorif, “Pengujian 20 Peserta: Alasan, Hasil, dan Jalur Penelitian,” laporan internal proyek akhir, 2 Desember 2026, berkas “Laporan jalur penelitian.pdf”. https://drive.google.com/file/d/1MW7lnPYJaxeUJTCyeVxH9vCnC5mX4XM2/view. Salinan diperiksa 15 Desember 2026. Isi laporan berbeda dari arsip eksperimen lokal; dipertahankan sebagai sumber historis.'
refs[29]='S. Robertson and H. Zaragoza, “The probabilistic relevance framework: BM25 and beyond,” Foundations and Trends in Information Retrieval, vol. 3, no. 4, pp. 333–389, 2009, doi: 10.1561/1500000019.'
refs[30]='F. Wilcoxon, “Individual comparisons by ranking methods,” Biometrics Bulletin, vol. 1, no. 6, pp. 80–83, 1945, doi: 10.2307/3001968.'
refs[31]='S. Holm, “A simple sequentially rejective multiple test procedure,” Scandinavian Journal of Statistics, vol. 6, no. 2, pp. 65–70, 1979. https://www.jstor.org/stable/4615733.'
refs[32]='B. Efron, “Bootstrap methods: Another look at the jackknife,” The Annals of Statistics, vol. 7, no. 1, pp. 1–26, 1979, doi: 10.1214/aos/1176344552.'
refs[33]='K. Y. M. Zhorif, “Arsip eksperimen uji20-aai-20261202,” data penelitian internal NAWALA, 2026. Berkas manifest.json, stt.json, metode.json, dan analisis.json; kode tool/sintesis/uji20_aai.py dan skor.py. Salinan lokal diaudit 15 Desember 2026; hash dan hasil perhitungan pada Verifikasi-data-lokal.json. Berbeda dari PDF laporan 2 Desember; bukan publikasi telaah sejawat.'
keys={1:'Kementerian Kesehatan 2022',2:'Kementerian Kesehatan 2020',3:'Kementerian Kesehatan 2025',4:'Direktorat Jenderal',5:'Kementerian Kesehatan 2021',6:'Sasseville',7:'Jacques',8:'Christof',9:'Zolensky',10:'Lukac',11:'Ellis',12:'Naderi',13:'Li',14:'Khatim',15:'Tran',16:'Kementerian Kesehatan 2026',17:'AssemblyAI',18:'Radford',19:'Chondhekar',20:'Moser',21:'Pranida',22:'Mastra',23:'Wang',24:'Zheng',25:'Gao',26:'Republik Indonesia',27:'Google',28:'Zhorif',29:'Robertson',30:'Wilcoxon',31:'Holm',32:'Efron'}
keys[33]='Zhorif 2026 Arsip';keys[28]='Zhorif 2026 Pengujian'
order=sorted(refs,key=lambda n:keys[n].lower());mapping={old:new for new,old in enumerate(order,1)}
for pp in list(allparas(d)):
 if pp in p[424:452]:continue
 for run in pp.runs:
  if run._r.xpath('.//w:drawing | .//w:pict | .//w:fldChar | .//w:instrText'):continue
  run.text=re.sub(r'\[(\d+(?:\s*,\s*\d+)*)\]',lambda m:'['+', '.join(str(mapping.get(int(x),int(x))) for x in m[1].split(','))+']',run.text)
for pp in p[424:452]:pp._p.getparent().remove(pp._p)
for old in order:
 pp=before(452,f'[{mapping[old]}] '+refs[old]);pp.paragraph_format.space_after=Pt(6);pp.paragraph_format.first_line_indent=Cm(-0.8);pp.paragraph_format.left_indent=Cm(0.8)
(O/'Daftar-pustaka-dan-pemetaan.json').write_text(json.dumps({'rule':'Urutan alfabetis nama penulis sesuai panduan buku, format entri bernomor; bukan urutan kemunculan IEEE murni.','mapping':mapping,'references':[{'old':old,'new':mapping[old],'text':refs[old]} for old in order]},ensure_ascii=False,indent=2),encoding='utf-8')
# Replace obsolete static indexes with fields updated by Word in the rendering step.
def field(pp,code):
 for kind,txt in [('begin',None),(None,code),('end',None)]:
  r=OxmlElement('w:r')
  if kind:
   x=OxmlElement('w:fldChar');x.set(qn('w:fldCharType'),kind)
  else:
   x=OxmlElement('w:instrText');x.set(qn('xml:space'),'preserve');x.text=txt
  r.append(x);pp._p.append(r)
for a,b,code in [(117,166,' TOC \\o "1-3" \\h \\z \\u '),(168,180,' TOC \\t "DaftarGambar,1" \\h \\z '),(182,200,' TOC \\t "DaftarTabel,1" \\h \\z ')]:
 for pp in p[a:b+1]:
  # Preserve section breaks that divide Roman and Arabic page numbering.
  if pp._p.xpath('./w:pPr/w:sectPr'):pp.clear();continue
  pp._p.getparent().remove(pp._p)
 anchor=p[167] if a==117 else p[181] if a==168 else p[201]
 pp=anchor.insert_paragraph_before();field(pp,code)
for style in d.styles:
 if style.type==1:
  style.font.name='Times New Roman';style.font.size=Pt(12)
for pp in allparas(d):
 if pp._p.getparent() is None:continue
 txt=pp.text.strip()
 if pp.style.name=='Normal' and len(txt)>140 and not txt.startswith('['):
  pp.paragraph_format.line_spacing=1.5;pp.paragraph_format.space_after=Pt(0);pp.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
 if pp.style.name=='Heading 1':
  pp.paragraph_format.page_break_before=True;pp.paragraph_format.keep_with_next=True
  for rr in pp.runs:rr.font.size=Pt(14);rr.bold=True
 elif pp.style.name in ['Heading 2','Heading 3']:
  pp.paragraph_format.keep_with_next=True
  if pp.style.name=='Heading 2':pp.text=pp.text.upper()
  for rr in pp.runs:rr.font.size=Pt(12);rr.bold=True
 if re.match(r'^(Gambar|Tabel) \d',txt) or re.match(r'^Tabel [AB]\.',txt):
  pp.style='DaftarGambar' if txt.startswith('Gambar') else 'DaftarTabel'
  pp.paragraph_format.line_spacing=1;pp.paragraph_format.keep_with_next=txt.startswith('Tabel')
  for rr in pp.runs:rr.font.size=Pt(11)
 for rr in pp.runs:rr.font.name='Times New Roman'
for rr in p[108].runs:rr.italic=True
for sec in d.sections:
 nums=sec._sectPr.xpath('./w:pgNumType')
 for n in nums[:-1]:sec._sectPr.remove(n)
 sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.left_margin=Cm(4);sec.right_margin=Cm(3);sec.top_margin=Cm(3);sec.bottom_margin=Cm(3)
settings=d.settings.element
if not settings.xpath('./w:mirrorMargins'):settings.append(OxmlElement('w:mirrorMargins'))
# Remove exported editing comments and generated descriptions, not scientific content.
for el in d._element.xpath('.//w:commentRangeStart | .//w:commentRangeEnd | .//w:commentReference'):el.getparent().remove(el)
for el in d._element.xpath('.//wp:docPr'):
 for k in ['descr','title']:
  if el.get(k) and 'AI-generated' in el.get(k):el.set(k,'Ilustrasi pada naskah proyek akhir NAWALA')
d.save(O/'NAWALA-D3-Revisi-Audit.docx')
text='\n'.join(pp.text for pp in allparas(d));(R/'revised.txt').write_text(text,encoding='utf-8')
validation={'abstract_words':len(p[103].text.split()),'english_words':len(p[108].text.split()),'references':len(refs),'old_result_present':'18,1%' in text,'wrong_degree_present':'Sarjana Terapan' in text,'figures_reused':len(captions),'source_report_sha256':hashlib.sha256((R/'1MW7lnPYJaxeUJTCyeVxH9vCnC5mX4XM2.pdf').read_bytes()).hexdigest()}
(O/'Pemeriksaan.json').write_text(json.dumps(validation,indent=2),encoding='utf-8');print(validation)
