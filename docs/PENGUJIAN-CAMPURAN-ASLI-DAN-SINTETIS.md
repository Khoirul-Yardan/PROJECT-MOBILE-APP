# Pengujian Campuran: Rekaman ASLI + Sintetis Pelengkap (25 November 2026)

Dokumen ini menggantikan pembingkaian lama "pengujian sintetis" (K-026/K-027/K-029). Mulai sekarang setiap angka wajib berlabel **ASLI** (rekaman manusia) atau **SINTETIS** (TTS). Sintetis dipakai hanya untuk naskah yang belum punya rekaman asli dan sebagai pembanding berpasangan. Hasil lama tidak dihapus; statusnya tetap "sintetis, optimistis, bukan metrik utama PA".

Naskah acuan: `docs/NASKAH-PERCAKAPAN-10-PASIEN.pdf` (10 naskah: N01-N05 remaja, N06-N10 dewasa; semua pasien perempuan). Pagar §2 tetap: hanya percakapan perawat-pasien, data fiktif, tidak ada diagnosis oleh LLM.

## 1. Inventaris dan penamaan

Pola nama: `<kode>-<jenis>-<kelompok>-<topik>`; sintetis ditambah kondisi (`-D35`, `-D50`, `-D60`).

| Kode | Sumber | Berkas di `audio/` | Jenis | Catatan |
|---|---|---|---|---|
| N01 | Naskah 1, nyeri perut/haid | `audio/asli/N01-asli-remaja-pr-nyeri-haid.m4a` | ASLI | dulu `Narsum 1.m4a.mp4` |
| N02 | Naskah 2, demam | `audio/asli/N02-asli-remaja-pr-demam.m4a` | ASLI | dulu `Narsum 2` |
| N03 | Naskah 3, diare | `audio/asli/N03-asli-remaja-pr-diare.m4a` | ASLI | dulu `Narsum 3` |
| N04 | Naskah 4, cemas ujian | `audio/asli/N04-asli-remaja-pr-cemas-ujian.m4a` | ASLI | dulu `Narsum 4` |
| N05 | Naskah 5, batuk berdahak | `audio/asli/N05-asli-remaja-pr-batuk-berdahak.m4a` | ASLI | dulu `Narsum 5` |
| N06 | Naskah 6, mual hamil | `audio/asli/N06-asli-dewasa-pr-mual-hamil.m4a` | ASLI | dulu `Narsum 6` |
| N07-N10 | Naskah 7-10 (insomnia, nyeri lutut, mudah lelah, kontrol gula) | belum direkam | SINTETIS | `audio/sintetis/wav/` (varian praproses di `audio/sintetis/praproses/`) |
| L01 | Naskah LAMA v5 no.1 (Batuk, dewasa) | `audio/asli/L01-asli-dewasa-lk-batuk-dari-video.m4a` | ASLI | suara diambil dari `video/WhatsApp Video 2026-11-25 at 00.19.16.mp4` (salinan AAC tanpa re-encode); BUKAN dari PDF 10 naskah |
| L02 | Naskah LAMA v5 no.2 (Batuk, remaja), rekaman 16 | `audio/asli/L02-asli-remaja-lk-batuk-tenang.aac` | ASLI | salinan `16-remaja-batuk-tenang.aac` (aslinya dibiarkan); dari WhatsApp; jenis kelamin pemeran dugaan (F0 median 117 Hz), perlu konfirmasi |
| 17, 18 | Naskah lama Remaja-Batuk | `17-...aac`, `18-...aac` | ASLI | tidak dipakai (satu rekaman Remaja-Batuk cukup untuk satu slot); tidak diganti nama |
| L03-L10 | Naskah lama v5 no.3-10, laki-laki | `audio/sintetis/wav/L0x-sintetis-<kel>-lk-...-D35/D50/D60.wav` | SINTETIS | dipakai ulang dari dataset v2 (P07-P10, P17-P20) |

Isi video: dialog perawat laki-laki dengan pasien laki-laki pekerja pabrik (naskah lama no.1), sekitar 0-105 detik; setelah itu obrolan kru produksi. Yang diambil sebagai data hanya 0-104,7 detik. Audio penuh tetap utuh di `audio/L01-...m4a` (172,2 detik).

