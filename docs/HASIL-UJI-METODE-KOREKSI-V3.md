# Hasil Uji Metode Koreksi Transkrip: Regex, Exact, CSC-proxy, Fuzzy v3, LLM

Tanggal uji: 21 November 2026 · Penguji: Claude Code · Dataset: **suara sintetis v3** (Gemini TTS, K-028)

> **Data ini SINTETIS** (suara hasil TTS, naskah fiktif). Angka di sini mengukur perilaku metode koreksi pada kondisi derau terkendali, bukan akurasi pada rekaman manusia. Whisper `large-v3-turbo` dipakai sebagai STT, bukan AssemblyAI. Tidak ada suara dokter; tidak ada data pasien nyata.

## 1. Ruang lingkup

| Item | Nilai |
|---|---|
| Masukan diuji | 154 transkrip = 77 rekaman × 2 varian audio (N0 tanpa peredam derau, N2 dengan peredam derau) |
| Cakupan | 11 peserta (P01 dst.), skenario 1–6, 7 kondisi derau × 11 peserta. Baru 11 dari 20 dialog v3 selesai (kuota harian TTS) |
| Kondisi | D35, D50, D60, D65 (derau menetap, dB SPL), J35, J50, J60 (latar bicara) |
| Metrik | WER leksikal (angka dinormalkan ke kata, disfluensi "eh/em" dibuang di acuan dan hasil); *fixed* = kata salah yang jadi benar; *broken* = kata benar yang jadi salah; kata kritis = angka dan negasi (tidak, belum, bukan, tanpa, kurang) |
| Metode | **T0** (tanpa koreksi) · **regex** · **exact** (kamus) · **CSC-proxy** (korpus leave-one-scenario-out) · **Fuzzy v3** (kode aplikasi, `bin-koreksi-fuzzy.exe`) · **LLM** (`gemini-3.1-flash-lite`, suhu 0,2, 3 kali jalan, dirata-rata) |
| Yang dijalankan sesi ini | Regex, exact, CSC-proxy, Fuzzy v3, dan skor ulang seluruh metode. Keluaran LLM (220 jalan, semua `success`) berasal dari sesi sebelumnya; tidak ada panggilan jaringan baru |

## 2. Hasil utama (semua skenario, rata-rata WER %, n = 77 per varian)

| Metode | N0 WER | N0 fixed / broken | N2 WER | N2 fixed / broken | Waktu/transkrip |
|---|---|---|---|---|---|
| T0 (tanpa koreksi) | 19,9 | – | 18,9 | – | – |
| Regex | 19,7 | 25 / 0 | 18,7 | 31 / 4 | ~4 ms |
| Exact | 19,6 | 29 / 0 | 18,7 | 33 / 4 | ~0,2 ms |
| CSC-proxy | **21,2** | 151 / **343** | **20,2** | 161 / **349** | ~82 ms |
| Fuzzy v3 | 19,3 | 67 / 0 | 18,4 | 76 / 8 | ~2 ms |
| LLM (Gemini) | **16,6** | 449 / 20 | **15,7** | 462 / 20 | ~1,9 detik |

Simpangan baku antar rekaman besar (±27 poin) karena kondisi J60 hampir tidak terbaca; bandingkan metode **berpasangan per masukan** (bagian 3), bukan dari rata-rata kasar.

## 3. Perbandingan berpasangan terhadap T0 (varian N0)

| Metode | Selisih WER rata-rata | Membaik | Memburuk | Sama |
|---|---|---|---|---|
| Regex | −0,21 | 19 | 0 | 58 |
| Exact | −0,24 | 21 | 0 | 56 |
| CSC-proxy | **+1,33** | 18 | **49** | 10 |
| Fuzzy v3 | −0,53 | 35 | 0 | 42 |
| LLM | **−3,21** | 70 | 0 | 7 |

Varian N2 memberi pola yang sama (Regex memburuk pada 2 masukan, Fuzzy v3 nol, LLM nol).

## 4. Per tingkat derau (WER %, N0)

| Kondisi | T0 | Regex | Exact | CSC-proxy | Fuzzy v3 | LLM |
|---|---|---|---|---|---|---|
| D35 | 2,1 | 1,9 | 1,8 | 4,8 | 1,7 | 0,9 |
| D50 | 2,2 | 2,2 | 2,1 | 5,0 | 1,9 | 1,0 |
| D60 | 6,3 | 6,1 | 6,1 | 8,0 | 5,7 | 3,3 |
| D65 | 19,9 | 19,6 | 19,6 | 19,6 | 19,1 | 12,1 |
| J35 | 2,5 | 2,4 | 2,3 | 5,2 | 2,0 | 1,0 |
| J50 | 21,3 | 21,0 | 21,0 | 21,9 | 20,7 | 16,4 |
| J60 | 84,6 | 84,4 | 84,4 | 83,9 | 84,2 | 81,9 |

