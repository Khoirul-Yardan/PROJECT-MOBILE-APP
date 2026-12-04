// Transkripsi AssemblyAI dengan beberapa kunci bertingkat (K-043). Kunci dipakai
// sesuai urutan ditambahkan; yang habis/ditolak diistirahatkan satu jam.
// Upload milik satu akun tidak bisa dipakai akun lain, jadi audio ditahan di
// memori sebentar supaya bisa diunggah ulang saat pindah kunci.
const BASE = (process.env.ASSEMBLYAI_BASE || 'https://api.assemblyai.com/v2').replace(/\/+$/, '');
const COOLDOWN_MS = 60 * 60 * 1000;
const AUDIO_TTL_MS = 5 * 60 * 1000;
const AUDIO_MAX_BYTES = 120 * 1024 * 1024;
const TIMEOUT_MS = 100000;

const resting = new Map(); // kunci -> waktu boleh dicoba lagi
const uploads = new Map(); // upload_url -> {key, bytes, timer}
const owners = new Map(); // transcript id -> kunci pembuatnya

const exhausted = (status, text) =>
  [401, 402, 403, 429].includes(status) || (status === 400 && /balance|credit|funds|quota|billing/i.test(text));

// Yang sedang istirahat tetap dicoba paling akhir: lebih baik daripada menolak.
const ordered = (keys) => [...keys].sort((a, b) => Number(resting.get(a) > Date.now()) - Number(resting.get(b) > Date.now()));

async function call(key, path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    ...options, headers: { authorization: key, ...options.headers }, signal: AbortSignal.timeout(TIMEOUT_MS),
  });
  const text = await res.text();
  if (exhausted(res.status, text)) resting.set(key, Date.now() + COOLDOWN_MS);
  return { status: res.status, ok: res.ok, text };
}

function forget(url) {
  clearTimeout(uploads.get(url)?.timer);
  uploads.delete(url);
}

function remember(url, key, bytes) {
  let total = bytes.length;
  for (const u of uploads.values()) total += u.bytes?.length || 0;
  const timer = setTimeout(() => uploads.delete(url), AUDIO_TTL_MS);
  timer.unref();
  // Memori penuh: tetap catat pemiliknya, tanpa kemampuan unggah ulang.
  uploads.set(url, { key, bytes: total <= AUDIO_MAX_BYTES ? bytes : null, timer });
}

const send = (key, bytes) => call(key, '/upload', { method: 'POST', body: bytes });

async function upload(keys, bytes) {
  let out;
  for (const key of ordered(keys)) {
    out = await send(key, bytes);
    if (out.ok) {
      remember(JSON.parse(out.text).upload_url, key, bytes);
      break;
    }
    if (!exhausted(out.status, out.text)) break;
  }
  return out;
}

async function createTranscript(keys, audioUrl) {
  const held = uploads.get(audioUrl);
  const queue = ordered(keys);
  if (held && keys.includes(held.key)) queue.sort((a, b) => Number(b === held.key) - Number(a === held.key));
  let out;
  for (const key of queue) {
    let url = audioUrl;
    if (held && key !== held.key) {
      if (!held.bytes) break;
      const again = await send(key, held.bytes);
      if (!again.ok) { out = again; continue; }
      url = JSON.parse(again.text).upload_url;
    }
    out = await call(key, '/transcript', {
      method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ audio_url: url, speaker_labels: true, speakers_expected: 2, language_code: 'id', punctuate: true, format_text: true }),
    });
    if (out.ok) {
      owners.set(JSON.parse(out.text).id, key);
      if (owners.size > 500) owners.delete(owners.keys().next().value);
      forget(audioUrl);
      break;
    }
    if (!exhausted(out.status, out.text)) break;
  }
  return out;
}

async function getTranscript(keys, id) {
  const owner = owners.get(id);
  let out;
  // Setelah relay mulai ulang pemiliknya tidak diingat: coba satu per satu.
  for (const key of owner ? [owner] : ordered(keys)) {
    out = await call(key, `/transcript/${encodeURIComponent(id)}`);
    if (out.ok) { owners.set(id, key); break; }
  }
  return out;
}

module.exports = { upload, createTranscript, getTranscript, exhausted };