Turunan: `audio/asli/wav16k/<id>.wav` (potongan 16 kHz mono) dan `audio/asli/praproses/<id>__2-praproses.wav` (praproses aplikasi `highpass+spectral_gating+agc_v1`). Semua folder `audio/` dan `data-penelitian/` di-gitignore (privat).

Bagian yang dibuang dari rekaman asli (bukan naskah): pembuka kesepakatan peran/hitung mundur dan penutup ("thank you", "nice"); waktunya dicatat per berkas di `meta_asli.json` (`potong`, `catatan_potong`).

## 2. Cara uji

Whisper lokal `large-v3-turbo` (sama dengan K-026/K-027), `language=id`, beam 5. N0 = audio apa adanya, N2 = setelah praproses aplikasi. Skrip: `tool/sintesis/v4_campuran.py` (tahap `asli`, `sintetis`, `stt`, `analisis`, `acuan`, `wer-acuan`). Pipeline dan prompt Bot BPJS tidak berubah.

Sintetis: mesin v2 (suara neural jv/su untuk pasien dengan variasi formant/nada, perawat `id-ID-GadisNeural`, jeda dan disfluensi, gema ruang, derau campuran terkalibrasi). Perawat dan pasien sengaja sama-sama perempuan (sapaan naskah: "Kak", "Sus", "Bu"); ini lebih sulit dipisahkan daripada pasangan lawan jenis pada v2. Kondisi D35/D50/D60 = derau 35/50/60 dB SPL pada jarak 50 cm. Rekaman asli tidak punya kalibrasi dB.

## 3. Hasil

Rata-rata per kelompok (N01-N06 untuk ASLI; N01-N10 untuk SINTETIS). `isi` = recall kata isi naskah (bag-of-words); `kritis` = recall angka dan kata negasi.

| Kelompok | n | WER vs naskah | isi | kritis | panjang transkrip / naskah |
|---|---|---|---|---|---|
| ASLI N0 | 6 | 79,3% | 87,7% | 96,7% | 1,63 |
| ASLI N2 | 6 | 80,1% | 86,9% | 96,7% | 1,63 |
| SINTETIS D35 N0 | 10 | 9,9% | 93,8% | 93,2% | 1,00 |
| SINTETIS D35 N2 | 10 | 10,4% | 93,6% | 93,2% | 1,00 |
| SINTETIS D50 N0 | 10 | 11,8% | 91,7% | 93,2% | 1,00 |
| SINTETIS D50 N2 | 10 | 12,2% | 90,8% | 94,6% | 1,00 |
| SINTETIS D60 N0 | 10 | 24,1% | 79,5% | 86,1% | 1,00 |
| SINTETIS D60 N2 | 10 | 24,7% | 78,5% | 87,3% | 1,00 |

Rincian per berkas: `data-penelitian/uji-campuran-20261125/analisis.json`.

Per rekaman ASLI (N0): N01 WER 69,6% / isi 88,6%; N02 74,7% / 86,6%; N03 87,4% / 83,1%; N04 77,5% / 87,8% (kritis 80%); N05 91,2% / 86,2%; N06 75,5% / 93,8%.

L01 (video, naskah lama, pemeran mengikuti naskah): tanpa VAD WER 62,6% (satu jendela 30 detik pertama hilang jadi "selamat menikmati"); dengan VAD 36,4% (isi 74,7%, kritis 56,2%); praproses N2 36,4% menjadi 37,9% (VAD). Suara pasien pelan, latar bising; ini kasus K2/K1 yang nyata dan paling sulit di set ini.

## 4. Temuan (apa yang boleh dan tidak boleh disimpulkan)