Pola: metode aturan (regex/exact/fuzzy) hanya menggeser WER 0,1–0,6 poin di semua tingkat. LLM memberi penurunan terbesar pada derau menengah (D65: 19,9 → 12,1; J50: 21,3 → 16,4). Pada J60 STT sudah gagal; tidak ada metode yang bisa memulihkan kata yang tidak pernah terdengar (81,9% tetap).

## 5. Kata kritis (angka dan negasi)

Total 1.288 kata kritis di acuan (per varian).

| Metode | N0 salah | N2 salah | Kata kritis *dirusak* koreksi |
|---|---|---|---|
| T0 | 246 | 239 | – |
| Regex / Exact / Fuzzy v3 | 246 | 239 | 0 |
| CSC-proxy | 244 | 238 | 0 |
| LLM | 231 | 220 | **1** (per varian) |

Perbaikan metode aturan tidak menyentuh kata kritis (aman, tetapi juga tidak membantu). LLM memperbaiki sebagian, namun merusak 1 kata kritis yang semula benar; pada dokumentasi klinis ini yang paling perlu diwaspadai, karena angka nyeri atau lama keluhan bersifat laporan pasien.

## 6. Perubahan yang paling sering dilakukan

| Metode | Perubahan teratas (jumlah) |
|---|---|
| Regex | nafas → napas (35), sesek → sesak (13), sesek nafas → sesak napas (3) |
| Exact | nafas → napas (35), sesek → sesak (13), parasetamol → paracetamol (5), gatel → gatal (1) |
| Fuzzy v3 | nyarinya → nyerinya (46), nafas → napas (35), sesek → sesak (11), melokok → merokok (8), parasitamol → parasetamol (6), sebelit → sembelit (5), berih → perih (5) |
| CSC-proxy | terutama → pertama (43), nyarinya → nyerinya (42), **tinggi → minggu (34)**, menurut → menerus (28), kental → kenal (24), besar → benar (24) |

Regex dan exact hanya menangani ejaan baku (nafas/napas); Fuzzy v3 menambah kesalahan dengar khas Whisper (nyarinya, melokok). CSC-proxy mengganti kata yang benar dengan kata yang sering muncul di korpus ("tinggi" jadi "minggu"), sehingga merusak 343 kata benar.

## 7. Konsistensi LLM

220 jalan LLM seluruhnya `success`. Dua keluaran dari masukan yang sama berbeda rata-rata **WER 53,2%** (pengukuran antar-jalan pada `analisis_metode.json`; semua pasangan jalan per masukan). Angka ini menunjukkan keluaran LLM tidak deterministik meski suhu 0,2, sedangkan regex/exact/fuzzy selalu menghasilkan keluaran identik untuk masukan sama.

## 8. Kesimpulan dan implikasi ke PA

1. **Regex/exact aman tetapi dampaknya kecil** (≤0,3 poin WER). Cocok sebagai lapisan normalisasi ejaan, bukan sebagai penyelamat akurasi.
2. **Fuzzy v3 adalah metode aturan terbaik**: 35 dari 77 masukan membaik, 0 memburuk pada N0, 2 ms, deterministik, tidak merusak kata kritis. Selaras dengan implementasi di aplikasi.
3. **CSC-proxy ditolak**: WER memburuk (+1,3 poin), 49 dari 77 masukan memburuk, 343 kata benar dirusak.
4. **LLM paling efektif** (−3,2 poin, 70 dari 77 membaik; terbesar di derau menengah) tetapi lambat (~1,9 detik), tidak deterministik, merusak 1 kata kritis per varian. Konsisten dengan pagar PA: LLM hanya mengoreksi/menata, transkrip asli tetap disimpan berdampingan (§2 butir 3) dan perawat menyunting sebelum dibagikan.
5. Untuk J60 dan derau serupa, masalah ada di STT/mikrofon, bukan di koreksi pasca-STT.

## 9. Batas validitas

- Data sintetis; kenaturalan belum dinilai pendengar manusia; hanya 11 dari 20 dialog (skenario 1–6). Ringkasan tanpa skenario 2 ada di `analisis_metode.json` (hasil searah: LLM 20,2 → 17,1 pada N0).
- STT = Whisper, bukan AssemblyAI; hasil WER mutlak tidak boleh dipindahkan ke angka pada HP.
- LLM satu model (`gemini-3.1-flash-lite`); model lain belum diuji. Metrik leksikal belum menilai kesesuaian isi atau factual consistency.
- Uji pada HP nyata (mode penelitian, AssemblyAI) ditunda sampai seluruh pengujian di komputer selesai.

## 10. Cara mengulang

```sh
python -I tool/sintesis/uji_metode.py --tanpa-llm   # regex/exact/CSC/fuzzy; aman diulang
python -I tool/sintesis/analisis_metode.py          # skor -> data-penelitian/suara-sintetis-v3/analisis_metode.json
```

Berkas mentah: `data-penelitian/suara-sintetis-v3/metode.json` (teks keluaran tiap metode) dan `analisis_metode.json` (seluruh angka).
