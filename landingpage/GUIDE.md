# Pemandu landing NAWALA

## Memakai pemandu

1. Maskot muncul langsung sebagai karakter bebas, dengan balon percakapan kecil. Tidak ada panel, bingkai karakter, formulir, atau autoplay suara.
2. Ketuk karakter atau **Dengarkan** untuk mengaktifkan narasi Gemini yang mengikuti bagian halaman saat menggulir. Ketuk **Suara aktif** untuk mematikannya.
3. Maskot berjalan ke posisi berbeda saat bagian berganti. Untuk jarak dekat ia berjalan; untuk lompatan jauh ia muncul di posisi baru agar balon tidak menyeberangi teks bacaan. Setelah narasi selesai, ia mengajak melanjutkan; tombol di balon menggulir ke bagian berikutnya hanya setelah diklik pengguna.
4. **Teks lengkap** membuka naskah narasi. Tombol ulang memutar kembali. Tombol gerakan mematikan animasi tanpa menghilangkan penjelasan.
5. Di desktop, setiap posisi maskot menempel pada kolom yang sedang dijelaskan (kiri untuk dokumentasi dan alur, kanan untuk komunikasi), bukan mengambang di tengah halaman. Saat maskot ditutup, ruang cadangannya ikut menciut sehingga tidak meninggalkan lubang kosong.
6. Tombol × atau Escape menyembunyikan karakter dan menghentikan suara. **Panggil NAWALA** mengembalikannya dalam keadaan senyap. Berpindah tab juga mematikan suara. Tidak ada autoplay yang disimpan lintas kunjungan.

## Aset dan optimasi

- `public/guide.js`, `public/guide.css`: pemandu vanilla JS/CSS, satu instance Audio. Tidak ada SDK AI di browser.
- `public/guide/narration.json`: teks yang sama dengan narasi, urutan bagian, lokasi MP3, model dan voice.
- `public/guide/audio/*.mp3`: lima narasi Gemini 3.8 Flash TTS dengan voice Puck, 24 kHz mono / 64 kbps. Sekitar 600 KB total, 13–17 detik per bagian.
- `public/guide/mascot-walk.png`: empat frame dalam grid 2×2, 512×512, PNG RGBA, sekitar 184 KB. CSS mengganti background-position saat karakter berpindah; gerakan kecil menemani narasi. Sprite dimuat saat karakter muncul, audio tetap sesuai permintaan.
- MP3 baru diunduh saat diputar, tanpa preload. Nama audio memakai hash teks/model/gaya untuk cache immutable. JSON/CSS/JS direvalidasi; teks dikompresi gzip.
- Hero dijeda ketika tidak terlihat. Pemandu menghormati reduced motion, tombol animasi, dan jeda animasi halaman.
- Tidak ada key di aset publik, manifest, atau source code. Key hanya dibaca dari environment proses generator dan tidak dipertahankan sesudah proses selesai.

## Regenerasi suara

Set `GEMINI_API_KEY` melalui environment terminal lokal. Jangan menaruh key di source atau perintah yang akan dibagikan.

```powershell
python landingpage/tools/generate-guide-audio.py
# Opsional, hanya satu bagian:
python landingpage/tools/generate-guide-audio.py --only top
```

Generator memakai REST resmi Google dan ffmpeg lokal. Teks publik tetap deterministik; yang dipanggil Google adalah proses pembuatan aset, bukan permintaan pengunjung. Cache generator melewati hasil dengan hash yang sama. Gaya suara selengkapnya ada pada konstanta `STYLE` dalam generator. Setelah mengubah teks, regenerasi sebelum deploy agar teks dan audio tetap cocok.

## Aset gambar dan prompt

Metode: built-in **image_gen**, `transparent_background=true`. Referensi: `LOGO/maskot.png`; referensi tidak diubah. Hasil generatif empat frame kemudian diperkecil memakai nearest-neighbor menjadi 512 px untuk pemakaian di UI. Ini bukan model 3D atau sprite asli dari referensi; karakter dianimasikan melalui pergantian frame CSS.

Prompt final:

> Use case: identity-preserve / game sprite animation. Create a production sprite sheet of the supplied NAWALA black-haired gold-eyed chibi mascot, black long coat with gold cloud embroidery, white shirt, black pants and boots and gold hair ornament. FOUR frames of a seamless WALK-IN-PLACE animation facing three-quarter right, arranged in an exact 2 by 2 grid on a square canvas with four equally sized square cells. Frame order top-left, top-right, bottom-left, bottom-right. Frame 1 left foot forward/right arm forward; frame 2 passing feet under hips; frame 3 right foot forward/left arm forward; frame 4 opposite passing pose. Real different leg and arm positions, same character proportions and height, full body in each cell, exact same center and ground baseline in each cell, same camera, same scale. Each character occupies 75 percent cell height, transparent padding all around. Gentle moving coat tails. Keep original pixel-art style. No robot, no floating cube, no gold ambient effects, no ground, no shadows, no text, no cell borders, no labels, no checkerboard. Truly transparent alpha background. This sheet will be animated using CSS background-position, so regular aligned 2x2 cells are essential.

## Pemeriksaan dan acuan UI/UX

```powershell
node --check landingpage/public/guide.js
python web/tests/landing_guide_smoke.py
```

Smoke test memakai Chrome terpasang dan `http://localhost:8096`, tanpa menghubungi Google/Supabase. Mencakup karakter tanpa panel, perpindahan posisi, frame berjalan, pemutaran MP3 nyata, opt-in, debounce scroll, mute/tutup, keyboard, tombol bagian berikutnya, reduced motion, viewport 320–1440 px, serta kegagalan audio. Narasi selesai tidak boleh menggulir halaman sendiri. Screenshot lokal di `.work-landing-review/` diabaikan Git. Pemeriksaan ini tidak berarti audit atau sertifikasi seluruh WCAG selesai.

Acuan yang dibaca:

- [Google: Gemini speech generation](https://aistudio.google.com/docs/speech-generation)
- [W3C: Audio Control, 1.4.2](https://www.w3.org/WAI/WCAG22/Understanding/audio-control.html)
- [W3C: Pause, Stop, Hide, 2.2.2](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide)
- [W3C: Animation from Interactions, 2.3.3](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions)

Pemandu hanya menjelaskan halaman promosi. Tidak menggunakan mikrofon, tidak mengirim data pasien, tidak menetapkan diagnosis, dan tidak mengubah pipeline atau metrik evaluasi PA.
