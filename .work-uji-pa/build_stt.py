from pathlib import Path
import json, sys, csv, zipfile
ROOT=Path(__file__).resolve().parents[1]
# Reuse only formatting helpers; do not execute or overwrite the earlier guide.
base=(ROOT/'.work-uji-pa/build_guide.py').read_text(encoding='utf8')
exec(base.split("p('PANDUAN PENELITIAN', 'Subtitle')")[0])
OUT=ROOT/'docs/PAKET-UJI-PA/Rancangan-Pengujian-Khusus-STT-PA.docx'
d.core_properties.title='Rancangan Pengujian Khusus STT — Apa yang Diuji dalam PA'
sec.header.paragraphs[0].text='AI HUB  /  PENGUJIAN KHUSUS STT'
sys.path.insert(0,str(ROOT/'web/tests'))
from score_wer import score
data=json.loads((ROOT/'docs/PAKET-UJI-PA/1792634835681594_217c472a-data (1).json').read_text(encoding='utf8'))
t0=next(e['data'] for e in data['events'] if e['stage']=='t0_stt')
refs=['Apa keluhan Anda hari ini','Saya sakit kepala sejak dua hari saya tidak demam','Apakah Anda merasa mual','Tidak mual saya belum minum obat']
scores=[score(r,s['text']) for r,s in zip(refs,t0['segments'])]
total=score(' '.join(refs),t0['plain_text'])
assert total==dict(S=8,D=3,I=0,N=24,WER=11/24)
def pct(x):return f'{x:.2f}'.replace('.',',')

p('BAHAN PENJELASAN KEPADA DOSEN','Subtitle')
d.add_heading('Apa yang diuji\npada STT dalam\nProyek Akhir ini?',0)
p('Rancangan, variabel, metrik, dan contoh hitungan dari arsip yang tersedia','Subtitle')
head('Jawaban singkat')
p('Penelitian menguji kemampuan STT mengubah percakapan simulasi perawat–pasien berbahasa Indonesia menjadi transkrip yang sesuai dengan audio. Pengukuran mencakup kesalahan kata, ketepatan peran pembicara, kesalahan informasi penting, perbedaan kinerja menurut kondisi rekaman, dan waktu pemrosesan. Variasi bahasa diuji sebagai blok tambahan terpisah bila dilaksanakan.')
table(['Yang ditetapkan','Pilihan untuk PA'],[
('Objek','Dialog pengkajian fiktif antara satu pemeran perawat dan satu pemeran pasien.'),
('Bahan utama','12 skenario × 3 kondisi = 36 rekaman manusia; 6 rekaman pilot terpisah.'),
('Pembanding STT','Transkrip manual dari audio yang sama, bukan hasil LLM atau naskah bacaan semata.'),
('Metrik utama','WER; ketepatan atribusi peran sesuai definisi naskah PA.'),
('Pelengkap','Audit negasi/angka/waktu/ketidakpastian, ΔWER, latensi dan kegagalan STT.'),
('Data yang sudah ada','Satu sesi smoke sintetis. Angka waktu adalah data tercatat; contoh WER di sini memakai acuan asumsi.')],[4.1,12.5])
note('24 Oktober 2026 • Draf rancangan untuk ditinjau pembimbing dan tenaga keperawatan. Dokumen ini hanya membahas STT dan atribusi awal; tidak menilai ringkasan LLM. Semua contoh fiktif. Jumlah rekaman merupakan rancangan praktis, bukan bukti kecukupan sampel statistik.')

