// Susunan dokumen yang disalin, dicetak, dan diekspor. Kembaran Dart:
// app/lib/services/bpjs_document.dart + bpjs_format.dart. Keduanya diuji
// terhadap berkas yang sama (app/test/fixtures/dokumen_*); ubah bersama.
// Modul murni (tanpa DOM) supaya bisa diuji dengan Node.

export const BLANK = '________';
export const SOURCE_MARK = ' (dari percakapan)';
const NOT_EXTRACTED = 'Belum tersusun; periksa transkrip asli.';
const NURSE_ONLY = 'Diisi perawat.';

const CORE_ORDER = ['ringkasan', 'keluhan_utama', 'durasi_gejala', 'riwayat_kesehatan', 'hasil_anamnesis'];

const PK_LABELS = {
  pk_keluhan_utama: 'Keluhan utama',
  pk_riwayat_penyakit_sekarang: 'Riwayat penyakit sekarang',
  pk_riwayat_penyakit_dahulu: 'Riwayat penyakit dahulu',
  pk_riwayat_penyakit_keluarga: 'Riwayat penyakit keluarga dan lingkungan',
  pk_pola_nutrisi: 'Nutrisi / metabolisme',
  pk_pola_eliminasi: 'Eliminasi',
  pk_pola_aktivitas: 'Aktivitas',
  pk_pola_istirahat_tidur: 'Istirahat / tidur',
  pk_pola_kebersihan_diri: 'Kebersihan diri',
  pk_kebiasaan_merokok_alkohol: 'Kebiasaan merokok / alkohol',
  pk_terapi_obat_digunakan: 'Obat yang sudah digunakan (menurut pasien)',
  pk_data_subjektif: 'Data subjektif (pernyataan pasien)',
  pk_belum_tergali: 'Belum tergali dalam percakapan',
};

const isFormatKey = (k) => k.startsWith('pk_');
const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k);

export function humanize(key) {
  const t = key.replaceAll('_', ' ').trim();
  return t ? t[0].toUpperCase() + t.slice(1) : key;
}

export function coreKeys(structured) {
  const others = Object.keys(structured)
    .filter((k) => !isFormatKey(k) && !CORE_ORDER.includes(k) && k !== 'catatan')
    .sort();
  return [...CORE_ORDER.filter((k) => has(structured, k)), ...others, ...(has(structured, 'catatan') ? ['catatan'] : [])];
}

const two = (n) => String(n).padStart(2, '0');
export function formatDate(iso) {
  const d = new Date(iso);
  return `${two(d.getDate())}/${two(d.getMonth() + 1)}/${d.getFullYear()} ${two(d.getHours())}:${two(d.getMinutes())}`;
}

export const speakerLabel = (s) => (s === 'perawat' ? 'Perawat' : s === 'pasien' ? 'Pasien' : s ?? '-');

