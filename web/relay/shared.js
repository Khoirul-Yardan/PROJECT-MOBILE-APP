// Kunci AI bawaan dari admin (K-042). Kunci hanya hidup di server: klien
// mengirim token login Supabase di tempat kunci biasa, relay memeriksanya lalu
// memasang kunci asli. Isi percakapan dan kunci tidak pernah di-log.
const crypto = require('crypto');
const { exhausted } = require('./assembly');
const agentic = require('./agentic');

const SUPABASE_URL = (process.env.SUPABASE_URL || 'https://zcydtoywdcfjmhofdwwq.supabase.co').replace(/\/+$/, '');
const SERVICE_KEY = process.env.SUPABASE_SERVICE_KEY || '';
const SECRET = process.env.SHARED_KEY_SECRET || '';
const MAX_BODY = 1024 * 1024;
const COOLDOWN_MS = 60 * 60 * 1000;
const resting = new Map(); // id kunci -> waktu boleh dicoba lagi

// Sama dengan admin/lib/shared-keys.js.
const LOCAL_HOST = /^(localhost|127\.[\d.]+|10\.[\d.]+|192\.168\.[\d.]+|172\.(1[6-9]|2\d|3[01])\.[\d.]+|host\.docker\.internal|ollama)$/;
const isLocal = (url) => { try { return LOCAL_HOST.test(new URL(url).hostname); } catch { return false; } };

const enabled = () => SERVICE_KEY.length > 20 && SECRET.length >= 16;

function decrypt(value) {
  const [iv, tag, data] = value.split('.').map((p) => Buffer.from(p, 'base64'));
  const d = crypto.createDecipheriv('aes-256-gcm', crypto.createHash('sha256').update(SECRET).digest(), iv);
  d.setAuthTag(tag);
  return Buffer.concat([d.update(data), d.final()]).toString('utf8');
}

function serviceHeaders(extra = {}) {
  const h = { apikey: SERVICE_KEY, 'content-type': 'application/json', ...extra };
  if (SERVICE_KEY.startsWith('eyJ')) h.authorization = h.authorization || `Bearer ${SERVICE_KEY}`;
  return h;
}

async function db(path, options = {}) {
  const res = await fetch(`${SUPABASE_URL}/rest/v1/${path}`, {
    ...options, headers: serviceHeaders(), signal: AbortSignal.timeout(10000),
  });
  if (!res.ok) throw new Error(`database ${res.status}`);
  return res.json();
}

/** Token diterima di tempat kunci ketiga format penyedia. */
async function userOf(req) {
  const h = req.headers;
  const token = (h.authorization || '').replace(/^Bearer\s+/i, '') || h['x-api-key'] || h['x-goog-api-key'];
  if (!token) return null;
  const res = await fetch(`${SUPABASE_URL}/auth/v1/user`, {
    headers: serviceHeaders({ authorization: `Bearer ${token}` }), signal: AbortSignal.timeout(10000),
  });
  if (!res.ok) return null;
  return (await res.json()).id || null;
}

const activeKeys = (filter) => db(`shared_ai_keys?active=is.true&${filter}&order=created_at`);

async function withinLimit(userId, key, totalLimit = key.daily_limit) {
  const used = await db('rpc/bump_shared_usage', { method: 'POST', body: JSON.stringify({ p_user: userId, p_key: key.id }) });
  return used <= totalLimit;
}

const POOL_NAMES = { gemini: 'Gemini', openai: 'ChatGPT', anthropic: 'Claude' };

function poolKey(row) {
  // Agent bisa memiliki tool/otorisasi berbeda meski format API sama.
  if (['mastra-agent', 'agentic'].includes(row.format)) return `agent:${row.id}`;
  return `${row.format}:${isLocal(row.endpoint) ? 'local' : 'cloud'}`;
}