page(1,'Daftar pengujian yang dipilih')
table(['Apa yang diuji','Yang dihitung','Data yang diperlukan'],[
('1. Ketepatan kata','WER = (S+D+I)/N × 100%. Lebih rendah lebih baik.','STT mentah dan transkrip manual yang telah diperiksa.'),
('2. Peran pembicara','KA = kata cocok berlabel peran benar / kata cocok dapat dinilai × 100%.','Alignment kata dan label acuan perawat/pasien.'),
('3. Informasi penting','Jumlah/proporsi fakta penting salah atau hilang; tambahan tanpa sumber dicatat terpisah.','Anotasi negasi, angka/satuan, waktu, ketidakpastian dari audio.'),
('4. Kondisi rekaman','WER C0/C1/C2 dan selisih terhadap C0 dalam poin persentase.','Rekaman per skenario pada tiap kondisi dan catatan lingkungan.'),
('5. Bahasa/register','WER tiap kelompok bahasa; bukan satu skor “akurasi bahasa”.','Bahan baku/percakapan berpasangan, penutur sama, acuan masing-masing.'),
('6. Waktu dan kegagalan','Detik sampai transkrip siap; jumlah sukses/gagal per percobaan.','Cap waktu, status, attempt_id, durasi audio.')],[4.1,6.7,5.8])
head('Bedakan faktor dengan metrik')
p('Bahasa, kebisingan, jarak, tempo, serta panjang tuturan adalah faktor atau karakteristik data. WER, KA, dan waktu adalah ukuran hasilnya. Contoh pertanyaan yang benar: “Berapa WER STT pada bahasa Indonesia baku dibanding Indonesia percakapan?” Bahasa itu sendiri bukan rumus akurasi.')
head('Mengapa memilih ini?')
p('WER dan penilaian atribusi lazim digunakan pada evaluasi ASR percakapan klinis [R1–R2]. Pengujian kondisi bising memiliki dasar pada studi ketahanan terhadap kesalahan ASR [R3]. Campur kode merupakan masalah ASR tersendiri [R4], tetapi tidak harus dimasukkan ke eksperimen utama PA. Definisi KA dan audit fakta di sini mengikuti/adaptasi protokol lokal, bukan seluruhnya metrik baku dari satu artikel.')
note('Tidak perlu menambah CER, SER, DER, atau WDER sekaligus. DER membutuhkan acuan waktu pembicara dan aturan evaluasi khusus; WDER membutuhkan definisi/alignment yang konsisten. KA pada naskah PA sudah lebih terarah untuk tugas ini dan tidak boleh diberi nama DER.')

page(2,'Data dan skenario yang sesuai pengkajian')
p('Gunakan isi dialog yang tersedia pada NASKAH-SIMULASI.md, lalu tinjau kewajarannya bersama perawat/dosen keperawatan. Yang diuji adalah pencatatan ucapan, bukan penentuan penyakit. [L1–L2]')
table(['Bahan yang sudah ada','Contoh/fokus','Yang diperiksa pada STT'],[
('S01: negasi','“Tidak muntah, tetapi makan saya berkurang.”','Kata tidak dan keluhan lain tidak hilang.'),
('S02: koreksi angka','“Tujuh, eh maksud saya empat sekarang.”','Seluruh koreksi tercatat; STT mentah tidak dinilai seperti ringkasan.'),
('S03: pasien bertanya','Pasien bertanya kepada perawat.','Kalimat tanya tidak otomatis diberi peran perawat.'),
('S04: ketidakpastian','“Saya tidak tahu, belum pernah diperiksa.”','Tidak tahu tidak berubah menjadi tidak ada alergi.'),
('S05–S09','Pengulangan, istilah awam, pembetulan, obat tidak diingat, kronologi.','Kata dan fakta pada ujaran dipertahankan.'),
('S10–S12','Jawaban pendek, interupsi ringan, teach-back, jeda.','Ucapan tidak hilang; diam tidak menghasilkan jawaban rekaan.')],[4.1,6.4,6.1])
head('Tiga kondisi inti: 12 × 3 = 36 rekaman')
table(['Kode','Cara merekam','Makna perbandingan'],[
('C0','Tenang; sekitar 50 cm; suara biasa.','Acuan untuk tiap skenario.'),
('C1','Jarak sama; suara kipas/AC dicatat.','Kondisi bising lapangan. Tidak otomatis setara SNR 10/15 dB.'),
('C2','Sekitar 100 cm; suara pasien lebih pelan.','Kondisi gabungan. Tidak membuktikan efek jarak saja atau volume saja.')],[1.6,7.5,7.5])
p('Gunakan tiga pasangan dewasa; setiap pasangan menjalankan empat skenario pada seluruh kondisi. Seimbangkan urutan C0/C1/C2. Perangkat, posisi mikrofon, model dan pengaturan STT dijaga tetap. Catat durasi dan penyimpangan nyata; tidak perlu memaksa semua dialog sama panjang.')
note('36 rekaman bukan 36 pasien independen. Skenario dan pemeran berulang. Enam pilot menggunakan bahan latihan terpisah dan tidak dimasukkan ke hasil utama.')