export function pengkajianSections(structured, pasienNama) {
  const v = (k) => String(structured[k] ?? '').trim() || NOT_EXTRACTED;
  const row = (k, label) => ({ label: label ?? PK_LABELS[k], value: v(k), fromConversation: true });
  const blanks = (names,keys=[]) => names.map((label,i) => {
    const value = keys[i] && structured[keys[i]];
    return { label, value:['string','number'].includes(typeof value) ? String(value) : '' };
  });
  const sec = (heading, rows, note, headers = [], tableRows = []) => ({ heading, rows, note, headers, tableRows });
  const table = (heading, headers, note = NURSE_ONLY) => sec(heading, [], note, headers, [headers.map(() => '')]);
  const planned = 'Ditetapkan perawat. Tidak disusun otomatis oleh AI.';
  return [
    sec('Data awal', blanks(['No. RM', 'Ruang', 'Tanggal masuk (MRS)', 'Tanggal pengkajian', 'Diagnosa medis'],['no_rm','ruangan','mrs','tanggal_pengkajian']),
      'Diisi perawat; diagnosa medis disalin dari catatan dokter.'),
    sec('1. Identitas', [
      { label: 'a. Biodata pasien - Nama', value: pasienNama || '' },
      ...blanks(['Jenis kelamin', 'Tanggal lahir', 'Umur', 'Agama', 'Suku/bangsa', 'Alamat',
        'b. Penanggung jawab - Nama', 'Jenis kelamin penanggung jawab', 'Umur penanggung jawab',
        'Agama penanggung jawab', 'Suku/bangsa penanggung jawab', 'Alamat penanggung jawab', 'Hubungan dengan pasien'],
        ['jenis_kelamin','tanggal_lahir','umur','agama','suku_bangsa','alamat','pj_nama','pj_jenis_kelamin','pj_umur','pj_agama','pj_suku_bangsa','pj_alamat','pj_hubungan']),
    ], `Tidak berasal dari percakapan; ${NURSE_ONLY}`),
    sec('2. Riwayat kesehatan', [
      row('pk_keluhan_utama', 'a. Keluhan utama'),
      row('pk_riwayat_penyakit_sekarang', 'b. Riwayat penyakit sekarang'),
      row('pk_riwayat_penyakit_dahulu', 'c. Riwayat penyakit dahulu'),
      row('pk_riwayat_penyakit_keluarga', 'd. Riwayat penyakit keluarga dan lingkungan'),
    ]),
    sec('3. Pola kebiasaan sehari-hari', [
      row('pk_pola_kebersihan_diri', 'Personal hygiene (kebersihan diri)'),
      row('pk_pola_aktivitas', 'Aktivitas / ketergantungan'),
      row('pk_pola_nutrisi', 'Pola nutrisi / metabolisme'),
      row('pk_pola_eliminasi', 'Eliminasi'),
      row('pk_pola_istirahat_tidur', 'Istirahat / tidur'),
      row('pk_kebiasaan_merokok_alkohol'),
    ], 'Format asli memisahkan "Sebelum MRS" dan "Saat MRS". Pemilahan itu dilakukan perawat.'),
    sec('4. Pemeriksaan fisik', blanks(['a. Keadaan umum', 'b. Tekanan darah', 'c. Frekuensi nadi',
      'd. Frekuensi napas', 'e. Suhu tubuh', 'f. Kesadaran dan GCS']),
      `Hasil pengamatan langsung perawat, bukan dari percakapan; ${NURSE_ONLY}`),
    sec('5. Pemeriksaan head to toe', blanks(['a. Kepala (rambut, wajah, hidung, telinga, gigi dan mulut)', 'b. Leher',
      'c. Dada (jantung, paru-paru)', 'd. Abdomen', 'e. Genetalia dan rektum', 'f. Ekstremitas']), NURSE_ONLY),
    sec('6. Terapi obat', [row('pk_terapi_obat_digunakan'), { label: 'Terapi dari ruangan / dokter', value: '' }],
      'Hanya obat yang disebut pasien sudah digunakan; terapi yang diresepkan diisi perawat.'),
    table('7. Pemeriksaan penunjang', ['No', 'Pemeriksaan', 'Hasil', 'Nilai rujukan', 'Satuan']),
    sec('Analisa data', [], `DS dari pernyataan pasien; DO, etiologi, dan masalah ${NURSE_ONLY}`,
      ['No', 'Data', 'Etiologi', 'Masalah'],
      [['1', `DS (dari percakapan):\n${v('pk_data_subjektif')}\nDO: ${BLANK}`, '', '']]),
    table('Diagnosa keperawatan', ['No', 'Tanggal', 'Diagnosa keperawatan'], planned),
    table('Perencanaan keperawatan',
      ['No', 'Diagnosis keperawatan', 'Tujuan dan kriteria hasil', 'Intervensi (tindakan)', 'Rasional'], planned),
    table('Tindakan keperawatan (implementasi)', ['No', 'No. Dx', 'Tgl/jam', 'Implementasi', 'Respon', 'Nama dan paraf']),
    table('Evaluasi keperawatan (SOAP)', ['No', 'No. Dx', 'Tgl/jam', 'Evaluasi (S, O, A, P)', 'Nama dan paraf']),
    sec('Kelengkapan wawancara', [row('pk_belum_tergali')], 'Daftar topik yang belum ditanyakan; bukan penilaian klinis.'),
  ];
}

