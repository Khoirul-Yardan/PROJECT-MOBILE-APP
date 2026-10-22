# Rancangan pengujian STT per kalimat dan dokumentasi Bot BPJS

Tanggal telaah: **22 Oktober 2026**. Status: **usulan protokol untuk pilot dan pembahasan dengan dosen; belum hasil eksperimen**. Semua contoh fiktif. Naskah PA di Google Docs dibaca pada tab `t.0`; dokumen daring dan PDF sumber tidak diubah. Kode yang diperiksa: commit `5fceef4`.

**Pembaruan implementasi 22 Oktober:** sumber lokal kini mempunyai mode penelitian yang diinstrumentasi dan pengolah tabel per kondisi/pasangan. Baca [panduan pengambilan data](PANDUAN-PENGAMBILAN-DATA-BOT-BPJS.md) untuk kondisi implementasi, batas uji dan format hasil. Keterangan belum diimplementasikan di bawah merupakan kondisi telaah awal `5fceef4`, bukan status seluruh sumber lokal terbaru. Validasi perangkat/API nyata tetap diperlukan sebelum data utama.

## 1. Rekomendasi yang sesuai dengan PA

Penelitian tetap tentang **otomatisasi dokumentasi percakapan perawat–pasien menggunakan STT dan LLM sebagai pendukung verifikasi diagnosis oleh dokter**. Nama fitur “Bot BPJS” tidak menjadikan penelitian ini uji penetapan diagnosis, ketepatan kode penyakit, atau kelayakan klaim BPJS.

Gunakan dua tingkat pengujian yang saling melengkapi:

| Tingkat | Pertanyaan penelitian | Data dan keluaran |
|---|---|---|
| **Uji komponen STT per tuturan** | Kata dan informasi penting mana yang keliru ketika bahasa, tempo, prosodi, volume, atau kondisi akustik berubah? | Audio → transkrip mentah → WER per tuturan dan gabungan; kesalahan negasi, angka, satuan, dan ketidakpastian |
| **Uji percakapan dan dokumentasi** | Apakah bantuan LLM menghasilkan catatan yang lebih lengkap, sesuai sumber, dan lebih cepat diselesaikan? | Percakapan dua orang → STT bersama → baseline tanpa LLM versus draf LLM + koreksi perawat |

**Prioritas pelaksanaan:** siapkan arsip data → pilot → 36 percakapan utama berikut penilaian per tuturan → paket kalimat terkontrol → perluasan kebisingan sintetis/durasi bila sumber daya cukup. Jangan mengganti seluruh eksperimen PA dengan pembacaan kalimat satu orang. Kalimat terisolasi adalah uji komponen, bukan mode dikte baru pada aplikasi.

Bahan praktis ada di [paket uji per kalimat](PAKET-UJI-PA/UJI-PER-KALIMAT/README.md): 12 kartu tuturan, pasangan bahasa, manifest rencana, dan lembar pengukuran kosong. Paket percakapan [12 skenario/36 rekaman](PAKET-UJI-PA/README.md) tetap menjadi dasar eksperimen utama.

## 2. Kesesuaian terhadap naskah PA terbaru

Sumber: [PROYEK AKHIR — Google Docs](https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit?tab=t.0), dibaca langsung, bukan hanya memakai telaah lokal 20 Oktober.

| Bagian naskah | Temuan saat dibaca | Penyesuaian yang disarankan |
|---|---|---|
| Abstrak dan Bab 3 | Sudah memakai AssemblyAI, lima kolom, dokter di luar aplikasi, serta baseline/proposed | Pertahankan; kekhawatiran telaah lama tentang Whisper/dikte tidak otomatis berlaku untuk versi terbaru |
| 3.2.12 Rancangan Pengujian; U02/F02 | WER dan atribusi pada 12 skenario × 3 kondisi | Tambahkan definisi unit tuturan, anotasi batas waktu, normalisasi, WER gabungan, dan audit kesalahan penting |
| 3.2.13 Variabel dan Analisis | Variabel utama adalah bantuan LLM | Pertahankan. Bahasa, tempo, durasi, dan prosodi menjadi faktor uji komponen atau rincian kondisi, bukan semuanya variabel utama PA |
| 3.2.14 Batas Rancangan | Bahasa daerah dinyatakan tidak diuji | Bila paket campur Jawa–Indonesia dilaksanakan, revisi menjadi “eksperimen utama berbahasa Indonesia; campur Jawa–Indonesia diuji secara eksploratif pada komponen STT” |
| Tabel 3.1/3.3; N03/F05 | Menyadari audio dihapus dan arsip penelitian perlu dipisah | Jadikan kesiapan arsip prasyarat pengambilan data, bukan sekadar rencana tertulis |
| Bab 4 Tabel 4.3 | Format hasil STT dan atribusi | Tambahkan jumlah tuturan/kata, S/D/I, WER gabungan, kondisi, tahap label dan jumlah kegagalan |
| Bab 4 Tabel 4.4 | Kualitas dan waktu dokumentasi | Pisahkan draf sebelum koreksi dari catatan akhir; waktu relabel dipisah dari waktu generasi |
| Lampiran A/B | Spesifikasi skenario dan catatan evaluasi | Tambahkan bank tuturan, kamus normalisasi, manifest, dan anotasi fakta penting |

Jumlah 36 rekaman dan 72 tugas bukan 36/72 pasien independen. Versi PA ini sudah mengakui hal tersebut. Empat penutur pada paket kalimat adalah usulan tambahan praktis, bukan hasil perhitungan daya statistik; dapat diambil dari enam pemeran utama jika kompetensi bahasa sesuai.

## 3. Koreksi terhadap PDF referensi dari dosen