page(3,'Bahasa: yang perlu dan yang opsional')
head('Utama: bahasa Indonesia dengan logat alami')
p('Pertahankan bahasa Indonesia pada dialog utama agar sesuai batas naskah PA. Catat ragam bahasa dan logat alami pemeran sebagai karakteristik data. Jangan meminta pemeran meniru aksen, bisikan, atau gangguan bicara. Bila tidak ada penugasan bahasa yang seimbang, rincian menurut ragam bahasa hanya deskriptif, bukan bukti sebab-akibat.')
head('Tambahan paling sederhana: baku vs percakapan')
p('Jika dosen meminta pengujian bahasa, pilih subset yang sudah tersedia: K04–K07 × empat penutur × dua ragam (B0 dan BI) = 32 klip. Ini tambahan terpisah dari 36 dialog. Setiap pasangan memakai fakta dan penutur yang sama serta kondisi tenang. Jumlah ini usulan praktis, belum hasil pengukuran. [L3]')
table(['Ragam','Contoh dari bank yang tersedia','Aturan penilaian'],[
('B0: Indonesia baku','K04: “Saya tidak demam sejak kemarin.”','Bandingkan dengan acuan Indonesia baku dari audio.'),
('BI: Indonesia percakapan','K04: “Saya nggak demam sejak kemarin.”','Kata nggak dipertahankan pada WER leksikal; tidak diganti otomatis menjadi tidak.'),
('JI: campur Jawa–Indonesia','K04: “Saya ora demam sejak wingi.”','Opsional; perlu tinjauan bilingual dan perubahan batas bahasa PA bila dilaksanakan.')],[4,6.8,5.8])
p('Jangan membandingkan keluaran Jawa dengan referensi Indonesia terjemahan. Setiap audio memiliki referensi sesuai ucapan sebenarnya. Kesesuaian makna diperiksa pada audit fakta secara terpisah. Naskah varian BI/JI yang tersedia masih berstatus perlu tinjauan.')
p('Konfigurasi aplikasi memakai language_code=id. Itu adalah pengaturan bahasa, bukan hasil deteksi bahwa seluruh kata sudah benar. Jika JI diuji dengan konfigurasi ini, tulis “kinerja konfigurasi Indonesia pada campur Jawa–Indonesia”, bukan klaim dukungan multibahasa.')
note('Studi Tazakka dkk. membahas Indonesia–Inggris [R4], bukan bukti kinerja Jawa–Indonesia. Dukungan referensi digunakan untuk alasan menguji campur kode; hasilnya tetap harus diukur sendiri. Tempo lambat/cepat dan penekanan kata dapat ditunda agar cakupan awal tidak melebar.')

page(4,'Contoh nyata yang sudah tersedia')
p('Sumber: 1792634835681594_217c472a-data (1).json dan berkas tahapan.csv dengan ID yang sama. Ini satu sesi smoke sintetis, bukan dua sampel. JSON menyatakan pilot, SYNTH-ZIRA-DAVID, audio impor, dan “Not PA data”. [L4]')
table(['Segmen','Peran keluaran aplikasi','Teks STT mentah, tanpa perbaikan'],[(str(i+1),s['speaker'],s['text']) for i,s in enumerate(t0['segments'])],[1.7,4,10.9])
table(['Parameter tercatat','Nilai dan interpretasi'],[
('Model aktual','universal-2, menurut speech_model_used. Nama model lain dalam daftar tidak membuktikan dipakai.'),
('Bahasa','language_code=id; language_reported=Indonesia. Belum merupakan validasi mutu bahasa.'),
('Pembicara','Dua kelompok A/B terdeteksi; empat segmen. Jumlah kelompok tidak membuktikan KA=100%.'),
('Durasi dan waktu','Durasi menurut penyedia 18 detik; elapsed_ms STT=26.150 ms atau 26,150 detik.'),
('Confidence','0,7056885. Ini skor keyakinan layanan, bukan bukti akurasi 70,57%.'),
('Kondisi','Label C0/50 cm ada, tetapi catatan menyebut jarak tidak berlaku karena audio sintetis diimpor.')],[4.3,12.3])
head('Yang belum bisa disimpulkan')
p('Belum ada referensi manual tervalidasi dan label acuan pada dua ekspor tersebut. Karena itu WER, KA, dan tingkat salah informasi penting belum menjadi hasil sah. Tidak tersedia pasangan C1/C2 atau B0/BI untuk menghitung pengaruh kondisi maupun bahasa. Audio sintetis ini juga tidak mewakili pengucapan manusia Indonesia.')
note('Audio sintetis lokal ditemukan pada arsip smoke, tetapi dokumen ini tidak menyatakan telah melakukan verifikasi dengar oleh dua penyusun. Contoh hitungan pada halaman berikut sengaja diberi status ilustrasi.')

