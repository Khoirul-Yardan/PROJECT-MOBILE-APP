import pathlib,json,sys,hashlib,shutil,re,csv
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from docx.shared import Cm,Pt
R=pathlib.Path(__file__).parent;O=pathlib.Path('Audit-PA-2026-12-15');O.mkdir(exist_ok=True)
refs=json.loads((O/'Daftar-pustaka-dan-pemetaan.json').read_text(encoding='utf-8'))
note='''# Audit naskah NAWALA — 15 Desember 2026

Status: belum layak dinyatakan final secara ilmiah. Naskah revisi telah disiapkan untuk ditinjau, tetapi konflik sumber data dan validasi acuan memerlukan penyelesaian berbasis bukti. Dokumen Google asli serta PDF sumber tidak diubah.

## Cakupan dan keputusan

Dokumen Google PROYEK AKHIR diunduh sebagai TXT, DOCX, dan PDF (64 halaman). Struktur folder Drive ditelusuri; 34 PDF/Word diunduh dan diekstrak untuk pemeriksaan bagian relevan, termasuk 17 berkas pada folder DaftarPustaka, tujuh dokumen inti, template buku, template proposal/progres, serta dokumen konsep dan kebutuhan produk. Ini bukan klaim telah memeriksa visual setiap halaman seluruh lampiran. APK, video, audio, gambar progres, dan Google Docs progres hanya diinventarisasi; tidak seluruhnya diuji, didengarkan, atau diperiksa isinya. Kredensial dan isi percakapan tidak disalin ke keluaran audit.

Pengguna mengonfirmasi jenjang D3 serta meminta penyesuaian dengan data terbaru dan metodenya. Template buku yang tersedia berjudul Sarjana Terapan; identitas diubah menjadi Diploma Tiga dan istilah gelar Sarjana Terapan dihapus. Nomenklatur gelar, pejabat penandatangan, dan pengesahan tetap harus mengikuti ketetapan program studi. Template khusus buku D3 belum ditemukan pada folder yang diberikan.

Jangan menyimpulkan urutan versi hanya dari tanggal: PDF laporan dan arsip lokal sama-sama bertanggal 2 Desember. Revisi memakai keluaran lokal yang dapat ditelusuri untuk analisis eksploratif, dengan konflik PDF disebutkan secara eksplisit. Ini bukan pengesahan bahwa arsip lokal adalah dataset final yang disetujui pembimbing.

## Temuan yang menentukan validitas

1. **Klaim 20 peserta manusia tidak sesuai manifest lokal.** Manifest dan analisis memuat 8 rekaman manusia serta 12 audio sintetis. Kode `tool/sintesis/uji20_aai.py` juga memisahkan jenis tersebut. P02–P05, P07–P10, dan P17–P20 merupakan sintetis. Label usia dan jenis kelamin pada sintetis adalah atribut skenario; tidak boleh dihitung sebagai demografi manusia. Jumlah pemeran manusia unik di delapan rekaman belum dibuktikan.
2. **Ada tiga versi hasil yang tidak boleh dicampur.** Google Docs memakai 18,1% → 13,8%; PDF 2 Desember memakai 9,5% → 7,7%; analisis lokal memakai 7,7459% → 6,0418% untuk gabungan manusia dan sintetis. PDF 2 Desember yang diunduh identik secara SHA-256 dengan salinan audit 12 Desember. Perbedaan bukan akibat kesalahan unduhan.
3. **Enam acuan masih DRAF.** N01–N06 berstatus DRAF; 14 lainnya NASKAH; tidak ada DIVERIFIKASI dalam analisis lokal. Naskah skenario juga belum otomatis menjadi transkrip ucapan aktual. Audit menghitung ulang WER dari acuan yang dibaca fungsi penilaian dan keluaran STT/LLM yang tersimpan: seluruh 20 skor STT dan rata-rata LLM cocok dengan analisis lokal. Kecocokan hitungan tidak membuktikan acuan benar.
4. **Sintetis memperbaiki rata-rata gabungan.** Hasil manusia: 12,4286% → 11,7564%, dengan 4 rekaman membaik, 1 tetap, 3 memburuk. Hasil sintetis: 4,6241% → 2,2320%, semua 12 membaik. Jangan memakai gabungan untuk menyatakan hasil pada 20 manusia atau keamanan klinis.
5. **Pertanyaan penelitian utama belum terjawab penuh.** Data tersedia menguji koreksi transkrip, sedangkan judul dan pagar PA menuntut dukungan dokumentasi. Belum ada hasil lengkap kelengkapan, kesesuaian isi, konsistensi faktual, serta waktu kerja perawat pada STT saja dibandingkan STT + LLM. Perbandingan lima korektor diposisikan sebagai eksperimen pendukung.
6. **Inferensi statistik belum cukup kuat untuk klaim umum.** Analisis lokal menyediakan nilai p dan interval, berbeda dari PDF. Sampel sintetis dapat berbagi suara/skenario; tiga panggilan LLM adalah pengulangan teknis. Uji gabungan tidak membuktikan 20 pengamatan manusia independen. Tidak ada analisis daya terdokumentasi yang membenarkan jumlah tersebut untuk seluruh tujuan.
7. **Kondisi derau salah berpotensi ditafsirkan.** D35/D50/D60 pada manifest sintetis adalah kondisi simulasi, bukan pengukuran kebisingan ruangan bagi 12 peserta. SNR audio berbeda dari dB SPL lingkungan. Konversi langsung SNR ke suasana ruangan tidak memiliki dasar kalibrasi dalam bukti yang diperiksa.
8. **Keberhasilan UI bukan keberhasilan pipeline.** Gambar aplikasi tidak membuktikan mikrofon Android, penanganan kegagalan, pembatasan akses, isi ekspor, atau integrasi Mastra. Status menyalin/membuka menu berbagi bukan bukti dokter menerima atau memverifikasi dokumen.

## Penyesuaian metode yang dapat dipertanggungjawabkan

Rumus WER mempertahankan substitusi, penghapusan, dan sisipan. Kode normalisasi mengubah angka menjadi kata, mengabaikan kapitalisasi/tanda baca, serta menghapus daftar kata pengisi dari kedua sisi. Catat aturan ini sebagai WER ternormalisasi; uji khusus angka desimal, dosis, satuan, dan negasi dibutuhkan karena normalisasi dapat menghilangkan perbedaan bermakna. Fungsi mengganti hipotesis kosong dengan token `x`, sehingga kasus kosong perlu ditinjau terpisah. Audit tidak mengubah kode eksperimen.

Pisahkan rata-rata per unit dan WER berbobot jumlah kata. Perhitungan ulang STT gabungan menghasilkan 7,7459% untuk rata-rata per unit dan 7,5504% untuk WER berbobot kata. Pada manusia masing-masing 12,4286% dan 12,6464%. Denominator dan S/D/I disertakan dalam CSV audit. Tidak ada pemanggilan ulang API atau pengambilan data baru.

Praproses lokal: 7,7459% → 7,5555%, selisih −0,1904 poin, interval bootstrap [−0,8012; 0,4094], p Wilcoxon 0,5525. Ini berbeda dari PDF 2 Desember. Statistik tersebut berasal dari arsip analisis, bukan uji statistik yang dijalankan ulang pada audit ini. Audit hanya mereproduksi WER dan agregasi STT/LLM.

Untuk evaluasi utama, kedua kondisi menggunakan audio/acuan dan struktur catatan yang sama. Kondisi baseline: perawat menyusun catatan dari STT tanpa LLM. Kondisi proposed: perawat memeriksa draf STT + LLM. Seimbangkan urutan untuk mengurangi efek belajar. Nilai fakta, negasi, angka, atribusi, kelengkapan, waktu, dan kegagalan dengan rubrik yang ditetapkan sebelum uji. Perbandingan korektor tetap dapat dilaporkan pada lapisan transkrip yang sebanding.

## Pemeriksaan template dan bahasa

Panduan buku meminta A4, Times New Roman 12, spasi 1,5, margin kiri 4 cm dan sisi lain 3 cm, judul bab 14 tebal, subbab 12 tebal, caption 11, mirror margins, serta awal bab pada halaman ganjil. Abstrak diminta 300–500 kata dan abstrak Inggris miring. PDF revisi mengikuti parameter tersebut; abstrak Indonesia 311 kata dan Inggris 325 kata menurut pemisahan spasi. PDF menjadi acuan pagination pada paket ini. DOCX adalah salinan yang dapat disunting; perbarui seluruh field daftar isi dan periksa pagination setelah dibuka atau dikonversi ke Google Docs.

PDF Google memulai Bab 1 dengan nomor tercetak 13, padahal panduan meminta angka 1. Daftar isi/gambar/tabel lama bersifat statis dan berisiko tertinggal. PDF revisi memakai daftar yang dihitung dari tata letak PDF; DOCX menggunakan field yang perlu diperbarui pada aplikasi penyunting. PDF dirender secara mandiri karena otomasi ekspor Microsoft Word tidak selesai, sehingga pemenggalan halaman PDF dan Word dapat berbeda. Bab 4 dikembalikan ke parameter, karakteristik data, tempat, waktu, spesifikasi, hasil, dan analisis sesuai struktur buku. Template proposal/progres memiliki fungsi berbeda; jangan mencampurkan struktur proposal dengan buku akhir.

Panduan buku secara bersamaan menyebut format IEEE dan urutan nama penulis. IEEE lazimnya mengikuti urutan kemunculan, tetapi revisi mengikuti instruksi lokal eksplisit: alfabetis menurut penulis, lalu tahun/judul. Nomor sitasi dipetakan ulang secara menyeluruh; JSON menyimpan nomor lama dan baru. Ini pilihan penyesuaian template, bukan klaim format IEEE murni. Bila prodi menetapkan urutan kemunculan, pemetaan perlu diganti konsisten.

Bahasa diperbaiki agar membedakan rancangan, implementasi, pengukuran, dan kesimpulan. Klaim absolut seperti “tidak ada yang memburuk” dihapus. Istilah “pelatihan LLM” dijelaskan sebagai contoh dalam prompt, bukan perubahan bobot. “Kejernihan” diperjelas menjadi estimasi SNR; “20 peserta” pada hasil lokal diganti dengan jenis unit yang sebenarnya. Nama merek tidak dimiringkan; istilah asing generik mengikuti EYD V. Nama penguji, tanggal tanda tangan, meterai, dan pengesahan tidak diisi dengan perkiraan.

Pedoman bahasa: https://ejaan.kemendikdasmen.go.id/eyd/penggunaan-huruf/huruf-miring/

## Pemeriksaan hukum dan etika

Permenkes 24/2022 dan Permenkes 26/2021 tercantum berlaku pada JDIH Kemenkes saat pemeriksaan. Naskah harus membedakan dokumentasi pengkajian, koordinasi/verifikasi asuhan dalam CPPT, dan verifikasi klaim BPJS. Ketiganya bukan proses yang sama. Aplikasi penelitian tidak otomatis memenuhi seluruh ketentuan rekam medis elektronik hanya karena memakai RLS dan enkripsi.

UU 27/2022 relevan terhadap dasar pemrosesan, data kesehatan, data anak, pengamanan, penilaian dampak berisiko tinggi, dan transfer lintas negara. Dalam konteks proyek, perlu bukti persetujuan pemeran, kebijakan arsip, dan pengaturan layanan eksternal; dialog fiktif tidak otomatis membuat suara manusia anonim. Bukti tersebut belum diperiksa/ditemukan sebagai paket persetujuan pada dokumen yang diunduh. Tidak ada kesimpulan bahwa telah terjadi pelanggaran hukum.

Permenkes 13/2025 memang relevan untuk kewenangan tenaga kesehatan, tetapi kutipan umum “Pasal 180–188” terlalu luas: cakupannya mencakup kredensial, pelimpahan, dan kondisi tertentu. Jangan menjadikannya dasar bahwa semua diagnosis hanya boleh dilakukan dokter; diagnosis keperawatan dan diagnosis medis harus dibedakan. Batas AI tidak menetapkan diagnosis dipertahankan sebagai batas sistem dan keselamatan penelitian.

Sumber resmi: https://jdih.kemkes.go.id/documents/peraturan-menteri-kesehatan-nomor-24-tahun-2022 ; https://jdih.kemkes.go.id/documents/peraturan-menteri-kesehatan-nomor-26-tahun-2021 ; https://jdih.kemkes.go.id/storage/documents/pdfs/2025permenkes013.pdf ; https://jdih.komdigi.go.id/produk_hukum/view/id/832/t/undangundang+nomor+27+tahun+2022

Pernyataan orisinalitas dan pengalihan hak cipta merupakan formulir institusi. Audit tidak menandatangani, mengesahkan, atau mengganti ketentuan institusi. Pemeriksaan sumber bukan sertifikat bebas plagiarisme. Kutipan/parafrase harus tetap menunjuk sumber dan tidak boleh mengubah temuan penelitian orang lain menjadi temuan proyek ini.

## Apa yang sudah diperbaiki dan yang masih terbuka

Sudah: identitas D3; perbedaan sumber manusia/sintetis; abstrak dua bahasa; batas klaim penelitian; tabel/grafik sesuai arsip lokal; pemisahan baseline dokumentasi dan eksperimen korektor; metadata daftar pustaka; tambahan sumber primer statistik/BM25; pemetaan nomor sitasi; penjelasan privasi; pelacakan sumber data; salinan revisi Word dan PDF.

Masih perlu bukti: tetapkan satu manifest dataset final; jelaskan hubungan PDF dengan arsip lokal; verifikasi enam acuan DRAF dan ucapan terhadap naskah; pastikan pemeran unik serta pemisahan suara/skenario; lengkapi persetujuan dan penilaian etik; selesaikan evaluasi dokumentasi utama; konfirmasi format pengesahan D3 dan pejabatnya. Kekurangan tersebut tidak dapat diperbaiki dengan penyuntingan bahasa atau mengganti angka saja.

## Audit pustaka per sumber

Nomor lama merujuk naskah sebelum audit; nomor baru merujuk revisi. Keberadaan metadata tidak sama dengan dukungan untuk setiap klaim. PDF bernama 01–17 di folder Drive tidak sama dengan nomor sitasi 1–27; pencocokan memakai judul/penulis/DOI, bukan nama berkas.
'''
findings={
1:'PDF regulasi dan status JDIH cocok; dasar rekam medis, bukan sertifikasi aplikasi.',2:'Salinan standar profesi cocok; pertahankan perbedaan diagnosis keperawatan dan medis.',3:'Nomor/judul cocok; rentang pasal yang terlalu umum dihapus dari metadata.',4:'PDF resmi memuat instrumen akreditasi dan PAP 1.2; konteks verifikasi asuhan, bukan klaim BPJS.',5:'PDF dan status JDIH cocok; konteks INA-CBG dipisahkan dari tujuan aplikasi.',6:'Judul/DOI terkonfirmasi Crossref dan salinan PDF; systematic review, bukan bukti manfaat lokal.',7:'Judul/penulis/DOI cocok Crossref/JMIR; 31,11% adalah flowsheet pada studi sumber, bukan seluruh dokumentasi lokal.',8:'Crossref terbaru terkena 429; identitas dikonfirmasi lewat Nature dan PDF pengguna, 25 Agustus 2026.',9:'Crossref terbaru terkena 429; prosiding Stanford mengonfirmasi judul/penulis/halaman 144–157. Tahun acara 2026 berbeda dari copyright 2025.',10:'Judul/DOI cocok Crossref; penelitian dokter tidak otomatis mewakili perawat Indonesia.',11:'arXiv v3 diperiksa; cantumkan versi 19 Januari 2026, bedakan preprint dari jurnal.',12:'Judul/DOI Interspeech cocok Crossref.',13:'Judul/DOI Interspeech cocok Crossref; angka hasil lintas studi tidak dibandingkan langsung tanpa protokol setara.',14:'Koreksi penting: penulis pertama N. A. Khatim, diikuti A. A. Irfan dan M. M. Arief. Versi v2 2025, v1 2024.',15:'Judul lama berupa ringkasan, bukan judul resmi. Metadata PubMed terindeks mengonfirmasi judul panjang; volume 2022 terbit 2023. Pembacaan langsung PMC dibatasi CAPTCHA, tidak diklaim membaca ulang seluruh artikel.',16:'Halaman SATUSEHAT tersedia; dokumentasi dinamis bukan bukti integrasi telah diterapkan.',17:'Dokumentasi AssemblyAI tersedia; model aktual harus dari arsip eksperimen, bukan nama katalog.',18:'Halaman PMLR mengonfirmasi judul, penulis, volume 202, halaman 28492–28518; Whisper bukan STT utama eksperimen.',19:'arXiv v1 diperiksa; status preprint/laporan teknis dipertahankan.',20:'Judul/DOI JAMIA Open cocok Crossref.',21:'Judul/DOI ACL cocok Crossref; konteks bahasa Sunda/Jawa tidak dianggap hasil NAWALA.',22:'Dokumentasi Mastra tersedia dari repositori resmi; branch main dinamis, snapshot disimpan. Tidak membuktikan integrasi dokumentasi selesai.',23:'Judul/DOI Interspeech cocok Crossref; CSC sederhana dalam kode bukan model neural yang identik dengan artikel.',24:'Identitas arXiv v4 cocok; LLM-as-judge tidak menggantikan penilai manusia tanpa validasi.',25:'Identitas arXiv v5 cocok; sumber survei RAG dipisahkan dari sumber primer BM25.',26:'PDF UU dan halaman resmi cocok; audit naskah tidak mengesahkan kepatuhan sistem.',27:'Dokumentasi resmi model tersedia; metadata model eksperimen diambil dari arsip lokal.',28:'PDF internal diunduh ulang dan hash cocok salinan lama. Isinya konflik dengan manifest lokal; bukan publikasi ilmiah eksternal.',29:'Tambahan sumber primer BM25; DOI Crossref cocok, vol. 3 no. 4, 333–389.',30:'Tambahan sumber primer Wilcoxon; DOI Crossref cocok, 1945, 80–83.',31:'Tambahan Holm 1979; metadata bibliografi terindeks, JSTOR stabil. Teks penuh tidak berhasil diunduh; tidak diklaim telaah penuh.',32:'Tambahan bootstrap Efron 1979; DOI Crossref cocok, Annals of Statistics 7(1), 1–26.',33:'Arsip lokal internal: manifest, keluaran cache dan analisis; WER dihitung ulang tanpa API. Bukan sumber ilmiah eksternal atau dataset tervalidasi.'}
note+='\n| Lama | Baru | Sumber dan pemeriksaan |\n|---|---|---|\n'
for x in sorted(refs['references'],key=lambda x:x['old']):
 url=re.search(r'https?://\S+|doi:\s*(\S+)',x['text']);link=url[0] if url else 'Lihat daftar pustaka revisi dan manifest bukti.'
 note+=f"| {x['old']} | {x['new']} | {findings[x['old']]} {link} |\n"
