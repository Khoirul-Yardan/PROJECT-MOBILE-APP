// Satu-satunya sumber RAG (K-035): ditetapkan di kode, pengguna tidak bisa
// menambah atau mengubah. Isinya ringkasan panduan UMUM (struktur dokumentasi, anamnesis,
// komunikasi, kebersihan tangan, istilah), bukan keputusan klinis, bukan data
// pasien, dan bukan pengganti SOP institusi. scope: 'all' atau id profil.
const NOTE = 'Ringkasan panduan umum; ikuti SOP institusi bila berbeda.';

export const SEED_DOCS = [
  {
    id: 'seed-batas-ai', scope: 'all',
    keywords: 'diagnosis obat dosis batas AI',
    source: 'Aturan proyek NAWALA (pagar akademik).',
    title: 'Batas peran AI di NAWALA',
    text: `AI di NAWALA hanya membantu mengekstrak, meringkas, menyusun struktur, dan memeriksa kelengkapan dokumentasi percakapan perawat-pasien.
AI tidak menetapkan diagnosis, tidak menyarankan obat atau dosis, dan tidak menggantikan penilaian dokter.
Angka seperti skala nyeri adalah laporan pasien, bukan keputusan klinis. Transkrip asli harus tetap tersimpan dan terlihat berdampingan dengan hasil AI. Perawat dapat mengedit hasil sebelum dibagikan. Verifikasi diagnosis dilakukan dokter di luar aplikasi.`,
  },
  {
    id: 'seed-nyeri', scope: 'all',
    keywords: 'nyeri skala PQRST menjalar tertusuk ulu hati',
    source: 'Ringkasan umum disusun untuk NAWALA; belum ditinjau pembimbing.',
    title: 'Menanyakan dan mencatat nyeri (PQRST)',
    text: `Gunakan PQRST saat pasien melaporkan nyeri. P (Provokes): apa yang memicu atau meredakan. Q (Quality): seperti apa rasanya, misalnya tertusuk, berdenyut, panas, tertekan. R (Region/Radiation): lokasi dan apakah menjalar. S (Severity): skala nyeri 0-10 menurut pasien (NRS), 0 tidak nyeri dan 10 nyeri terhebat. T (Time): kapan mulai, berapa lama, terus-menerus atau hilang timbul.
Catat angka dan kata-kata pasien apa adanya sebagai laporan pasien. Jangan menyimpulkan penyebab nyeri. ${NOTE}`,
  },
  {
    id: 'seed-kebersihan-tangan', scope: 'all',
    keywords: 'cuci tangan handrub alkohol sabun durasi gosok',
    source: 'WHO, Five moments for hand hygiene; Hand Hygiene: Why, How and When (who.int).',
    title: 'Kebersihan tangan: 5 momen (WHO)',
    text: `Lima momen kebersihan tangan: (1) sebelum kontak dengan pasien, (2) sebelum tindakan bersih atau aseptik, (3) setelah berisiko terpapar cairan tubuh, (4) setelah kontak dengan pasien, (5) setelah kontak dengan lingkungan sekitar pasien.
Cuci tangan dengan sabun dan air mengalir sekitar 40-60 detik; gosok tangan dengan cairan berbasis alkohol sekitar 20-30 detik bila tangan tidak tampak kotor. ${NOTE}`,
  },
  {
    id: 'seed-anamnesis', scope: 'perawat',
    keywords: 'anamnesis keluhan utama riwayat pembuka urutan',
    source: 'Ringkasan umum disusun untuk NAWALA; belum ditinjau pembimbing.',
    title: 'Alur anamnesis keperawatan',
    text: `Urutan anamnesis yang runtut: identitas dan sapaan; keluhan utama dengan kata pasien; riwayat keluhan sekarang (mulai kapan, sifat, lokasi, memburuk atau membaik oleh apa, keluhan penyerta); riwayat penyakit dahulu; alergi (obat, makanan); obat yang sedang dikonsumsi termasuk herbal; riwayat penyakit keluarga; kebiasaan (merokok, alkohol, tidur, makan); lalu tanyakan apakah ada yang ingin disampaikan lagi.
Singkatan SAMPLE membantu: Sign/Symptom, Allergies, Medications, Past history, Last oral intake, Events. Tandai butir yang belum ditanyakan sebagai "belum ditanyakan", bukan "tidak ada". ${NOTE}`,
  },
  {
    id: 'seed-soap', scope: 'perawat',
    keywords: 'SOAP subjektif objektif asesmen perencanaan catatan',
    source: 'Ringkasan umum disusun untuk NAWALA; belum ditinjau pembimbing.',
    title: 'Format catatan SOAP',
    text: `S (Subjektif): apa yang dikatakan pasien atau keluarga, ditulis dekat dengan kata aslinya. O (Objektif): hasil yang diamati atau diukur, misalnya tanda vital dan pemeriksaan fisik oleh perawat. A (Asesmen): masalah keperawatan yang dikenali perawat, bukan diagnosis medis. P (Perencanaan): tindakan keperawatan dan hal yang dilaporkan atau dikonsultasikan.
Pisahkan jelas ucapan pasien dari pengamatan perawat. Hasil ekstraksi AI harus dicek dan diedit perawat sebelum dibagikan. ${NOTE}`,
  },
  {
    id: 'seed-sbar', scope: 'perawat',
    keywords: 'SBAR lapor dokter telepon serah terima situation background',
    source: 'Ringkasan umum disusun untuk NAWALA; belum ditinjau pembimbing.',
    title: 'Melapor ke dokter dengan SBAR',
    text: `S (Situation): sebutkan siapa pasien dan masalah yang dilaporkan sekarang. B (Background): latar singkat, misalnya alasan datang, riwayat penting, alergi, obat. A (Assessment): temuan yang diukur atau dilaporkan pasien, termasuk tanda vital terbaru. R (Recommendation): apa yang perawat minta atau tanyakan kepada dokter, misalnya mohon dinilai atau mohon instruksi.
Sampaikan ringkas, berurutan, dan sebut batas informasi yang belum diperoleh. ${NOTE}`,
  },
  {
    id: 'seed-ttv', scope: 'perawat',
    keywords: 'tanda vital tekanan darah nadi napas suhu saturasi normal',
    source: 'Rentang tekanan darah: UF Health, Vital signs; nadi dan suhu: StatPearls, Vital Sign Assessment; saturasi: belum diverifikasi.',
    title: 'Tanda vital: rujukan umum dewasa',
    text: `Rujukan umum untuk dewasa istirahat (bukan batas keputusan): tekanan darah sekitar 90/60 sampai 120/80 mmHg, nadi 60-100 kali per menit, napas 12-20 kali per menit, suhu sekitar 36,5-37,5 derajat Celsius, saturasi oksigen 95 persen atau lebih.
Nilai di luar rentang atau perubahan mendadak dilaporkan sesuai protokol ruangan dan dikonsultasikan ke dokter; AI tidak menafsirkan angka menjadi diagnosis. ${NOTE}`,
  },
  {
    id: 'seed-teachback', scope: 'perawat',
    keywords: 'teach-back edukasi paham ulang penjelasan pulang',
    source: 'AHRQ, Health Literacy Universal Precautions Toolkit: Teach-Back.',
    title: 'Teach-back: memastikan pasien paham',
    text: `Setelah memberi penjelasan atau edukasi, minta pasien mengulang dengan kata-katanya sendiri, misalnya "Supaya saya yakin sudah menjelaskan dengan jelas, coba ceritakan bagaimana Ibu/Bapak akan melakukannya di rumah." Bila ada yang keliru, jelaskan ulang dengan cara lain, lalu minta mengulang lagi. Catat apa yang sudah dipahami dan yang masih perlu dijelaskan.`,
  },
  {
    id: 'seed-istilah', scope: 'perawat',
    keywords: 'singkatan istilah arti KU RPS RPD RPK TTV',
    source: 'Ringkasan umum disusun untuk NAWALA; belum ditinjau pembimbing.',
    title: 'Singkatan dan istilah dokumentasi umum',
    text: `KU keluhan utama. RPS riwayat penyakit sekarang. RPD riwayat penyakit dahulu. RPK riwayat penyakit keluarga. TTV tanda-tanda vital. TD tekanan darah. N nadi. RR frekuensi napas. S suhu. SpO2 saturasi oksigen. NRS skala nyeri numerik 0-10. GCS skala kesadaran. BAB buang air besar. BAK buang air kecil. Anamnesis wawancara riwayat kesehatan. Asesmen penilaian kondisi.`,
  },
  {
    id: 'seed-catat-fakta', scope: 'perawat',
    keywords: 'penyangkalan tidak tahu ragu koreksi angka meralat ditulis',
    source: 'Aturan proyek NAWALA (konsistensi fakta).',
    title: 'Mencatat jawaban pasien apa adanya',
    text: `Pertahankan angka, penyangkalan ("tidak", "belum") dan ketidakpastian ("kurang tahu") persis seperti diucapkan. "Kurang tahu" tidak boleh diubah menjadi "tidak ada". Hal yang belum ditanyakan ditulis "belum ditanyakan". Bila pasien mengoreksi diri ("lima hari, eh, enam hari"), tulis nilai akhir dan sebut bahwa ada koreksi. Bila ucapan tidak jelas atau meragukan di transkrip, konfirmasi ke pasien; jangan menebak.`,
  },
  {
    id: 'seed-napas', scope: 'perawat',
    keywords: 'batuk dahak sesak napas mengi pilek merokok',
    source: 'Ringkasan umum disusun untuk NAWALA; belum ditinjau pembimbing.',
    title: 'Menggali keluhan batuk dan sesak',
    text: `Tanyakan: sejak kapan; kering atau berdahak; warna, kekentalan, dan jumlah dahak; ada darah atau tidak; waktu memberat; sesak saat istirahat atau aktivitas; bunyi napas; demam, keringat malam, penurunan berat badan; obat yang sudah dipakai dan hasilnya; kebiasaan merokok; paparan debu atau asap; orang sekitar dengan keluhan serupa. Darah pada dahak, sesak berat, atau bibir kebiruan segera dilaporkan sesuai protokol ruangan.`,
  },
  {
    id: 'seed-demam', scope: 'perawat',
    keywords: 'demam panas meriang menggigil suhu',
    source: 'Ringkasan umum disusun untuk NAWALA; belum ditinjau pembimbing.',
    title: 'Menggali keluhan demam',
    text: `Tanyakan: sejak kapan; terus-menerus atau naik turun dan pada waktu apa; suhu bila pernah diukur dan alat ukurnya; menggigil atau berkeringat; keluhan penyerta (batuk, nyeri, ruam, mual, diare, nyeri saat berkemih); asupan minum; obat penurun panas yang sudah diminum beserta waktu; riwayat bepergian dan orang sekitar yang sakit. Suhu perkiraan pasien dicatat sebagai laporan, bukan hasil ukur.`,
  },
  {
    id: 'seed-cerna', scope: 'perawat',
    keywords: 'mual muntah diare mencret sembelit BAB perut nafsu makan',
    source: 'Ringkasan umum disusun untuk NAWALA; belum ditinjau pembimbing.',
    title: 'Menggali mual, muntah, dan perubahan buang air besar',
    text: `Tanyakan: sejak kapan; frekuensi muntah atau buang air besar per hari; isi muntahan; bentuk dan warna tinja; darah atau lendir; nyeri perut; kemampuan makan dan minum; frekuensi buang air kecil, rasa haus, dan lemas; makanan yang dicurigai pasien; orang serumah dengan keluhan serupa; obat yang sudah dipakai.`,
  },
  {
    id: 'seed-obat-alergi', scope: 'perawat',
    keywords: 'obat warung apotek dosis diminum alergi herbal antibiotik',
    source: 'Ringkasan umum disusun untuk NAWALA; belum ditinjau pembimbing.',
    title: 'Mencatat obat yang sudah digunakan dan alergi',
    text: `Catat nama obat atau ramuan menurut pasien (termasuk beli sendiri di warung atau apotek), berapa banyak, berapa kali, sejak kapan, kapan terakhir, dan efek yang dirasakan. Bila nama tidak diketahui, tulis ciri yang disebut dan tandai perlu dicek. Untuk alergi, catat pencetus (obat, makanan, lain), reaksi, dan kapan terjadi. Tidak tahu berbeda dari tidak ada. Pencatatan ini bukan saran obat.`,
  },
  {
    id: 'seed-ds-do', scope: 'perawat',
    keywords: 'DS DO analisa data subjektif objektif SDKI',
    source: 'PPNI, Standar Diagnosis Keperawatan Indonesia (SDKI); contoh Format Asuhan Keperawatan D3 Keperawatan.',
    title: 'Data subjektif, data objektif, dan analisa data',
    text: `Data subjektif (DS) adalah ungkapan pasien atau keluarga, ditulis dekat dengan kata aslinya. Data objektif (DO) adalah hasil pengamatan dan pengukuran langsung oleh perawat. Lembar analisa data memuat kolom Data, Etiologi, dan Masalah. Dari percakapan hanya DS yang dapat disalin; DO, etiologi, masalah, dan diagnosa keperawatan ditetapkan perawat.`,
  },
  {
    id: 'seed-format-askep', scope: 'perawat',
    keywords: 'format asuhan keperawatan pengkajian identitas head to toe terapi penunjang implementasi evaluasi',
    source: 'Contoh Format Asuhan Keperawatan D3 Keperawatan (DaftarPustaka proyek).',
    title: 'Susunan Format Asuhan Keperawatan',
    text: `Urutan: data awal (No. RM, ruang, tanggal); identitas pasien dan penanggung jawab; riwayat kesehatan (keluhan utama, penyakit sekarang, dahulu, keluarga); pola kebiasaan sebelum dan saat masuk rumah sakit (kebersihan diri, aktivitas, nutrisi, eliminasi, istirahat tidur); pemeriksaan fisik dan head to toe; terapi obat; pemeriksaan penunjang; analisa data; diagnosa keperawatan; perencanaan; tindakan; evaluasi SOAP. NAWALA hanya mengisi bagian yang diucapkan dalam percakapan; sisanya diisi perawat.`,
  },
  {
    id: 'seed-komunikasi-pasien', scope: 'perawat',
    keywords: 'komunikasi berbicara bicara suara serak tenggorokan nyeri menelan papan tulis isyarat tertutup terapeutik',
    source: 'Ringkasan panduan komunikasi terapeutik keperawatan untuk NAWALA.',
    title: 'Komunikasi dengan pasien yang sulit atau nyeri berbicara',
    text: `Saat pasien mengalami nyeri tenggorokan, suara serak, batuk berat, atau sesak saat berbicara: (1) anjurkan pasien berbicara seperlunya saja agar iritasi atau kelelahan tidak bertambah; (2) sediakan media alternatif seperti kertas dan pulpen, papan tulis kecil, atau Papan Komunikasi di NAWALA; (3) utamakan pertanyaan tertutup yang bisa dijawab singkat (ya/tidak, anggukan/gelengan, atau tunjuk skala angka); (4) berbicara dengan pelan, jelas, dan beri jeda agar pasien tidak terburu-buru. Tetap catat jawaban singkat atau isyarat pasien apa adanya sebagai laporan pasien.`,
  },
  {
    id: 'seed-dokumentasi-nawala', scope: 'perawat',
    keywords: 'dokumentasi riwayat menu bpjs anamnesis papan komunikasi ekspor pdf edit transkrip status siap dikirim',
    source: 'Panduan sistem NAWALA (menu Dokumentasi & Riwayat /bpjs).',
    title: 'Dokumentasi & Riwayat di NAWALA (fleksibel sesuai kebutuhan)',
    text: `Menu Dokumentasi & Riwayat (/bpjs, dapat dibuka lewat Bot Hub atau Pengaturan) menghimpun catatan dari tiga sumber: Bot Dokumentasi Anamnesis (rekaman percakapan perawat-pasien), Bot Voice Transkrip (sesi tanya-jawab terstruktur), dan Papan Komunikasi (pilihan sentuhan pasien). Di dalamnya perawat dapat: melihat transkrip asli berdampingan dengan ringkasan dan format pengkajian AI; memeriksa asal tiap data (ucapan pasien, STT, AI, atau sentuhan); menyunting draf sebelum dibagikan; mengekspor teks atau laporan PDF; serta menandai status Siap Dikirim atau Sudah Dikirim. AI membantu menyusun atau merapikan catatan secara fleksibel sesuai kebutuhan perawat, bukan menetapkan diagnosis.`,
  },
  {
    id: 'seed-baca-dokumentasi', scope: 'dokter',
    keywords: 'baca tinjau ringkasan transkrip dokter',
    source: 'Aturan proyek NAWALA.',
    title: 'Cara membaca dokumentasi percakapan perawat-pasien',
    text: `Urutan membaca yang disarankan: (1) ringkasan satu-dua kalimat, (2) keluhan dan hal yang dilaporkan pasien, (3) hal yang diamati atau diukur perawat, (4) informasi yang belum lengkap atau belum ditanyakan, (5) transkrip asli untuk memeriksa kebenaran kutipan.
Isi dokumentasi adalah laporan pasien dan hasil ekstraksi otomatis dari percakapan; keputusan diagnosis tetap di tangan dokter dan verifikasi dilakukan di luar aplikasi. Bila ringkasan dan transkrip berbeda, transkrip asli yang menjadi acuan.`,
  },
  {
    id: 'seed-kelengkapan', scope: 'dokter',
    keywords: 'daftar periksa kelengkapan peninjau terdokumentasi',
    source: 'Ringkasan umum disusun untuk NAWALA; belum ditinjau pembimbing.',
    title: 'Daftar periksa kelengkapan anamnesis untuk peninjau',
    text: `Periksa apakah ada: keluhan utama; onset dan durasi; sifat dan lokasi; skala nyeri bila ada nyeri; gejala penyerta; faktor memperberat dan meringankan; riwayat penyakit dahulu; alergi; obat yang sedang dikonsumsi; riwayat keluarga; kebiasaan; tanda vital. Butir yang tidak ada di transkrip sebaiknya ditandai "tidak terdokumentasi", bukan dianggap negatif.`,
  },
  {
    id: 'seed-umum-ringkas', scope: 'umum',
    keywords: 'ringkas rangkuman catatan poin inti dokumen bacaan',
    source: 'Panduan penggunaan umum NAWALA.',
    title: 'Cara meringkas dan menyusun catatan di NAWALA',
    text: `Untuk meringkas teks atau catatan panjang: (1) mulai dari inti atau kesimpulan utama dalam 1-2 kalimat; (2) lanjutkan dengan poin-poin penting yang berurutan; (3) cantumkan tindak lanjut atau pertanyaan terbuka bila ada. Anda juga bisa memakai perintah /ringkas diikuti teks di kolom Chat.`,
  },
  {
    id: 'seed-umum-komunikasi', scope: 'umum',
    keywords: 'menulis pesan email sopan jelas terjemah bahasa jelaskan',
    source: 'Panduan penggunaan umum NAWALA.',
    title: 'Menyusun tulisan, penjelasan, dan terjemahan',
    text: `Saat meminta AI membantu menulis pesan, email, atau laporan: sebutkan tujuan, penerima, dan nada bahasa yang diinginkan (resmi, santai, atau singkat). Gunakan /jelaskan <topik> untuk penjelasan sederhana, atau /terjemah <teks> untuk menerjemahkan antar bahasa.`,
  },
  {
    id: 'seed-umum-mcp-skills', scope: 'umum',
    keywords: 'mcp skill perintah slash tools hubungkan server pengaturan',
    source: 'Panduan fitur NAWALA.',
    title: 'Memakai perintah "/" (Skills) dan Server MCP',
    text: `Ketik "/" di kotak pesan Chat untuk melihat daftar perintah cepat seperti /ringkas, /jelaskan, /terjemah, /system, /skills, dan /mcp. Untuk menghubungkan alat atau layanan eksternal lewat MCP (Model Context Protocol), buka menu Lainnya -> Server MCP, masukkan URL server MCP, lalu uji koneksi untuk memuat daftar tool-nya.`,
  },
];