PDF lokal berjudul *Referensi dan Rancangan Pengujian STT – Project Mobile App*, 21 Oktober 2026, empat halaman, **berguna sebagai peta awal**. Bagian berikut perlu diperjelas sebelum dipakai pada Bab 2/3.

| Isi PDF | Hasil pemeriksaan dan keputusan untuk PA |
|---|---|
| Satu faktor diubah per kondisi | Tepat untuk uji terkontrol. C2 lama mengubah jarak sekaligus volume; tetap boleh sebagai kondisi gabungan realistis, tetapi tidak membuktikan efek jarak saja |
| Tran dkk. memakai 36 percakapan, sehingga “pembanding langsung” | Studi tersebut memang melaporkan 36 percakapan dan WER/WDER. Kesamaan jumlah bukan kesetaraan bahasa, penutur, perangkat, model, atau tugas. Gunakan sebagai rujukan metodologi, bukan target WER atau pembanding statistik langsung [R4] |
| WDER paling praktis karena layanan memberi label per kata | Respons layanan dapat memuat kata, tetapi kode aplikasi menyimpan teks/offset awal per segmen, bukan seluruh alignment kata. Untuk kondisi sekarang, prioritaskan ketepatan peran pada unit acuan. WDER/DER memerlukan arsip tambahan [R8–R9] |
| Tidak ditemukan studi intonasi khusus | Ada penelitian prosodi Indonesia tentang ambiguitas ujaran, oleh **Widiaputri dkk.**, dengan jeda dan pitch. Relevan sebagai dasar; bukan protokol tervalidasi untuk Bot BPJS. Intonasi harus dibedakan dari volume dan bisikan [R3] |
| Jawa/Sunda belum didukung mesin besar | Klaim umum ini tidak dapat dipakai. Dokumentasi AssemblyAI yang diperiksa mencantumkan Javanese pada Universal-2, tetapi kode Bot BPJS memakai `id`. Dukungan satu bahasa, dukungan diarization, dan dukungan campur kode adalah hal berbeda [R7] |
| WERD | Boleh melaporkan perubahan WER. Dokumen ini mendefinisikan **ΔWER = WER kondisi − WER acuan** dalam poin persentase; tidak menganggap seluruh publikasi memakai konvensi identik [R10] |
| Major/minor dapat langsung diadopsi | Kerangka Asgari dkk. sudah terbit di *npj Digital Medicine* pada 2025, bukan hanya medRxiv. Skema dampak perlu adaptasi dan penilai klinis; tanpa itu gunakan label “perubahan makna inti/minor”, bukan klaim keselamatan klinis tervalidasi [R6] |
| Durasi <3 dan >15 detik, rekaman 1–5 menit | Jadikan rentang rancangan lokal/pilot. Bukan ambang universal yang menjamin STT baik atau buruk |
| Noise ±15/10 dB | Nyatakan **SNR target 15 dB dan 10 dB** bila pencampuran terukur; bukan ±15 dB, bukan tingkat suara ruangan dalam dBA. C1 kipas tidak otomatis bersesuaian dengan SNR ini [R1] |

Status referensi lain dan batas verifikasinya dicatat pada §12. Tidak semua rujukan PDF harus masuk daftar pustaka inti.

## 4. Apa yang benar-benar dilakukan Bot BPJS sekarang

| Titik kode | Perilaku yang ditemukan | Dampak rancangan uji |
|---|---|---|
| `app/lib/screens/bot_bpjs_screen.dart`, `_recorder.start` | Rekam berkas AAC-LC; sample rate/jumlah kanal tidak diatur eksplisit pada pemanggilan ini | Catat metadata berkas yang benar-benar terbentuk; jangan menulis 16 kHz mono sebagai fakta tanpa pemeriksaan |
| `assemblyai_service.dart`, `_requestTranscript`; `web/relay/server.js` | `language_code: id`, `speaker_labels: true`, `speakers_expected: 2`, `punctuate: true`, `format_text: true` | Bekukan konfigurasi dan jalur direct/relay. Kode yang diperiksa tidak mematok `speech_models`; nama model aktual harus dicatat dari respons bila tersedia |
| `mapSpeakers` | Pembicara pertama dipetakan menjadi perawat | Uji kasus pasien bicara lebih dahulu; identitas A/B tidak sama dengan peran klinis |
| `_finishRecording`, relabel | Bila terdeteksi <2 pembicara dan ada kredensial, teks dipecah lalu dilabeli LLM | Simpan keluaran sebelum relabel. Kondisi “tanpa LLM” tidak boleh diam-diam memakai label hasil LLM |
| `splitIntoSentences` | Pemisahan berdasarkan `.?!`; potongan mewarisi offset yang sama | Batas kalimat hasil aplikasi bukan anotasi waktu referensi; tidak cukup untuk DER |
| `generateDocumentation` | Meminta `ringkasan`, `keluhan_utama`, `durasi_gejala`, `riwayat_kesehatan`, `hasil_anamnesis` | Nilai lima kolom ini. Tidak menambah diagnosis, resep, atau SOAP lengkap sebagai target baru |
| Penyimpanan | Audio dihapus segera setelah STT berhasil; `replaceTranscript` mengganti segmen tersimpan | Riwayat aplikasi saja tidak menjamin tersedianya audio dan label mentah untuk audit |
| Metrik aplikasi | Waktu STT mencakup upload, permintaan dan polling; timer draf dimulai setelah relabel | Waktu STT bukan waktu inferensi murni. `llm_waktu_ms` tidak mencakup relabel. Catat waktu relabel dan waktu total dengan pengukuran tambahan |
| Durasi audio | Durasi respons dikonversi melalui `toInt() * 1000` | Untuk kalimat pendek, ukur durasi langsung dari sampel audio; jangan hanya memakai angka aplikasi yang dibulatkan ke detik |

