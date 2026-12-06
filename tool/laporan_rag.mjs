// Membangun Dokumentasi/Dokumentasi RAG.pdf. Isi rujukan, gaya jawab,
// dan contoh skor dibaca langsung dari kode web agar dokumen tidak menyimpang.
// Jalankan dari root proyek: node tool/laporan_rag.mjs
import { writeFileSync, existsSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { SEED_DOCS } from '../web/public/rag-seed.js';
import { BUILTIN_PROFILES, RAG_GUARD, search, tokenize, chunkText } from '../web/public/rag-core.js';

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const forRole = (r) => SEED_DOCS.filter((d) => d.scope === 'all' || d.scope === r);
const who = { all: 'Perawat dan Dokter', perawat: 'Perawat', dokter: 'Dokter' };
const num = (n) => n.toFixed(2).replace('.', ',');

const QUESTION = 'Bagaimana cara menanyakan nyeri pada pasien?';
const hits = search(QUESTION, forRole('perawat'));
// Kata pertanyaan (bentuk aslinya) yang juga ada di dokumen, dihitung seperti mesin pencari.
const matched = (hit) => {
  const inDoc = new Set(tokenize(`${hit.title} ${hit.text}`));
  return (QUESTION.toLowerCase().match(/[a-z0-9]+/g) ?? []).filter((w) => tokenize(w).some((t) => inDoc.has(t))).join(', ');
};

const WHO = 'https://www.afro.who.int/sites/default/files/2017-06/Hand_Hygiene_Why_How_and_When_Brochure.pdf';
const REFS = [
  ['Menanyakan nyeri (PQRST)', 'Open RN, Nursing Fundamentals: Pain Assessment Methods', 'https://med.libretexts.org/Bookshelves/Nursing/Nursing_Fundamentals_(OpenRN)/11:_Comfort/11.03:_Pain_Assessment_Methods'],
  ['Kebersihan tangan 5 momen', 'WHO, Hand Hygiene: Why, How and When', WHO],
  ['Catatan SOAP', 'StatPearls, SOAP Notes (NCBI Bookshelf)', 'https://www.ncbi.nlm.nih.gov/books/NBK482263/'],
  ['Melapor dengan SBAR', 'Institute for Healthcare Improvement, SBAR Tool', 'https://www.ihi.org/resources/Pages/Tools/sbartoolkit.aspx'],
  ['Teach-back', 'AHRQ, Health Literacy Toolkit, Tool 5', 'https://www.ahrq.gov/health-literacy/improve/precautions/tool5.html'],
];

// Rincian skor dokumen teratas, memakai rumus dan pengaturan yang sama dengan rag-core.js.
const K1 = 1.5, B = 0.75;
const chunks = forRole('perawat').flatMap((d) => chunkText(d.text).map((t) => ({ title: d.title, tokens: tokenize(`${d.title} ${t}`) })));
const N = chunks.length;
const avgLen = chunks.reduce((n, c) => n + c.tokens.length, 0) / N;
const top = chunks.find((c) => c.title === hits[0].title);
const rows = [...new Set((QUESTION.toLowerCase().match(/[a-z0-9]+/g) ?? []).filter((w) => tokenize(w).length))].map((word) => {
  const t = tokenize(word)[0];
  const f = top.tokens.filter((x) => x === t).length;
  const n = chunks.filter((c) => c.tokens.includes(t)).length;
  const rare = Math.log(1 + (N - n + 0.5) / (n + 0.5));
  const freq = (f * (K1 + 1)) / (f + K1 * (1 - B + B * (top.tokens.length / avgLen)));
  return { word, stem: t, f, n, rare, freq, point: rare * freq };
});
const total = rows.reduce((a, r) => a + r.point, 0);
if (Math.abs(total - hits[0].score) > 1e-9) throw new Error('Rincian skor tidak sama dengan skor aplikasi.');
const cut = rows.find((r) => r.stem !== r.word);
const found = rows.filter((r) => r.f);
const lenFactor = K1 * (1 - B + B * (top.tokens.length / avgLen));
const dec = (x, d) => x.toFixed(d).replace('.', ',');

// ---- Gambar desain sistem (SVG) -----------------------------------------
const box = (x, y, w, h, title, lines = [], kind = '') => `<g class="${kind}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10"/>
<text class="t" x="${x + w / 2}" y="${y + 22}">${esc(title)}</text>${lines.map((l, i) => `<text class="s" x="${x + w / 2}" y="${y + 41 + i * 16}">${esc(l)}</text>`).join('')}</g>`;
const line = (d, label = '', x = 0, y = 0, anchor = 'start') => `<path class="a" d="${d}" marker-end="url(#m)"/>${label ? `<text class="l" x="${x}" y="${y}" text-anchor="${anchor}">${esc(label)}</text>` : ''}`;
const svg = (h, body) => `<svg viewBox="0 0 720 ${h}" xmlns="http://www.w3.org/2000/svg"><defs><marker id="m" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#6b5a50"/></marker></defs>${body}</svg>`;

const design = svg(470, [
  '<rect class="zone" x="8" y="8" width="704" height="334" rx="14"/><text class="z" x="24" y="32">Di perangkat pengguna (browser Chrome / aplikasi)</text>',
  box(30, 52, 200, 76, '1. Pilihan peran', ['Perawat atau Dokter', '(atau RAG mati)'], 'user'),
  box(490, 52, 200, 76, 'Sumber rujukan tetap', [`${SEED_DOCS.length} dokumen panduan`, 'ditetapkan pengembang'], 'data'),
  box(30, 230, 200, 76, '2. Pertanyaan', ['diketik pengguna', 'di halaman Chat'], 'user'),
  box(260, 140, 200, 76, '3. Mesin pencari', ['metode BM25', 'maksimal 4 kutipan']),
  box(490, 230, 200, 76, '4. Penyusun pesan', ['gaya jawab + kutipan', '+ batas keselamatan']),
  line('M230 90 H360 V140', 'peran', 290, 82),
  line('M490 90 H400 V140', 'dokumen', 420, 82),
  line('M230 268 H360 V216', 'kata-kata', 250, 260),
  line('M460 178 H590 V230', 'kutipan cocok', 470, 170),
  box(490, 376, 200, 76, '5. Layanan AI (internet)', ['provider pilihan pengguna', 'mis. Gemini, OpenRouter'], 'ext'),
  box(30, 376, 260, 76, '6. Jawaban di Chat', ['dibaca dan diperiksa pengguna'], 'user'),
  line('M590 306 V376', 'pesan + pertanyaan', 582, 362, 'end'),
  line('M490 414 H290', 'jawaban', 390, 406, 'middle'),
].join(''));

const flow = svg(560, [
  box(230, 8, 260, 44, 'Pengguna menekan tombol kirim', [], 'user'),
  line('M360 52 V82'),
  '<g class="dec"><path d="M360 84 L470 124 L360 164 L250 124 Z"/><text class="t" x="360" y="129">RAG menyala?</text></g>',
  line('M470 124 H530', 'tidak', 482, 116),
  box(532, 94, 180, 60, 'Chat biasa', ['tanpa rujukan'], 'ext'),
  line('M360 164 V196', 'ya', 370, 184),
  box(210, 198, 300, 60, 'Ambil dokumen sesuai peran', [`Perawat ${forRole('perawat').length} dokumen, Dokter ${forRole('dokter').length} dokumen`]),
  line('M360 258 V286'),
  box(210, 288, 300, 60, 'Cocokkan kata pertanyaan', ['setiap dokumen diberi skor (BM25)']),
  line('M360 348 V374'),
  '<g class="dec"><path d="M360 376 L490 416 L360 456 L230 416 Z"/><text class="t" x="360" y="421">Ada skor ≥ 0,8?</text></g>',
  line('M490 416 H530', 'tidak', 500, 408),
  box(532, 378, 180, 76, 'Tanpa kutipan', ['hanya gaya jawab', '+ batas keselamatan']),
  line('M230 416 H190', 'ya', 218, 408, 'end'),
  box(8, 378, 180, 76, 'Ambil kutipan', ['maksimal 4', 'yang paling cocok']),
  line('M98 454 V524 H208'),
  line('M622 454 V524 H512'),
  box(210, 494, 300, 60, 'Kirim ke AI, tampilkan jawaban', ['jawaban muncul di Chat'], 'user'),
].join(''));

const shot = (file, caption, legend) => {
  const path = `Dokumentasi/sumber/rag/${file}`;
  if (!existsSync(path)) throw new Error(`Gambar tidak ada: ${path}`);
  return `<figure><img src="rag/${file}" alt="${esc(caption)}"/><figcaption><b>${esc(caption)}</b><ol>${legend.map((l) => `<li>${l}</li>`).join('')}</ol></figcaption></figure>`;
};

const html = `<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Dokumentasi RAG NAWALA</title><style>
@page { size:A4; margin:16mm 15mm; }
body { font:10.5pt/1.55 'Segoe UI',Arial,sans-serif; color:#2c221d; margin:0; }
h1 { font-size:22pt; margin:0 0 4px; } h2 { font-size:14pt; color:#8a3f2c; border-bottom:2px solid #ead9c4; padding-bottom:4px; margin:22px 0 10px; break-after:avoid; }
h3 { font-size:11.5pt; margin:14px 0 6px; break-after:avoid; } p { margin:6px 0; }
.page { break-before:page; } .page > h2:first-child { margin-top:0; }
table { width:100%; border-collapse:collapse; margin:8px 0; font-size:9.5pt; } th,td { border:1px solid #d9c7b4; padding:5px 7px; text-align:left; vertical-align:top; } th { background:#f4e9da; } tr { break-inside:avoid; }
figure { margin:10px 0 16px; break-inside:avoid; } figure img { display:block; width:auto; max-width:100%; max-height:98mm; margin:0 auto; border:1px solid #d9c7b4; border-radius:8px; }
figcaption { margin-top:6px; font-size:9.5pt; } figcaption ol { margin:3px 0; padding-left:20px; }
.note { background:#fbf3e6; border-left:4px solid #c98a3d; padding:8px 12px; margin:10px 0; break-inside:avoid; }
.doc { border:1px solid #d9c7b4; border-radius:8px; padding:8px 12px; margin:8px 0; break-inside:avoid; } .doc h3 { margin:0; } .doc small { color:#8a3f2c; } .doc p { white-space:pre-line; font-size:9.5pt; }
code { background:#f1ebe4; padding:1px 4px; border-radius:4px; font-size:9pt; } a { color:#8a3f2c; word-break:break-all; }
svg { display:block; width:100%; max-height:150mm; height:auto; break-inside:avoid; margin:6px 0; }
svg rect, svg .dec path { fill:#fff; stroke:#6b5a50; stroke-width:1.2; } svg .user rect { fill:#f6e0d6; } svg .data rect { fill:#e3ebe1; } svg .ext rect { fill:#eeeae6; stroke-dasharray:5 4; } svg .dec path { fill:#f9edd3; }
svg rect.zone { fill:#fbf8f4; stroke:#c9b49e; stroke-dasharray:7 5; }
.kecil svg { max-height:108mm; }
svg text { font-family:'Segoe UI',Arial,sans-serif; fill:#2c221d; } svg .t { font-size:13.5px; font-weight:700; text-anchor:middle; } svg .s { font-size:12px; text-anchor:middle; } svg .l { font-size:11.5px; fill:#6b5a50; } svg .z { font-size:12.5px; font-weight:700; fill:#8a3f2c; }
svg .a { fill:none; stroke:#6b5a50; stroke-width:1.4; }
</style></head><body>
<h1>Dokumentasi RAG NAWALA</h1>
<p>Sumber, isi, desain sistem, dan cara pakai. Keadaan per 27 November 2026.</p>

<h2>1. RAG</h2>
<p><b>RAG</b> (<i>Retrieval-Augmented Generation</i>) artinya: sebelum AI menjawab, aplikasi lebih dulu <b>mencari kutipan yang cocok</b> dari kumpulan rujukan, lalu <b>menyertakan kutipan itu</b> bersama pertanyaan. Ibaratnya ujian buku terbuka: AI diberi halaman yang relevan sebelum menjawab.</p>
<p>Di NAWALA pengguna cukup <b>memilih satu peran: Perawat atau Dokter</b>. Pengguna tidak bisa mengunggah, menambah, atau mengubah dokumen. Isi rujukan ditetapkan sementara oleh pengembang.</p>
<table><tr><th>Pilihan</th><th>Cara AI menjawab</th><th>Jumlah dokumen</th></tr>
${BUILTIN_PROFILES.map((p) => `<tr><td><b>${p.name}</b></td><td>${esc(p.persona.replace(/^Pengguna [^.]+\. /, ''))}</td><td>${forRole(p.id).length}</td></tr>`).join('')}</table>

<h2>2. Sumber RAG</h2>
<p><b>Sumbernya adalah ${SEED_DOCS.length} ringkasan panduan umum yang disimpan di dalam aplikasi.</b> Isinya tidak diambil dari internet saat dipakai, bukan data pasien, dan bukan unggahan pengguna.</p>
<h3>Rujukan pembanding untuk pemeriksaan</h3>
<p>Tautan ini ditemukan lewat pencarian pada 27 November 2026 untuk bahan pencocokan. Tautan ini bukan dasar penulisan teks dan belum dicocokkan kalimat demi kalimat.</p>
<table><tr><th>Topik</th><th>Rujukan</th></tr>${REFS.map(([t, n, u]) => `<tr><td>${t}</td><td><a href="${u}">${esc(n)}</a></td></tr>`).join('')}</table>
<p>Topik lain belum diberi rujukan resmi.</p>

<h2>3. Metode pencarian: BM25</h2>
<p><b>BM25</b> (singkatan dari <i>Best Matching 25</i>) adalah metode untuk <b>mengurutkan dokumen menurut kecocokan kata</b> dengan pertanyaan. Angka 25 menunjukkan urutan versi rumus yang dikembangkan para penelitinya. Metode ini lazim dipakai pada mesin pencari.</p>
<table><tr><th>Yang dinilai</th><th>Penjelasan</th><th>Contoh</th></tr>
<tr><td><b>Seberapa sering kata muncul</b></td><td>Dokumen yang lebih sering memuat kata pertanyaan mendapat nilai lebih tinggi. Pengulangan berikutnya menambah nilai makin sedikit.</td><td>Dokumen yang membahas "nyeri" berkali-kali.</td></tr>
<tr><td><b>Seberapa langka kata itu</b></td><td>Kata yang hanya ada di sedikit dokumen dianggap lebih penting.</td><td>"nyeri" lebih menentukan daripada "pasien".</td></tr>
<tr><td><b>Panjang dokumen</b></td><td>Dokumen panjang tidak otomatis menang hanya karena memuat lebih banyak kata.</td><td>Ringkasan pendek yang tepat tetap bisa teratas.</td></tr></table>
<p>BM25 dipilih karena berjalan langsung di perangkat, ringan, dan hasilnya mudah dijelaskan. Kekurangannya, sinonim bisa terlewat, misalnya "sakit" tidak dianggap sama dengan "nyeri".</p>
<p>Rujukan: <a href="https://doi.org/10.1561/1500000019">Robertson &amp; Zaragoza (2009), BM25 and Beyond</a>. Gagasan RAG: <a href="https://arxiv.org/abs/2005.11401">Lewis dkk. (2020)</a>.</p>

<h2>4. Arti singkatan</h2>
<table><tr><th>Singkatan</th><th>Kepanjangan</th><th>Arti ringkas</th></tr>
<tr><td><b>RAG</b></td><td>Retrieval-Augmented Generation</td><td>AI mencari rujukan dulu, baru menjawab.</td></tr>
<tr><td><b>BM25</b></td><td>Best Matching 25</td><td>Metode mengurutkan dokumen menurut kecocokan kata.</td></tr>
<tr><td><b>PQRST</b></td><td>Provokes, Quality, Region, Severity, Time</td><td>Panduan menanyakan nyeri: pemicu, rasa, lokasi, tingkat, dan waktu.</td></tr>
<tr><td><b>SOAP</b></td><td>Subjektif, Objektif, Asesmen, Perencanaan</td><td>Format catatan: keluhan pasien, hasil pengamatan, masalah keperawatan, dan rencana.</td></tr>
<tr><td><b>SBAR</b></td><td>Situation, Background, Assessment, Recommendation</td><td>Urutan melapor ke dokter: keadaan, latar belakang, temuan, dan permintaan.</td></tr>
<tr><td><b>SAMPLE</b></td><td>Sign/Symptom, Allergies, Medications, Past history, Last oral intake, Events</td><td>Pengingat anamnesis: gejala, alergi, obat, riwayat, makan atau minum terakhir, dan kejadian.</td></tr>
<tr><td><b>NRS</b></td><td>Numeric Rating Scale</td><td>Skala nyeri 0 sampai 10 menurut pasien.</td></tr>
<tr><td><b>TTV</b></td><td>Tanda-Tanda Vital</td><td>Tekanan darah, nadi, napas, dan suhu.</td></tr>
<tr><td><b>SpO2</b></td><td>Saturasi oksigen perifer</td><td>Kadar oksigen darah yang diukur di ujung jari.</td></tr>
<tr><td><b>GCS</b></td><td>Glasgow Coma Scale</td><td>Skala tingkat kesadaran.</td></tr>
<tr><td><b>WHO</b></td><td>World Health Organization</td><td>Organisasi Kesehatan Dunia.</td></tr></table>
<p><b>Teach-back</b> bukan singkatan. Artinya pasien diminta mengulang penjelasan dengan kata-katanya sendiri.</p>

<div class="page"><h2>5. Desain sistem</h2>
<h3>Gambar 1. Bagian-bagian sistem</h3>${design}
<p>Kotak 1 sampai 4 berjalan di perangkat pengguna. Setelah itu pertanyaan dan kutipan yang cocok dikirim ke layanan AI pilihan pengguna, lalu jawabannya tampil di Chat.</p></div>

<div class="page"><h2>6. Alur setiap kali pesan dikirim</h2>
<h3>Gambar 2. Alur kerja</h3><div class="kecil">${flow}</div>
<h3 style="break-before:page;margin-top:0">Memahami skor</h3>
<p><b>Skor adalah nilai kecocokan antara pertanyaan dan satu dokumen.</b> Makin banyak dan makin khas kata yang sama, makin tinggi skornya.</p>
<table><tr><th>Aturan</th><th>Artinya</th></tr>
<tr><td>Skor tinggi</td><td>Dokumen lebih cocok, sehingga berada di urutan atas.</td></tr>
<tr><td>Skor minimal 0,8</td><td>Di bawah angka ini dokumen dianggap kurang cocok dan tidak dipakai.</td></tr>
<tr><td>Paling banyak 4 dokumen</td><td>Hanya empat skor tertinggi yang dikirim ke AI.</td></tr>
<tr><td>Bukan nilai 0 sampai 100</td><td>Skor 4,40 bukan berarti 4,4 persen dan bukan ukuran kebenaran. Skor hanya dipakai untuk membandingkan dokumen pada pertanyaan yang sama.</td></tr></table>
<h3>Contoh nyata (peran Perawat)</h3>
<p>Pertanyaan: <b>"${QUESTION}"</b>. Kata umum seperti "bagaimana" dan "pada" diabaikan.</p>
<table><tr><th>Urutan</th><th>Dokumen terambil</th><th>Kata yang cocok</th><th>Skor</th></tr>${hits.map((h, i) => `<tr><td>${i + 1}</td><td>${esc(h.title)}</td><td>${esc(matched(h))}</td><td>${num(h.score)}</td></tr>`).join('')}</table>
<p>Dokumen nyeri berada paling atas karena skornya tertinggi. Pertanyaan di luar topik, misalnya "cuaca hari ini", tidak mengambil dokumen apa pun.</p>
<h3 style="break-before:page;margin-top:0">Cara skor dihitung</h3>
<p>Setiap kata pertanyaan yang ada di dokumen mendapat poin, lalu <b>semua poin dijumlahkan</b>.</p>
<div class="note"><b>Poin satu kata = nilai kelangkaan × nilai kemunculan</b></div>
<table><tr><th>Bagian</th><th>Dihitung dari</th></tr>
<tr><td><b>Nilai kelangkaan</b></td><td>Di berapa dokumen kata itu ada, dari ${N} dokumen Perawat. Makin sedikit, makin besar nilainya.</td></tr>
<tr><td><b>Nilai kemunculan</b></td><td>Berapa kali kata itu muncul di dokumen tersebut (termasuk judul), disesuaikan dengan panjang dokumen.</td></tr></table>
<h3>Hitungan dokumen "${esc(hits[0].title)}"</h3>
<p>Kata "bagaimana" dan "pada" dibuang.${cut ? ` Akhiran kata dipangkas, sehingga "${cut.word}" dibaca "${cut.stem}".` : ''} Angka dasarnya:</p>
<table><tr><th>Angka</th><th>Asalnya</th></tr>
<tr><td><b>${N}</b></td><td>Jumlah dokumen peran Perawat.</td></tr>
<tr><td><b>${top.tokens.length}</b></td><td>Jumlah kata di dokumen nyeri, setelah kata umum dibuang.</td></tr>
<tr><td><b>${dec(avgLen, 1)}</b></td><td>Rata-rata jumlah kata dari ${N} dokumen.</td></tr>
<tr><td><b>${dec(K1, 1)}</b> dan <b>${dec(B, 2)}</b></td><td>Pengaturan baku BM25 yang dipasang di aplikasi. Yang pertama membatasi pengaruh pengulangan kata, yang kedua mengatur pengaruh panjang dokumen.</td></tr></table>

<h3>Langkah 1. Nilai kelangkaan</h3>
<p>Rumusnya: ln(1 + (jumlah dokumen − dokumen berisi kata + 0,5) ÷ (dokumen berisi kata + 0,5)). "ln" adalah logaritma natural, tersedia di kalkulator. Angka 0,5 adalah bagian rumus baku.</p>
<table><tr><th>Kata</th><th>Ada di berapa dokumen</th><th>Hitungan</th><th>Nilai kelangkaan</th></tr>
${found.map((r) => `<tr><td>${r.word}</td><td>${r.n} dari ${N}</td><td>ln(1 + (${N} − ${r.n} + 0,5) ÷ (${r.n} + 0,5))</td><td><b>${num(r.rare)}</b></td></tr>`).join('')}</table>

<h3>Langkah 2. Penyesuaian panjang dokumen</h3>
<p>Dihitung sekali untuk satu dokumen:</p>
<div class="note">${dec(K1, 1)} × (1 − ${dec(B, 2)} + ${dec(B, 2)} × ${top.tokens.length} ÷ ${dec(avgLen, 1)}) = <b>${num(lenFactor)}</b></div>

<h3 style="break-before:page;margin-top:0">Langkah 3. Nilai kemunculan</h3>
<p>Rumusnya: (kemunculan × ${dec(K1 + 1, 1)}) ÷ (kemunculan + ${num(lenFactor)}). Angka ${dec(K1 + 1, 1)} berasal dari ${dec(K1, 1)} + 1.</p>
<table><tr><th>Kata</th><th>Muncul di dokumen nyeri</th><th>Hitungan</th><th>Nilai kemunculan</th></tr>
${found.map((r) => `<tr><td>${r.word}</td><td>${r.f} kali</td><td>(${r.f} × ${dec(K1 + 1, 1)}) ÷ (${r.f} + ${num(lenFactor)})</td><td><b>${num(r.freq)}</b></td></tr>`).join('')}</table>

<h3>Langkah 4. Kalikan lalu jumlahkan</h3>
<table><tr><th>Kata</th><th>Kelangkaan × kemunculan</th><th>Poin</th></tr>
${rows.map((r) => `<tr><td>${r.word}</td><td>${r.f ? `${num(r.rare)} × ${num(r.freq)}` : 'tidak ada di dokumen ini'}</td><td>${r.f ? num(r.point) : '0'}</td></tr>`).join('')}
<tr><td colspan="2"><b>Skor (jumlah semua poin)</b></td><td><b>${num(total)}</b></td></tr></table>
<p>Angka ditampilkan dengan pembulatan dua desimal, sehingga hasil hitung manual bisa berbeda 0,01. Aplikasi menghitung semuanya otomatis.</p>
<h3>Batas yang selalu ikut dikirim</h3>
<div class="note">${esc(RAG_GUARD)}</div>
<p>AI juga diminta mengakui bila rujukan tidak memuat jawaban. Jawabannya tetap harus diperiksa.</p></div>

<div class="page"><h2>7. Letak fitur dan cara pakai</h2>
<h3>Langkah 1. Buka menu</h3>
${shot('1-menu.png', 'Menu Pengaturan', ['Klik <b>More</b>.', 'Klik <b>Basis Pengetahuan (RAG)</b>.'])}
<h3>Langkah 2. Pilih peran</h3>
${shot('2-pilih.png', 'Halaman Basis Pengetahuan', ['Kartu <b>Perawat</b>. Tanda "Dipakai di Chat" berarti sedang aktif.', 'Kartu <b>Dokter</b>. Klik untuk memilihnya.', 'Daftar dokumen milik peran yang aktif.'])}
${shot('3-dokter.png', 'Setelah memilih Dokter', ['Tanda aktif pindah ke kartu Dokter.', `Daftar berubah menjadi ${forRole('dokter').length} dokumen.`])}
<h3>Langkah 3. Baca isi rujukan (bila perlu)</h3>
${shot('4-isi.png', 'Isi satu dokumen', ['Klik judul untuk membuka atau menutup isinya.'])}
<h3>Langkah 4. Bertanya di Chat</h3>
${shot('5-chat.png', 'Halaman Chat', ['Pilih <b>RAG · Perawat</b>, <b>RAG · Dokter</b>, atau <b>RAG mati</b>.', '<b>Lihat isi</b> membuka halaman Basis Pengetahuan.', 'Tulis pertanyaan.', 'Tekan tombol kirim.'])}
</div>

<div class="page"><h2>8. Isi lengkap rujukan</h2>
${SEED_DOCS.map((d, i) => `<div class="doc"><h3>${i + 1}. ${esc(d.title)}</h3><small>Dipakai peran: ${who[d.scope]}</small><p>${esc(d.text)}</p></div>`).join('')}</div>

</body></html>`;

const htmlPath = resolve('Dokumentasi/sumber/Dokumentasi-RAG-NAWALA.html');
const pdfPath = resolve('Dokumentasi/Dokumentasi RAG.pdf');
writeFileSync(htmlPath, html);
const chrome = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe']
  .find((p) => existsSync(p));
execFileSync(chrome, ['--headless=new', '--disable-gpu', '--no-pdf-header-footer', `--print-to-pdf=${pdfPath}`, pathToFileURL(htmlPath).href], { stdio: 'ignore' });
console.log('PDF:', pdfPath);