async function handleMastra(req, res, path, key, userId) {
  const base = String(key.endpoint || '').replace(/\/+$/, '');
  const suffix = path.slice(`/shared/${key.id}`.length);
  const discovery = req.method === 'GET' && suffix === '/capabilities';
  const chat = req.method === 'POST' && suffix === '/chat';
  if (!discovery && !chat) return fail(res, 404, 'Rute agent tidak ditemukan.');
  let messages;
  if (chat) {
    let body;
    try { body = await readJson(req); } catch { return fail(res, 400, 'Permintaan tidak valid.'); }
    if (!Array.isArray(body.messages) || !body.messages.length || body.messages.length > 100
        || body.messages.some((m) => !m || !['user', 'assistant', 'system'].includes(m.role)
          || typeof m.content !== 'string' || !m.content.length || m.content.length > 16000)
        || body.messages.at(-1).role !== 'user') return fail(res, 400, 'Format pesan agent tidak valid.');
    messages = body.messages.map(({ role, content }) => ({ role, content }));
    if (!(await withinLimit(userId, key))) return fail(res, 429, 'Batas harian agent bawaan habis.');
  }
  try {
    if (key.format === 'agentic') {
      if (discovery) return reply(res, 200, { protocol: 'ai-hub-mastra-agent-v1', agent: { name: key.label }, skills: [] });
      const upstream = await fetch(`${base}/run`, {
        method: 'POST', redirect: 'error', signal: AbortSignal.timeout(120000),
        headers: { authorization: `Bearer ${decrypt(key.encrypted_key)}`, 'content-type': 'application/json', accept: 'text/event-stream' },
        body: JSON.stringify(agentic.requestBody(userId, key.id, messages, SECRET)),
      });
      if (!upstream.ok) {
        await upstream.body?.cancel();
        return fail(res, upstream.status === 429 ? 429 : 502, `Agent eksternal menolak permintaan (HTTP ${upstream.status}). Periksa token, slug, dan status agent di panel admin.`);
      }
      let text;
      try { text = await agentic.readResult(upstream); }
      catch (e) { return fail(res, 502, e.message); }
      return reply(res, 200, { protocol: 'ai-hub-mastra-agent-v1', text });
    }
    const upstream = await fetch(`${base}/${discovery ? 'capabilities' : 'chat'}`, {
      method: discovery ? 'GET' : 'POST', redirect: 'error', signal: AbortSignal.timeout(120000),
      headers: { authorization: `Bearer ${decrypt(key.encrypted_key)}`, 'content-type': 'application/json' },
      ...(chat ? { body: JSON.stringify({ messages }) } : {}),
    });
    // Galat upstream dapat memuat token; jangan teruskan isi galatnya.
    if (!upstream.ok) {
      await upstream.body?.cancel();
      return fail(res, upstream.status === 429 ? 429 : 502, 'Agent Mastra gagal merespons. Hubungi admin untuk memeriksa koneksi dan token.');
    }
    const data = await upstream.json();
    const protocol = 'ai-hub-mastra-agent-v1';
    if (data.protocol !== protocol) throw new Error();
    if (chat) {
      if (typeof data.text !== 'string' || !data.text.trim()) throw new Error();
      return reply(res, 200, { protocol, text: data.text });
    }
    if (data.agent?.id !== new URL(base).pathname.split('/').at(-1)) throw new Error();
    const skills = (Array.isArray(data.skills) ? data.skills : [])
      .filter(s => s && typeof s.name === 'string' && /^[\w-]{1,80}$/.test(s.name)).slice(0, 100)
      .map(s => ({ id: s.name, name: s.name, description: String(s.description || '').slice(0, 500) }));
    return reply(res, 200, { protocol, agent: { id: data.agent.id, name: key.label }, skills });
  } catch { return fail(res, 502, 'Server agent Mastra tidak dapat dihubungi atau respons tidak sesuai.'); }
}

/** Semua kunci AssemblyAI aktif, urut sesuai waktu ditambahkan. */
async function assemblyKeys() {
  if (!enabled()) return [];
  const rows = await activeKeys('format=eq.assemblyai');
  return rows.map((row) => ({ ...row, secret: decrypt(row.encrypted_key) }));
}

// Hanya field yang diperlukan yang diteruskan: model dikunci admin, dan tool
// berbayar (pencarian web, dsb.) tidak bisa ditambahkan dari klien.
function upstreamRequest(key, body) {
  const secret = decrypt(key.encrypted_key);
  if (key.format === 'gemini') {
    return {
      url: `${key.endpoint.replace(/\/+$/, '')}/${key.model}:generateContent`,
      headers: { 'x-goog-api-key': secret },
      body: { systemInstruction: body.systemInstruction, contents: body.contents },
    };
  }
  if (key.format === 'anthropic') {
    return {
      url: key.endpoint,
      headers: { 'x-api-key': secret, 'anthropic-version': '2023-06-01' },
      body: { model: key.model, max_tokens: Math.min(Number(body.max_tokens) || 1024, 4096), system: body.system, messages: body.messages },
    };
  }
  return { url: key.endpoint, headers: { authorization: `Bearer ${secret}` }, body: { model: key.model, messages: body.messages } };
}

function reply(res, status, body) {
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(body));
}
const fail = (res, status, message) => reply(res, status, { error: { message } });

async function readJson(req) {
  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > MAX_BODY) throw new Error('terlalu besar');
    chunks.push(chunk);
  }
  return JSON.parse(Buffer.concat(chunks).toString('utf8') || '{}');
}