**Kesiapan eksperimen:** sebelum merekam dataset utama, buktikan dapat menyimpan berkas audio yang persis dikirim, respons STT mentah, keluaran sebelum/sesudah relabel, dan draf sebelum diedit. Saat ini paket dokumentasi tidak menambahkan fasilitas arsip atau runner API. Kebutuhan instrumentasi dicatat di HANDOFF untuk pemilik native. Jangan menyalakan log transkrip di console untuk memenuhi kebutuhan ini.

Rekaman pada alat kedua boleh membantu penyusun referensi, tetapi bukan pengganti arsip audio yang dikirim ke STT: saluran mikrofon dan kualitasnya berbeda. Jangan mengklaim replikasi payload aplikasi jika hanya memainkan audio melalui speaker lalu merekam ulang.

## 5. Cara menguji STT per kalimat/tuturan

### 5.1 Unit yang dipakai

Gunakan **tuturan acuan**: satu rentang ucapan dari satu pembicara dengan batas awal/akhir berdasarkan audio. Unit boleh berupa “Tidak”, satu kalimat, atau beberapa klausa dalam satu jawaban. Satu giliran bicara dapat berisi beberapa tuturan. Beri ID, misalnya `S01-C0-U04`, serta `start_ms`, `end_ms`, penutur, peran, bahasa, dan teks referensi.

Jangan memecah referensi mengikuti tanda baca STT, sebab tanda baca itu sendiri bisa salah. Untuk pertanyaan “Demam?” dan jawaban “Tidak”, simpan dua unit dan hubungan konteksnya. “Tidak” yang terisolasi tidak membuktikan kemampuan sistem memahami keluhan yang disangkal.

### 5.2 Dua cara pengujian yang tidak dicampur

| Mode | Prosedur | Kesimpulan yang sah |
|---|---|---|
| **Dalam konteks — utama** | Proses audio percakapan utuh sekali melalui jalur eksperimen; selaraskan hasil dengan referensi tuturan setelah transkripsi | Kinerja STT/peran pada konteks penggunaan Bot BPJS |
| **Klip terisolasi — tambahan** | Satu tuturan menjadi satu audio untuk uji komponen STT; pertahankan model/bahasa/format, dokumentasikan perbedaan request | Sensitivitas STT terhadap kondisi kalimat pendek; tidak mewakili seluruh pipeline percakapan |

Untuk klip satu penutur, runner komponen yang disiapkan kelak sebaiknya menonaktifkan `speaker_labels` dan tidak mengirim `speakers_expected: 2`; jangan memaksa dua pembicara atau menjalankan relabel. Ini konfigurasi **uji komponen terpisah**, bukan perubahan produksi. Bila memakai payload dua-pembicara yang sama persis, laporkan ketidakcocokan itu dan jangan menilai peran dari klip satu orang. Hasil kedua konfigurasi tidak digabung.

### 5.3 Langkah per rekaman

1. Bekukan naskah, ID penutur, kondisi, urutan acak, konfigurasi layanan, dan versi aturan transkripsi sebelum uji utama. Pilot memakai tuturan berbeda.
2. Rekam dengan perangkat/posisi tetap. Untuk klip, sisakan sekitar 0,5 detik konteks hening di awal/akhir sebagai aturan lokal; jangan memotong fonem. Durasi ujaran dihitung tanpa padding, durasi berkas dicatat terpisah.
3. Simpan audio asli dan hash SHA-256 pada arsip privat. Simpan hubungan berkas asli dengan turunan noise/potongan.
4. Dua penyusun mendengarkan audio secara independen sebelum melihat STT. Transkripsikan apa yang terdengar, termasuk koreksi dan negasi, lalu selesaikan perbedaan. Naskah bacaan bukan ground truth final.
5. Tandai bagian benar-benar tak terdengar, overlap, atau tanpa ucapan. Jangan menebak kata dari naskah. Analisis utama seluruh tuturan yang dapat ditranskripsi; laporkan jumlah/durasi yang tidak dapat dinilai dan alasannya.
6. Proses setiap audio sekali pada konfigurasi yang dibekukan. Jika gagal, simpan percobaan pertama dan statusnya. Pengulangan memakai aturan tetap, bukan memilih hasil terbaik.
7. Selaraskan urutan kata hipotesis terhadap referensi. Bila respons mentah mempunyai waktu kata, gunakan sebagai bantuan; verifikasi batas. Jika tidak, lakukan alignment teks urutan penuh dan tandai bagian ambigu. Jangan menghapus sisipan di antara tuturan: atribusikan ke unit sebelumnya (di awal rekaman ke unit pertama) sesuai aturan yang dibekukan.
8. Hitung S/D/I/N per unit. Hitung juga WER dari alignment percakapan penuh; perbedaan akibat pemotongan/alignment harus dilaporkan, bukan dipaksa sama. Agregasi unit hanya sah jika seluruh kata/sisipan teralokasi tepat sekali.
9. Audit perubahan negasi, angka/satuan, ketidakpastian dan peran terhadap audio; kemudian nilai dampaknya pada draf lima kolom dan hasil koreksi.

Untuk overlapping speech, laporan utama WER urutan tunggal dapat dibatasi pada bagian non-overlap yang ditentukan dari audio sebelum melihat hasil. Sajikan subset overlap terpisah, jumlah kata yang dikecualikan, serta metode urutan kata. Jangan menyebut WER sederhana sebagai tcpWER/cpWER. Keberhasilan menangani overlap diperiksa lewat atribusi/fakta; evaluasi overlap formal memerlukan anotasi dan scorer tersendiri.

### 5.4 Normalisasi yang dibekukan

