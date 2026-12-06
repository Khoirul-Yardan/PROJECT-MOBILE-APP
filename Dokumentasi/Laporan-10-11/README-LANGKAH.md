# Laporan 10/11 — Hasil Uji 3 Rekaman (Fuzzy vs LLM)

Folder ini berisi laporan, naskah, kode pengujian, dan data hasil uji tanggal 10 November 2026.
(Tanda "/" tidak boleh dipakai pada nama folder Windows, jadi namanya `Laporan-10-11`.)

## Isi folder

| Isi | Keterangan |
|---|---|
| `Laporan-Uji-3-Rekaman-Fuzzy-vs-LLM.pdf` | Laporan utama (angka, penjelasan, kesesuaian dengan PA v4, alasan gagal) |
| `naskah/` | Naskah dialog fiktif: `naskah-v4/` (3 naskah yang dipakai + file fakta), `Naskah-Dialog-10-Skenario.pdf` (10 skenario), `naskah-v5/buat_naskah.py` (pembuatnya) |
| `kode-pengujian/` | **Salinan** kode untuk dibaca/diarsipkan. Kode yang dijalankan tetap yang ada di akar proyek (lihat bawah) |
| `data-hasil/` | Arsip uji ke-3 (data laporan ini): JSON dan CSV, penilaian LLM-judge, diagnosa. **Tanpa audio** (berisi suara rekaman). Uji ke-1 dan ke-2 (sebelum perbaikan K-021) ada di `data-penelitian/` proyek sebagai jejak |

Audio asli dan hasil praproses ada di `audio/hasil-praproses/` pada akar proyek (di-gitignore).

## Yang dibutuhkan

| Kebutuhan | Dipakai untuk | Versi saat uji |
|---|---|---|
| Python 3 + `matplotlib` | Membuat laporan, hitung ulang WER | 3.10 / 3.10.8 |
| Microsoft Edge (atau Chrome) | Mencetak HTML menjadi PDF | terpasang di Windows |
| Flutter dan Dart | Uji langsung dan tes otomatis | Flutter 3.47, Dart 3.13 |
| ffmpeg | Mengubah rekaman AAC ke WAV 16 kHz | bebas |
| Kunci API AssemblyAI | STT | `ASSEMBLYAI_API_KEY` di `web/.env` |
| Kunci API Google Gemini | LLM koreksi, dokumentasi, penilai | `GOOGLE_API_KEY` di `mastra-test/.env` |

Berkas `.env` tidak ada di folder ini dan tidak boleh di-commit. Jalankan semua perintah dari **akar proyek**
(`D:\DOKUMEN\PROJECT MOBILE APP`) kecuali tertulis `cd app`.

## Langkah A — Buat ulang laporan (tanpa internet, tanpa kunci API)

Paling mudah dan cukup untuk membuktikan angka laporan:

```powershell
python tool/laporan_uji_3rekaman.py uji-langsung-20261110-lengkap-v3
```

Skrip membaca `data-penelitian/uji-langsung-20261110-lengkap-v3/ekspor`, **menghitung ulang semua WER**
dan menghentikan diri bila ada angka yang tidak cocok dengan arsip. Hasil: PDF di
`Dokumentasi/Laporan-10-11/`. (Isi `data-hasil/` di folder ini adalah salinan data itu; untuk
menjalankan dari salinan, kembalikan ke `data-penelitian/` di akar proyek.)

## Langkah B — Siapkan audio

```powershell
ffmpeg -i rekaman.aac -ar 16000 -ac 1 audio/wav16k/16-remaja-batuk-tenang.wav
```

Nama berkas harus persis sama dengan nama naskah di `docs/PAKET-UJI-PA/naskah-v4/`
(`16-remaja-batuk-tenang`, `17-remaja-batuk-kipas-ac`, `18-remaja-batuk-jauh-pelan-dialog2`).

## Langkah C — Praproses satu berkas (opsional)

```powershell
cd app
dart run tool/praproses_audio.dart ..\audio\wav16k\17-remaja-batuk-kipas-ac.wav ..\audio\hasil-praproses\coba.wav
```

Keluaran: laporan JSON berisi volume suara bicara, noise, dan SNR sebelum dan sesudah.

## Langkah D — Uji langsung (STT, fuzzy, LLM, dokumentasi)

Memakai API sungguhan; butuh kunci dan internet. Lama sekitar 10 menit.

```powershell
cd app
$env:PA_PROVIDER='gemini'
$env:PA_GEN_MODEL='gemini-3.5-flash-lite'
$env:PA_STAMP='coba-saya'
flutter test --no-pub test/live/jalankan_uji_pa.dart
```

