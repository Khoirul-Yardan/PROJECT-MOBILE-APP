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

export const extendedQuestions = [
  ['pk_riwayat_penyakit_keluarga','Riwayat keluarga dan lingkungan',/riwayat penyakit keluarga/i],
  ['pk_pola_nutrisi','Nutrisi',/pola makan dan minum/i],
  ['pk_pola_eliminasi','Eliminasi',/buang air kecil dan besar/i],
  ['pk_pola_aktivitas','Aktivitas',/aktivitas sehari/i],
  ['pk_pola_istirahat_tidur','Tidur',/pola tidur/i],
  ['pk_pola_kebersihan_diri','Kebersihan diri',/menjaga kebersihan diri/i],
  ['pk_kebiasaan_merokok_alkohol','Merokok dan alkohol',/kebiasaan merokok/i],
];

export function reviewGaps(data) {
  return Object.keys(topics).filter(key=>{
    const text = data[key] || '';
    return !available(text) || uncertain.test(text) || /(?:^|\n|Pasien: |Alergi: |Riwayat penyakit: )(?:tidak tahu|kurang tahu|tidak ingat|lupa|belum tahu)[.!\s]*(?:\n|$)/i.test(text);
  });
}

export function guidedDraft(source, lines, audit, edited = false) {
  const accepted = new Map();
  const all = [...guidedFields,...extendedQuestions];
  function capture(question, answer, id) {
    const field = all.find(([key])=>key===id) || all.find(([, , re])=>re.test(question || ''));
    if (field) accepted.set(field[0],typeof answer === 'string' ? answer.trim() : '');
  }
  lines.forEach((t,i)=>{
    if (t.speaker==='pasien' && lines[i-1]?.speaker==='perawat') capture(lines[i-1].text,t.text);
  });
  if (Array.isArray(audit)) for (const a of audit) {
    if (a?.pertanyaan || a?.field) capture(a.pertanyaan,a.via==='dilewati' ? '' : a.final,a.field);
  }
  const data = {...source};
  for (const [key] of all) {
    if (edited && Object.hasOwn(source,key)) continue;
    if (!accepted.has(key)) continue;
    if (accepted.get(key)) data[key] = accepted.get(key);
    else delete data[key];
  }
  const questions = [...guidedFields,...extendedQuestions.filter(([key])=>accepted.has(key))];
  const join = keys => questions.filter(([key])=>keys.includes(key) && available(data[key]))
    .map(([key,label])=>label+': '+data[key]).join('\n');
  const sections = {
    pk_keluhan_utama:['keluhan_utama'],
    pk_riwayat_penyakit_sekarang:['durasi_gejala','lokasi_dan_berat','keluhan_lain'],
    pk_riwayat_penyakit_dahulu:['riwayat_penyakit','alergi'],
    pk_terapi_obat_digunakan:['obat_rutin'],
    pk_data_subjektif:questions.map(([k])=>k),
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
  const gaps = questions.filter(([key])=>!available(data[key]) || uncertain.test(data[key])).map(([,label])=>label);
  draft.guided = { total:questions.length, missing:gaps };
  draft.missing = reviewGaps(draft.data).map(k=>k.slice(3).replaceAll('_',' '));
  const pending = [...new Set([...gaps,...draft.missing])];
  if (!available(source.pk_belum_tergali)) draft.data.pk_belum_tergali = pending.length
    ? 'Perlu dikonfirmasi: '+pending.join(', ') : 'Cocokkan jawaban dengan catatan asli.';
  if (!edited) {
    if (!available(draft.data.riwayat_kesehatan)) draft.data.riwayat_kesehatan = join(['riwayat_penyakit','alergi','obat_rutin','pk_riwayat_penyakit_keluarga']);
    if (!available(draft.data.hasil_anamnesis)) draft.data.hasil_anamnesis = join(['keluhan_utama','durasi_gejala','lokasi_dan_berat','keluhan_lain']);
  }
  return draft;
}

export const interviewKeys = [...Object.keys(topics),'pk_data_subjektif'];
export const editableKeys = new Set([...interviewKeys,'pk_belum_tergali','ringkasan',
  'riwayat_kesehatan','hasil_anamnesis',...guidedFields.map(([key])=>key)]);

export function looksLikeDialogue(value, lines = []) {
  const text = String(value || '').trim();
  if (!text) return false;
  const normalize = s=>s.toLowerCase().replace(/(?:pasien|perawat)\s*:/g,'').replace(/\s+/g,' ').trim();
  const raw = normalize(lines.map(l=>l.text).join(' '));
  const summary = normalize(text);
  if (raw.length > 70 && (summary.includes(raw) || (summary.length > raw.length*.8 && raw.includes(summary)))) return true;
  return (text.match(/(?:perawat|pasien)\s*:/gi)||[]).length >= 2 ||
    (text.match(/\?/g)||[]).length >= 2 ||
    (/\b(?:selamat (?:pagi|siang|sore|malam)|silakan duduk)\b/i.test(text) && text.includes('?'));
}

// Cadangan lokal untuk arsip dengan salinan dialog di kolom ringkasan.
// Angka dan negasi diambil utuh, tanpa menerka koreksi istilah dari STT.
export function prefillInterview(data,lines) {
  const duration = [];
  const complaint = [];
  for (const [i,line] of lines.entries()) {
    if (line.speaker!=='pasien' || !line.text || line.text.includes('?')) continue;
    const prev = lines[i-1];
    const question = prev?.speaker==='perawat' ? prev.text || '' : '';
    if (/(?:sejak kapan|berapa lama)/i.test(question) && !/obat|terapi|rokok/i.test(question) &&
        /^(?:sudah |sejak )?(?:\d+|satu|dua|tiga|empat|lima|enam|tujuh|delapan|sembilan|sepuluh) (?:hari|jam|minggu|bulan)[.!]?$/i.test(line.text.trim())) duration.push(line.text.trim());
    const symptom = line.text.match(/\b(?:saya|aku) (?:merasa |mengalami )?(?:batuk|nyeri|sakit|pusing|mual|demam|sesak|muntah|diare|gatal|lemas)\b[^.!?]*(?:[.!]|$)/i);
    if (symptom && line.text.length<=180 && !/\b(?:bukan|kalau|dulu|andai)\b/i.test(line.text.slice(0,symptom.index))) complaint.push(line.text.trim());
  }
  if (!available(data.durasi_gejala) && duration.length===1) data.durasi_gejala=duration[0];
  if (!available(data.keluhan_utama) && !available(data.pk_keluhan_utama) && complaint.length===1) {
    data.pk_keluhan_utama=complaint[0];
    data.keluhan_utama=complaint[0];
  }
  for (const [field,key] of [['keluhan_utama','pk_keluhan_utama'],['riwayat_kesehatan','pk_riwayat_penyakit_dahulu'],['hasil_anamnesis','pk_riwayat_penyakit_sekarang']]) {
    if (!available(data[field]) && available(data[key]) && !looksLikeDialogue(data[key])) data[field] = data[key];
  }
}

export function prepareSummary(data, lines) {
  const original = data.ringkasan;
  if (available(original) && !looksLikeDialogue(original, lines)) return false;
  const points = [];
  const add = (label,value) => {
    if (!available(value) || value.length>220 || looksLikeDialogue(value) || /Perawat:|\?/.test(value)) return;
    const text = value.trim();
    if (!points.some(p=>p.endsWith(text))) points.push(label+' · '+text);
  };
  add('Keluhan',data.keluhan_utama || data.pk_keluhan_utama);
  add('Durasi',data.durasi_gejala);
  add('Perkembangan',data.pk_riwayat_penyakit_sekarang);
  add('Obat menurut pasien',data.obat_rutin || data.pk_terapi_obat_digunakan);
  if (!points.length) {
    for (const [i,t] of lines.entries()) {
      if (t.speaker!=='pasien' || !t.text || t.text.includes('?') || t.text.trim().length<12 ||
          /^(selamat |terima kasih|baik[,. ]|iya[,. ]|halo)/i.test(t.text.trim())) continue;
      add('Pasien [baris '+(i+1)+']',t.text);
      if (points.length===3) break;
    }
  }
  data.ringkasan = points.length ? points.join('\n') : 'Ringkasan belum dapat dipisahkan dari dialog. Periksa sumber atau susun ulang dengan AI.';
  return true;
}

// Input diurutkan dari versi terbaru. Jangan mengubah baris asli atau menimpa kolom yang sengaja dikosongkan.
export function sessionDocuments(rows) {
  const docs = new Map();
  for (const row of rows) {
    const latest = docs.get(row.session_id);
    if (!latest) {
      docs.set(row.session_id,{...row,originalFields:row.dokumentasi_terstruktur,dokumentasi_terstruktur:{...row.dokumentasi_terstruktur}});
      continue;
    }
    // Flutter menyimpan versi baru. Pertahankan koreksi, jangan salin saran AI usang.
    const old = row.dokumentasi_terstruktur?.pk_tinjauan_web;
    if (old && !latest.dokumentasi_terstruktur?.pk_tinjauan_web) {
      const previous = structuredClone(old);
      delete previous.proposed;
      delete previous.assistant;
      delete previous.rag;
      for (const key of Object.keys(previous.corrections || {})) {
        if (latest.perbandingan?.disunting_perawat && Object.hasOwn(latest.dokumentasi_terstruktur || {},key)
            && latest.dokumentasi_terstruktur[key] !== row.dokumentasi_terstruktur[key]) delete previous.corrections[key];
      }
      latest.dokumentasi_terstruktur = {...latest.dokumentasi_terstruktur,pk_tinjauan_web:previous};
    }
    // Koreksi pembicara dapat membalik arti jawaban. Hindari penggabungan transkrip berbeda.
    if (latest.alur_percakapan?.length && row.alur_percakapan?.length &&
        JSON.stringify(latest.alur_percakapan)!==JSON.stringify(row.alur_percakapan)) continue;
    for (const [key,value] of Object.entries(row.dokumentasi_terstruktur || {})) {
      if (editableKeys.has(key) && !Object.hasOwn(latest.dokumentasi_terstruktur,key) && available(value)) {
        latest.dokumentasi_terstruktur[key] = value;
      }
    }
    if (!latest.alur_percakapan?.length && row.alur_percakapan?.length) latest.alur_percakapan = row.alur_percakapan;
    if (!latest.perbandingan?.audit_jawaban && row.perbandingan?.audit_jawaban) {
      latest.perbandingan = {...latest.perbandingan,sumber:row.perbandingan.sumber,audit_jawaban:row.perbandingan.audit_jawaban};
    }
  }
  return docs;
}
