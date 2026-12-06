# Pengkajian & pengujian PA

Inti rancangan: apa yang diuji, sumbernya, dan arah hasilnya.

## 1. Tujuan yang sesuai judul PA

Menilai ketepatan STT dalam menyalin percakapan perawat–pasien, lalu menilai apakah LLM membantu menyusun dokumentasi yang lengkap dan sesuai percakapan sebagai bahan pendukung verifikasi diagnosis oleh dokter.

Judul PA: Pengembangan Aplikasi Mobile untuk Otomatisasi Dokumentasi Percakapan Perawat-Pasien sebagai Pendukung Verifikasi Diagnosis Pasien Menggunakan Speech-to-Text dan Large Language Model.

## 2. Apa yang diambil dari pengujian STT?

| Aspek | Yang diperiksa |
| --- | --- |
| Kata bahasa Indonesia | Kata yang salah, hilang, atau bertambah dibanding audio acuan. Bahasa utama: Indonesia percakapan sehari-hari. |
| Angka dan waktu | Skala nyeri, jumlah kejadian, dan waktu mulai keluhan; termasuk ucapan yang dikoreksi sendiri. |
| Penyangkalan dan ketidakpastian | “Tidak muntah”, “belum minum obat”, dan “tidak tahu alergi” harus tetap berbeda maknanya. |
| Peran pembicara | Ucapan perawat dan pasien tidak tertukar. Peran ditetapkan dari konteks sesi, bukan biometrik suara. |
| Kondisi perekaman | Perubahan hasil pada kondisi tenang, gangguan latar, serta suara pelan dengan jarak lebih jauh. |

Logat alami dicatat. Rancangan ini tidak menguji perbandingan bahasa Indonesia versus Jawa atau membuktikan logat tertentu lebih sulit; itu memerlukan kelompok uji tersendiri.

## 3. Alur hasil

Audio → transkrip asli + label pembicara → draf terstruktur LLM → pemeriksaan/edit perawat → dokumen dibagikan untuk ditelaah dokter di luar aplikasi.

LLM hanya mengekstraksi dan merangkum. Transkrip asli tetap disimpan dan terlihat. Diagnosis serta saran obat tidak dihasilkan AI. Dokumen ini berisi rancangan, bukan hasil eksperimen.


---

# Contoh A · Nyeri perut

Cuplikan dialog fiktif untuk menjelaskan pengujian angka, waktu, negasi, dan ketidakpastian. Baca panel dari atas ke bawah.

![Tiga giliran tanya-jawab perawat dan pasien: lokasi/waktu nyeri, koreksi skala tujuh menjadi enam, tidak muntah dan alergi belum diketahui.](ilustrasi-ringkas/dialog-a-nyeri.png)

## Yang harus tetap benar

Nyeri perut atas: dua hari; mual: kemarin sore; skala terakhir: 6/10; tidak muntah; riwayat alergi belum diketahui. STT tetap menyalin “tujuh… maaf, enam”; ringkasan memakai nilai terakhir, enam.

Asal: dipadatkan dari dialog fiktif pada dokumen sebelumnya. Prinsip wawancara dan data subjektif mengacu Open RN [1]; kalimat, kasus, dan angka disusun untuk PA, bukan kutipan buku atau data pasien. Ilustrasi dibuat dengan AI.


---

# Contoh B · Batuk

Cuplikan dialog fiktif untuk menjelaskan pengujian durasi, penyangkalan, dan dampak keluhan. Pemeran hanya perawat dan pasien.

![Tiga giliran tanya-jawab perawat dan pasien tentang batuk tiga hari terutama malam, tanpa dahak/sesak/rasa demam, dua kali terbangun dan belum minum obat batuk.](ilustrasi-ringkas/dialog-b-batuk.png)

## Yang harus tetap benar

Batuk: tiga hari, terutama malam; tidak berdahak, tidak sesak, tidak merasa demam; dua kali terbangun; belum minum obat batuk. “Tidak merasa demam” adalah laporan pasien, bukan hasil ukur suhu normal.

Asal: dipadatkan dari dialog rawat jalan fiktif pada dokumen sebelumnya; prinsip pengumpulan keluhan dan data subjektif mengacu Open RN [1]. Dialog A/B perlu ditinjau perawat/dosen keperawatan sebelum menjadi bahan uji utama. Ilustrasi dibuat dengan AI.


---

# Cara menguji STT

