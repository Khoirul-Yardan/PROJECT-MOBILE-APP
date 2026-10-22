# Paket tambahan uji STT per kalimat/tuturan

Draf 22 Oktober 2026. **Belum direkam atau dinilai.** Seluruh kalimat fiktif. Baca [protokol utama dan rujukan](../../RANCANGAN-UJI-STT-PER-KALIMAT-DAN-BOT-BPJS.md) sebelum memakai lembar ini.

## Cara mulai

1. Tinjau kartu bersama perawat/dosen; untuk BI/JI, minta penutur bilingual meninjau kewajaran dan kesetaraan fakta. Ejaan serta dialek diputuskan sebelum pengambilan data. Naskah Jawa di CSV adalah usulan, bukan terjemahan tervalidasi.
2. Pilih blok yang akan dilaksanakan. B0 merupakan acuan semua pasangan. N15/N10 opsional; jangan melaporkan semua 176 item jika hanya sebagian dikerjakan.
3. Lakukan pilot dengan dua kartu lain, dua penutur, tiga kondisi (normal/cepat/pelan). Tetapkan cara arsip, normalisasi, pengukuran dan konfigurasi sebelum data utama.
4. Salin paket ke **arsip penelitian privat**. Pertahankan paket dalam repo sebagai templat kosong; jangan memasukkan audio, respons API, identitas peserta, atau hasil berisi informasi pasien ke repo.
5. Pilih P01–P04, semuanya penutur dewasa yang nyaman memakai varian bahasa jika blok JI digunakan. Kode peserta tidak memuat nama asli. Peran pada kartu adalah peran dalam skenario, bukan identitas profesi pemeran.
6. Isi urutan rekaman/request secara acak dan seimbang sebelum eksperimen. Manifest belum diacak: jangan memakai urutan baris sebagai urutan pelaksanaan. Untuk TL/TC, kecepatan normal pribadi boleh dikalibrasi dari pilot terpisah agar B0 tidak selalu harus direkam lebih dahulu.
7. Rekam naskah sesuai kondisi, simpan audio dan hash. **Konteks pada CSV tidak ikut dibaca pada klip terisolasi.** Pada uji percakapan, konteks harus hadir dalam dialog.
8. Dua penyusun menghasilkan referensi dari audio. Jika pemeran salah baca, jangan menggantinya diam-diam dengan naskah: catat deviasi. Pengambilan ulang hanya mengikuti kriteria kegagalan rekaman yang ditetapkan sebelum melihat STT; simpan ID take yang diganti.
9. Isi hasil setelah pengukuran. Jangan menyalin naskah ke kolom referensi tanpa mendengar rekaman. Hasil klip terisolasi dipisah dari penilaian per tuturan dalam 36 percakapan utama.

Paket ini berisi instrumen penelitian. Sumber lokal kini menyediakan **mode Pengujian PA terpisah di Bot BPJS** untuk arsip privat audio, tahap STT/LLM, referensi dan timer. Alur produksi biasa tetap mempunyai kebijakan audio sendiri. Baca [panduan pengambilan data dan tabel](../../PANDUAN-PENGAMBILAN-DATA-BOT-BPJS.md); mode penelitian masih perlu uji perangkat/API dan pilot sebelum eksperimen utama.

## Berkas

| Berkas | Isi |
|---|---|
| [bank-kalimat.csv](bank-kalimat.csv) | 12 kartu Indonesia baku, konteks, peran, fakta dan fokus prosodi |
| [varian-bahasa.csv](varian-bahasa.csv) | 8 varian BI/JI untuk K04–K07; perlu tinjauan bilingual |
| [manifest-rencana.csv](manifest-rencana.csv) | 176 slot: 144 rekaman manusia dan 32 turunan noise opsional |
| [hasil-per-kalimat-kosong.csv](hasil-per-kalimat-kosong.csv) | 176 ID dengan seluruh hasil pengukuran kosong |
| [anotasi-tuturan-kosong.csv](anotasi-tuturan-kosong.csv) | Header untuk anotasi per tuturan dari percakapan; tambah baris berdasarkan audio |
| [konfigurasi-kosong.csv](konfigurasi-kosong.csv) | Header untuk konfigurasi yang dibekukan; jangan masukkan API key |

Generator paket lama `prepare_pa_dataset.py` tidak mengelola subfolder ini. Jangan menganggap paket lama sudah memasukkan rancangan 176 item.

## Kode kondisi dan pasangan

| Kode | Pelaksanaan | Jumlah |
|---|---|---:|
| B0 | Indonesia baku, tempo/volume/intonasi alami, tenang, jarak tetap sekitar 50 cm | 48 |
| TL | K04–K07, lebih lambat; target awal 0,75× WPM pribadi, ukur aktual | 16 |
| TC | K04–K07, lebih cepat; target awal 1,25× WPM pribadi, ukur aktual | 16 |
| VL | K04–K07, suara lebih pelan; jarak dan tempo dipertahankan | 16 |
| PE | K04–K07, tekankan kata fokus tanpa mengubah maksud/volume keseluruhan secara sengaja | 16 |
| BI | K04–K07, Indonesia percakapan dari CSV varian | 16 |
| JI | K04–K07, campur Jawa–Indonesia dari CSV varian | 16 |
| N15 | Turunan B0 K04–K07, noise nonucapan SNR target 15 dB | 16 |
| N10 | Turunan B0 K04–K07, noise nonucapan SNR target 10 dB | 16 |