page(5,'Contoh hitungan WER dari teks kita')
p('STATUS: ILUSTRASI, BUKAN HASIL AKURASI PA. Hipotesis adalah keluaran STT asli pada Bagian 4. Teks acuan di bawah disusun sebagai ASUMSI untuk mengajarkan hitungan; bukan transkrip manusia yang sudah diverifikasi dari audio. Jangan mengambil acuan dari ringkasan LLM.')
table(['No.','Acuan asumsi untuk ilustrasi','S','D','I','N','WER'],[(str(i+1),r,str(s['S']),str(s['D']),str(s['I']),str(s['N']),pct(s['WER']*100)+'%') for i,(r,s) in enumerate(zip(refs,scores))],[.8,8.6,1,1,1,1,3.2])
head('Cara membaca satu baris')
p('Segmen 1: acuan “apa keluhan anda hari ini” memiliki 5 kata. STT menghasilkan “apa kaluhan anda hariini”. Salah satu alignment minimum adalah: apa→apa; keluhan→kaluhan (S); anda→anda; hari→hilang (D); ini→hariini (S). Maka S=2, D=1, I=0, N=5; WER=3/5×100%=60%.')
head('Hitungan seluruh percakapan ilustrasi')
p('Jumlah substitusi S=8; penghapusan D=3; sisipan I=0; kata referensi N=24. WER = (8+3+0)/24 × 100% = 45,83%. Ini juga cocok dengan alignment teks gabungan. Jangan merata-ratakan empat WER segmen sebagai WER keseluruhan karena panjang segmen berbeda.')
head('Kalau ingin menuliskan “akurasi”?')
p('Gunakan istilah yang jelas: skor word accuracy turunan = 100% − WER = 54,17% untuk ilustrasi ini. Utamakan WER pada laporan. Skor turunan tersebut bukan probabilitas benar, bukan akurasi klinis, dan bukan confidence API. Pada banyak sisipan, WER dapat >100% sehingga skor turunan dapat negatif; jangan dipaksa menjadi 0–100%.')
p('Jumlah kata cocok pada ilustrasi = N−S−D = 13. Proporsi kata referensi cocok = 13/24 = 54,17%. Kesamaan dengan 100−WER terjadi di contoh ini karena I=0; bila ada sisipan, kedua ukuran berbeda.')
note('Hitungan diperiksa memakai web/tests/score_wer.py: lowercase dan tokenisasi kata, tanpa koreksi ejaan atau pemisahan HARIINI/DUAHARI/MINAMOBA. Aturan tie alignment skrip dipertahankan. WER resmi tetap menunggu acuan audio tervalidasi.')

