# NAWALA

Aplikasi Android hybrid untuk **dokumentasi percakapan perawat-pasien** (Bot BPJS), ditambah chat AI, agent, dan VPN.

- `app/` : shell Flutter yang memuat satu WebView, plus fitur native (mikrofon, STT, TTS, VPN).
- `web/` : tampilan aplikasi (vanilla JavaScript) dan relay.
- `admin/` : panel admin.
- Supabase : akun, database, dan RLS.

Inti proyek akhir: transkrip asli → draf dokumentasi → disunting perawat → diekspor untuk ditinjau dokter di luar aplikasi. **AI tidak menetapkan diagnosis.**

## Daftar isi

1. [Yang perlu dipasang](#1-yang-perlu-dipasang)
2. [Menjalankan di laptop](#2-menjalankan-di-laptop)
3. [Panel admin dan kunci AI bawaan](#3-panel-admin-dan-kunci-ai-bawaan)
4. [Menjalankan di HP lewat ADB](#4-menjalankan-di-hp-lewat-adb)
5. [Membuat dan memasang APK](#5-membuat-dan-memasang-apk)
6. [Pasang ke internet (Fly.io)](#6-pasang-ke-internet-flyio)
7. [Memeriksa sebelum commit](#7-memeriksa-sebelum-commit)
8. [Kalau ada masalah](#8-kalau-ada-masalah)
9. [Chat, agent, dan dokumen lain](#9-chat-agent-dan-dokumen-lain)

## 1. Yang perlu dipasang

| Alat | Untuk apa | Cek |
|---|---|---|
| Docker Desktop (Linux containers) | web, relay, admin | `docker --version` |
| Flutter SDK dan Android SDK | aplikasi Android | `flutter doctor` |
| Android Platform Tools (`adb`) | menghubungkan HP | `adb version` |
| Python + Playwright + Chrome | tes tampilan | `python --version` |
| Node.js 20 ke atas | tes relay | `node --version` |

Semua perintah dijalankan di PowerShell dari folder proyek, kecuali disebut lain.

## 2. Menjalankan di laptop

**Database (sekali saja).** Di Supabase → SQL Editor, jalankan berurutan:

1. `app/supabase/schema.sql`
2. `app/supabase/schema-admin.sql`
3. (opsional) `app/supabase/seed-rag-documents.sql`

**Pengaturan.** Buat file `web/.env` (jangan di-commit):

```ini
SUPABASE_SERVICE_KEY=   # Supabase -> Project Settings -> API Keys (secret)
SHARED_KEY_SECRET=      # teks acak, minimal 16 karakter
ADMIN_PASSWORD=         # password panel admin
SESSION_SECRET=         # teks acak
ASSEMBLYAI_API_KEY=     # opsional, cadangan bila panel kosong
```

**Jalankan.**

```powershell
cd web
docker compose up -d --build web relay admin
docker compose ps
```

| Layanan | Alamat |
|---|---|
| Aplikasi | http://localhost:8090 |
| Panel admin | http://localhost:8095 |

```powershell
docker compose up -d --build        # setelah mengubah kode
docker compose logs --tail 40 relay # melihat log
docker compose stop                 # menghentikan
```

## 3. Panel admin dan kunci AI bawaan

Masuk ke http://localhost:8095 (nama pengguna `admin`, atau `ADMIN_USER` bila diisi).

| Menu | Fungsi |
|---|---|
| Maintenance | Menjadwalkan pemeliharaan dan memberi tahu pengguna |
| Basis pengetahuan RAG | Mengelola dokumen panduan umum (bukan data pasien) |
| Kunci API bawaan | Kunci AssemblyAI dan AI yang dipakai semua pengguna |
| Status & Setup | Memeriksa database, web, dan relay |

**Menambah kunci:** Kunci API bawaan → Tambah kunci → pilih jenis, beri nama, tempel kunci, isi model (kecuali AssemblyAI), atur batas harian → Simpan.

- Pengguna bisa memakai kunci itu, tetapi **tidak pernah menerimanya**.
- Kunci pribadi yang ditambahkan pengguna hanya untuk akunnya sendiri.
- Isi dua kunci atau lebih **dengan jenis yang sama** agar pindah otomatis saat satu habis.
- Percakapan yang memakai kunci bawaan melewati relay (tidak disimpan di relay).
- Mengganti `SHARED_KEY_SECRET` berarti semua kunci harus diisi ulang.

Rincian: [docs/PANEL-ADMIN.md](docs/PANEL-ADMIN.md).

### LLM lokal (Ollama)

1. Pasang Ollama (https://ollama.com) di komputer yang menjalankan Docker, lalu unduh model, mis. `ollama pull qwen2.5:7b`.
2. Perbesar konteks agar transkrip panjang tidak terpotong diam-diam: atur variabel lingkungan `OLLAMA_CONTEXT_LENGTH=8192`, lalu mulai ulang Ollama.
3. Panel → Kunci API bawaan → Tambah kunci → **Ollama / LLM lokal**. Isi model persis seperti di `ollama list`, tekan Simpan, lalu **Tes**.
4. Di aplikasi pilih AI tersebut (bertanda "bawaan").

- Server Linux: atur `OLLAMA_HOST=0.0.0.0` agar terjangkau dari Docker, **tutup port 11434 dari internet**, dan isi `RELAY_BLOCK_PRIVATE=1` di `web/.env`.
- Ollama lokal tidak bisa dipakai oleh deployment Fly.
- Transkripsi suara tetap memakai AssemblyAI (internet); yang lokal hanya LLM.
- Jawaban dibatasi sekitar 100 detik; pilih model yang sesuai kemampuan komputer.

## 4. Menjalankan di HP lewat ADB

### 4.1 Siapkan HP (sekali saja)

1. **Setelan → Tentang ponsel**, ketuk **Nomor versi / Build number** 7 kali sampai mode pengembang aktif.
2. **Setelan → Opsi pengembang**, aktifkan **USB debugging**.
3. Colok kabel data, lalu pilih **Izinkan** pada kotak yang muncul di HP.

Letak menu bisa sedikit berbeda antar merek.

### 4.2 Sambungkan

```powershell
adb devices
```

Harus muncul nomor seri berstatus `device`. Kalau `unauthorized`, terima izin di HP. Kalau kosong, ganti kabel atau pasang driver USB HP.

```powershell
adb reverse tcp:8090 tcp:8090
adb reverse --list
```

`adb reverse` membuat `localhost:8090` di HP mengarah ke laptop. **Ulangi setiap kabel dicabut atau HP/laptop dimulai ulang.**

### 4.3 Coba

- **Tampilan saja:** buka Chrome HP ke `http://localhost:8090`.
- **Fitur native (mikrofon, STT, VPN):** jalankan aplikasinya.

```powershell
cd app
flutter pub get
flutter run --dart-define=WEB_HUB_URL=http://localhost:8090
```

Saat `flutter run` aktif: `r` muat ulang cepat, `R` mulai ulang, `q` keluar.

### 4.4 Tanpa kabel (Wi-Fi, Android 11 ke atas)

Laptop dan HP di jaringan yang sama. Di Opsi pengembang → **Proses debug nirkabel** → **Sambungkan perangkat dengan kode**:

```powershell
adb pair <ip-hp>:<port-pairing>      # masukkan kode 6 angka
adb connect <ip-hp>:<port-koneksi>   # port ini berbeda dari port pairing
adb reverse tcp:8090 tcp:8090
```

### 4.5 Perintah ADB yang sering dipakai

| Perintah | Fungsi |
|---|---|
| `adb devices` | Daftar perangkat |
| `adb -s <seri> <perintah>` | Pilih perangkat bila lebih dari satu |
| `adb reverse --remove-all` | Hapus semua reverse |
| `adb install -r <file.apk>` | Pasang atau perbarui APK |
| `adb uninstall com.aihub.ai_hub` | Copot aplikasi (data lokal ikut hilang) |
| `adb shell am force-stop com.aihub.ai_hub` | Tutup paksa |
| `adb kill-server; adb start-server` | Mulai ulang ADB bila macet |
| `adb logcat -c; adb logcat *:E` | Lihat galat (periksa dulu sebelum dibagikan) |

## 5. Membuat dan memasang APK

```powershell
cd app
flutter build apk --release
adb install -r build/app/outputs/flutter-apk/app-release.apk
```

| Jenis build | Alamat bawaan |
|---|---|
| `flutter run` (debug) | `http://localhost:8090` (perlu `adb reverse`) |
| APK release | `https://ai-hub-web.fly.dev` |

Alamat lain: tambahkan `--dart-define=WEB_HUB_URL=https://alamat-anda`.

- Perubahan di `web/` tayang tanpa APK baru, **setelah di-deploy**.
- Perubahan di `app/` perlu APK baru.

## 6. Pasang ke internet (Fly.io)

Memengaruhi pengguna aktif, jadi uji lokal dulu.

```powershell
# Secret (sekali; SHARED_KEY_SECRET harus sama di keduanya)
fly secrets set SUPABASE_SERVICE_KEY=... SHARED_KEY_SECRET=... -a ai-hub-web
fly secrets set SHARED_KEY_SECRET=... -a ai-hub-admin

# Web + relay
cd web
flyctl deploy . --config fly.toml --local-only --ha=false --yes

# Admin (dari folder proyek)
cd ..
flyctl deploy . --config admin/fly.toml --ignorefile admin/Dockerfile.fly.dockerignore --local-only --ha=false --yes
```

APK lama tidak bisa memakai kunci AssemblyAI bersama di relay baru, jadi pasang APK baru bersamaan.

## 7. Memeriksa sebelum commit

```powershell
cd app
flutter analyze --no-pub
flutter test --no-pub
cd ..
node --test web/tests/shared_keys.test.mjs web/tests/assembly_failover.test.mjs
python web/tests/ui_smoke.py
```

`ui_smoke.py` memakai data tiruan, tidak menyentuh Supabase. Tes tiruan bukan bukti layanan asli (AssemblyAI, Gemini, dll.) berjalan.

## 8. Kalau ada masalah

| Gejala | Periksa |
|---|---|
| HP tidak bisa membuka aplikasi | `adb devices`, `adb reverse --list`, `docker compose ps` |
| Mikrofon tidak merekam | Izin mikrofon di setelan aplikasi |
| Transkripsi gagal | Tekan **Proses ulang rekaman**; pasien tidak perlu ditanya ulang |
| Panel: 503 saat membuka Kunci API | `SHARED_KEY_SECRET` kosong di `web/.env`; lalu `docker compose up -d` |
| Menu admin baru tidak muncul | `docker compose up -d --build admin`, lalu Ctrl+F5 |
| AI "(bawaan)" tidak muncul | Kunci aktif di panel, relay sudah dibangun ulang, sudah login |
| 429 | Batas harian di panel atau kuota penyedia habis |
| 502 pada `/relay/` | `docker compose logs relay` |
| Perubahan web tidak terlihat di APK | APK release membuka Fly, bukan Docker lokal |
| Simpan kunci gagal lewat IP Wi-Fi | Pakai HTTPS atau USB (`localhost`) |

## 9. Chat, agent, dan dokumen lain

**Perintah di Chat:** `/help`, `/system`, `/clear`, `/skills`. Tambahan tergantung penyedia (mis. Gemini: `/search`, `/code`, `/url`). AI bawaan hanya untuk chat teks; alat tambahan tidak diteruskan.

**Agent Mastra (eksperimen):** `docker compose -f web/docker-compose.yml --profile mastra up -d --build web relay mastra`, lalu ikuti [panduan koneksi](docs/MASTRA-KONEKSI.md) dan [desktop serta pengujian](docs/MASTRA-DESKTOP-DAN-UJI.md).

| Dokumen | Isi |
|---|---|
| [Dokumentasi Seluruh sistem.md](<Dokumentasi Seluruh sistem.md>) | Arsitektur, modul, database, keamanan |
| [docs/KEPUTUSAN.md](docs/KEPUTUSAN.md) | Keputusan dan alasannya |
| [docs/PAKET-UJI-PA/](docs/PAKET-UJI-PA/README.md) | Bahan pengujian PA |
| [docs/README.md](docs/README.md) | Indeks dokumen |
| `PRD/` | Kebutuhan akademik dan produk |

**Jangan commit** `.env`, kunci API, profil VPN asli, data pasien nyata, atau folder build.