- Simpan versi verbatim dan versi untuk skor secara terpisah. Huruf kecil, normalisasi Unicode, spasi konsisten; label peran/timestamp/anotasi nonverbal tidak menjadi token WER.
- Tanda baca diabaikan untuk WER leksikal. Kesalahan tanda tanya/jenis tuturan dinilai terpisah. Jangan menghapus negasi, satuan, durasi, pengulangan bermakna, atau koreksi “tujuh, maksud saya empat”.
- Bentuk angka setara seperti `4` dan `empat` boleh dipetakan dengan kamus sebelum uji. Desimal/rentang/satuan harus ditangani sebelum tokenisasi; `2,5` tidak boleh diam-diam menjadi dua token `2 5`. Kamus yang sama berlaku pada referensi dan hipotesis.
- Kata `tidak`, `nggak`, dan `ora` tetap berbeda pada WER leksikal. Kesetaraan makna diperiksa pada anotasi fakta. Jangan menerjemahkan teks Jawa ke Indonesia sebelum menghitung WER.
- Pilih aturan filler terlebih dahulu. Rekomendasi: skor utama mengecualikan hanya filler nonleksikal pada daftar tetap (`eee`, `emm`); versi verbatim tetap tersimpan. Kata “eh” pada koreksi dipertahankan. Laporkan daftar, jangan memperluas setelah melihat hasil.
- Pemeriksa bilingual menyepakati ejaan Jawa dan campur kode sebelum uji. Variasi ejaan yang diterima dicatat; CER boleh menjadi pelengkap, bukan pembenaran untuk mengganti WER sesudah hasil buruk.

Skrip yang sudah ada: `python web/tests/score_wer.py referensi.txt stt-mentah.txt`. Skrip hanya melakukan lowercase dan tokenisasi `\w+`; **belum mengimplementasikan kamus angka, filler, alignment lintas tuturan, atau anotasi semantik**. Siapkan file normalisasi terlebih dahulu. Jangan memasukkan ringkasan LLM ke skrip WER.

## 6. Faktor dan parameter yang relevan

Rentang berikut adalah **pilihan operasional untuk pilot**, bukan standar klinis atau ambang akurasi dari jurnal. Teks/penutur/perangkat/ruang tetap untuk pasangan akustik; satu faktor diminta berubah pada satu waktu, tetapi perubahan tidak disengaja tetap diukur.

| Faktor | Tingkat/rancangan | Yang diukur/dikontrol | Kedudukan |
|---|---|---|---|
| Bahasa/register | Indonesia baku; Indonesia percakapan; campur Jawa–Indonesia dengan fakta setara | Penutur bilingual yang sama, tempo/volume sebanding, proporsi kata per bahasa, ejaan acuan | Baku/percakapan inti; campur Jawa eksploratif |
| Bahasa Jawa penuh/Inggris penuh | Tidak masuk paket utama | Memerlukan konfigurasi layanan dan protokol bahasa tersendiri | Tunda; bukan perluasan otomatis klaim multilingual |
| Aksen | Aksen alami penutur, dicatat | Identitas pseudonim dan bahasa sehari-hari; tidak meniru aksen | Variasi penutur, bukan faktor kausal yang terisolasi |
| Tempo | Normal pribadi; lambat sekitar 0,75× WPM normal; cepat sekitar 1,25× | Kata sama, ukur WPM aktual; suara tetap nyaman | Uji terkontrol; target rasio dapat disesuaikan saat pilot lalu dibekukan |
| Durasi tuturan | Pendek <3 dtk; sedang 3–15 dtk; panjang >15 dtk | Awal/akhir ujaran, jumlah kata, jeda, WPM | Stratifikasi deskriptif; jangan menyimpulkan sebab-akibat durasi saja |
| Panjang teks | Jawaban satu kata, kalimat sedang, jawaban multi-klausa | N kata dan jenis isi | Dilaporkan bersama durasi; teks lebih panjang mengubah kompleksitas |
| Intonasi/prosodi | Tuturan netral versus penekanan kata fokus dengan maksud tetap; tanya/deklaratif sebagai jenis terpisah | Pemeriksaan dua pendengar; bila tersedia kontur F0/jeda | Eksploratif; WER tidak mengukur pemahaman nada secara langsung |
| Volume suara | Biasa versus lebih pelan pada jarak sama | Kondisi produksi, RMS relatif/dBFS jika ada; AGC dicatat | Terpisah dari intonasi; bukan “suara pasien sakit” |
| Bisikan | Tidak wajib | Karakter fonasi berubah, F0 mungkin tidak tersedia | Tambahan tersendiri; jangan digabung dengan suara pelan |
| Noise nyata | C0 tenang; C1 kipas/AC pada posisi sama | Jenis, posisi, setelan; dBA hanya bila benar-benar diukur | Bagian 36 percakapan utama |
| Noise terkontrol | Audio bersih yang sama + noise nonucapan pada SNR 15 dan 10 dB | Sumber noise/hash, seed, gain, sample rate, clipping | Tambahan berpasangan; bukan rekaman bangsal nyata |
| Jarak | 50 versus 100 cm dengan volume biasa | Jarak mulut tiap penutur ke mic, sudut/ruang sama | Tambahan jika ingin mengisolasi jarak; berbeda dari C2 lama |
| Fenomena dialog | Negasi, koreksi, pertanyaan balik, konfirmasi, ketidakpastian, jeda, overlap | Label per tuturan dan fakta acuan | Wajib dalam 12 skenario percakapan |
| Durasi sesi | Target utama 30–90 dtk, catat aktual; tambahan 1/3/5 menit | Jumlah kata, giliran, waktu bicara tiap orang dan latency | Durasi sesi panjang adalah uji tambahan, bukan syarat mengganti semua skenario |
| Penutur | Usulan 4 dewasa untuk kartu; 3 pasangan untuk percakapan | Pseudonim, pengalaman bahasa, variasi suara alami | Jumlah praktis; tidak cukup mengklaim efek gender/usia |