/** Rute /shared (daftar) dan /shared/<id>[/models[/<model>:generateContent]]. */
async function handleShared(req, res, path) {
  if (!enabled()) return path === '/shared' ? reply(res, 200, { keys: [] }) : fail(res, 503, 'AI bawaan belum disiapkan.');
  const userId = await userOf(req);
  if (!userId) return fail(res, 401, 'Silakan masuk akun terlebih dahulu.');
  if (path === '/shared') {
    const rows = await activeKeys('format=neq.assemblyai');
    const groups = new Map();
    for (const r of rows) {
      const g = poolKey(r);
      if (!groups.has(g)) groups.set(g, []);
      groups.get(g).push(r);
    }
    const pooled = [...groups.values()].map((list) => {
      const first = list[0];
      const local = isLocal(first.endpoint);
      const label = list.length > 1 ? (local ? 'LLM Lokal' : (POOL_NAMES[first.format] || first.label)) : first.label;
      // Penanda opsional pada nama koneksi pertama dalam satu kelompok kunci.
      const marker = /\s*\[wajah:([1-5])\]$/i;
      const selected = first.label.match(marker);
      return { id: first.id, label:label.replace(marker, '') || first.format,
        ...(selected ? { face:Number(selected[1])-1 } : {}),
        format: first.format, model: first.model, poolCount: list.length };
    });
    return reply(res, 200, { keys: pooled });
  }
  const id = path.split('/')[2];
  if (!/^[0-9a-f-]{36}$/i.test(id || '')) return fail(res, 404, 'Tidak ditemukan.');
  const [key] = await activeKeys(`id=eq.${id}&format=neq.assemblyai`);
  if (!key) return fail(res, 404, 'AI bawaan ini sudah dimatikan admin.');
  if (['mastra-agent', 'agentic'].includes(key.format)) return handleMastra(req, res, path, key, userId);
  if (req.method === 'GET') {
    return reply(res, 200, {
      data: [{ id: key.model }],
      models: [{ name: `models/${key.model}`, supportedGenerationMethods: ['generateContent'] }],
    });
  }
  if (req.method !== 'POST') return fail(res, 405, 'Metode tidak didukung.');
  let body;
  try { body = await readJson(req); } catch { return fail(res, 400, 'Permintaan tidak valid.'); }
  const same = (await activeKeys(`format=eq.${key.format}`)).filter((k) => isLocal(k.endpoint) === isLocal(key.endpoint));
  const totalLimit = same.reduce((sum, k) => sum + (Number(k.daily_limit) || 0), 0) || key.daily_limit;
  if (!(await withinLimit(userId, key, totalLimit))) return fail(res, 429, 'Batas harian AI bawaan habis. Coba besok atau pakai kunci sendiri.');
  const out = await forward(key, body, same);
  res.writeHead(out.status, { 'Content-Type': 'application/json' });
  res.end(out.text);
}

/** Kunci yang dipilih dulu; bila habis, pindah ke kunci lain berjenis sama
 * (bentuk permintaannya sama), dengan model milik kunci tersebut (K-044). */
async function forward(chosen, body, sameList) {
  // Cadangan tidak boleh menyeberang lokal <-> internet: percakapan yang dipilih
  // diproses LLM lokal tidak boleh terkirim ke penyedia luar.
  const same = sameList || (await activeKeys(`format=eq.${chosen.format}`)).filter((k) => isLocal(k.endpoint) === isLocal(chosen.endpoint));
  const isResting = (k) => resting.get(k.id) > Date.now();
  const queue = [chosen, ...same.filter((k) => k.id !== chosen.id)].sort((a, b) => isResting(a) - isResting(b));
  let result;
  for (const key of queue) {
    const out = upstreamRequest(key, body);
    const upstream = await fetch(out.url, {
      method: 'POST', redirect: 'error', signal: AbortSignal.timeout(100000),
      headers: { 'content-type': 'application/json', ...out.headers }, body: JSON.stringify(out.body),
    });
    result = { status: upstream.status, text: await upstream.text() };
    if (!exhausted(result.status, result.text) && !/api.key.not.valid/i.test(upstream.ok ? '' : result.text)) break;
    resting.set(key.id, Date.now() + COOLDOWN_MS);
  }
  return result;
}

// Hanya pengaturan publik yang juga dipakai APK. Abaikan tujuan dari pemanggil.
async function mobileWeb(res) {
  res.setHeader('Cache-Control','no-store');
  res.setHeader('Content-Type','text/plain; charset=utf-8');
  try {
    const [row] = await db('app_settings?key=eq.mobile_web&is_public=eq.true&select=value&limit=1');
    const setting = row?.value;
    if (setting?.enabled !== true) {
      res.writeHead(503);
      return res.end('URL aplikasi belum diaktifkan oleh admin.');
    }
    const raw = setting.url;
    if (typeof raw !== 'string' || raw.length > 2048 || !/^https:\/\/[^\\/?#@\s:]+\/?$/.test(raw)) throw new Error();
    const url = new URL(raw);
    if (!url.hostname.includes('.') || url.origin !== raw.replace(/\/$/, '')) throw new Error();
    res.writeHead(302, { Location:url.origin+'/app/#/login' });
    res.end();
  } catch {
    res.writeHead(503);
    res.end('Alamat aplikasi belum dapat dimuat. Silakan coba lagi.');
  }
}

module.exports = { mobileWeb, handleShared, assemblyKeys, userOf, withinLimit };