Hasil: `data-penelitian/uji-langsung-coba-saya/` (arsip dan ekspor per rekaman).
Per rekaman dan per versi audio (asli dan praproses) uji menjalankan: STT, hitung WER terhadap naskah,
fuzzy 1 kali, LLM 3 kali, dokumentasi lima kolom + format pengkajian dari tiga teks (mentah, fuzzy, LLM).

Bila model Gemini mengembalikan HTTP 503 ("sibuk"), panggilan itu tercatat gagal. Ganti model lewat
`PA_GEN_MODEL` atau ulangi nanti.

## Langkah E — Penilaian LLM-judge

```powershell
python tool/nilai_judge_ringan.py uji-langsung-coba-saya gemini-3-flash-preview
```

Bila satu model kehabisan kuota, jalankan lagi dengan model lain (hasil yang sudah ada dilewati, tiap hasil mencatat model penilainya). Kunci lain bisa dipilih lewat `$env:GOOGLE_KEY_NAME='NAMA_KUNCI_DI_ENV'`. Memakai rubrik `judge_v1` (sama dengan `app/lib/services/bpjs_service.dart`). Penilai **harus model
berbeda** dari pembuat. Layanan gratis Google punya batas kuota harian; bila kuota habis skrip berhenti
dan hasil yang sudah ada disimpan. Jalankan lagi esok hari untuk melanjutkan (hasil lama tidak diulang).

## Langkah F — Diagnosa alasan gagal

```powershell
python tool/diagnosa_gagal_llm.py uji-langsung-coba-saya gemini-3.5-flash-lite 5
python tool/diagnosa_pengkajian.py uji-langsung-coba-saya gemini-3.5-flash-lite 4
```

`diagnosa_pengkajian.py` memeriksa kenapa format pengkajian gagal dibuat: apakah jawaban terbelah dua bagian
(temuan K-021) atau server sibuk.

Mengulang panggilan koreksi dan mencatat penyebab tiap kegagalan (HTTP 503, kuota, jawaban kosong, atau
ditolak aturan panjang). Kode aplikasi sendiri hanya mencatat "gagal" tanpa alasan.

## Langkah G — Buat laporan dari uji baru, dan tes otomatis

```powershell
python tool/laporan_uji_3rekaman.py uji-langsung-coba-saya
cd app
flutter analyze --no-pub
flutter test --no-pub
```

## Peta kode (lokasi asli di proyek)

| Fungsi | Berkas |
|---|---|
| Runner uji langsung | `app/test/live/jalankan_uji_pa.dart` |
| STT AssemblyAI | `app/lib/services/assemblyai_service.dart` |
| Praproses audio | `app/lib/services/audio_preprocess.dart`, `app/tool/praproses_audio.dart` |
| Fuzzy (fuzzy_v3) | `app/lib/services/bpjs_correction.dart` |
| Prompt LLM koreksi, dokumentasi, judge | `app/lib/services/bpjs_service.dart` |
| Format pengkajian (13 bagian) | `app/lib/services/bpjs_format.dart` |
| Hitung WER dan arsip | `app/lib/services/bpjs_research_service.dart` |
| Tes logika | `app/test/bpjs_pa_v4_test.dart` |
| Penilai ringan, diagnosa, laporan | `tool/nilai_judge_ringan.py`, `tool/diagnosa_gagal_llm.py`, `tool/laporan_uji_3rekaman.py` (+ `laporan_3_rekaman.py`, `laporan_hasil_uji.py`, `laporan_data_asli.py`) |

## Batas yang harus diingat

- Acuan WER = **naskah sementara**, bukan transkrip manual dua orang.
- Hanya 3 rekaman, remaja, topik batuk. Fuzzy disetel pada rekaman 17 dan 18.
- LLM-judge memakai dua model karena kuota harian satu model habis; skornya pelengkap. Satu dokumentasi tetap gagal dibuat (gangguan sesaat).
- Uji ke-1 dan ke-2 mengandung kegagalan akibat bug pembacaan jawaban Gemini (K-021, sudah diperbaiki); hanya uji ke-3 dipakai untuk membandingkan metode.
- Semua data fiktif; jangan menaruh data pasien nyata di folder ini.

## Catatan: melengkapi dokumentasi yang gagal

Bila ada format pengkajian yang tetap gagal setelah 3 percobaan (gangguan server), buat ulang terpisah:

```powershell
python tool/lengkapi_dokumentasi_gagal.py <folder-uji>
```

Hasilnya ditambahkan ke arsip sebagai kejadian baru bertanda `dibuat_ulang_terpisah` (tidak menimpa yang lama).