Contoh: `T-K04-P01-TC` dibandingkan dengan `T-K04-P01-B0`. Untuk N15/N10, `pasangan_acuan_id` juga menunjuk audio sumber; bukan rekaman ulang. `snr_target_db` adalah rancangan, bukan nilai yang telah diukur. Simpan SNR aktual/metode/gain/mask pada catatan artefak noise di arsip privat.

K01–K03 menguji ujaran sangat pendek. K04–K10 kalimat sedang. K11–K12 jawaban panjang multi-klausa; istilah “per kalimat” pada paket dioperasionalkan sebagai per **tuturan**, bukan harus satu titik. Batas <3, 3–15, >15 detik ditentukan dari audio aktual. Jangan memaksa panjang target dengan diam atau menganggap target pada bank sebagai hasil.

## Arti kolom hasil dan aturan isi

| Kolom | Isi/aturan |
|---|---|
| `item_id` | Identik dengan manifest; satu unit konfigurasi pada pengukuran awal |
| `audio_sha256`, `path_audio_privat` | Hash dan lokasi privat audio yang benar-benar dikirim |
| `reference_id`, `hypothesis_id` | Rujukan berkas teks verbatim/normalisasi dalam arsip; jangan menaruh teks sensitif pada repo |
| `config_id` | Mengacu lembar konfigurasi; bedakan komponen satu suara dari payload produk dua pembicara |
| `attempt_id` | Misalnya A01; bila retry, tambah baris dengan ID percobaan baru, jangan menimpa hasil pertama |
| `start_ms`, `end_ms` | Batas ucapan dalam berkas asli, bukan hasil pembagian tanda baca STT |
| `durasi_ujaran_s` | `(end_ms-start_ms)/1000`, termasuk jeda internal, tanpa padding |
| `durasi_berkas_s` | Seluruh durasi audio, termasuk padding |
| `jumlah_kata_acuan`, `wpm` | N setelah normalisasi; WPM sesuai rumus protokol |
| `S`, `D`, `I`, `WER_persen` | Hasil alignment; WER=(S+D+I)/N×100, tidak dibatasi maksimum 100 |
| `negasi_acuan`, `negasi_salah_hilang` | Jumlah proposisi negatif acuan dan jumlah yang salah/hilang; bukan sekadar jumlah token “tidak” |
| `negasi_tambahan` | Jumlah klaim negatif tanpa dukungan; simpan ID bukti di anotasi terpisah |
| `angka_*`, `satuan_*` | Jumlah slot acuan dan salah/hilang untuk masing-masing kategori |
| `ketidakpastian_*` | Jumlah fakta tak pasti dan jumlah yang dipastikan secara salah/hilang |
| `waktu_stt_ms` | Batas waktu mulai/selesai mengikuti konfigurasi; catat apakah termasuk upload/poll |
| `status_request` | `sukses`, `sukses_kosong`, `gagal_api`, `timeout`, atau `tidak_dijalankan`; kosong sebelum pengukuran |
| `alasan_tidak_dinilai` | Alasan spesifik jika tidak ada skor; jangan isi WER=0 untuk gagal |
| `catatan` | Deviasi kondisi, mutu anotasi, rujukan error, status penilaian; bukan rahasia |

Setelah diukur, gunakan `0` hanya untuk jumlah yang benar-benar nol; kosong berarti belum tersedia, `NA` berarti tidak berlaku dengan alasan. Skor kesalahan berpenyebut nol ditulis NA, bukan 0%/100%. Simpan anotasi fakta beserta sumbernya untuk memeriksa hitungan agregat.

Pada `anotasi-tuturan-kosong.csv`, gunakan ID seperti `S01-C0-U04`. `peran_benar_T0/T1` bernilai 1/0 setelah dinilai, kosong sebelum dinilai, atau NA dengan alasan. Unit acuan yang dapat didengar tetapi hilang dari hipotesis dihitung salah untuk ukuran peran end-to-end yang didefinisikan protokol. Dua penilai menggunakan baris terpisah (`penilai_id`); simpan penilaian sebelum konsensus.

## Tabel yang dibawa saat diskusi dosen

- Cakupan wajib: 36 percakapan dan penilaian per tuturan; baseline/proposed masukan sama.
- Tambahan disarankan: 144 klip untuk bahasa, tempo, prosodi, volume; pilih blok sebelum mulai bila beban terlalu besar.
- Tambahan opsional: 32 turunan noise; uji 1/3/5 menit dan jarak terpisah belum termasuk manifest ini.
- Keluaran yang dinilai: teks/peran, fakta dalam lima kolom, dan waktu; bukan diagnosis/klaim BPJS.
- Kebutuhan sebelum eksekusi: arsip audio/respons mentah serta cara memisahkan relabel dari generasi draf.