1. **WER terhadap naskah TIDAK valid untuk rekaman ASLI N01-N06.** Pemeran berimprovisasi: transkrip rata-rata 1,63x lebih panjang dari naskah (sisipan kalimat, sapaan "Dik/Kak", "Oke aku bantu cek dulu" dsb.), sehingga WER 70-91% sebagian besar adalah sisipan, bukan salah dengar. Jangan dikutip sebagai galat STT di laporan. Yang masih bermakna: recall isi naskah 83-94% dan angka/negasi terjaga (kritis 100% di lima dari enam; N04 80% karena pemeran mengucap "beberapa minggu" menggantikan "dua minggu" pada naskah). Isi klinis naskah hampir seluruhnya tertangkap.
2. **WER valid hanya bila ada acuan manual** (transkrip yang didengarkan manusia). Draf sudah disiapkan di `data-penelitian/uji-campuran-20261125/acuan-manual/<id>.txt` dari keluaran N0 dengan status `DRAF-BELUM-DIVERIFIKASI`. Cara: dengarkan `audio/asli/wav16k/<id>.wav`, koreksi teks, ubah baris pertama menjadi `STATUS: DIVERIFIKASI`, lalu `python -I tool/sintesis/v4_campuran.py wer-acuan`. Draf bukan acuan sampai diperiksa (acuan dari STT sendiri akan membuat WER tampak terlalu bagus).
3. **Sintetis terbukti optimistis.** Pada naskah yang sama (N01-N06, D35) WER sintetis 7-22% memakai acuan naskah yang pasti benar; ini tidak dapat dibandingkan langsung dengan WER asli di atas. Perbandingan berpasangan yang adil baru bisa dibuat setelah acuan manual asli selesai.
4. **Efek praproses (N2) pada rekaman asli kecil dan tidak konsisten** (WER +0,8 poin rata-rata, isi -0,8 poin; N06 membaik, N05 memburuk). Sejalan dengan K-026/K-027: spectral gating tidak menolong Whisper besar pada audio yang sudah cukup bersih. Pada L01 (bising, pelan) juga tidak membantu. Untuk sintetis D60, N2 praktis sama dengan N0 (24,7% vs 24,1%).
5. **Derau menaikkan WER sintetis tajam di D60** (9,9% pada D35 menjadi 24,1% pada D60; recall isi 93,8% menjadi 79,5%). Rekaman asli kita tenang (ruang biasa), jadi belum mewakili D50-D60; rekam ulang dengan latar nyata bila kondisi ini ingin diklaim.
6. **VAD berpengaruh besar pada rekaman pelan** (L01: 62,6% menjadi 36,4%). Catat di eksperimen: konfigurasi VAD harus tetap dan dilaporkan.

## 5. Keterbatasan yang harus ditulis di laporan

- Hanya 6 rekaman asli dari naskah baru, identitas dan jumlah pemeran per berkas tidak tercatat (peran bergantian, sebagian pembuka menyebut tukar peran); ragam suara tidak mewakili 20 peserta rencana K-025.
- Kondisi rekaman asli tidak tercatat (jarak, perangkat, tingkat dB); jangan dilabeli C0/C1/C2 atau dB tanpa pengukuran.
- N07-N10 hanya sintetis sampai direkam; ucapan sintetis tidak memuat improvisasi sehingga WER-nya tidak boleh digabung dengan asli.
- Diarization (dua pembicara) tidak diuji di sini; yang diuji hanya STT lokal. Bot BPJS (AssemblyAI + LLM) belum dijalankan pada rekaman baru ini.
- Whisper lokal bukan mesin produksi (AssemblyAI); angka WER lokal tidak dapat dipindahkan ke klaim tentang aplikasi.

## 6. Langkah berikutnya

1. Pengguna memverifikasi `acuan-manual` untuk N01-N06 dan L01 (draf tersedia), lalu jalankan `wer-acuan`.
2. Rekam N07-N10 asli; setelah ada, ganti berkas sintetisnya di tabel (sintetis tetap disimpan sebagai pembanding).
3. Impor rekaman asli ke mode penelitian aplikasi (AssemblyAI + relabel + LLM) agar metrik PA (kelengkapan, kesesuaian isi, factual consistency) terisi; ini butuh perangkat dan kunci milik pengguna.

## 7. Uji metode koreksi pada data campuran (lanjutan K-029)

Laporan: `Dokumentasi/Uji-Metode-Koreksi-Transkrip-Campuran.pdf` (laporan sintetis lama tidak ditimpa). Skrip: `uji_metode_campuran.py`, `analisis_metode_campuran.py`, `laporan_metode_campuran.py` di `tool/sintesis/`; data `data-penelitian/uji-campuran-20261125/metode.json` dan `analisis_metode.json`. Metode sebelum dilatih; pada rekaman asli dinilai dengan recall kata isi dan angka/negasi, bukan WER.

