import sys,pathlib,json,hashlib,shutil,re
sys.path.insert(0,'docs/.work-speech/lib');sys.stdout.reconfigure(encoding='utf-8')
from docx import Document
from docx.shared import Cm,Pt,RGBColor
R=pathlib.Path(__file__).parent;O=pathlib.Path('Revisi-PA-2026-12-12')
d=Document();sec=d.sections[0];sec.top_margin=sec.bottom_margin=Cm(2);sec.left_margin=sec.right_margin=Cm(2.2)
st=d.styles['Normal'];st.font.name='Calibri';st.font.size=Pt(10.5);st.paragraph_format.space_after=Pt(5)
def p(s):d.add_paragraph(s)
def table(headers,rows):
 t=d.add_table(rows=1,cols=len(headers));t.style='Light Shading Accent 1'
 for c,x in zip(t.rows[0].cells,headers):c.text=x
 for row in rows:
  for c,x in zip(t.add_row().cells,row):c.text=str(x)
 return t
d.add_heading('Catatan audit revisi proyek akhir NAWALA',0)
p('Versi 12 Desember 2026. Sumber hasil utama: laporan 2 Desember 2026, sesuai keputusan pengguna. Dokumen ini mendampingi naskah revisi, bukan hasil eksperimen baru.')
d.add_heading('Perubahan yang sudah disiapkan',1)
for s in ['Abstrak, Bab 4, kesimpulan, grafik, dan lampiran memakai data 2 Desember. Angka lama 18,1% menjadi 13,8% tidak dicampurkan dengan hasil terbaru 9,5% menjadi 7,7%.',
 'Tujuh gambar lama diganti dengan tiga gambar landing page dan empat gambar aplikasi terbaru: masuk, beranda, Bot Hub, dan contoh laporan fiktif. Identitas akun serta daftar sesi disamarkan. Tidak ada rekaman pasien baru atau perubahan data akun.',
 'Contoh kode JSON diganti tabel berbahasa biasa. Penjelasan membedakan struktur dasar draf, format asuhan sembilan lembar, dan kolom yang hanya boleh dilengkapi tenaga kesehatan. Tanda em dash dihapus dari teks revisi.',
 'Nomor pustaka 1–27 dipertahankan; metadata yang salah diperbaiki. Nomor 28 ditambahkan untuk laporan internal sumber data terbaru. Daftar pustaka, manifest, salinan halaman dokumentasi dinamis, dan metadata DOI disertakan agar versi ini dapat ditelusuri.']:p(s)
d.add_heading('Celah yang masih harus ditutup',1)
table(['Prioritas','Temuan','Tindak lanjut'],[
 ['Utama','Belum ada hasil kelengkapan, kesesuaian isi, konsistensi faktual, dan waktu kerja perawat pada dokumentasi akhir.','Uji STT saja dibanding STT dan LLM dengan acuan serta format catatan yang sama. Perbandingan lima korektor menjadi eksperimen pendukung.'],
 ['Utama','Empat peserta memburuk setelah koreksi LLM: 3, 4, 11, dan 14.','Pertahankan transkrip asli, telaah jenis kesalahan, dan laporkan hasil per peserta. Jangan memakai klaim lama “tidak ada yang memburuk”.'],
 ['Utama','Nama audio peserta 12–15 di Drive masih memakai topik lama, sedangkan laporan terbaru menyebut sulit tidur, nyeri lutut, mudah lelah, dan kontrol gula darah.','Buat manifest audio, kode peserta, skenario, tanggal, dan hash berkas. Cocokkan sumber sebelum menyatakan eksperimen dapat direproduksi.'],
 ['Utama','Laporan terbaru menyebut WER; laporan lama mengecualikan kata sambung dan sisipan.','Arsipkan acuan, normalisasi, dan perhitungan substitusi/penghapusan/sisipan. Jangan membandingkan langsung skor kedua protokol.'],
 ['Utama','Nilai p Holm hanya berupa rentang 0,006–0,022 pada laporan.','Lampirkan empat pasangan nilai p, ukuran efek, interval kepercayaan, penanganan nilai sama, dan keluaran uji. Revisi ini tidak menghitung ulang signifikansi.'],
 ['Penting','Label dB lingkungan dan estimasi SNR memiliki makna berbeda. Delapan rekaman tidak memiliki pengukuran lingkungan.','Cantumkan alat, kalibrasi, kondisi jarak, dan metode estimasi; jangan mengubah SNR menjadi ukuran dB SPL ruangan.'],
 ['Penting','Jumlah pemeran per rekaman tidak jelas dari ungkapan “satu peserta membacakan dialog”.','Nyatakan apakah dua orang bercakap atau satu orang memerankan dua peran. Uji diarization dan peran hanya dengan acuan yang sesuai.'],
 ['Penting','Integrasi Mastra pada dokumentasi, pemulihan, ekspor, dan akses data belum dibuktikan oleh uji koreksi.','Lengkapi uji perangkat serta bukti fungsi sebelum menyatakan seluruh alur telah berhasil.'],
 ['Penting','Contoh laporan fiktif memiliki rincian yang lebih banyak daripada cuplikan transkrip empat baris pada kode contoh.','Perlakukan sebagai ilustrasi tampilan. Lengkapi transkrip contoh atau selaraskan isinya sebelum dijadikan bukti konsistensi faktual.'],
 ['Administratif','Sampul sumber menyebut Sarjana Terapan; konteks repositori menyebut D3. Nama penguji dan tanggal tanda tangan masih kosong.','Konfirmasi program studi resmi dan isi hanya berdasarkan dokumen institusi. Revisi mempertahankan identitas sampul yang diberikan.'],
 ['Teknis','Gambar browser tidak membuktikan fungsi mikrofon native Android.','Ambil bukti perangkat Android, versi APK, model STT/LLM, prompt, spesifikasi, dan tanggal tiap eksperimen.']])