page(6,'Peran dan informasi penting: cara menghitung')
head('Ketepatan atribusi peran (KA), sesuai naskah PA')
p('Lakukan alignment STT–referensi, ambil kata yang cocok dan dapat diberi label acuan, lalu periksa perannya. KA = Wbenar/Wsejajar × 100%. Laporkan cakupan = Wsejajar/N × 100%. Kata salah, hilang, dan tambahan tetap masuk WER; tidak boleh dilupakan hanya karena KA tinggi. [L1]')
p('Contoh bersyarat memakai hitungan ilustrasi tadi: bila semua 13 kata cocok dapat dinilai, lalu 12 diberi peran benar, KA=12/13=92,31%; cakupan=13/24=54,17%. Angka 12 benar ini ASUMSI tambahan, bukan hasil arsip. Dari berkas yang ada kita baru tahu dua kelompok pembicara terdeteksi, belum berapa kata berlabel benar.')
head('Audit informasi penting pada transkrip mentah')
table(['Kategori','Acuan dari bahan kita','Kesalahan yang dicatat'],[
('Negasi','K04: saya tidak demam sejak kemarin.','Tidak hilang/berubah; negasi tambahan dicatat terpisah.'),
('Angka dan koreksi','S02/K07: tujuh, eh maksud saya empat.','Angka atau frasa koreksi salah/hilang. Pada STT mentah keduanya tetap harus tercatat.'),
('Waktu/satuan','K05: batuk sejak dua hari yang lalu.','Dua/hari salah, hilang, atau berubah menjadi satuan lain.'),
('Ketidakpastian','K06: belum tahu apakah punya alergi obat.','Belum tahu berubah menjadi pernyataan pasti.'),
('Atribusi konteks','Perawat bertanya demam; pasien menjawab tidak.','Pertanyaan tercatat sebagai pernyataan pasien atau jawabannya salah peran.')],[3.3,6.8,6.5])
p('Definisikan satu unit sebagai satu fakta/proposisi acuan, bukan jumlah token. Tingkat kesalahan kategori = unit kategori yang salah atau hilang / seluruh unit kategori acuan × 100%. Satu unit dihitung paling banyak sekali dalam kategori yang sama. Kategori bisa beririsan, sehingga jangan menjumlah persentasenya menjadi satu “akurasi”.')
p('Contoh simulasi tambahan: acuan K04 memiliki satu negasi. Jika keluaran buatan menjadi “Saya demam sejak kemarin”, negasi salah/hilang=1/1=100%. Keluaran buatan ini bukan hasil STT yang telah direkam. Bila tidak ada negasi acuan, skornya N/A; negasi tambahan tanpa sumber tetap dicatat sebagai jumlah.')
note('Audit kategori adalah ukuran operasional lokal, bukan klaim metrik keselamatan klinis tervalidasi. Simpan kutipan dan ID tuturan untuk setiap kesalahan. Penilai memeriksa audio; jangan memakai LLM sebagai satu-satunya penilai.')

page(7,'Kondisi, bahasa, waktu, dan normalisasi')
head('Perbandingan kondisi dan bahasa')
p('ΔWER = WER kondisi uji − WER acuan, dalam poin persentase. Contoh aritmetika hipotetis: C0=10%, C1=15% → ΔWER=+5 poin persentase. Ini belum hasil data kita. Gunakan pasangan skenario/pemeran yang sama; semua kegagalan dan pasangan tidak lengkap dilaporkan.')
p('Untuk bahasa, hitung WER gabungan tiap ragam: jumlah S+D+I seluruh klip ragam itu dibagi jumlah N ragam itu. B0 dan BI dapat berbeda jumlah kata; gunakan referensi masing-masing. Laporkan pasangan penutur/bahan dan jumlah data yang dinilai. Jangan menyimpulkan bahasa tertentu lebih baik dari satu kalimat.')
head('Hitungan waktu yang benar-benar tersedia')
p('elapsed_ms STT=26.150 ms → 26,150 detik. Durasi audio menurut penyedia=18.000 ms → 18 detik. Rasio waktu layanan terhadap durasi audio = 26,150/18 = 1,453 kali. Ini rasio latensi alur layanan pada satu smoke test, bukan RTF inferensi murni atau kecepatan pengenalan manusia. Durasi berkas aktual sebaiknya diverifikasi terpisah.')
p('Satu percobaan STT A1 berhasil dari satu percobaan tercatat: 1/1. Penyebut sangat kecil sehingga tidak membuktikan reliabilitas 100% pada populasi. Nilai stt_processing_ms=26.137 ms merupakan timer lain; jangan dicampur dengan elapsed_ms saat membandingkan sesi.')
head('Normalisasi sebelum menghitung WER')
table(['Bagian','Aturan yang dibekukan sebelum uji'],[
('Huruf dan tanda baca','Lowercase; hilangkan tanda baca dan label pembicara/timestamp untuk WER leksikal.'),
('Angka','Jika 4 dan empat dianggap setara, gunakan kamus identik pada acuan/hipotesis. Jaga desimal dan satuan.'),
('Bahasa dan ejaan','Jangan memperbaiki KALUHAN menjadi keluhan sebelum skor. Jangan menerjemahkan Jawa ke Indonesia.'),
('Kata pengisi dan negasi','Tetapkan daftar filler; pertahankan negasi, koreksi dan pengulangan bermakna.'),
('Tidak terdengar/overlap','Tentukan dari audio sebelum melihat skor; laporkan unit/kata yang tidak dapat dinilai dan alasannya.')],[4,12.6])
note('Sukses tetapi teks kosong dengan acuan berisi kata dapat dinilai sebagai semua kata hilang. Gagal API tanpa keluaran diberi WER=N/A dan masuk jumlah kegagalan, bukan WER=0. Confidence tidak menggantikan referensi manusia.')