- Rekaman asli (N0): kata isi naskah tertangkap tanpa koreksi 87,7%; Regex/Exact 87,9%; Fuzzy v3 87,3%; CSC 79,9% (merusak); LLM 91,1% tanpa kata isi dirusak. Contoh perbaikan LLM: "hide" menjadi "haid", "rangat" menjadi "air hangat".
- Sintetis (30 rekaman): WER tanpa koreksi 15,2%; Regex/Exact 15,2%; Fuzzy 15,3%; CSC 19,5%. LLM tidak terukur pada sintetis dan L01.
- Keterbatasan LLM: 31 dari 102 panggilan berhasil. `gemini-3.1-flash-lite` (model K-029) menjawab 503, jadi dipakai `gemini-3.5-flash`; lalu kuota harian habis. Angka LLM tidak boleh digabung dengan K-029. Lengkapi dengan `python -I tool/sintesis/uji_metode_campuran.py --model gemini-3.5-flash` saat kuota pulih (melanjutkan yang gagal).

## 8. Pembaruan: susunan 20 peserta sesuai revisi dosen, MP3 video, LLM (25 November 2026, sesi 2)

**Susunan** (10 remaja + 10 dewasa; 5 perempuan + 5 laki-laki per kelompok). Slot dengan rekaman asli memakai rekaman itu; slot kosong diisi sintetis:

| Kelompok | Asli | Sintetis pengganti |
|---|---|---|
| Remaja perempuan | N01-N05 (5) | - |
| Remaja laki-laki | L02 (1, jenis kelamin dugaan) | L04, L06, L08, L10 (4) |
| Dewasa perempuan | N06 (1) | N07-N10 (4) |
| Dewasa laki-laki | L01 dari video (1) | L03, L05, L07, L09 (4) |
| **Total** | **8** | **12** |

Sintetis N01-N06 tetap ada sebagai pembanding berpasangan dan tidak dihitung dalam 20 peserta. Slot Remaja laki-laki dan Dewasa laki-laki hanya terisi satu asli; rekaman asli laki-laki tambahan paling berguna untuk menggantikan sintetis.

**Penamaan baru** memuat jenis kelamin: `<kode>-<asli|sintetis>-<kelompok>-<pr|lk>-<topik>[-D35|D50|D60]`. Suara video dikonversi ke audio terpisah: `audio/asli/L01-asli-dewasa-lk-batuk-dari-video.mp3` (m4a asli tanpa re-encode tetap ada).

**Hasil per peserta, WER valid (naskah diikuti):** L02 (asli) WER 23,3%; L01 (asli, VAD) 36,4%; sintetis pengganti 0-11% pada 35 dB. Sintetis jauh lebih mudah daripada suara manusia, sehingga hanya sebagai pelengkap slot.

**LLM (Gemini, kunci dari pengguna lewat variabel lingkungan `GEMINI_API_KEY`, tidak disimpan di berkas).** `gemini-3.1-flash-lite` (model K-029) terus menjawab 503. Kuota harian gratis tiap model ternyata kecil (sekitar 20 panggilan per model per hari): `gemini-3.5-flash` menghasilkan 53 panggilan berhasil, `gemini-2.5-flash` hanya 18, `gemini-3-flash-preview` kena batas laju (429). Yang dianalisis adalah `gemini-3.5-flash` saja (satu model per tabel):
- Asli N01-N06 lengkap (3 jalan): kata isi tertangkap 87,7% (tanpa koreksi) menjadi 91,1% (N0) dan 86,9% menjadi 91,0% (N2), tanpa kata isi dirusak.
- Sintetis pasangan: 8 dari 18 rekaman (WER 17,0% menjadi 9,1% pada rekaman yang terukur; subset berbeda, jangan dibandingkan langsung dengan 17,0% seluruh 18).
- Belum terukur: L01, L02, dan sintetis pengganti (kuota harian habis). Lanjutkan saat kuota pulih: `python -I tool/sintesis/uji_metode_campuran.py --model gemini-3.5-flash`, lalu `analisis_metode_campuran.py` dan `laporan_metode_campuran.py`.

Laporan: `Dokumentasi/Uji-Metode-Koreksi-Transkrip-Campuran.pdf` (5 halaman; dibuat ulang dengan susunan 20 peserta).
