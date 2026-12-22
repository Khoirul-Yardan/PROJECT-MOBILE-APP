// Isian tambahan hanya untuk pratinjau web. Kutipan dipertahankan utuh
// beserta urutan barisnya, tanpa mengubah sumber atau hasil evaluasi.
const topics = {
  pk_keluhan_utama: /keluhan(?: utama| saya|nya)?|yang paling mengganggu|apa yang (?:dirasakan|dirasa)|sakit apa|kenapa (?:datang|ke sini)/i,
  pk_riwayat_penyakit_sekarang: /\b(?:sejak|mulai terasa|sudah berapa lama|kapan mulai|makin parah|bertambah berat|mereda|gejala lain|skala nyeri|menjalar|hilang timbul|(?:\d+|satu|dua|tiga|empat|lima|enam|tujuh|delapan|sembilan|sepuluh|beberapa|seminggu|sebulan|sehari)\s*(?:jam|hari|minggu|bulan)|seminggu|sebulan|sehari)\b/i,
  pk_riwayat_penyakit_dahulu: /pernah (?:sakit|dirawat|operasi|dioperasi|rawat inap)|riwayat penyakit(?! keluarga)|penyakit (?:sebelumnya|dahulu|lama)|dulu pernah|alergi|penyakit penyerta/i,
  pk_riwayat_penyakit_keluarga: /\b(?:ayah|ibu saya|saudara saya|keluarga|orang tua saya|paparan|asap rokok|lingkungan kerja)\b/i,
  pk_pola_nutrisi: /\b(?:makan|minum air|nafsu makan|berat badan|porsi|selera makan|asupan|nutrisi|minum berapa gelas)\b/i,
  pk_pola_eliminasi: /\b(?:bab|bak|buang air|kencing|sembelit|diare|berkemih|pipis|mencret|susah buang|eliminasi)\b/i,
  pk_pola_aktivitas: /\b(?:berjalan|jalan kaki|beraktivitas|bekerja|olahraga|aktivitas|aktifitas|naik tangga|kegiatan sehari|berkegiatan)\b/i,
  pk_pola_istirahat_tidur: /tidur|terbangun|istirahat|begadang|insomnia/i,
  pk_pola_kebersihan_diri: /\b(?:mandi|sikat gigi|gosok gigi|keramas|kebersihan diri|menggosok gigi|membersihkan diri)\b/i,
  pk_kebiasaan_merokok_alkohol: /\b(?:merokok|perokok|alkohol|minuman keras|batang rokok|vape|kebiasaan rokok)\b/i,
  pk_terapi_obat_digunakan: /(?:minum|pakai|makan|mengonsumsi|konsumsi|diberi|memakai|membeli|menggunakan) (?:\w+ )?obat|obat (?:apa|yang|dari|rutin|batuk|warung)|sudah (?:minum|mencoba) (?:ramuan|jamu)|diobati/i,
};
const available = v => typeof v === 'string' && !!v.trim() && !/^(?:[-–—.]+$|null$|n\/a$|tidak disebut|tidak tersedia|tidak ada data|belum (?:tersusun|tergali|ditanyakan|ada jawaban|ada data)|jawaban belum jelas)/i.test(v.trim());
const uncertain = /^(?:tidak tahu|kurang tahu|tidak ingat|lupa|kurang jelas|nggak tahu|belum tahu)[.! ]*$/i;
const quote = rows => rows.map(t=>'[Baris '+t.n+'] '+t.text).join('\n');
function matches(text) {
  const found = Object.keys(topics).filter(k=>topics[k].test(text));
  // "Makan obat" bukan bukti pola nutrisi. Pertanyaan keluarga bukan riwayat pribadi.
  return found.filter(k=>{
    if (k==='pk_pola_nutrisi') return topics[k].test(text.replace(/makan obat/gi,''));
    if (k==='pk_riwayat_penyakit_dahulu') return !/\b(?:keluarga|ayah|ibu saya)\b/i.test(text);
    return true;
  });
}