note+='\n## Inventaris 34 berkas PDF/Word\n\nNama dan ID disimpan agar dokumen dapat dicari ulang. Status berikut menunjukkan cakupan pemeriksaan, bukan pengesahan semua isi.\n\n| Berkas | ID Drive | Cakupan |\n|---|---|---|\n'
downloads=json.loads((R/'downloads.json').read_text(encoding='utf-8'))
for x in downloads:
 name=x['name'].split(' Dibagikan')[0]
 typ='Metadata dan bagian yang mendukung sitasi' if re.search(r'PDF \d\d\.pdf',name) else 'Struktur/isi terkait dan konflik versi'
 if 'Panduan' in name:typ='Struktur template, aturan penulisan, format daftar pustaka'
 note+=f"| {name} | {x['id']} | {typ} |\n"
note+='\n## Bukti dan batas penggunaan paket\n\nPaket ini menyertakan CSV skor tanpa transkrip, manifest hash, pemetaan referensi, serta sumber internal PDF 2 Desember. Snapshot metadata/sumber daring disimpan untuk keterlacakan. Berkas audio, cache STT/LLM yang memuat percakapan, dan kredensial tidak disalin ke paket. Hash mengidentifikasi versi berkas; hash tidak membuktikan kebenaran isinya.\n'
(O/'Catatan-Audit.md').write_text(note,encoding='utf-8')
d=Document();sec=d.sections[0];sec.top_margin=sec.bottom_margin=Cm(2);sec.left_margin=sec.right_margin=Cm(2)
d.styles['Normal'].font.name='Calibri';d.styles['Normal'].font.size=Pt(10)
lines=note.splitlines();i=0
while i<len(lines):
 line=lines[i]
 if line.startswith('|'):
  rows=[]
  while i<len(lines) and lines[i].startswith('|'):
   if not re.match(r'^\|[-| ]+\|$',lines[i]):rows.append([x.strip() for x in lines[i].strip('|').split('|')])
   i+=1
  t=d.add_table(rows=1,cols=len(rows[0]));t.style='Light Shading Accent 1'
  for c,x in zip(t.rows[0].cells,rows[0]):c.text=x
  for row in rows[1:]:
   for c,x in zip(t.add_row().cells,row):c.text=x
  continue
 if line.startswith('# '):d.add_heading(line[2:],0)
 elif line.startswith('## '):d.add_heading(line[3:],1)
 elif line.strip():d.add_paragraph(line.replace('**','').replace('`',''))
 i+=1