## 4. Bahan dan kondisi

Rencana awal tetap 12 skenario × 3 kondisi = 36 rekaman, dengan 3 pasangan pemeran dewasa. Setiap skenario dimainkan pasangan yang sama pada ketiga kondisi. Enam rekaman latihan dipisahkan. Jumlah ini rancangan praktis dari dokumen sebelumnya, bukan ketentuan jurnal atau 36 pasien independen.

| Kondisi | Pengaturan simulasi |
| --- | --- |
| K1 · Tenang | Suara biasa; mikrofon sekitar 50 cm dari masing-masing pemeran. |
| K2 · Gangguan latar | Dialog, jarak, dan volume bicara seperti K1; tambah satu sumber tetap, misalnya kipas. Hindari angin langsung ke mikrofon. |
| K3 · Pelan dan jauh | Latar tenang; pasien bersuara lebih pelan; mikrofon sekitar 100 cm. Ini kondisi gabungan, bukan pemisahan pengaruh jarak dan volume. |

Urutan K1/K2/K3 diseimbangkan antar skenario. Gunakan HP, model STT, bahasa/pengaturan, dan versi aplikasi yang sama. Catat durasi audio, logat, jarak, gangguan nyata, versi model, waktu proses, serta kegagalan. Dua cuplikan bergambar bukan seluruh bank 12 skenario.

## 5. Acuan dan ukuran penilaian

Dua penyusun mendengarkan audio yang benar-benar direkam, lalu menyepakati transkrip manual, label pembicara, dan daftar fakta. Acuan bukan sekadar naskah yang seharusnya dibaca. Simpan keluaran STT sebelum koreksi LLM/perawat.

| Ukuran | Cara menghitung / melaporkan |
| --- | --- |
| WER · kesalahan kata [2,3] | (S + D + I) / N × 100%. S = kata diganti; D = hilang; I = tambahan; N = jumlah kata acuan. Semakin rendah semakin baik. |
| Ketepatan peran [2] | Kata cocok dengan peran benar / kata cocok yang dapat dinilai × 100%. Laporkan juga cakupan kata yang dinilai terhadap N; ini ukuran lokal, bukan DER. |
| Informasi penting | Hitung fakta benar / fakta acuan per kategori: angka/waktu, negasi, dan ketidakpastian. Sajikan jumlah benar/total dan contoh kesalahan; jangan hanya WER. |
| Waktu dan kegagalan | Detik dari kirim audio hingga transkrip diterima; laporkan durasi audio dan proses gagal/total percobaan. |

Untuk WER, tetapkan normalisasi yang sama: huruf kecil, tanda baca diabaikan, angka diseragamkan (mis. 6 → enam). Negasi dan koreksi diri tetap dihitung. Bandingkan WER tiap skenario antarkondisi; ringkas median/rentang serta WER gabungan. Dasar variasi gangguan: [4]; pengaturan 50/100 cm adalah adaptasi lokal.


---

# Hasilnya digunakan untuk apa?

## 6. STT menjadi dasar evaluasi dokumentasi

Satu audio menghasilkan satu transkrip STT yang dipakai pada kedua jalur. Dengan masukan yang sama, penilaian dapat menunjukkan manfaat bantuan LLM tanpa mencampurkannya dengan perbedaan kualitas rekaman.

| Baseline · STT saja | Proposed · STT + LLM |
| --- | --- |
| Perawat membaca transkrip STT, lalu menyusun catatan tanpa bantuan LLM. | LLM menyusun draf dari transkrip STT yang sama, lalu perawat memeriksa dan menyuntingnya. |
| Simpan catatan akhir dan waktu kerja manusia. | Simpan draf awal, catatan akhir, waktu proses LLM, dan waktu kerja manusia. |

## 7. Ukuran hasil dokumentasi [5]

| Ukuran | Cara menilai |
| --- | --- |
| Kelengkapan | Fakta relevan acuan yang tercakup benar / seluruh fakta relevan acuan × 100%. |
| Kesesuaian isi | Periksa tiap fakta: isi, negasi, angka, waktu, dan pembicara sesuai atau tidak. Laporkan proporsi fakta keluaran yang sesuai dan jenis kesalahannya. |
| Konsistensi faktual | Pernyataan keluaran yang didukung acuan audio/manual / seluruh pernyataan keluaran × 100%. Tandai tambahan tanpa dasar; untuk draf LLM telusuri juga dukungan dari transkrip masukan. |
| Waktu | Pisahkan waktu mesin dan waktu menyusun/mengoreksi sampai catatan siap. Kualitas tetap dinilai, meskipun proses lebih cepat. |