// Catatan lama kadang hanya memiliki ringkasan berlabel tanpa kunci pk_*.
function labeledHistory(source) {
  const fields = {};
  const paragraphs = [source.ringkasan,source.hasil_anamnesis,source.riwayat_kesehatan];
  for (const text of paragraphs.filter(available)) {
    for (const line of text.split('\n')) {
      const match = line.match(/^\s*(?:[-*•]|\d+[.)])?\s*([^:]{2,60}):\s*(.+)$/);
      if (!match || !available(match[2])) continue;
      const label = match[1].trim().toLowerCase().replace(/[\s/]+/g,'_');
      const key = Object.keys(topics).find(k=>k.slice(3)===label || aliases[k]?.includes(label));
      if (key && !fields[key]) fields[key] = '[Catatan sesi] '+match[2].trim();
    }
  }
  return fields;
}
const aliases = {
  pk_riwayat_penyakit_dahulu:['riwayat_penyakit_lalu','riwayat_dahulu'],
  pk_riwayat_penyakit_keluarga:['riwayat_keluarga'],
  pk_pola_istirahat_tidur:['pola_tidur','istirahat_tidur'],
  pk_pola_kebersihan_diri:['personal_hygiene','kebersihan_diri'],
  pk_terapi_obat_digunakan:['obat_yang_digunakan','riwayat_pengobatan'],
};

export function enrichDraft(source, lines, {edited=false}={}) {
  const data = {...source};
  const legacy = labeledHistory(source);
  const answers = [];
  const candidates = {};
  const unclear = new Set();
  for (const [i,line] of lines.entries()) {
    if (line.speaker !== 'pasien' || !line.text?.trim()) continue;
    const text = line.text.trim();
    const answer = { n:i+1, text };
    answers.push(answer);
    if (text.endsWith('?')) continue;
    const prev = lines[i-1];
    const question = prev?.speaker === 'perawat' ? prev.text?.trim() : '';
    const asked = question ? matches(question) : [];
    const own = matches(text);
    // Hindari menempelkan jawaban "iya" pada beberapa pertanyaan sekaligus.
    const single = asked.length === 1 && (question.match(/\?/g)||[]).length <= 1
      && /\?|(?:^|\s)(?:apa|berapa|bagaimana|sejak|apakah|pernah|ada|kapan|sudah|gimana|keluhannya|riwayat)\b/i.test(question);
    if (single) {
      const key = asked[0];
      const pair = {n:i+'-'+(i+1),text:'Perawat: '+question+' / Pasien: '+text};
      (candidates[key] ??= []).push(pair);
      if (uncertain.test(text)) unclear.add(key);
    }
    for (const key of own) {
      if (single && key === asked[0]) continue;
      if (key === 'pk_riwayat_penyakit_sekarang' && !own.includes('pk_keluhan_utama')
          && (own.length > 1 || (single && asked[0] !== 'pk_keluhan_utama'))) continue;
      (candidates[key] ??= []).push(answer);
    }
  }
  const added = [];
  const missing = [];
  for (const key of Object.keys(topics)) {
    if (!available(data[key]) && !(edited && Object.hasOwn(data,key))) {
      let value = [key.slice(3), ...(aliases[key] || [])].map(k=>source[k]).find(available);
      if (!value && candidates[key]) value = quote(candidates[key]);
      if (!value) value = legacy[key];
      if (!value && key === 'pk_riwayat_penyakit_sekarang' && available(source.durasi_gejala)) {
        value = 'Durasi gejala menurut dokumentasi: '+source.durasi_gejala;
      }
      if (value) {
        data[key] = value;
        added.push(key);
      }
    }
    if (!available(data[key]) || unclear.has(key) || uncertain.test(data[key])) missing.push(key.slice(3).replaceAll('_',' '));
  }
  if (!available(data.pk_data_subjektif) && !(edited && Object.hasOwn(data,'pk_data_subjektif'))) {
    const ds = available(source.data_subjektif) ? source.data_subjektif : quote(answers);
    if (ds) data.pk_data_subjektif = ds;
  }
  if (!(edited && Object.hasOwn(data,'pk_belum_tergali')) && !available(data.pk_belum_tergali) && (added.length || answers.length || Object.keys(data).some(k=>k.startsWith('pk_')))) {
    data.pk_belum_tergali = missing.length ? 'Periksa kembali: '+missing.join(', ') : 'Semua topik memiliki isian awal. Periksa dengan transkrip.';
  }
  return { data, missing, added, total:Object.keys(topics).length };
}