d.save(O/'Catatan-Audit.docx')
shutil.copy2(R/'1MW7lnPYJaxeUJTCyeVxH9vCnC5mX4XM2.pdf',O/'Sumber-PDF-2-Desember.pdf')
proof=O/'Bukti-referensi';proof.mkdir(exist_ok=True)
for pattern in ['doi-*.json','url-*.html','reference-checks.json','folder-index.json','downloads.json']:
 for f in R.glob(pattern):shutil.copy2(f,proof/f.name)
manifest={'date':'2026-12-15','google_document':'https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit','files':[]}
for f in sorted(R.glob('*')):
 if f.suffix in ['.pdf','.docx','.json','.py']:manifest['files'].append({'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size})
(O/'Manifest-audit.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(O/'BACA-DULU.txt').write_text('AUDIT NAWALA 15 DESEMBER 2026\n\nBaca Catatan-Audit.pdf atau Catatan-Audit.md terlebih dahulu.\nNAWALA-D3-Revisi-Audit.docx/PDF adalah revisi untuk ditinjau, bukan naskah ilmiah yang sudah disahkan.\nTemuan utama: PDF menyebut 20 orang, arsip lokal berisi 8 rekaman manusia + 12 sintetis; 6 acuan masih DRAF.\nDua versi tanggal 2 Desember berbeda. Jangan mencampur angka atau menganggap urutan tanggal cukup membuktikan versi final.\nWER lokal berhasil dihitung ulang; keabsahan acuan dan evaluasi dokumentasi belum selesai.\nDokumen Google asli belum diubah.\n',encoding='utf-8')
print('Audit report, references, inventory, and evidence manifest written.')