export function comparisonLines(c) {
  if (!c || Object.keys(c).length === 0) return [];
  const sec = (ms) => (ms == null ? '-' : `${(ms / 1000).toFixed(1)} dtk`);
  const by = c.llm_provider ? ` (${c.llm_provider})` : '';
  if (c.sumber === 'anamnesis_terpandu') {
    return [
      `Pertanyaan dijawab: ${c.pertanyaan_dijawab} dari ${c.pertanyaan_total}`,
      `Jawaban lewat suara: ${c.jawaban_suara}; diketik: ${c.jawaban_diketik}; dikoreksi perawat: ${c.jawaban_dikoreksi}`,
      `Ringkasan AI${by}: ${c.llm_berhasil === true ? 'berhasil' : 'tidak berhasil, memakai jawaban mentah'}`,
    ];
  }
  const lv = c.level_suara;
  return [
    ...(lv && typeof lv === 'object' ? [
      `Level suara (mikrofon HP): Leq ${lv.dbfs_leq} dBFS, P10 ${lv.dbfs_p10}, P90 ${lv.dbfs_p90}, `
      + `puncak ${lv.dbfs_puncak}; perkiraan ${lv.db_spl_estimasi} dB SPL (offset bawaan ${lv.offset_kalibrasi_db})`
      + `${c.noise_cancel_perangkat === true ? '; noise canceling perangkat aktif' : ''}`,
    ] : []),
    `Durasi audio: ${sec(c.durasi_audio_ms)}`,
    `STT: ${c.stt_kata} kata, ${c.stt_segmen} segmen, diproses ${sec(c.stt_waktu_ms)}`,
    `Ringkasan AI${by}: ${c.llm_kata} kata, diproses ${sec(c.llm_waktu_ms)}`,
    `Rasio ringkasan/STT: ${c.rasio_ringkas}`,
    `Pembicara terdeteksi AssemblyAI: ${c.pembicara_terdeteksi}${c.relabel_llm === true ? ' (dikoreksi LLM)' : ''}`,
  ];
}

/** transcript: [{speaker, text}]. `tanggal` sudah diformat (formatDate). */
export function buildBlocks({
  dokterNama, dokterInstansi, pasienNama, tanggal, structured = {}, transcript = [],
  processLines = [], anamnesis = false, edited = false,
}) {
  const hasFormat = Object.keys(structured).some(isFormatKey);
  const out = [];
  const add = (kind, text = '', extra = {}) => out.push({ kind, text, ...extra });
  add('title', anamnesis ? 'BOT VOICE TRANSKRIP (DRAF)' : 'DOKUMENTASI PERCAKAPAN PERAWAT-PASIEN');
  add('meta', `${dokterNama}${dokterInstansi ? ` (${dokterInstansi})` : ''}`, { label: 'Untuk' });
  add('meta', pasienNama, { label: 'Pasien' });
  add('meta', tanggal, { label: 'Tanggal' });
  add('meta', edited ? 'sudah disunting perawat' : 'draf otomatis, belum disunting perawat', { label: 'Status isi' });
  add('part', 'BAGIAN A. RINGKASAN DOKUMENTASI');
  add('note', 'Disusun otomatis dari percakapan; diperiksa dan dapat disunting perawat.');
  const keys = coreKeys(structured);
  if (keys.length === 0) add('text', 'Belum ada draf dokumentasi.');
  keys.forEach((k) => add('field', String(structured[k]), { label: humanize(k) }));
  if (hasFormat) {
    add('part', 'BAGIAN B. FORMAT ASUHAN KEPERAWATAN');
    add('note', 'Isian bertanda "(dari percakapan)" berasal dari ucapan di rekaman. '
      + 'Garis kosong diisi perawat; AI tidak mengisinya.');
    pengkajianSections(structured, pasienNama).forEach((s) => {
      add('section', s.heading);
      if (s.note) add('note', s.note);
      s.rows.forEach((r) => add('field', r.value.trim() ? r.value : BLANK,
        { label: r.label, fromConversation: !!r.fromConversation }));
      if (s.headers.length) add('table', '', { headers: s.headers, rows: s.tableRows });
    });
  }
  if (transcript.length) {
    const letter = hasFormat ? 'BAGIAN C' : 'BAGIAN B';
    add('part', anamnesis ? `${letter}. TANYA-JAWAB ASLI` : `${letter}. TRANSKRIP ASLI (HASIL STT PER PEMBICARA)`);
    add('note', 'Tidak diringkas dan tidak diperbaiki AI; menjadi acuan bila berbeda dengan bagian di atas.');
    transcript.forEach((t) => add('text', `${speakerLabel(t.speaker)}: ${t.text}`));
  }
  if (processLines.length) {
    add('part', 'LAMPIRAN. DATA PROSES');
    processLines.forEach((l) => add('text', l));
  }
  add('note', 'Catatan: draf ini dibuat otomatis dan perlu diverifikasi oleh dokter sebelum digunakan sebagai dasar tindakan medis.');
  return out;
}

