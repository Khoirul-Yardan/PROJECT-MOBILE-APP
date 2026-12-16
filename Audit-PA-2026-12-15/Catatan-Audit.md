# Audit naskah NAWALA — 15 Desember 2026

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

| Lama | Baru | Sumber dan pemeriksaan |
|---|---|---|
| 1 | 13 | PDF regulasi dan status JDIH cocok; dasar rekam medis, bukan sertifikasi aplikasi. https://peraturan.bpk.go.id/Details/245544/permenkes-no-24-tahun-2022. |
| 2 | 11 | Salinan standar profesi cocok; pertahankan perbedaan diagnosis keperawatan dan medis. https://repositori-ditjen-nakes.kemkes.go.id/307/ |
| 3 | 14 | Nomor/judul cocok; rentang pasal yang terlalu umum dihapus dari metadata. https://peraturan.bpk.go.id/Details/335214/permenkes-no-13-tahun-2025 |
| 4 | 4 | PDF resmi memuat instrumen akreditasi dan PAP 1.2; konteks verifikasi asuhan, bukan klaim BPJS. https://keslan.kemkes.go.id/unduhan/fileunduhan_1737603973_377193.pdf |
| 5 | 12 | PDF dan status JDIH cocok; konteks INA-CBG dipisahkan dari tujuan aplikasi. https://peraturan.bpk.go.id/Details/353186/permenkes-no-26-tahun-2021 |
| 6 | 26 | Judul/DOI terkonfirmasi Crossref dan salinan PDF; systematic review, bukan bukti manfaat lokal. doi: 10.3390/healthcare13121447. |
| 7 | 10 | Judul/penulis/DOI cocok Crossref/JMIR; 31,11% adalah flowsheet pada studi sumber, bukan seluruh dokumentasi lokal. doi: 10.2196/69651. |
| 8 | 3 | Crossref terbaru terkena 429; identitas dikonfirmasi lewat Nature dan PDF pengguna, 25 Agustus 2026. doi: 10.1038/s43856-026-01823-z. |
| 9 | 33 | Crossref terbaru terkena 429; prosiding Stanford mengonfirmasi judul/penulis/halaman 144–157. Tahun acara 2026 berbeda dari copyright 2025. doi: 10.1142/9789819824755_0011. |
| 10 | 18 | Judul/DOI cocok Crossref; penelitian dokter tidak otomatis mewakili perawat Indonesia. doi: 10.1056/AIoa2501000. |
| 11 | 6 | arXiv v3 diperiksa; cantumkan versi 19 Januari 2026, bedakan preprint dari jurnal. https://arxiv.org/abs/2511.16544v3. |
| 12 | 21 | Judul/DOI Interspeech cocok Crossref. doi: 10.21437/Interspeech.2024-989. |
| 13 | 17 | Judul/DOI Interspeech cocok Crossref; angka hasil lintas studi tidak dibandingkan langsung tanpa protokol setara. doi: 10.21437/Interspeech.2024-368. |
| 14 | 16 | Koreksi penting: penulis pertama N. A. Khatim, diikuti A. A. Irfan dan M. M. Arief. Versi v2 2025, v1 2024. https://arxiv.org/abs/2409.17054v2. |
| 15 | 27 | Judul lama berupa ringkasan, bukan judul resmi. Metadata PubMed terindeks mengonfirmasi judul panjang; volume 2022 terbit 2023. Pembacaan langsung PMC dibatasi CAPTCHA, tidak diklaim membaca ulang seluruh artikel. https://pubmed.ncbi.nlm.nih.gov/37128439/. |
| 16 | 15 | Halaman SATUSEHAT tersedia; dokumentasi dinamis bukan bukti integrasi telah diterapkan. https://satusehat.kemkes.go.id/platform/docs/id/interoperability/klaim-bpjs/. |
| 17 | 1 | Dokumentasi AssemblyAI tersedia; model aktual harus dari arsip eksperimen, bukan nama katalog. https://www.assemblyai.com/docs/pre-recorded-audio/label-speakers. |
| 18 | 23 | Halaman PMLR mengonfirmasi judul, penulis, volume 202, halaman 28492–28518; Whisper bukan STT utama eksperimen. https://proceedings.mlr.press/v202/radford23a.html. |
| 19 | 2 | arXiv v1 diperiksa; status preprint/laporan teknis dipertahankan. https://arxiv.org/abs/2512.17562v1. |
| 20 | 20 | Judul/DOI JAMIA Open cocok Crossref. doi: 10.1093/jamiaopen/ooaf147. |
| 21 | 22 | Judul/DOI ACL cocok Crossref; konteks bahasa Sunda/Jawa tidak dianggap hasil NAWALA. doi: 10.18653/v1/2025.winlp-main.16. |
| 22 | 19 | Dokumentasi Mastra tersedia dari repositori resmi; branch main dinamis, snapshot disimpan. Tidak membuktikan integrasi dokumentasi selesai. https://github.com/mastra-ai/mastra/blob/main/docs/src/content/en/docs/agents/overview.mdx. |
| 23 | 28 | Judul/DOI Interspeech cocok Crossref; CSC sederhana dalam kode bukan model neural yang identik dengan artikel. doi: 10.21437/Interspeech.2021-379. |
| 24 | 30 | Identitas arXiv v4 cocok; LLM-as-judge tidak menggantikan penilai manusia tanpa validasi. https://arxiv.org/abs/2306.05685v4. |
| 25 | 7 | Identitas arXiv v5 cocok; sumber survei RAG dipisahkan dari sumber primer BM25. https://arxiv.org/abs/2312.10997v5. |
| 26 | 24 | PDF UU dan halaman resmi cocok; audit naskah tidak mengesahkan kepatuhan sistem. https://peraturan.bpk.go.id/Details/229798/uu-no-27-tahun-2022. |
| 27 | 8 | Dokumentasi resmi model tersedia; metadata model eksperimen diambil dari arsip lokal. https://ai.google.dev/gemini-api/docs/models. |
| 28 | 32 | PDF internal diunduh ulang dan hash cocok salinan lama. Isinya konflik dengan manifest lokal; bukan publikasi ilmiah eksternal. https://drive.google.com/file/d/1MW7lnPYJaxeUJTCyeVxH9vCnC5mX4XM2/view. |
| 29 | 25 | Tambahan sumber primer BM25; DOI Crossref cocok, vol. 3 no. 4, 333–389. doi: 10.1561/1500000019. |
| 30 | 29 | Tambahan sumber primer Wilcoxon; DOI Crossref cocok, 1945, 80–83. doi: 10.2307/3001968. |
| 31 | 9 | Tambahan Holm 1979; metadata bibliografi terindeks, JSTOR stabil. Teks penuh tidak berhasil diunduh; tidak diklaim telaah penuh. https://www.jstor.org/stable/4615733. |
| 32 | 5 | Tambahan bootstrap Efron 1979; DOI Crossref cocok, Annals of Statistics 7(1), 1–26. doi: 10.1214/aos/1176344552. |
| 33 | 31 | Arsip lokal internal: manifest, keluaran cache dan analisis; WER dihitung ulang tanpa API. Bukan sumber ilmiah eksternal atau dataset tervalidasi. Lihat daftar pustaka revisi dan manifest bukti. |