page(8,'Prosedur dan tabel yang dibawa ke dosen')
table(['Langkah','Bukti yang dihasilkan'],[
('1. Tinjau skenario','Perawat/dosen memeriksa kewajaran bahasa pengkajian; catat tanggal dan versi.'),
('2. Pilot lalu bekukan','Enam dialog pilot; tetapkan perangkat, model, bahasa, request, urutan, normalisasi dan aturan retry.'),
('3. Rekam data utama','36 dialog; audio asli yang persis dikirim, hash, metadata, persetujuan dan kode pemeran.'),
('4. Buat acuan','Dua penyusun mendengarkan independen; transkrip, batas tuturan, peran, fakta; selesaikan perbedaan.'),
('5. Jalankan STT','Simpan respons mentah dan timer sebelum koreksi/relabel LLM. Simpan semua percobaan, jangan pilih hasil terbaik.'),
('6. Hitung dan periksa','S/D/I/N; KA dan cakupan; audit informasi penting; waktu dan kegagalan. Tambahan bahasa dipisahkan.')],[3.7,12.9])
p('Satu audio dialog diproses utuh; analisis per tuturan dilakukan sesudahnya. Tuturan bukan potongan yang ditentukan tanda baca STT. Klip bahasa satu penutur merupakan konfigurasi komponen terpisah tanpa memaksa dua pembicara. Simpan seluruh arsip pada lokasi privat.')
head('Format hasil utama — belum diukur')
table(['Kondisi','Rencana','Valid/gagal','S/D/I/N','WER','KA; cakupan'],[
('C0','12','—','—','—','—'),('C1','12','—','—','—','—'),('C2','12','—','—','—','—')],[1.7,2.1,3,3.9,2,3.9])
p('Tambahkan tabel terpisah untuk jumlah salah/hilang negasi, angka, waktu, ketidakpastian; serta median/IQR waktu STT. Bila blok bahasa dijalankan, tampilkan B0 dan BI dengan jumlah klip/kata/penutur dan WER masing-masing. Simpan hasil per skenario agar kesalahan tidak tertutup nilai gabungan.')
head('Kalimat siap digunakan saat menjelaskan')
p('“Pada bagian STT, saya menguji ketepatan transkripsi dialog simulasi perawat–pasien berbahasa Indonesia. Saya membandingkan keluaran mentah dengan transkrip manual menggunakan WER, menilai atribusi peran dan kesalahan informasi penting, lalu membandingkan hasil pada kondisi tenang, bising, serta suara lebih pelan dan jauh. Waktu proses juga dicatat. Uji ragam bahasa merupakan tambahan terpisah. Data sintetis yang ada baru untuk uji teknis dan contoh hitungan, belum hasil utama.”')