**WPM = 60 × jumlah kata referensi / durasi tuturan (detik)**. Durasi tuturan mencakup jeda internal tetapi tidak padding; jika juga mengukur laju artikulasi tanpa jeda, laporkan sebagai ukuran berbeda. Memperlambat kalimat yang sama menambah durasi, sehingga efek tempo dan durasi tidak independen. Memperpanjang teks pada WPM sama mengubah isi; sebut analisis deskriptif terstratifikasi, bukan bukti durasi sebagai sebab tunggal.

Intonasi “Demam?” dan “Demam.” dapat menghasilkan WER 0 setelah tanda baca dihapus, padahal fungsi komunikasinya berbeda. Periksa apakah pertanyaan berubah menjadi fakta pasien pada draf. Perubahan fungsi ini jangan dicampur dengan pasangan penekanan yang maknanya dipertahankan.

Untuk noise sintetis, definisikan `SNR = 10 log10(P_ujaran/P_noise)` pada mask waktu ujaran yang sama. Skala noise dengan `a = sqrt(P_ujaran / (P_noise × 10^(SNR_target/10)))`, lalu campur `y = x + a·n`. Hilangkan offset DC, gunakan rate/kanal sama, simpan mask dan sumber. Jika perlu mencegah clipping, skalakan **seluruh campuran** dan catat gain; jangan menormalkan komponen terpisah setelah pencampuran. Acuan harus cukup bersih; background yang sudah ada membatasi klaim SNR total. Ini prosedur usulan, belum ada audio campuran yang dibuat.

## 7. Jumlah data dan urutan eksperimen yang disarankan

### A. Eksperimen utama PA: tetap 36 percakapan

Pertahankan 12 skenario × C0/C1/C2, tiga pasangan, enam rekaman pilot terpisah, dan 72 tugas dokumentasi dari paket awal. Setiap rekaman juga diberi anotasi per tuturan. C2 tetap diberi label **jauh + pelan** agar tidak merusak konsistensi manifest lama. Jika ingin desain satu faktor, buat versi manifest baru yang memisahkan jarak/volume sebelum merekam; jangan menimpa definisi C2 setelah ada data.

### B. Paket komponen tambahan: maksimal 176 item pada rancangan ini

| Blok | Perhitungan | Item | Keterangan |
|---|---|---:|---|
| Acuan `B0` | 12 kartu × 4 penutur | 48 | Beragam panjang/jenis tuturan; kondisi normal |
| Tempo `TL/TC` | K04–K07 × 4 penutur × 2 | 32 | Berpasangan dengan B0 kartu/penutur yang sama |
| Volume `VL` | K04–K07 × 4 penutur | 16 | Jarak sama, suara lebih pelan |
| Prosodi `PE` | K04–K07 × 4 penutur | 16 | Penekanan fokus; arti tetap |
| Register/campur kode `BI/JI` | K04–K07 × 4 penutur × 2 | 32 | Fakta sama, bentuk leksikal berbeda; rujukan teks masing-masing |
| Noise `N15/N10` opsional | B0 K04–K07 × 4 penutur × 2 turunan | 32 | Turunan digital, bukan 32 penutur/rekaman lapangan baru |
| **Total** | **144 rekaman manusia + 32 turunan** | **176** | Seluruh hasil masih kosong |

Paket ini bukan full factorial. Efek gabungan cepat + bising + campur bahasa belum diuji. Jika terbatas, dahulukan B0 dan blok yang diminta dosen; nyatakan blok yang tidak dikerjakan. Pilot tambahan: dua kartu baru di luar K01–K12 × dua penutur × normal/cepat/pelan = 12 klip untuk memeriksa prosedur; bukan data utama.

Bahasa dalam paket merupakan perubahan bahan uji; panjang kata/struktur ikut berubah. Karena itu, hasilnya membandingkan kinerja pada **varian bahasa berfakta setara**, bukan efek bahasa murni. Semua empat penutur harus mampu mengucapkan varian dengan alami. Jangan mengandalkan Google Translate sebagai validasi naskah Jawa.

Tambahan durasi sesi bila disepakati: dua skenario baru × versi 1/3/5 menit = enam sesi. Susun dialog koheren dengan pembukaan, klarifikasi, dan penutupan, bukan menyalin ulang audio atau menambah diam demi durasi. Laporkan perubahan jumlah kata/fakta/giliran; enam sesi ini tidak dimasukkan ke perbandingan utama tanpa rencana penugasan baru. Tambahan jarak dan sesi panjang **tidak termasuk 176 item**.

## 8. Metrik, penyebut, dan contoh