Gunakan format catatan dan akses dengar ulang yang sama; seimbangkan penugasan agar orang yang sama tidak mengerjakan audio identik pada kedua jalur. Dua penilai menilai fakta dengan rubrik yang disepakati. Jika pembagi nol, tulis “tidak dapat dinilai”, bukan 100%.

## 8. Bukti yang masuk laporan PA

Bab Metode: naskah tervalidasi, kondisi rekaman, acuan manual, versi sistem, dan rumus. Bab Hasil: tabel K1/K2/K3, contoh kata/fakta yang berubah, serta perbandingan kualitas dan waktu baseline–proposed. Lampiran: audio beridentitas simulasi, transkrip asli, daftar fakta, draf awal, catatan akhir, dan lembar penilaian.

Kesimpulan menjawab: seberapa tepat transkripsi pada kondisi uji; informasi apa yang rawan berubah; dan apakah LLM membantu dokumentasi dengan mutu yang terjaga. Hasil dipakai untuk memperbaiki perekaman dan pemeriksaan catatan, lalu mendukung telaah dokter di luar aplikasi. Ketepatan diagnosis tidak diuji dalam rancangan ini.


---

# Sumber dan batas penggunaan

Sumber berikut mendasari konsep dialog dan cara menilai. Skenario, jarak, jumlah rekaman, serta rubrik lokal adalah adaptasi untuk PA dan perlu ditinjau sebelum pengambilan data utama.

## [1] Dasar penyusunan dialog

Open RN. Nursing Fundamentals 2e, §4.3 Assessment. Dipakai untuk wawancara pengkajian dan pembedaan laporan pasien (subjektif) dengan hasil pemeriksaan (objektif). Sumber ini tidak menyediakan dialog A/B secara verbatim.

[Baca Open RN · Assessment](https://wtcs.pressbooks.pub/nursingfundamentals/chapter/4-3-assessment/)

## [2] Evaluasi transkripsi dan pembicara

Tran, B. D., dkk. (2023). Automatic speech recognition performance for digital scribes. AMIA Annual Symposium Proceedings 2022, 1072–1080. Dasar penggunaan WER dan perhatian pada atribusi pembicara dalam percakapan klinis. Hasil penelitian tersebut bukan target angka kelulusan PA.

[Baca penelitian Tran dkk.](https://scholarlycommons.henryford.com/research_articles/60/)

## [3] Perhitungan kesalahan kata

NIST. Speech Recognition Scoring Toolkit (SCTK). Rujukan alat pencocokan dan penilaian transkrip otomatis terhadap transkrip acuan. Aturan normalisasi tetap ditetapkan dan dilaporkan untuk data PA.

[Buka NIST · SCTK](https://github.com/usnistgov/SCTK)

## [4] Variasi gangguan dan pembicara

Feng, L., dkk. (2021; revisi 2022). ASR-GLUE: A New Multi-task Benchmark for ASR-Robust Natural Language Understanding. Dasar mengamati dampak kebisingan dan variasi pembicara pada sistem berbasis ASR. Bukan protokol klinis dan tidak menentukan jarak 50/100 cm atau 36 rekaman.

[Baca ASR-GLUE](https://arxiv.org/abs/2108.13048)

## [5] Evaluasi isi catatan LLM

Ben Abacha, A., dkk. (2023). An Investigation of Evaluation Methods in Automatic Medical Note Generation. Findings of ACL, 2575–2588. Dasar membandingkan fakta keluaran dengan acuan serta memeriksa penghilangan dan tambahan informasi. Adaptasinya di PA tetap hanya percakapan perawat–pasien.

[Baca penelitian Ben Abacha dkk.](https://aclanthology.org/2023.findings-acl.161/)

## Status naskah

Ringkasan dokumen PA sebelumnya; sumber daring diperiksa 29 Oktober 2026. Belum ada hasil ukur baru. Dialog tidak diklaim sebagai instrumen SDKI tervalidasi. Sebelum uji utama, minta tinjauan pembimbing serta perawat/dosen keperawatan atas naskah, daftar fakta, rubrik, dan jumlah rekaman. Semua pemeran dan data menggunakan simulasi dengan persetujuan.