page(9,'Pemetaan referensi dan batas kesimpulan')
p('Sumber daring diperiksa 24 Oktober 2026. Referensi memberi dasar metode; tidak otomatis menetapkan jumlah sampel, ambang WER baik, atau membuktikan skenario sudah umum dipakai perawat. Kewajaran skenario perlu peninjauan tenaga keperawatan.')
sources=[
('R1 • AssemblyAI, Evaluating Pre-recorded STT models.','https://www.assemblyai.com/docs/pre-recorded-audio/evaluations','Dasar WER dan normalisasi. Dokumentasi vendor; bukan standar akurasi klinis.'),
('R2 • Tran, B. D., dkk. Automatic speech recognition performance for digital scribes. AMIA Annual Symposium Proceedings 2022, 1072–1080; dipublikasikan 2023.','https://scholarlycommons.henryford.com/research_articles/60/','Evaluasi kata dan diarization pada 36 percakapan. Bahasa, penutur, dan model berbeda; angka WER studi ini bukan target PA.'),
('R3 • Feng, L., dkk. ASR-GLUE: A New Multi-task Benchmark for ASR-Robust Natural Language Understanding. arXiv:2108.13048v2, 2022.','https://arxiv.org/html/2108.13048v2','Dasar pengujian variasi kebisingan/penutur. C0/C1/C2 PA adalah adaptasi lokal, bukan replikasi studi.'),
('R4 • Tazakka, R. V. M., dkk. Indonesian-English Code-Switching Speech Recognition Using the Machine Speech Chain Based Semi-Supervised Learning. SIGUL 2024, 143–148.','https://aclanthology.org/2024.sigul-1.18/','Dasar campur kode sebagai faktor ASR. Tidak membuktikan kinerja Jawa–Indonesia atau AssemblyAI.'),
('R5 • AssemblyAI, Speaker Diarization.','https://www.assemblyai.com/docs/pre-recorded-audio/label-speakers','Kelompok pembicara dan utterances. Label A/B tidak otomatis berarti perawat/pasien.'),
('L1 • Naskah PA pengguna, terutama 2.2.5, 3.2.12–3.2.14, dan Tabel 4.3.','https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit','Dasar desain 36 rekaman, bahasa Indonesia, WER, dan KA pada kata cocok. Telah dibaca pada penyusunan panduan sebelumnya.'),
('L2 • Paket lokal percakapan.','docs/PAKET-UJI-PA/README.md; NASKAH-SIMULASI.md; manifest-rekaman.csv','Bahan dialog fiktif, belum pengesahan kewajaran klinis.'),
('L3 • Paket lokal tuturan.','docs/PAKET-UJI-PA/UJI-PER-KALIMAT/bank-kalimat.csv; varian-bahasa.csv; README.md','Sumber K04–K07/B0/BI/JI; subset 32 klip adalah usulan praktis lokal.'),
('L4 • Arsip contoh dan skrip hitung.','docs/PAKET-UJI-PA/1792634835681594_217c472a-data (1).json\ndocs/PAKET-UJI-PA/1792634835681594_217c472a-tahapan.csv\nweb/tests/score_wer.py','Teks hipotesis dan timer nyata; acuan pada contoh WER masih asumsi. CSV pendamping diberi status ilustrasi.')]
for title,url,desc in sources:
    x=p(title);x.paragraph_format.space_after=Pt(2)
    for r in x.runs:r.bold=True;r.font.size=Pt(9)
    x=p(url);x.paragraph_format.space_after=Pt(2)
    for r in x.runs:r.font.size=Pt(8);r.font.color.rgb=RGBColor.from_string('235F8B')
    x=p(desc);x.paragraph_format.space_after=Pt(7)
    for r in x.runs:r.font.size=Pt(9)
note('Tidak ada angka hasil utama yang dibuat. Tidak mengubah batas objek rekaman, aplikasi, atau naskah PA daring. Pilihan blok bahasa, kecukupan sampel, dan aturan penilaian dibekukan setelah tinjauan pembimbing/pilot.')
d.save(OUT)
csvout=OUT.with_name('Contoh-Hitungan-WER-ILUSTRASI-BUKAN-HASIL-PA.csv')
with csvout.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['status','segmen','acuan_asumsi_belum_diverifikasi','hipotesis_STT_asli','S','D','I','N','WER_persen'])
    for i,(r,s,sc) in enumerate(zip(refs,t0['segments'],scores),1):w.writerow(['ILUSTRASI_BUKAN_HASIL_PA',i,r,s['text'],sc['S'],sc['D'],sc['I'],sc['N'],round(sc['WER']*100,6)])
    w.writerow(['ILUSTRASI_BUKAN_HASIL_PA','GABUNGAN',' '.join(refs),t0['plain_text'],8,3,0,24,round(total['WER']*100,6)])
assert zipfile.ZipFile(OUT).testzip() is None
print(OUT);print(csvout);print('WER illustration',total,'Tables',len(d.tables))