d.add_heading('Pemeriksaan angka',1)
p('Tabel peserta pada laporan terbaru ditranskripsikan ke CSV. Perhitungan ulang atas angka yang sudah dibulatkan menghasilkan rata-rata STT 9,45% dan LLM 7,69%, konsisten dengan ringkasan 9,5% dan 7,7%. Terdapat 13 peserta membaik, tiga tetap, dan empat memburuk. Tidak ada pemanggilan ulang layanan STT atau LLM.')
p('SNR meningkat 7,4 dB (19,5 menjadi 26,9), sementara kesalahan STT naik 0,4 poin persentase (9,5 menjadi 9,9). Selisih LLM terhadap STT adalah 1,8 poin persentase. Waktu 3,4 milidetik untuk fuzzy dan 3,7 detik untuk LLM berasal dari gambar jalur penelitian pada halaman 6 sumber, bukan pengukuran baru.')
d.add_heading('Audit keaslian dan identitas pustaka',1)
p('Keaslian di sini berarti keberadaan dan kecocokan metadata dengan penerbit, DOI, arXiv, PubMed, atau lembaga resmi. Pemeriksaan ini bukan sertifikat bebas plagiarisme, bukan audit seluruh isi artikel, dan bukan verifikasi independen data penelitian internal. Identitas sumber ditemukan untuk semua 27 rujukan awal; rincian pasal hukum dan kecocokan setiap klaim masih perlu dibaca pada konteks pemakaiannya.')
rows=[
 [1,'Permenkes 24/2022','Identitas dan status ditemukan di JDIH BPK; tautan resmi ditambahkan.'],
 [2,'Standar Profesi Perawat','Identitas ditemukan di repositori Ditjen Tenaga Kesehatan.'],
 [3,'Permenkes 13/2025','Judul dan nomor cocok pada JDIH BPK; rincian pasal tidak diaudit menyeluruh.'],
 [4,'Instrumen akreditasi 2024','PDF resmi memuat HK.02.02/D/47104/2024.'],
 [5,'Permenkes 26/2021','Judul dan nomor cocok pada JDIH BPK.'],
 [6,'Sasseville dkk.','Judul, penulis, tahun, dan DOI cocok dengan Crossref.'],
 [7,'Jacques dkk.','Judul dan DOI cocok dengan Crossref/JMIR.'],
 [8,'Christof dkk.','DOI dan metadata cocok; publikasi 25 Agustus 2026.'],
 [9,'Zolensky dkk.','DOI cocok. Prosiding PSB 2026; metadata terbit daring Desember 2025. Tahun acara dibedakan dari tanggal publikasi.'],
 [10,'Lukac dkk.','Judul dan DOI cocok dengan Crossref.'],
 [11,'Ellis dkk.','Dikunci ke arXiv v3, 19 Januari 2026; v1 terbit November 2025.'],
 [12,'Naderi dkk.','Judul dan DOI Interspeech cocok dengan Crossref.'],
 [13,'Li dkk.','Judul dan DOI Interspeech cocok dengan Crossref.'],
 [14,'Khatim, Irfan, Arief','Urutan penulis diperbaiki sesuai arXiv. Versi v2 bertanggal 23 Agustus 2025; publikasi pertama 2024.'],
 [15,'Tran dkk.','Judul lama merupakan ringkasan, bukan judul resmi. Diganti sesuai PubMed; volume 2022 dipublikasikan 29 April 2023.'],
 [16,'SATUSEHAT klaim BPJS','Halaman resmi mencantumkan versi 2, 24 Agustus 2026. Salinan halaman disimpan.'],
 [17,'AssemblyAI diarization','Dokumentasi resmi tersedia; salinan halaman disimpan. Tidak membuktikan model eksperimen.'],
 [18,'Radford dkk.','Judul, penulis, volume, halaman, dan tahun cocok pada PMLR.'],
 [19,'Chondhekar dkk.','arXiv v1, 19 Desember 2025; berjenis laporan teknis.'],
 [20,'Moser dkk.','Judul dan DOI JAMIA Open cocok dengan Crossref.'],
 [21,'Pranida dkk.','Judul dan DOI ACL Anthology cocok dengan Crossref.'],
 [22,'Mastra Agents','Berkas dokumentasi resmi tersedia. Tautan main bersifat berubah; salinan teks dan hash disimpan.'],
 [23,'Wang dkk.','Judul dan DOI Interspeech 2021 cocok dengan Crossref.'],
 [24,'Zheng dkk.','Identitas cocok pada arXiv; tautan versi v4 dicantumkan.'],
 [25,'Gao dkk.','Dikunci ke arXiv v5, 27 Maret 2024.'],
 [26,'UU 27/2022','Judul dan nomor cocok pada JDIH BPK; tautan resmi ditambahkan.'],
 [27,'Google Gemini models','Dokumentasi resmi tersedia dan salinan disimpan; katalog terkini bukan bukti ID model saat uji.'],
 [28,'Laporan 2 Desember','Berkas internal ditemukan di folder pengguna; dipakai sebagai sumber hasil, bukan publikasi ilmiah yang ditelaah sejawat.']]
