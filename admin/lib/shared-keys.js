// Kunci AI bawaan (K-042). Kunci dienkripsi sebelum disimpan dan tidak pernah
// dikirim balik ke browser; yang tampil hanya 4 karakter terakhir.
// Format enkripsi harus sama dengan web/relay/shared.js.
import crypto from 'node:crypto';
import * as sb from './supabase.js';

const TABLE = 'shared_ai_keys';
const SECRET = process.env.SHARED_KEY_SECRET || '';
const ENDPOINTS = {
  assemblyai: '',
  openai: 'https://api.openai.com/v1/chat/completions',
  gemini: 'https://generativelanguage.googleapis.com/v1beta/models',
  anthropic: 'https://api.anthropic.com/v1/messages',
  'mastra-agent': '',
  'agentic': '',
};

// LLM di jaringan sendiri (mis. Ollama): boleh http dan tanpa kunci.
const LOCAL_HOST = /^(localhost|127\.[\d.]+|10\.[\d.]+|192\.168\.[\d.]+|172\.(1[6-9]|2\d|3[01])\.[\d.]+|host\.docker\.internal|ollama)$/;
export const isLocal = (url) => { try { return LOCAL_HOST.test(new URL(url).hostname); } catch { return false; } };

export function encrypt(text, secret = SECRET) {
  const iv = crypto.randomBytes(12);
  const c = crypto.createCipheriv('aes-256-gcm', crypto.createHash('sha256').update(secret).digest(), iv);
  const data = Buffer.concat([c.update(text, 'utf8'), c.final()]);
  return [iv, c.getAuthTag(), data].map((b) => b.toString('base64')).join('.');
}

export function decrypt(value, secret = SECRET) {
  const [iv, tag, data] = value.split('.').map((p) => Buffer.from(p, 'base64'));
  const d = crypto.createDecipheriv('aes-256-gcm', crypto.createHash('sha256').update(secret).digest(), iv);
  d.setAuthTag(tag);
  return Buffer.concat([d.update(data), d.final()]).toString('utf8');
}

// Permintaan baca saja (daftar model/transkrip): tidak memakai kuota dan tidak
// mengirim isi apa pun. Hanya membuktikan kunci diterima, bukan saldo cukup.
export function testRequest(row, secret) {
  const base = String(row.endpoint || '').replace(/\/+$/, '');
  if (row.format === 'mastra-agent') return { url: `${base}/capabilities`, headers: { authorization: `Bearer ${secret}` } };
  if (row.format === 'agentic') return { url: `${base}/health`, headers: { authorization: `Bearer ${secret}` } };
  if (row.format === 'assemblyai') return { url: 'https://api.assemblyai.com/v2/transcript?limit=1', headers: { authorization: secret } };
  if (row.format === 'gemini') return { url: `${base}/${row.model}`, headers: { 'x-goog-api-key': secret } };
  if (row.format === 'anthropic') return { url: base.replace(/\/messages$/, '/models'), headers: { 'x-api-key': secret, 'anthropic-version': '2023-06-01' } };
  return { url: base.replace(/\/chat\/completions$/, '/models'), headers: { authorization: `Bearer ${secret}` } };
}

// Isi balasan penyedia tidak diteruskan: bisa memuat potongan kunci.
export function testResult(status) {
  if (status >= 200 && status < 300) return { ok: true, message: 'Kunci diterima penyedia. Sisa saldo/kuota tidak ikut diperiksa.' };
  if (status === 401 || status === 403) return { ok: false, message: `Kunci ditolak penyedia (${status}).` };
  if (status === 429) return { ok: false, message: 'Kuota atau batas laju sedang habis (429).' };
  if (status === 404) return { ok: false, message: 'Alamat atau model tidak ditemukan (404). Periksa model; layanan kompatibel OpenAI tertentu tidak bisa dites.' };
  return { ok: false, message: `Penyedia menjawab ${status}.` };
}