// Urutan pertanyaan dapat berubah. Kenali teks TTS, jangan menebak dari posisi.
export const guidedFields = [
  ['keluhan_utama','Keluhan utama',/keluhan utama/i],
  ['durasi_gejala','Durasi gejala',/sejak kapan|durasi gejala/i],
  ['lokasi_dan_berat','Lokasi dan skala menurut pasien',/bagian tubuh mana|seberapa berat|lokasi dan skala/i],
  ['riwayat_penyakit','Riwayat penyakit',/riwayat penyakit sebelumnya|riwayat penyakit dahulu/i],
  ['alergi','Alergi',/alergi/i],
  ['obat_rutin','Obat rutin',/obat.*rutin|rutin.*obat/i],
  ['keluhan_lain','Keluhan lain',/keluhan lain/i],
];

export function reviewGaps(data) {
  return Object.keys(topics).filter(key=>{
    const text = data[key] || '';
    return !available(text) || uncertain.test(text) || /(?:^|\n|Pasien: |Alergi: |Riwayat penyakit: )(?:tidak tahu|kurang tahu|tidak ingat|lupa|belum tahu)[.!\s]*(?:\n|$)/i.test(text);
  });
}

export function guidedDraft(source, lines, audit, edited = false) {
  const accepted = new Map();
  function capture(question, answer) {
    const field = guidedFields.find(([, , re])=>re.test(question || ''));
    if (field) accepted.set(field[0],typeof answer === 'string' ? answer.trim() : '');
  }
  lines.forEach((t,i)=>{
    if (t.speaker==='pasien' && lines[i-1]?.speaker==='perawat') capture(lines[i-1].text,t.text);
  });
  if (Array.isArray(audit)) for (const a of audit) {
    if (a?.pertanyaan) capture(a.pertanyaan,a.via==='dilewati' ? '' : a.final);
  }
  const data = {...source};
  for (const [key] of guidedFields) {
    if (!accepted.has(key)) continue;
    if (accepted.get(key)) data[key] = accepted.get(key);
    else delete data[key];
  }
  const join = keys => guidedFields.filter(([key])=>keys.includes(key) && available(data[key]))
    .map(([key,label])=>label+': '+data[key]).join('\n');
  const sections = {
    pk_keluhan_utama:['keluhan_utama'],
    pk_riwayat_penyakit_sekarang:['durasi_gejala','lokasi_dan_berat','keluhan_lain'],
    pk_riwayat_penyakit_dahulu:['riwayat_penyakit','alergi'],
    pk_terapi_obat_digunakan:['obat_rutin'],
    pk_data_subjektif:guidedFields.map(([k])=>k),
  };
  for (const [key,keys] of Object.entries(sections)) {
    if (!available(data[key]) && !(edited && Object.hasOwn(data,key)) && join(keys)) data[key] = join(keys);
  }
  // Jangan mengartikan contoh penyakit dalam pertanyaan TTS sebagai gejala.
  const answers = guidedFields.map(([key])=>data[key]).filter(available).map(text=>({speaker:'pasien',text}));
  const draft = enrichDraft(data,[],{edited});
  const extra = enrichDraft({},answers);
  for (const key of extra.added) {
    if (key in sections || available(data[key]) || (edited && Object.hasOwn(data,key))) continue;
    draft.data[key] = extra.data[key].replace(/\[Baris \d+\]/g,'[Jawaban akhir]');
    draft.added.push(key);
  }
  const gaps = guidedFields.filter(([key])=>!available(data[key]) || uncertain.test(data[key])).map(([,label])=>label);
  draft.guided = { total:guidedFields.length, missing:gaps };
  draft.missing = reviewGaps(draft.data).map(k=>k.slice(3).replaceAll('_',' '));
  const pending = [...new Set([...gaps,...draft.missing])];
  if (!available(source.pk_belum_tergali)) draft.data.pk_belum_tergali = pending.length
    ? 'Perlu dikonfirmasi: '+pending.join(', ') : 'Cocokkan jawaban dengan catatan asli.';
  return draft;
}