export function toPlainText(blocks) {
  const out = [];
  for (const b of blocks) {
    if (b.kind === 'title' || b.kind === 'text') out.push(b.text);
    else if (b.kind === 'meta') out.push(`${b.label}: ${b.text}`);
    else if (b.kind === 'part') out.push('', `=== ${b.text} ===`);
    else if (b.kind === 'section') out.push('', b.text);
    else if (b.kind === 'note') out.push(`(${b.text})`);
    else if (b.kind === 'field') {
      const label = `${b.label}${b.fromConversation ? SOURCE_MARK : ''}`;
      if (b.text.includes('\n')) out.push(`${label}:`, b.text);
      else out.push(`${label}: ${b.text}`);
    } else if (b.kind === 'table') {
      out.push(`Kolom: ${b.headers.join(' | ')}`);
      b.rows.forEach((row, i) => {
        out.push(`Baris ${i + 1}`);
        b.headers.forEach((head, c) => out.push(`  ${head}: ${row[c] || BLANK}`));
      });
    }
  }
  return `${out.join('\n')}\n`;
}

/**
 * Buang baris transkrip yang tersimpan ganda (simpan berbarengan pada versi
 * lama). `alur` = alur_percakapan dokumen terbaru, ditulis dari satu daftar
 * sehingga jumlah tiap ucapan di sana adalah jumlah yang benar. Ucapan yang
 * memang diulang tetap utuh; tanpa pembanding tidak ada yang dibuang.
 * Database tidak diubah.
 */
export function dedupeTranscript(rows, alur) {
  const key = (offset, text) => `${Number(offset) || 0}|${text}`;
  const expected = new Map();
  (Array.isArray(alur) ? alur : []).forEach((a) => {
    if (!a) return;
    const k = key(a.offset, a.text);
    expected.set(k, (expected.get(k) || 0) + 1);
  });
  // Baris terbaru didahulukan supaya peran hasil penukaran terakhir yang dipakai.
  const newestFirst = [...rows].sort((a, b) => String(b.created_at ?? '').localeCompare(String(a.created_at ?? '')));
  const taken = new Map();
  const keep = new Set();
  for (const r of newestFirst) {
    const k = key(r.timestamp_offset_ms, r.text_segment);
    const n = taken.get(k) || 0;
    if (!expected.has(k) || n < expected.get(k)) keep.add(r);
    taken.set(k, n + 1);
  }
  const clean = rows.filter((r) => keep.has(r));
  // Daftar lintas sesi dapat terpotong. Lengkapi hanya dari arsip sesi ini,
  // jika semua baris yang dibaca cocok dengan arsip. Utamakan koreksi pembicara.
  if (Array.isArray(alur) && alur.length > clean.length &&
      alur.every(a=>typeof a?.text === 'string' && a.text.trim() && typeof a.speaker === 'string')) {
    const buckets = new Map();
    for (const row of clean) {
      const k = key(row.timestamp_offset_ms,row.text_segment);
      if (!buckets.has(k)) buckets.set(k,[]);
      buckets.get(k).push(row);
    }
    if ([...buckets].every(([k,items])=>expected.has(k) && items.length <= expected.get(k))) {
      const restored = alur.map(a=>buckets.get(key(a.offset,a.text))?.shift() ??
        {speaker:a.speaker, text_segment:a.text, timestamp_offset_ms:Number(a.offset)||0});
      return { rows:restored, removed:rows.length-clean.length, recovered:restored.length-clean.length };
    }
  }
  return { rows: clean, removed: rows.length - clean.length };
}
