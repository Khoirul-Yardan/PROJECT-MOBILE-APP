# Pengambilan data dan tabel perbandingan Bot BPJS

22 Oktober 2026. **Rancangan untuk pilot dan peninjauan pembimbing. Belum ada hasil eksperimen utama.** PDF dosen dan naskah PA tab `t.0` dibaca kembali pada tanggal ini. Naskah Google Docs tidak diubah. Contoh dan kode peserta di bawah fiktif.

## 1. Apa yang sebenarnya diuji?

Pertanyaan utama PA tetap: apakah bantuan LLM memperbaiki kelengkapan dan konsistensi dokumentasi serta mengurangi waktu kerja, ketika transkrip STT masukannya sama? Pengujian STT menjelaskan kualitas masukan dan batas kemampuan sistem, bukan menggantikan eksperimen utama dengan lomba model.

| Lapisan | Perbandingan | Unit | Hasil yang dilaporkan |
|---|---|---|---|
| Komponen STT | Kondisi acuan versus perubahan satu faktor | Satu tuturan; pemeran dan bahan yang sama | S/D/I/N, WER, selisih WER, durasi, WPM, kegagalan |
| Percakapan | C0, C1, C2 pada 12 skenario | Percakapan perawat–pasien, dianotasi per tuturan | WER, atribusi peran, negasi/angka/satuan/ketidakpastian |
| Dokumentasi | Baseline manual dari STT versus draf LLM yang disunting perawat | Catatan lima kolom dari input STT identik | Kelengkapan, kesesuaian, konsistensi faktual, waktu mesin/manusia |

Saat ini engine yang diinstrumentasi adalah AssemblyAI. Tabel antarkondisi **bukan tabel perbandingan beberapa model STT**. Jika pembimbing meminta perbandingan engine, kirim berkas audio yang identik ke setiap engine, pisahkan konfigurasi, dan gunakan referensi serta normalisasi yang sama. Tidak perlu menambah engine hanya untuk memperbanyak tabel.

## 2. Parameter yang cocok

| Parameter | Pelaksanaan | Pengukuran dan kontrol | Prioritas |
|---|---|---|---|
| Panjang tuturan | Jawaban pendek, sedang, panjang pada bank K01–K12 | Durasi aktual dari awal sampai akhir suara, termasuk jeda internal; <3, 3–15, >15 detik sebagai kategori operasional lokal | Utama komponen |
| Tempo | B0 normal; TL lambat; TC cepat, bahan sama | WPM = 60 × jumlah kata referensi / detik tuturan. Target pilot 0,75×/1,25× bukan hasil pengukuran | Utama komponen |
| Bahasa/register | Indonesia baku, Indonesia percakapan, campur Jawa–Indonesia | Referensi masing-masing sesuai audio; fakta disetarakan, penutur bilingual meninjau. Jangan menerjemahkan hipotesis sebelum WER | Tambahan relevan Lamongan |
| Intonasi/prosodi | B0 alami versus PE penekanan kata tertentu | Kata, arti, jarak, tempo dijaga; catat kata fokus dan cek kepatuhan. F0 tidak diukur aplikasi | Eksploratif |
| Volume | B0 biasa versus VL pelan pada jarak tetap | Catat cara perekaman/AGC; jangan menyebut level dB SPL tanpa alat ukur | Tambahan |
| Noise | C1 kipas/AC nyata; atau N15/N10 sintetis | C1 bukan otomatis SNR tertentu. Turunan sintetis menyimpan sumber, gain, mask, dan SNR terukur | Sesuai sumber daya |
| Jarak | Kondisi terpisah J100 dengan volume biasa | Jangan memakai C2 untuk menyimpulkan efek jarak saja: C2 mengubah jarak dan volume | Opsional |
| Durasi sesi | Dialog koheren sekitar 1/3/5 menit | Durasi, kata, fakta, giliran dan latensi aktual; perubahan durasi bukan efek murni karena isi berubah | Opsional sesudah inti |
| Fenomena makna | Negasi, koreksi angka, ketidakpastian, jeda, overlap | Acuan dari audio, penilaian manusia; jangan menyimpulkan keamanan hanya dari WER | Wajib pada percakapan |