async function testKey(row) {
  let secret;
  try { secret = decrypt(row.encrypted_key); }
  catch { return { ok: false, message: 'Kunci tidak bisa dibuka: SHARED_KEY_SECRET berbeda. Isi ulang kunci.' }; }
  const { url, headers } = testRequest(row, secret);
  try {
    const res = await fetch(url, { headers, redirect: 'error', signal: AbortSignal.timeout(15000) });
    if (row.format === 'agentic' && res.ok) {
      const body = await res.json().catch(() => ({}));
      const data = body.data;
      const expected = new URL(row.endpoint).pathname.split('/').at(-1);
      const ok = data?.status === 'ok' && data.agentId === expected;
      return { ok, message: ok ? 'Token diterima; agent eksternal siap digunakan.' : 'Respons health tidak cocok atau agent belum siap.' };
    }
    if (row.format === 'mastra-agent' && res.ok) {
      const data = await res.json().catch(() => ({}));
      const expected = new URL(row.endpoint).pathname.split('/').at(-1);
      const ok = data.protocol === 'ai-hub-mastra-agent-v1' && data.agent?.id === expected;
      return { ok, message: ok ? 'Token diterima dan identitas agent Mastra cocok.' : 'Endpoint bukan agent Mastra NAWALA yang sesuai.' };
    }
    await res.body?.cancel();
    return testResult(res.status);
  } catch { return { ok: false, message: 'Penyedia tidak bisa dihubungi dari server admin.' }; }
}

// Pemakaian 7 hari: hanya angka per pengguna per kunci, tanpa isi percakapan.
export async function usageReport() {
  const since = new Date(Date.now() - 6 * 86400000).toISOString().slice(0, 10);
  const [usage, keys, users] = await Promise.all([
    sb.list('shared_ai_usage', { filters: [`day=gte.${since}`], order: 'day.desc,used.desc', limit: 1000 }),
    sb.list(TABLE, { select: 'id,label,format,daily_limit', limit: 100 }),
    sb.listUsers(1, 1000),
  ]);
  const key = new Map(keys.rows.map((r) => [r.id, r]));
  const email = new Map((users.users || []).map((u) => [u.id, u.email]));
  return {
    today: new Date().toISOString().slice(0, 10),
    rows: usage.rows.map((r) => ({
      day: r.day, used: r.used, email: email.get(r.user_id) || r.user_id,
      label: key.get(r.key_id)?.label || '(terhapus)', limit: key.get(r.key_id)?.daily_limit ?? null,
    })),
  };
}

const bad = (error, status = 400) => ({ status, body: { error } });
const visible = ({ encrypted_key, ...row }) => row;