| Metrik | Definisi operasional | Batas interpretasi |
|---|---|---|
| WER per tuturan | `(S + D + I) / N × 100%` | N berasal dari referensi normalisasi. WER dapat >100% |
| WER gabungan (*micro*) | `Σ(S+D+I) / ΣN × 100%` pada subset sebanding | Jangan merata-ratakan persen kalimat sebagai hasil utama; laporkan N dan jumlah unit |
| ΔWER | `WER_kondisi − WER_B0`, poin persentase | Bandingkan pasangan kartu/penutur yang sama, bukan semua 48 B0 versus subset 16 |
| Error tuturan utuh | Tuturan dengan minimal satu error leksikal / tuturan yang dinilai | Pelengkap untuk jawaban pendek; sensitif pada panjang |
| Kesalahan negasi | Proposisi negatif acuan yang polaritasnya salah/hilang / semua proposisi negatif acuan | Rubrik lokal; tidak menyatakan identik dengan semua definisi NER publikasi |
| Negasi tambahan | Klaim negatif tanpa dukungan sumber, jumlah dan ID | Dilaporkan terpisah agar penyebut negasi acuan tidak menyembunyikan sisipan |
| Kesalahan angka/satuan | Slot angka atau satuan acuan yang berubah/hilang / seluruh slot acuan terkait | Laporkan angka dan satuan terpisah; contoh “dua hari” menjadi “dua minggu” |
| Ketidakpastian | Fakta tak pasti yang salah diubah jadi pasti/hilang / fakta tak pasti acuan | “Belum tahu alergi” berbeda dari “tidak ada alergi” |
| Ketepatan peran utama, mengikuti naskah PA | Kata cocok setelah alignment dengan label peran benar / kata cocok yang dapat dinilai | Laporkan jumlah kata yang dinilai dan coverage terhadap referensi; substitusi/insersi tetap masuk WER. Bukan DER. Penilaian per unit merupakan analisis tambahan dengan nama/penyebut berbeda |
| Kelengkapan catatan | Fakta relevan yang tercakup benar / semua fakta relevan referensi | Fakta salah tidak dihitung sebagai lengkap |
| Factual consistency | Klaim faktual didukung sumber / seluruh klaim faktual keluaran | Bedakan bertentangan dan tidak didukung; tidak ada klaim → N/A |
| Omission | Fakta acuan tidak tercakup benar / fakta acuan | Daftar fakta dan relevansinya ditetapkan manusia sebelum penilaian |
| Kesesuaian isi | Rubrik 0–3 pada paket percakapan, dua penilai | Bukan skor otomatis dari LLM yang sedang diuji |
| Waktu | Upload+STT, relabel, generasi draf, kerja perawat, total aktual | Tidak menjumlahkan kembali tahap yang tumpang tindih; kegagalan dicatat |
| Rasio waktu terhadap audio | Waktu proses STT total / durasi berkas | Beri nama rasio end-to-end, bukan RTF inferensi murni server |

Contoh perhitungan fiktif: referensi **“saya tidak demam sejak kemarin”**, hipotesis **“saya demam sejak kemarin”** → N=5, D=1, S=I=0, WER=20%. Hilangnya “tidak” tetap dicatat sebagai kesalahan polaritas meskipun empat kata lainnya benar. Pada pasangan tuturan 1 kata dengan 1 error dan 9 kata tanpa error, WER micro adalah 1/10=10%; rata-rata WER per tuturan adalah 50%. Keduanya berbeda; laporkan micro sebagai agregat utama.

Untuk audio hening N=0, WER per unit dinyatakan N/A; catat jumlah kata halusinasi dan jumlah klip hening. Skrip WER lokal menolak referensi kosong. Kegagalan API bukan WER=0; laporkan gagal/seluruh request. Bila layanan berhasil tetapi hipotesis kosong pada ujaran berisi kata, semua N kata merupakan deletion.

**DER/WDER tidak wajib untuk tahap awal.** DER memerlukan batas waktu lengkap dan konvensi collar/overlap; WDER memerlukan alignment kata dan aturan hitung yang eksplisit. Label peran tidak boleh ditukar secara optimal untuk menyembunyikan kesalahan “pasien pertama dianggap perawat”. Optimal permutation untuk cluster A/B merupakan evaluasi diarization yang berbeda dari akurasi peran semantik.

## 9. Pembanding STT versus STT + LLM yang adil

Eksperimen utama mengisolasi **bantuan penyusunan draf**: teks dan label sebelum relabel LLM dibekukan sebagai masukan bersama. Baseline: perawat menyusun lima kolom dari masukan itu. Proposed: LLM menyusun draf dari masukan yang sama, lalu perawat memeriksa dan menyunting. Akses audio/transkrip dan aturan koreksi dibuat sama.

Pipeline aplikasi otomatis dapat menjalankan relabel dahulu. Karena itu, hasil aplikasi setelah relabel **tidak otomatis menjadi eksperimen utama tersebut**. Diperlukan runner/arsip terkontrol atau jalur evaluasi yang dapat memberikan input beku ke generasi draf. Jika memakai pipeline produk tanpa pemisahan, namai sebagai eksperimen tambahan **paket bantuan relabel + draf**, lalu batasi klaim pada paket tersebut. Jangan mengklaim manfaat generasi draf saja.

Simpan tahap T0 (STT dan label mentah), T1 (relabel), D0 (draf awal), D1 (hasil suntingan), serta input nyata tiap draf. Penilaian atribusi sebelum/sesudah relabel dilakukan pada unit acuan yang sama. LLM tidak ditugaskan membuat transkrip referensi atau menilai kebenarannya sendiri.

Penilai fakta membandingkan keluaran dengan audio/referensi manual. Untuk menelusuri sumber error, tandai: sudah salah di STT; muncul pada relabel; ditambahkan/dihilangkan pada draf; atau dikoreksi manusia. Fakta benar yang kebetulan ditebak dari STT salah tidak membuktikan kemampuan memulihkan audio.

Pengacakan, enam penyusun catatan, penilaian buta kondisi, dan rubrik paket lama dipertahankan. Utamakan tabel per kondisi, median/IQR, serta pasangan selisih per rekaman dan per penyusun. Jangan memperlakukan ratusan tuturan dari orang yang sama sebagai ratusan subjek independen. Bila memakai CI/bootstrap atau uji hipotesis, tentukan unit pengelompokan penutur/skenario bersama pembimbing; empat penutur tidak menopang klaim populasi luas. WER seluruh varian bahasa tidak boleh digabung menjadi satu angka “akurasi Indonesia”.

## 10. Apa yang cocok dan yang tidak perlu ditambahkan