Bedakan intonasi, keras suara, kecepatan, dan jenis kalimat. Contoh `Tidak demam` dengan penekanan pada `tidak` dapat dibandingkan secara leksikal; membandingkan pertanyaan dengan pernyataan yang berbeda kata/arti bukan isolasi intonasi. Batas durasi dan target tempo di atas adalah rancangan proyek, bukan ambang universal dari jurnal.

**Beban kerja yang disarankan:** pertahankan rancangan 36 percakapan utama, lakukan pilot terpisah, kemudian pilih blok komponen bersama dosen. Paket lengkap yang sudah tersedia berisi 144 rekaman manusia dan 32 turunan noise opsional; jumlah itu tidak wajib dan belum merupakan ukuran sampel tervalidasi. Jangan mengubah definisi atau jumlah setelah melihat skor untuk memperbagus hasil.

## 3. Dasar referensi dan koreksi terhadap PDF

| Referensi primer | Kegunaan untuk proyek | Batas penerapan |
|---|---|---|
| [Tran dkk., AMIA volume 2022, terbit 2023](https://scholarlycommons.henryford.com/research_articles/60/) | Memisahkan evaluasi transkripsi dan atribusi pada percakapan klinis | Kesamaan jumlah 36 rekaman tidak menjadikan hasil mereka pembanding angka langsung untuk bahasa/perangkat kita |
| [Feng dkk., ASR-GLUE, 2022](https://arxiv.org/html/2108.13048v2) | Kondisi akustik terkontrol; contoh tingkatan SNR | Studi juga memakai reverberasi. Paket kita memisahkan faktor; bukan replikasi penuh |
| [Tazakka dkk., SIGUL 2024](https://aclanthology.org/2024.sigul-1.18/) | Campur kode merupakan persoalan ASR tersendiri | Studi Indonesia–Inggris, bukan bukti kinerja Jawa–Indonesia |
| [Widiaputri dkk., EMNLP 2023](https://aclanthology.org/2023.emnlp-main.1045/) | Prosodi relevan terhadap interpretasi ujaran Indonesia | Bukan eksperimen klinis; tidak menetapkan ambang intonasi PA |
| [Ben Abacha dkk., Findings ACL 2023](https://aclanthology.org/2023.findings-acl.161/) | Evaluasi catatan berdasarkan fakta, penghilangan dan tambahan informasi | Rubrik disesuaikan ke lima kolom dan fakta pengkajian |
| [Asgari dkk., npj Digital Medicine 2025](https://www.nature.com/articles/s41746-025-01670-7) | Taksonomi kesalahan dan penilaian dampaknya | Sudah terbit jurnal, bukan hanya medRxiv. Label major/minor membutuhkan penilai klinis; angka artikelnya bukan hasil/target PA |

Dokumentasi [bahasa AssemblyAI](https://www.assemblyai.com/docs/pre-recorded-audio/supported-languages) dan [diarization](https://www.assemblyai.com/docs/pre-recorded-audio/label-speakers) digunakan untuk konfigurasi layanan. Daftar dukungan bergantung model; pengaturan aplikasi tetap `language_code=id`. Uji JI menilai konfigurasi Indonesia pada campur kode, bukan mengklaim dukungan produk multibahasa. Satu tuturan memakai konfigurasi tanpa diarization; jangan menggabungkan skornya dengan percakapan dua pembicara sebagai satu populasi pengujian.

Daftar rujukan lain, status dan batas verifikasi ada pada [rancangan rinci](RANCANGAN-UJI-STT-PER-KALIMAT-DAN-BOT-BPJS.md). Klaim dari artikel yang belum berhasil diakses tidak dipakai untuk menentukan target.

## 4. Alur di Bot BPJS

Mode penelitian tersedia pada sumber lokal melalui ikon **Pengujian PA** di Bot BPJS. Perubahan native memerlukan APK baru; keberadaan kode bukan bukti fitur telah terpasang pada HP.

1. Masuk ke akun, buka Pengujian PA, pilih **Pilot / latihan** terlebih dahulu. Gunakan identitas fiktif dan persetujuan pemeran untuk perekaman serta pemrosesan layanan eksternal.
2. Isi kode unik, misalnya `T-K04-P01-TC`, kode bahan `K04`, pengulangan `1`, kode pemeran, perangkat, bahasa, jarak dan catatan kondisi. Untuk TC, kode acuan berisi `T-K04-P01-B0`. Acuan harus penutur, bahan, pengulangan, perangkat, dan konfigurasi yang sama. Ulangi pengambilan dengan kode rekaman baru, jangan menduplikasi kode.
3. Pilih **Satu tuturan — uji komponen** untuk kartu terisolasi atau **Percakapan dua pemeran** untuk skenario utama. Awali dialog dengan perawat sesuai pemetaan konteks aplikasi. Pemetaan ini harus dinilai, bukan dianggap selalu benar.
4. Rekam atau impor audio. N15/N10 harus memakai berkas campuran yang telah disiapkan. Simpan audio persis yang dikirim, hash dan catatan sumber; jangan merekam lewat alat kedua sebagai pengganti bukti input.
5. Jalankan STT. Mode satu tuturan membutuhkan API key AssemblyAI langsung; dialog memakai relay dengan fallback sesuai aplikasi. Jalur, payload dan model yang dilaporkan layanan masuk arsip. Model yang tidak dilaporkan tetap dinyatakan tidak diketahui.
6. Untuk dialog, pilih provider/model LLM yang disepakati protokol, lalu pilih tugas dokumentasi sebelum membaca transkrip. Mode penelitian memakai tepat slot kredensial yang dipilih, tanpa berpindah provider otomatis saat gagal; pilihan dikunci setelah draf berhasil terlihat. Timer mulai saat masukan/draf dibuka. Draf memakai masukan T0 yang dibekukan. Relabel tersedia sebagai eksperimen tambahan dan tidak mengganti masukan utama. Jika provider gagal, simpan kegagalannya; pergantian provider untuk diagnosis masalah hanya dilakukan pada pilot, bukan dicampur ke eksperimen utama.
7. Referensi dibuat independen dari audio oleh dua penyusun, lalu disepakati. Setelah tugas dokumentasi selesai, isi referensi dan kode pemeriksa. Untuk satu tuturan, isi durasi terukur bila tersedia. WER di layar adalah seluruh klip; pada klip satu tuturan, nilainya sekaligus WER tuturan tersebut. Jangan memakai seluruh dialog sebagai satu skor “per kalimat”.
8. Ekspor audio, JSON dan CSV ke arsip privat. Riwayat lokal menyimpan tahap yang selesai serta kegagalan. Membuka kembali arsip tidak menganggap pekerjaan terputus sebagai tugas selesai.

Arsip yang sudah dibuat sebelum kolom baru ada perlu diperlakukan sebagai data pilot/versi lama. Alat analisis tidak menebak kode penilai, pasangan, atau tahap penelitian yang hilang.

**Batas tugas manusia:** aplikasi menyediakan timer tugas per arsip, tetapi bukan sistem pembagian tugas enam penilai atau penilaian buta. Mengerjakan kedua kondisi pada perangkat/sesi yang sama ditandai risiko pilot/efek belajar. Untuk eksperimen utama, gunakan penugasan berimbang pada paket PA, penilai berbeda untuk rekaman yang sama, pisahkan bahan baseline dari draf, dan catat waktu penugasan eksternal di lembar penilaian. Jangan menganggap semua tugas lokal otomatis memenuhi desain utama.

## 5. Data minimum yang harus dipertahankan

| Tahap | Bukti |
|---|---|
| Sesi | Kode bahan/rekaman/pemeran, tahap penelitian, pengulangan, kondisi, bahasa, perangkat, jarak, tanggal, versi sumber |
| Audio | Berkas asli yang dikirim, SHA-256, ukuran, sumber mikrofon/impor, format aktual dari inspeksi audio |
| T0 | Teks mentah, kelompok pembicara, words/utterances dan waktu yang disediakan API, konfigurasi dan model, percobaan, waktu proses |
| Acuan | Referensi verbatim dari audio, normalisasi, pemeriksa, batas tuturan dan label peran acuan; deviasi dari naskah dicatat |
| T1 | Input relabel, prompt/provider/model, label keluaran dan waktu; analisis tambahan |
| D0 | Input/hash yang sama dengan baseline, prompt/hash/provider/model, draf awal dan waktu LLM |
| Baseline final / D1 | Lima kolom catatan, kode penyusun, waktu kerja, status tugas |
| Penilaian | Fakta acuan, klaim keluaran, dukungan/kontradiksi/tambahan, kesalahan negasi/angka/satuan/ketidakpastian, penilai |

Respons API yang diarsipkan memakai daftar field bukti yang diizinkan, bukan salinan semua field tanpa penyaringan. Key dan URL upload tidak ikut. SNR, F0, dB SPL, format/durasi audio independen dan keterpahaman klinis **tidak diukur otomatis**. Durasi layanan diberi label sumbernya; jangan menyamakan timer tombol rekam dengan durasi tuturan.

## 6. Menghasilkan tabel

Simpan hasil pada folder privat `data-penelitian/` yang dikecualikan Git. Contoh perintah dari root proyek:

```powershell
python web/tests/bandingkan_stt_pa.py data-penelitian/ekspor-pilot data-penelitian/tabel-pilot-01
```

Folder hasil harus baru agar pengolahan tidak menimpa hasil sebelumnya. Setiap arsip hanya boleh memiliki satu ekspor terbaru di folder masukan. Semua ekspor lama tetap disimpan di lokasi arsip terpisah.

| Berkas keluaran | Fungsi |
|---|---|
| `hasil-stt-terverifikasi.csv` | Satu baris per arsip; WER dihitung ulang dari referensi yang terhubung ke T0, dengan kode pemeriksa. Skor yang tidak memenuhi syarat dikosongkan dan diberi alasan |
| `perbandingan-kondisi.csv` | Jumlah rekaman, yang dinilai/tidak dinilai, gagal/kosong, S/D/I/N dan WER micro; pilot, bahasa, mode, dan konfigurasi terpisah |
| `perbandingan-berpasangan.csv` | Selisih WER kondisi − acuan dalam poin persentase; pasangan tidak sah ditandai, bukan dihitung |
| `waktu-dokumentasi.csv` | Waktu manusia dan LLM terpisah, penilai, pemeriksaan input bersama, penanda risiko pilot |
| Tujuh lembar dasar dari pengolah lama | Inventaris/tahapan/segmen serta templat penilaian manusia. Gunakan tabel STT terverifikasi untuk analisis, bukan skor tersalin pada inventaris lama |

Contoh bentuk tabel Bab 4, **seluruh hasil belum diukur**:

| Kondisi | Rekaman dinilai/total | N kata | S | D | I | WER micro (%) | Pasangan valid | ΔWER (pp) |
|---|---|---|---|---|---|---|---|---|
| B0 normal | — | — | — | — | — | — | — | acuan |
| TC cepat | — | — | — | — | — | — | — | — |
| PE penekanan | — | — | — | — | — | — | — | — |
| JI campur bahasa | — | — | — | — | — | — | — | — |

WER micro = `100 × Σ(S+D+I) / ΣN`. WER dapat melebihi 100%. Keluaran STT kosong dengan referensi valid dihitung sebagai penghapusan seluruh kata; kegagalan API tanpa transkrip tidak diberi WER nol. Referensi kosong tidak dinilai. Skor tanpa pemeriksa atau dengan input/percobaan berbeda dikeluarkan dari agregasi dan alasannya dilaporkan. Beberapa T0 dalam satu arsip memerlukan pemilihan eksplisit sesuai protokol; skrip tidak memilih hasil terbaik.

ΔWER per pasangan tersedia per rekaman. Jangan mengurangi rerata kelompok TC dengan seluruh B0 bila jumlah/bahan berbeda. Kelompok durasi dan WPM hanya deskriptif bila bahan berbeda; simpulan kausal memerlukan kontrol yang sesuai. Metadata model yang tidak lengkap ditandai pada kolom peringatan.

Untuk dialog, salin [templat anotasi per tuturan](PAKET-UJI-PA/UJI-PER-KALIMAT/anotasi-untuk-pengolah-kosong.csv), tentukan batas dari audio, lalu selaraskan bagian hipotesis berdasarkan waktu kata. Setiap kata hipotesis hanya dialokasikan sekali. Jawaban yang hilang tetap mempunyai baris referensi dengan hipotesis kosong; sisipan tetap dimasukkan pada unit terkait. Isi `alignment_checked=yes` hanya setelah pemeriksaan manusia.

```powershell
python web/tests/bandingkan_stt_pa.py data-penelitian/ekspor-utama data-penelitian/tabel-utama-01 --tuturan data-penelitian/anotasi.csv
```

Tambahan `hasil-tuturan.csv` menghitung S/D/I/N per unit yang sudah diperiksa. Skrip tidak melakukan segmentasi acuan otomatis dari tanda titik atau offset hasil split aplikasi.

## 7. Peran pembicara dan penilaian dokumen

Ikuti definisi naskah PA terbaru: **ketepatan peran bersyarat pada kata yang cocok setelah alignment**, yaitu kata cocok berlabel benar dibagi semua kata cocok yang bisa dinilai. Laporkan penyebut dan coverage terhadap kata referensi. Substitusi/insersi tetap masuk WER, tetapi bukan penyebut ketepatan peran. Ini bukan DER berbasis durasi. Tabel anotasi lama berbasis unit boleh dipakai sebagai analisis tambahan dengan nama berbeda, bukan menggantikan metrik naskah.

| Keluaran | Fakta benar/relevan → kelengkapan | Klaim didukung/total → konsistensi | Kesesuaian isi | Waktu |
|---|---|---|---|---|
| Baseline final | — / — | — / — | — | kerja manusia |
| Proposed D0 | — / — | — / — | — | generasi LLM |
| Proposed D1 | — / — | — / — | — | koreksi manusia |

Kelengkapan hanya menghitung fakta yang tercakup **dengan benar**. Klaim tambahan, kontradiksi, dan penghilangan dicatat terpisah. Penilaian isi/fakta dilakukan manusia terhadap audio dan referensi; skrip tidak menciptakan nilai kualitas secara otomatis. Median/IQR waktu dilaporkan bersama jumlah dan pengelompokan penyusun; total waktu tidak otomatis menjumlahkan tahap yang saling tumpang tindih. Tidak menghitung WER ringkasan LLM.

## 8. Sebelum pengambilan data utama

- Dosen menyepakati blok uji, jumlah, definisi metrik, pengulangan dan aturan gagal/retry setelah pilot.
- Pemeran, dua penyusun referensi, penilai dokumentasi, persetujuan dan retensi arsip ditetapkan.
- APK dengan perubahan ini diuji di HP: rekam/impor, STT nyata, kegagalan, buka ulang arsip, ekspor dan cocokkan hash audio.
- Cantumkan versi build menggunakan `--dart-define=PA_SOURCE_REVISION=<commit-atau-id-build>`; bila working tree berubah, beri ID build unik dan simpan patch privat. Commit saja tidak mewakili perubahan yang belum di-commit.
- Bekukan provider/model/prompt, konfigurasi, normalisasi, urutan acak dan penugasan. Nilai yang belum tersedia tetap kosong, bukan nol.

Pemeriksaan perangkat dan API nyata belum merupakan bagian dari bukti unit test. Tidak ada rekaman atau angka hasil utama yang dibuat oleh dokumen ini.
