from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
src=(ROOT/'.work-uji-pa/revise_stt.py').read_text(encoding='utf8')
src=src.replace("OUT=ROOT/'docs/PAKET-UJI-PA/Rancangan-Pengujian-Khusus-STT-PA.docx'", "OUT=ROOT/'docs/PAKET-UJI-PA/Rancangan-Pengujian-Khusus-STT-PA-Revisi-2.docx'")
src=src.replace("if OUT.exists() and not backup.exists():shutil.copy2(OUT,backup)","# Earlier editions remain available; this edition uses a new filename.")
src=src.replace('Kebisingan dalam dBA, jarak mikrofon dalam sentimeter, bahasa, dan durasi rekaman merupakan data kondisi pengujian.', 'Kebisingan dalam dBA (desibel berbobot A, yaitu ukuran tingkat suara yang memperhitungkan kepekaan pendengaran manusia), jarak mikrofon dalam sentimeter, bahasa, dan durasi rekaman merupakan data kondisi pengujian.')
start=src.index("newpage('Desibel dan data kondisi yang diukur')")
end=src.index("newpage('Pelaksanaan dan bentuk hasil penelitian')")
replacement='''newpage('Arti istilah suara yang digunakan')
p('Istilah berikut dipakai untuk menjelaskan keadaan audio. Tidak semuanya harus dihitung pada pengujian awal. Untuk memulai, utamakan kondisi ruang, jarak, serta hasil transkrip; tambahkan angka kebisingan jika alatnya tersedia.')
table(['Istilah','Arti sederhana','Contoh dan penggunaannya'],[
('dB (desibel)','Satuan logaritmik untuk menyatakan perbandingan tingkat/daya suara; acuan pengukurannya harus jelas.','Jangan menulis “50 dB” tanpa menjelaskan apa yang diukur dan dengan alat apa.'),
('dBA atau dB(A) (desibel berbobot A)','Tingkat suara dengan pembobotan frekuensi yang mendekati kepekaan telinga manusia.','Dipakai untuk mencatat kebisingan lingkungan dekat mikrofon. Nilai lebih besar berarti tingkat suara berbobot A lebih tinggi.'),
('LAeq (tingkat suara setara berbobot A)','Satu nilai yang mewakili energi suara selama interval tertentu; bukan rata-rata aritmetika bacaan dBA.','Misalnya LAeq selama 30 detik sebelum dialog, saat kedua pemeran diam.'),
('SNR (Signal-to-Noise Ratio; perbandingan sinyal terhadap bising)','Perbandingan daya suara yang ingin dikenali dengan daya suara pengganggu. Biasanya dinyatakan dalam dB.','SNR lebih tinggi berarti ucapan lebih dominan terhadap bising. Tidak sama dengan tingkat bising ruangan dalam dBA.'),
('Noise (suara pengganggu)','Suara selain ucapan target, misalnya kipas, troli, atau bunyi alat.','Catat sumbernya; dua lingkungan dengan dBA sama belum tentu sama sulit bagi STT.'),
('Reverberasi (dengung akibat pantulan)','Suara memantul dan bertahan di ruangan.','Ruangan kosong berdinding keras bisa lebih bergema walaupun tidak ramai.')],[4,6.1,6.5])
head('Contoh angka agar tidak tertukar')
p('Contoh hipotetis: ruang A terukur 45 dBA dan ruang B 65 dBA. Itu berarti tingkat suara berbobot A di ruang B lebih tinggi. Angka ini bukan hasil pengukuran kita, bukan standar poli/IGD, dan bukan batas kelulusan STT.')
p('Pada audio campuran terkontrol, SNR 10 dB berarti daya ucapan 10 kali daya bising; SNR 20 dB berarti 100 kali. Rumusnya: SNR = 10 × log₁₀(daya ucapan ÷ daya bising). Perhitungan memerlukan sumber ucapan dan bising yang dapat dipisahkan dengan metode yang jelas. Jangan memperoleh SNR dengan mengurangi dua bacaan dBA sembarang.')
link('LAeq, dBA, kalibrasi dan keterbatasan aplikasi ukur — NIOSH','https://www.cdc.gov/niosh/noise/about/app.html')
link('Contoh pengujian audio dengan SNR berbeda — ASR-GLUE','https://arxiv.org/html/2108.13048v2')

newpage('Contoh situasi poli dan IGD')
p('Contoh berikut adalah kasus simulasi yang masuk akal untuk menjelaskan penggunaan sistem. Kondisi sebenarnya harus diperiksa; nama unit rumah sakit saja tidak menentukan apakah STT akan bagus.')
table(['Situasi contoh','Dialog dan keadaan rekaman','Perkiraan tantangan STT'],[
('Ruang pengkajian poli sedang sepi','Perawat menanyakan keluhan dan durasi. Pasien menjawab dengan suara biasa; pintu tertutup, tidak dekat antrean, HP sekitar 50 cm dari kedua pemeran.','Ucapan lebih mudah dipisahkan dari gangguan. Ini kandidat kondisi mendukung; mutu tetap dibuktikan lewat WER dan atribusi peran.'),
('Poli dekat ruang tunggu yang ramai','Dialog sama, tetapi terdengar panggilan antrean dan percakapan orang lain dari luar.','Kata atau peran bisa tertukar. Poli tidak selalu lebih tenang; lokasi mikrofon dan sumber suara lebih menentukan.'),
('Area pengkajian IGD saat pasien stabil dan sadar','Perawat menanyakan lokasi nyeri dan waktu mulai; ada bunyi alat atau aktivitas di sekitar. Pasien tetap dapat berdialog.','Suara pengganggu yang berubah-ubah dapat menutupi kata pendek, angka, atau negasi. Ini contoh kondisi menantang, bukan skenario resusitasi.'),
('Pasien berbicara pelan, HP terlalu jauh','Bisa terjadi di poli maupun IGD; HP sekitar 100 cm dan jawaban pasien lebih pelan.','Ucapan kurang dominan terhadap bising. Jarak dan pelannya suara berubah bersama, sehingga efek keduanya tidak dapat dipisahkan.')],[4.1,6.6,5.9])
head('Kapan kondisinya lebih mendukung STT?')
p('Ketika ucapan perawat dan pasien terdengar jelas di mikrofon, tidak saling menimpa, mikrofon tidak tertutup, jarak cukup dekat dan konsisten, serta sumber bising tidak mendominasi. Ruang pengkajian poli yang sepi dapat memenuhi kondisi ini; area IGD yang tenang pada waktu tertentu juga dapat memenuhinya. Tidak ada angka dBA tunggal yang menjamin transkrip benar.')
p('Studi di IGD Johns Hopkins melaporkan tingkat suara rata-rata sekitar 61–69 dBA pada lokasi yang diteliti. Angka tersebut memberi konteks bahwa IGD dapat menantang untuk komunikasi; bukan nilai yang otomatis berlaku di rumah sakit kita dan bukan target volume simulasi.')
link('Noise in the adult emergency department of Johns Hopkins Hospital','https://pubmed.ncbi.nlm.nih.gov/17471716/')
note('Untuk PA, lakukan simulasi di ruang latihan. Tidak perlu merekam pasien nyata atau aktivitas IGD. Bunyi kipas hanya mewakili gangguan latar yang stabil, bukan seluruh kerumitan IGD seperti alarm, percakapan banyak orang, dan keadaan darurat.')

newpage('Cara mengambil data tanpa terlalu rumit')
head('Peralatan yang cukup untuk memulai')
p('Satu HP untuk merekam dan menjalankan sistem, meteran/penggaris untuk jarak, kipas atau AC sebagai gangguan yang mudah diulang, naskah dialog fiktif, serta dua pemeran. Pengambilan dapat dilakukan di ruang kelas atau ruang latihan yang bisa dikendalikan. Untuk dataset utama, tetap ikuti rencana tiga pasangan pemeran dan 36 rekaman.')
table(['Langkah praktis','Yang dilakukan'],[
('Mulai dari satu dialog latihan','Misalnya: perawat bertanya keluhan; pasien menjawab mual sejak kemarin sore dan tidak muntah. Ini bahan latihan, bukan hasil utama.'),
('Rekam pada tiga keadaan','Tenang sekitar 50 cm; posisi sama dengan kipas menyala; lalu sekitar 100 cm dengan suara pasien lebih pelan. Pada keadaan ketiga, kembali ke latar tenang agar tidak menambah faktor bising.'),
('Pertahankan hal lain','Pakai ruangan, HP, model STT, dan isi dialog yang sama. Seimbangkan urutan kondisi. Catat posisi/kecepatan kipas agar bisa diulang.'),
('Buat transkrip pembanding','Dengarkan audio, tulis ucapan sebenarnya, periksa bersama penyusun kedua, lalu bandingkan dengan STT mentah.'),
('Isi empat hasil utama','WER; ketepatan peran dan cakupan; kesalahan informasi penting; selisih WER terhadap kondisi tenang.')],[4.2,12.4])
head('Jika ingin mencatat desibel')
p('Pilihan terbaik: pinjam pengukur tingkat suara yang terkalibrasi dari laboratorium. Letakkan dekat mikrofon tanpa menghalanginya; ukur LAeq selama 30 detik sebelum dialog ketika pemeran diam. Catat model alat dan waktu ukur. Durasi 30 detik adalah usulan lokal untuk pilot, bukan standar universal pengukuran rumah sakit; ulangi jika lingkungan berubah.')
p('Jika hanya ada aplikasi pada HP kedua yang belum diverifikasi, tulis hasil sebagai “estimasi kebisingan dari aplikasi”, gunakan alat dan posisi yang sama, dan jangan menganggap nilainya setara alat terkalibrasi. Jika alat tidak tersedia, tulis “tidak diukur” serta deskripsikan sumber bising; mintakan peninjauan pembimbing atas keterbatasan itu sebelum data utama. Jangan mengarang angka desibel.')
head('Yang boleh ditunda')
p('SNR terukur, pencampuran noise khusus, variasi bahasa daerah, tempo khusus, dan rekaman langsung di rumah sakit tidak wajib untuk memulai empat penilaian inti. Penyederhanaan ini mengurangi beban pengambilan data tanpa mengganti referensi manual atau menghapus penilaian kesalahan makna.')
note('Hasil harus disebut pengujian dialog simulasi pada kondisi terkontrol. Jangan menyimpulkan “STT di poli lebih baik daripada IGD” jika kedua unit tidak benar-benar diuji dengan rancangan yang sesuai.')

'''
src=src[:start]+replacement+src[end:]
src=src.replace('Kebisingan dan jarak diukur agar kondisi pengujian dapat dijelaskan.', 'Jarak dicatat dan kebisingan diukur bila alat tersedia; metode serta keterbatasannya dilaporkan agar kondisi pengujian jelas.')
src=src.replace('Sertakan jumlah rekaman berhasil/gagal, jumlah kata referensi, pembilang dan penyebut setiap ukuran.', 'Pada kolom bising, tulis dBA terukur beserta alatnya, atau tandai sebagai estimasi/tidak diukur. Sertakan jumlah rekaman berhasil/gagal, jumlah kata referensi, pembilang dan penyebut setiap ukuran.')
refs='''newpage('Daftar referensi dan tautan')
p('Referensi berikut mendasari metrik, kondisi suara, dan contoh konteks rumah sakit. Tautan dapat diklik. Contoh poli, prosedur latihan, jarak, dan durasi ukur dalam panduan ini adalah adaptasi rancangan PA; bukan hasil pengukuran rumah sakit atau standar baku dari seluruh sumber.')
items=[
('AssemblyAI — Evaluating Pre-recorded STT models','https://www.assemblyai.com/docs/pre-recorded-audio/evaluations','Dasar WER, transkrip acuan, dan normalisasi sebelum penilaian.'),
('AssemblyAI — Speaker Diarization','https://www.assemblyai.com/docs/pre-recorded-audio/label-speakers','Menjelaskan pemisahan kelompok pembicara; pemetaan perawat/pasien memerlukan konteks.'),
('Tran dkk. — Automatic speech recognition performance for digital scribes (AMIA 2022; terbit 2023)','https://scholarlycommons.henryford.com/research_articles/60/','Contoh penelitian yang memisahkan evaluasi transkripsi dan diarization pada percakapan klinis.'),
('Ellis dkk. — WER is Unaware (IWSDS 2026)','https://aclanthology.org/2026.iwsds-1.39/','Dasar perlunya memeriksa perubahan makna, tidak hanya kesalahan kata. Rubrik PA tetap adaptasi lokal.'),
('Feng dkk. — ASR-GLUE (versi 2022)','https://arxiv.org/html/2108.13048v2','Contoh pengujian kebisingan dan penutur, termasuk SNR 15/10 dB serta reverberasi; bukan standar poli/IGD.'),
('NIOSH — Sound Level Meter App','https://www.cdc.gov/niosh/noise/about/app.html','Penjelasan fitur ukur LAeq/dBA, kalibrasi dan keterbatasan pengukuran melalui telepon.'),
('Orellana, Busch-Vishniac, dan West — Noise in the adult emergency department of Johns Hopkins Hospital (2007)','https://pubmed.ncbi.nlm.nih.gov/17471716/','Dasar contoh kebisingan IGD; angka penelitian ini tidak mewakili rumah sakit pengguna.'),
('Naskah Proyek Akhir pengguna','https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit','Acuan 36 dialog, empat aspek STT, batas simulasi dan definisi ketepatan atribusi peran.')]
for title,url,desc in items:
    link(title,url)
    x=p(desc);x.paragraph_format.space_after=Pt(12)
    for run in x.runs:run.font.size=Pt(10)
note('Sumber kebisingan rumah sakit dan NIOSH diperiksa 24 Oktober 2026; sumber metrik juga telah diperiksa saat revisi sebelumnya. Belum ada hasil eksperimen utama yang ditambahkan. Data sintetis lama tetap hanya bukti uji teknis.')

'''
src=src.replace('try:\n    d.save(OUT)',refs+'try:\n    d.save(OUT)')
src=src.replace("OUT=OUT.with_name('Rancangan-Pengujian-Khusus-STT-PA-Revisi.docx')", "OUT=OUT.with_name('Rancangan-Pengujian-Khusus-STT-PA-Revisi-2-Salinan.docx')")
exec(compile(src,str(ROOT/'.work-uji-pa/revise_stt.py'),'exec'))