## Inventaris 34 berkas PDF/Word

Nama dan ID disimpan agar dokumen dapat dicari ulang. Status berikut menunjukkan cakupan pemeriksaan, bukan pengesahan semua isi.

| Berkas | ID Drive | Cakupan |
|---|---|---|
| Microsoft Word Panduan Buku_PA_SarjanaTerapan_A4_Rev05.docx | 1Lj4wRXA2-0emC-V0vDVJ68OsWe3LGsa6 | Struktur template, aturan penulisan, format daftar pustaka |
| PDF Panduan_Buku_PA_SarjanaTerapan_A4_Rev05.pdf | 1NQTiIUuQ1y0FlevYoqzF2vSy6fg7QgEw | Struktur template, aturan penulisan, format daftar pustaka |
| PDF Pengembangan Aplikasi Mobile untuk Otomatisasi Dokumentasi Percakapan Perawat-Pasien sebagai Pendukung Verifikasi Diagnosis Pasien Menggunakan Speech-to-Text dan Large Language Model_ Studi Kasus di Rumah Saki.pdf | 1KPPU8lwXGOf_jm9UXgcMY4p09Thm2tRp | Struktur/isi terkait dan konflik versi |
| Microsoft Word Bab_1-3_Dokumentasi_Percakapan_Perawat_Pasien_Revisi.docx | 1ewuFMsDvDpxIXDnp3-91hDRRCDS9BAb4 | Struktur/isi terkait dan konflik versi |
| Microsoft Word Ringkasan awal Bab_1-3.docx | 1AkE_FvaK2u16vbz0fwwFYwUZJG94x5rv | Struktur/isi terkait dan konflik versi |
| PDF 01.pdf | 1hwta3wtCTfTFFGobX8BEeBlmt4yq5lHk | Metadata dan bagian yang mendukung sitasi |
| PDF 02.pdf | 1FZeljE92YvriBcpXFKVk2FDhsqz7a3vv | Metadata dan bagian yang mendukung sitasi |
| PDF 03.pdf | 1MQNYpCKVNiKSKgqB8KV4XvFuhJ9CZ4TO | Metadata dan bagian yang mendukung sitasi |
| PDF 04.pdf | 13WvcElp3ZJuF6ClFwWZb0C5JyFYGV08E | Metadata dan bagian yang mendukung sitasi |
| PDF 05.pdf | 1CY3bPjA2Dbb8eYng-FdnKHTfXGanXc1l | Metadata dan bagian yang mendukung sitasi |
| PDF 06.pdf | 1wnqd5fJbFDPuWU2UtbVH-4SCj1KuDO4B | Metadata dan bagian yang mendukung sitasi |
| PDF 07.pdf | 1apCQH5Esv1u20aJJ0fAPFNxOQdYaM861 | Metadata dan bagian yang mendukung sitasi |
| PDF 08.pdf | 1k_3MDo_MtErGuoYn1qQkdmon5Fo0nszq | Metadata dan bagian yang mendukung sitasi |
| PDF 09.pdf | 1P1TYaI57nEgcDiVDNUz1MNAjPej3kcYu | Metadata dan bagian yang mendukung sitasi |
| PDF 10.pdf | 1WMEn8vV6ArUYlfoTxjZL7lRdnd8x0Fng | Metadata dan bagian yang mendukung sitasi |
| PDF 11.pdf | 1GZrPypuixKqtnozetpCqsUX2laFwT_-N | Metadata dan bagian yang mendukung sitasi |
| PDF 12.pdf | 12krtQvtmRxy2OpyPz2_PQ1a3iTOO8cEw | Metadata dan bagian yang mendukung sitasi |
| PDF 13.pdf | 1VlG4Y6v2aq0Om7oe6I3FkIZRJRAjoEiR | Metadata dan bagian yang mendukung sitasi |
| PDF 14.pdf | 1exPvih33FDPys6bBz0ufowBCuAAWzvdv | Metadata dan bagian yang mendukung sitasi |
| PDF 15.pdf | 1WyZiOhW7VEfRJVGcRjuEyeXuLUVddoIj | Metadata dan bagian yang mendukung sitasi |
| PDF 16.pdf | 1dDyKfmTZl9zLloOstWcnEOM8nPpEymc9 | Metadata dan bagian yang mendukung sitasi |
| PDF 17.pdf | 17upVLlTwFeR4nMEvYQ0Og6PoA4FaXwhb | Metadata dan bagian yang mendukung sitasi |
| Microsoft Word Dokumentasi macam speech perawat dan pasien.docx | 1xYk7aBZu1buKzgTWMK5_3EHooQj5iM8u | Struktur/isi terkait dan konflik versi |
| PDF Alasan pemakaian Fuzzy dan LLM.pdf | 1JMfr7B8kWFuciM8dfIIFBb-Bv_BoQwjQ | Struktur/isi terkait dan konflik versi |
| PDF Dokumentasi RAG.pdf | 15JcSTcDgXWmlNcOqjZIY8WPDaABz2i0G | Struktur/isi terkait dan konflik versi |
| PDF Laporan 20 Peserta.pdf | 1ymQ-BZUMba-eZ4SncfLMx0B87NzNN88B | Struktur/isi terkait dan konflik versi |
| PDF Laporan jalur penelitian.pdf | 1MW7lnPYJaxeUJTCyeVxH9vCnC5mX4XM2 | Struktur/isi terkait dan konflik versi |
| PDF Laporan Uji 3 Rekaman Fuzzy dan LLM.pdf | 1ziQLwFATRdRjmUIBOM8fOC4Vq_NBjijS | Struktur/isi terkait dan konflik versi |
| PDF Laporan Uji Metode Pembanding.pdf | 1fqIKaWkDKm3CcuzGQhribxgLGxXDChfy | Struktur/isi terkait dan konflik versi |
| PDF Perbandingan metode WE.pdf | 1VEWpTJBa6ckevmCWmctyNlgSvJm_Prqc | Struktur/isi terkait dan konflik versi |
| Microsoft Word Panduan_Progres_PA_A4.docx | 1IYXTvgIsrAqAhcIlMMynFthC6yMY1mRB | Struktur template, aturan penulisan, format daftar pustaka |
| Microsoft Word Panduan_Proposal_PA_A4.docx | 1hyWtWu-wUd3rWA0Cws4fHeUQuQMj8QS6 | Struktur template, aturan penulisan, format daftar pustaka |
| Microsoft Word PRD.docx | 1ROb99Dc45XPWkvCrELE1_Hyx2U6XtWOi | Struktur/isi terkait dan konflik versi |
| Microsoft Word progres 2 Try and error sistem.docx | 1op5niLVEW4ZkbfQQTTXfLL4f1kgPBlsL | Struktur/isi terkait dan konflik versi |

## Bukti dan batas penggunaan paket

Paket ini menyertakan CSV skor tanpa transkrip, manifest hash, pemetaan referensi, serta sumber internal PDF 2 Desember. Snapshot metadata/sumber daring disimpan untuk keterlacakan. Berkas audio, cache STT/LLM yang memuat percakapan, dan kredensial tidak disalin ke paket. Hash mengidentifikasi versi berkas; hash tidak membuktikan kebenaran isinya.