table(['No.','Sumber','Hasil pemeriksaan'],rows)
d.add_heading('Aturan daftar pustaka tetap',1)
p('Gunakan Daftar-pustaka-tetap.txt sebagai versi acuan. Nomor tidak diacak pada penyuntingan bahasa. Metadata diubah hanya jika ada bukti koreksi; sumber baru ditambahkan hanya jika benar-benar dirujuk. Catat alasan perubahan dan simpan versi lama. Untuk arXiv gunakan nomor versi; untuk dokumentasi dinamis simpan tanggal akses dan salinan. Hash pada manifest mendeteksi perubahan berkas, bukan membuktikan kebenaran isinya.')
d.add_heading('Status penyimpanan',1)
p('Revisi disiapkan sebagai berkas Word lokal agar dapat ditinjau dan diunggah ke Google Docs. Dokumen Google asli belum disunting karena belum ada koneksi penyuntingan Google Docs/Drive yang terkonfirmasi. Tidak ada kata sandi atau token akun pada paket hasil.')
d.save(O/'Catatan-Audit.docx')
archive=O/'Bukti-referensi';archive.mkdir(exist_ok=True)
for pattern in ['doi-*.json','reference-*']:
 for f in R.glob(pattern):shutil.copy2(f,archive/f.name)
shutil.copy2(R/'support-1MW7lnPYJaxeUJTCyeVxH9vCnC5mX4XM2.pdf',O/'Sumber-Laporan-2-Desember.pdf')
manifest=json.loads((O/'Manifest-referensi.json').read_text(encoding='utf-8'))
manifest['reference_snapshots']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in archive.iterdir()}
(O/'Manifest-referensi.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(O/'BACA-DULU.txt').write_text('REVISI PROYEK AKHIR NAWALA, 12 DESEMBER 2026\n\n1. PROYEK-AKHIR-Revisi.docx: naskah revisi.\n2. Catatan-Audit.docx: perubahan, celah penelitian, dan pemeriksaan 28 sumber.\n3. Daftar-pustaka-tetap.txt serta Manifest-referensi.json: acuan rujukan yang stabil.\n4. Data-peserta-2-Desember.csv: angka yang disalin dari lampiran sumber terbaru.\n5. Sumber-Laporan-2-Desember.pdf: sumber angka.\n6. Bukti-referensi: metadata DOI dan salinan dokumentasi resmi.\n\nDokumen Google asli belum berubah. Salinan revisi dapat diunggah ke Google Docs; periksa kembali daftar isi dan pemenggalan halaman setelah konversi.\nData uji tidak dijalankan ulang. Tidak ada kredensial akun dalam paket hasil.\n',encoding='utf-8')
print('Audit dan arsip referensi tersimpan.')