| Prioritas | Isi |
|---|---|
| Wajib | Percakapan dua pemeran, referensi manual, arsip tahapan, WER, peran, negasi/angka/ketidakpastian, kualitas lima kolom, waktu dan kegagalan |
| Sesuai untuk tambahan | Kalimat pendek/panjang, bahasa santai, campur Jawa–Indonesia, tempo, penekanan, volume, noise terukur, jarak terpisah |
| Opsional sesuai kemampuan anotasi | CER, DER/WDER, pengukuran F0, uji durasi 1/3/5 menit, penilaian dampak major/minor oleh tenaga klinis |
| Di luar tujuan eksperimen | Diagnosis AI, rekomendasi terapi, ketepatan klaim BPJS, suara/dikte dokter, voice-print identitas, chatbot umum/Mastra, akun verifikasi dokter |

Papan Komunikasi dan Anamnesis Terpandu tetap modul pendukung. Pertanyaan TTS pada Anamnesis bukan rekaman perawat dan tidak digabung ke dataset utama. Temuan referensi tidak menjadi alasan mengubah RLS atau menyimpan data pasien nyata di repo. Gunakan identitas simulasi, persetujuan pemeran termasuk pemrosesan layanan eksternal, dan arsip penelitian dengan akses/retensi yang ditetapkan.

## 11. Teks usulan untuk Bab 3 dan format laporan

> Pengujian dilakukan pada tingkat komponen transkripsi dan tingkat penyusunan dokumentasi. Pada tingkat komponen, tuturan acuan ditentukan dari audio berdasarkan batas ujaran dan pembicara, kemudian dibandingkan dengan keluaran STT menggunakan WER per tuturan dan WER gabungan. Kesalahan negasi, angka, satuan, ketidakpastian, dan atribusi peran dicatat terpisah karena kesalahan leksikal dengan jumlah sama dapat memberi perubahan makna yang berbeda. Variasi bahasa, tempo, durasi, prosodi, volume, dan kondisi akustik digunakan untuk merinci batas kemampuan sistem. Rentang dan jumlah sampel ditetapkan setelah pilot dan dibekukan sebelum pengambilan data utama.
>
> Pada tingkat dokumentasi, rancangan utama membandingkan penyusunan catatan tanpa LLM dan penyuntingan draf LLM menggunakan transkrip serta label masukan yang sama. Keluaran dinilai melalui kelengkapan, kesesuaian isi, konsistensi faktual, serta waktu penyelesaian. Hasil sebelum relabel, setelah relabel, draf awal, dan catatan akhir diarsipkan terpisah. Campur Jawa–Indonesia, bila dilaksanakan, dilaporkan sebagai uji eksploratif komponen, sedangkan eksperimen utama tetap percakapan perawat–pasien berbahasa Indonesia. Sistem tidak menetapkan diagnosis dan dokter meninjau dokumentasi di luar aplikasi.

Teks tersebut adalah **usulan**, bukan keterangan bahwa instrumentasi atau pengukuran sudah terlaksana. Isi jumlah aktual, versi, peserta, penilai, tempat, tanggal, dan status arsip sebelum dipakai pada laporan hasil.

Tabel hasil minimum: (a) per kondisi: jumlah penutur/rekaman/tuturan, N, S/D/I, WER, kegagalan; (b) pasangan perubahan WER pada unit sama; (c) kesalahan penting dengan penyebut; (d) akurasi peran T0/T1; (e) baseline final, proposed D0 dan D1: kelengkapan, isi, konsistensi dan waktu. Tampilkan satu contoh kesalahan lengkap dengan ID sumber untuk audit, menggunakan data simulasi.

## 12. Rujukan terverifikasi dan batas pemakaian

Semua tautan berikut diperiksa 22 Oktober 2026. Ringkasan digunakan sebagai dasar pilihan metode; angka target, jumlah sampel, dan kartu uji dalam dokumen ini adalah rancangan lokal. Status penerimaan pada arXiv adalah keterangan penulis pada halaman yang diperiksa, bukan pemeriksaan independen seluruh proses review.