export function clean(body, current) {
  const row = { ...current };
  for (const f of ['label', 'format', 'endpoint', 'model']) if (body[f] !== undefined) row[f] = String(body[f]).trim();
  if (body.daily_limit !== undefined) row.daily_limit = Number(body.daily_limit);
  if (body.active !== undefined) row.active = !!body.active;
  if (!(row.format in ENDPOINTS)) return { error: 'Jenis penyedia tidak dikenal' };
  if (row.format === 'assemblyai' && !row.label) row.label = 'AssemblyAI';
  if (!row.label || row.label.length > 60) return { error: 'Nama wajib diisi (maksimal 60 karakter)' };
  row.endpoint = row.format === 'assemblyai' ? '' : row.endpoint || ENDPOINTS[row.format];
  const agent = ['mastra-agent', 'agentic'].includes(row.format);
  const local = (row.format === 'openai' || agent) && isLocal(row.endpoint);
  if (row.endpoint && !(local ? /^https?:\/\/\S+$/ : /^https:\/\/\S+$/).test(row.endpoint)) return { error: 'Alamat API harus https:// (http hanya untuk LLM lokal)' };
  if (agent) {
    try {
      const url = new URL(row.endpoint);
      const pattern = row.format === 'agentic' ? /^\/v1\/agents\/[\w-]{1,80}\/?$/ : /^\/ai-hub\/agents\/[\w-]{1,80}\/?$/;
      if (url.username || url.password || url.search || url.hash || !pattern.test(url.pathname)) throw new Error();
      row.endpoint = url.href.replace(/\/+$/, '');
    } catch { return { error: row.format === 'agentic' ? 'Isi endpoint agent: https://server/v1/agents/slug-agent (tanpa /run)' : 'Isi endpoint lengkap Mastra: https://server/ai-hub/agents/ai-hub' }; }
  }
  row.model = row.format === 'assemblyai' || agent ? '' : String(row.model || '').replace(/^models\//, '');
  if (row.format !== 'assemblyai' && !agent && !/^[A-Za-z0-9][A-Za-z0-9._:/-]*$/.test(row.model)) return { error: 'Model wajib diisi, mis. gemini-2.5-flash' };
  const limit = row.daily_limit ?? 50;
  if (!Number.isInteger(limit) || limit < 1 || limit > 10000) return { error: 'Batas harian 1 sampai 10000' };
  row.daily_limit = limit;
  const key = String(body.key || '').trim();
  if (key) { row.encrypted_key = encrypt(key); row.last4 = key.slice(-4); }
  return { row };
}

export async function keysApi(method, id, body, action) {
  if (SECRET.length < 16) return bad('SHARED_KEY_SECRET (minimal 16 karakter) belum diisi di server admin', 503);
  if (method === 'GET' && !id) {
    const { rows } = await sb.list(TABLE, { order: 'created_at', limit: 100 });
    return { status: 200, body: { rows: rows.map(visible) } };
  }
  const fields = Object.keys(body || {}).filter((f) => f !== 'key').concat(body?.key ? ['key'] : []);
  if (method === 'POST' && !id) {
    if (body.format === 'mastra-agent') return bad('Untuk koneksi Mastra baru, gunakan Mastra Platform.');
    if (!String(body.key || '').trim()) {
      if (body.format !== 'openai' || !isLocal(body.endpoint)) return bad('Kunci API atau token agent wajib diisi');
      body = { ...body, key: 'lokal' };
    }
    const { row, error } = clean(body, { active: true });
    if (error) return bad(error);
    const saved = await sb.insert(TABLE, row);
    return { status: 201, body: visible(saved), audit: 'create', target: saved.id, fields };
  }
  if (id && !/^[0-9a-f-]{36}$/i.test(id)) return bad('ID tidak valid');
  if (method === 'POST' && id && action === 'test') {
    const row = (await sb.list(TABLE, { filters: [`id=eq.${id}`], limit: 1 })).rows[0];
    if (!row) return bad('Data tidak ditemukan', 404);
    return { status: 200, body: await testKey(row), audit: 'test', target: id, fields: [] };
  }
  if (method === 'PATCH' && id) {
    const current = (await sb.list(TABLE, { filters: [`id=eq.${id}`], limit: 1 })).rows[0];
    if (!current) return bad('Data tidak ditemukan', 404);
    // Ganti penyedia/alamat wajib mengisi ulang kunci: kunci lama tidak boleh
    // terkirim ke alamat baru.
    const moved = ['format', 'endpoint'].some((f) => body[f] !== undefined && body[f] !== current[f]);
    if (moved && !body.key) return bad('Isi ulang kunci bila jenis atau alamat diubah');
    const { row, error } = clean(body, current);
    if (error) return bad(error);
    const saved = await sb.update(TABLE, 'id', id, { ...row, updated_at: new Date().toISOString() });
    return { status: 200, body: visible(saved), audit: 'update', target: id, fields };
  }
  if (method === 'DELETE' && id) {
    await sb.remove(TABLE, 'id', id);
    return { status: 200, body: { ok: true }, audit: 'delete', target: id, fields: [] };
  }
  return bad('Endpoint tidak ditemukan', 404);
}
