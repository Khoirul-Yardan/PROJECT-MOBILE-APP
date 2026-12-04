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
};

export function encrypt(text, secret = SECRET) {
  const iv = crypto.randomBytes(12);
  const c = crypto.createCipheriv('aes-256-gcm', crypto.createHash('sha256').update(secret).digest(), iv);
  const data = Buffer.concat([c.update(text, 'utf8'), c.final()]);
  return [iv, c.getAuthTag(), data].map((b) => b.toString('base64')).join('.');
}

const bad = (error, status = 400) => ({ status, body: { error } });
const visible = ({ encrypted_key, ...row }) => row;

function clean(body, current) {
  const row = { ...current };
  for (const f of ['label', 'format', 'endpoint', 'model']) if (body[f] !== undefined) row[f] = String(body[f]).trim();
  if (body.daily_limit !== undefined) row.daily_limit = Number(body.daily_limit);
  if (body.active !== undefined) row.active = !!body.active;
  if (!row.label || row.label.length > 60) return { error: 'Nama wajib diisi (maksimal 60 karakter)' };
  if (!(row.format in ENDPOINTS)) return { error: 'Jenis penyedia tidak dikenal' };
  row.endpoint = row.format === 'assemblyai' ? '' : row.endpoint || ENDPOINTS[row.format];
  if (row.endpoint && !/^https:\/\/\S+$/.test(row.endpoint)) return { error: 'Alamat API harus https://' };
  row.model = row.format === 'assemblyai' ? '' : String(row.model || '').replace(/^models\//, '');
  if (row.format !== 'assemblyai' && !/^[A-Za-z0-9][A-Za-z0-9._:/-]*$/.test(row.model)) return { error: 'Model wajib diisi, mis. gemini-2.5-flash' };
  const limit = row.daily_limit ?? 50;
  if (!Number.isInteger(limit) || limit < 1 || limit > 10000) return { error: 'Batas harian 1 sampai 10000' };
  row.daily_limit = limit;
  const key = String(body.key || '').trim();
  if (key) { row.encrypted_key = encrypt(key); row.last4 = key.slice(-4); }
  return { row };
}

export async function keysApi(method, id, body) {
  if (SECRET.length < 16) return bad('SHARED_KEY_SECRET (minimal 16 karakter) belum diisi di server admin', 503);
  if (method === 'GET' && !id) {
    const { rows } = await sb.list(TABLE, { order: 'created_at', limit: 100 });
    return { status: 200, body: { rows: rows.map(visible) } };
  }
  const fields = Object.keys(body || {}).filter((f) => f !== 'key').concat(body?.key ? ['key'] : []);
  if (method === 'POST' && !id) {
    if (!String(body.key || '').trim()) return bad('Kunci API wajib diisi');
    const { row, error } = clean(body, { active: true });
    if (error) return bad(error);
    const saved = await sb.insert(TABLE, row);
    return { status: 201, body: visible(saved), audit: 'create', target: saved.id, fields };
  }
  if (id && !/^[0-9a-f-]{36}$/i.test(id)) return bad('ID tidak valid');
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