| ID | Sumber primer dan status | Dipakai untuk |
|---|---|---|
| R1 | Feng dkk., *ASR-GLUE*, [naskah 2022](https://arxiv.org/html/2108.13048v2) | Contoh variasi noise 15/10 dB beserta reverberasi. Paket kita memisahkan noise dari reverberasi untuk mengurangi perancu |
| R2 | Tazakka dkk., *Indonesian-English Code-Switching Speech Recognition*, [SIGUL/LREC-COLING 2024](https://aclanthology.org/2024.sigul-1.18/) | Dasar bahwa campur kode merupakan masalah ASR tersendiri; tidak membuktikan akurasi Jawa–Indonesia atau AssemblyAI |
| R3 | Widiaputri dkk., *Speech Recognition and Meaning Interpretation*, [EMNLP 2023](https://aclanthology.org/2023.emnlp-main.1045/) | Prosodi/jeda/pitch untuk interpretasi ujaran Indonesia; bukan validasi klinis |
| R4 | Tran dkk., *Automatic speech recognition performance for digital scribes*, [AMIA volume 2022, tercatat terbit 2023](https://scholarlycommons.henryford.com/research_articles/60/) | Evaluasi STT dan atribusi dalam percakapan klinis; bukan target keberhasilan PA |
| R5 | Ben Abacha dkk., *An Investigation of Evaluation Methods in Automatic Medical Note Generation*, [Findings ACL 2023](https://aclanthology.org/2023.findings-acl.161/) | Penilaian fakta, hallucination, omission; rubrik PA tetap disesuaikan pada fakta pengkajian |
| R6 | Asgari dkk., *A framework to assess clinical safety and hallucination rates of LLMs for medical text summarisation*, [npj Digital Medicine 8:274, 2025](https://www.nature.com/articles/s41746-025-01670-7) | Taksonomi error dan kebutuhan penilaian dampak klinis; metrik per fakta kita tidak langsung sebanding dengan angka per kalimat sumber |
| R7 | AssemblyAI, [Supported Languages](https://www.assemblyai.com/docs/pre-recorded-audio/supported-languages), dokumentasi vendor | Dukungan bergantung model/bahasa/fitur; daftar bahasa bukan jaminan WER dataset PA |
| R8 | AssemblyAI, [Speaker Diarization](https://www.assemblyai.com/docs/pre-recorded-audio/label-speakers), dokumentasi vendor | Respons utterances/words dan kebutuhan konteks suara. Saran vendor tentang durasi bicara bukan batas wajib untuk tiap jawaban pasien |
| R9 | [dscore](https://github.com/nryant/dscore), perangkat evaluasi; [penjelasan pyannote](https://www.pyannote.ai/blog/how-to-evaluate-speaker-diarization-performance), vendor | DER/WDER/JER mempunyai prasyarat anotasi dan definisi; tidak menyamakan akurasi peran dengan DER |
| R10 | Shah dan Raj, *Revisiting Acoustic Features for Robust ASR*, [arXiv 2024](https://arxiv.org/html/2409.16399v1) | Perubahan WER pada gangguan; bukan sumber jumlah penutur PA |
| R11 | [NIST SCTK](https://github.com/usnistgov/SCTK) dan [JiWER](https://jitsi.github.io/jiwer/), dokumentasi perangkat | Alignment referensi–hipotesis dan jarak edit; tidak memasang dependensi baru pada tugas ini |
| R12 | Ellis dkk., *WER is Unaware*, [arXiv v3; menyebut presentasi oral IWSDS 2026](https://arxiv.org/abs/2511.16544v3) | Alasan tidak mengandalkan WER untuk makna klinis. Penilai otomatis artikel tidak otomatis dipakai pada PA |

Referensi tambahan dalam PDF:

- [PAREDA](https://arxiv.org/abs/2605.17860): halaman menyatakan workshop SPEAKABLE/LREC 2026; domain diskusi NLP beraksen Inggris. Relevan untuk variasi tempo/aksen, bukan pembuktian angka kondisi pada pasien Indonesia. Angka percepatan/noise dalam PDF tidak dijadikan parameter baku di sini.
- [LOTUSDIS](https://arxiv.org/abs/2509.18722): korpus rapat bahasa Thai, dasar perhatian terhadap jarak; bukan representasi ruangan/perangkat PA.
- [Basu dkk., faktor ASR bahasa Indic](https://arxiv.org/abs/2606.09335): naskah arXiv; melaporkan analisis korelasi WER dengan karakteristik ujaran, bukan ambang durasi universal Indonesia. Tautan primer menggantikan agregator Emergent Mind.
- [Beyond WER](https://arxiv.org/abs/2606.05909): halaman menyatakan diterima di INTERSPEECH 2026; mendukung pasangan audio dan konfigurasi tetap. Penelitian PA tidak mengadopsi tugas penalaran/diagnosisnya.
- [DISPLACE-M](https://arxiv.org/abs/2603.02813): halaman yang diperiksa menyebut submitted for review, menggunakan DER/tcpWER dan rangkuman. Jangan menyebutnya standar wajib PA atau mengklaim review selesai tanpa sumber lanjutan.
- [Jember Javanese Spontaneous Speech Corpus](https://mozilladatacollective.com/datasets/cmlgm5a94008kny07nz2intus): halaman pengelola menyebut sekitar 10 jam dan campuran bahasa. Dasar konteks lokal saja; korpus Jember bukan otomatis dialek Lamongan atau percakapan perawat–pasien, dan lisensinya harus diperiksa sebelum dipakai. Tidak ada audio korpus yang diunduh.
- *From Speech to Summary*, JAIC: [halaman sumber PDF](https://jurnal.polibatam.ac.id/index.php/JAIC/article/view/11826) dan unduhan gagal dibuka pada telaah ini. Klaim “6 Whisper/13 peringkas” **belum diverifikasi**, sehingga tidak dipakai untuk menentukan eksperimen atau target.
- Panduan Corti dan blog umum bahasa Indonesia bukan dasar utama; scoring dirujuk ke dokumentasi evaluator, dukungan bahasa ke dokumentasi layanan. Blog tidak dipakai untuk menyimpulkan semua penyedia tidak mendukung Jawa/Sunda.

## 13. Checklist sebelum pengambilan data

- [ ] Dosen/perawat meninjau skenario, fakta, variasi bahasa, dan blok yang benar-benar dikerjakan; catat nama/tanggal serta versi.
- [ ] Pemeran menyetujui perekaman dan pemrosesan layanan eksternal; arsip privat dan retensi ditetapkan.
- [ ] Ada bukti pilot bahwa audio yang dikirim, respons T0, T1, D0, D1 dan waktu relabel dapat disimpan tanpa log data sensitif.
- [ ] Model, jalur relay/direct, request, prompt/hash, parameter default/eksplisit, perangkat, format dan tanggal dibekukan.
- [ ] Acuan manual, batas tuturan, aturan normalisasi dan penyebut metrik disepakati sebelum melihat hasil utama.
- [ ] Kondisi komponen dan kondisi produk dipisah; C2 tetap dikenali sebagai gabungan jarak+volume.
- [ ] Manifest teracak dan penugasan baseline/proposed dibekukan; kegagalan/retry mempunyai aturan.
- [ ] Semua kolom hasil kosong sampai pengukuran; tidak menyalin angka literatur sebagai hasil PA.

Dokumen ini menyelesaikan penyesuaian rancangan dan bahan pengujian. Pelaksanaan rekaman, implementasi instrumentasi native, serta pengukuran layanan nyata belum dilakukan.
