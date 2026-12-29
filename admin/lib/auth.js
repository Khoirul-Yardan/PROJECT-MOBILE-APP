// Satu proses panel per volume. Setelah diganti, sandi awal tidak berlaku lagi.
import fs from 'node:fs';
import { promisify } from 'node:util';
// Sesi = cookie bertanda tangan HMAC (HttpOnly, SameSite=Strict). Tanpa
// database sesi; ganti SESSION_SECRET untuk memaksa semua admin keluar.
import crypto from 'node:crypto';

const SECRET = process.env.SESSION_SECRET || crypto.randomBytes(32).toString('hex');
const TTL_MS = 8 * 3600 * 1000;
export const COOKIE = process.env.ADMIN_SUBPATH === 'true' ? 'nawala_panel' : 'aihub_admin';

const sign = (payload) => crypto.createHmac('sha256', SECRET).update(payload).digest('base64url');

function safeEqual(a, b) {
  const ha = crypto.createHash('sha256').update(String(a)).digest();
  const hb = crypto.createHash('sha256').update(String(b)).digest();
  return crypto.timingSafeEqual(ha, hb);
}

const file = process.env.ADMIN_PASSWORD_FILE;
const derive = promisify(crypto.scrypt);
const userName = process.env.ADMIN_USER || 'admin';
let saved = null;
if (file) {
  try {
    saved = JSON.parse(fs.readFileSync(file, 'utf8'));
    if (!saved?.salt || !saved?.hash) throw new Error('Data sandi admin tidak valid');
  } catch (err) {
    if (err.code !== 'ENOENT') throw err;
  }
}

export const editable = !!file;
export const usesInitialPassword = () => editable && !saved;

// Token hanya masuk ke fragmen URL, sehingga tidak terkirim ke log akses nginx.
const ticket = file && file + '.login';
const digest = value => crypto.createHash('sha256').update(value).digest('hex');
export function issueLoginLink() {
  if (!usesInitialPassword() || process.env.ADMIN_PASSWORD !== 'admin123') return null;
  const key = crypto.randomBytes(32).toString('hex');
  const temp = ticket + '.' + crypto.randomUUID();
  fs.writeFileSync(temp, JSON.stringify({ hash: digest(key), expires: Date.now() + 600000 }),
    { mode: 0o600, flag: 'wx' });
  fs.renameSync(temp, ticket);
  return 'https://nawala.hcm-lab.id/admin/#setup=' + key;
}

export function consumeLoginLink(key) {
  if (!usesInitialPassword() || typeof key !== 'string' || !/^[a-f0-9]{64}$/.test(key)) return false;
  try {
    const record = JSON.parse(fs.readFileSync(ticket, 'utf8'));
    if (!(record.expires > Date.now()) || !safeEqual(record.hash, digest(key))) return false;
    fs.unlinkSync(ticket);
    return true;
  } catch { return false; }
}

export async function checkCredentials(user, password) {
  if (typeof password !== 'string' || typeof user !== 'string') return false;
  const snapshot = saved;
  const expected = snapshot?.hash || process.env.ADMIN_PASSWORD;
  if (!expected) return false;
  const actual = snapshot
    ? (await derive(password, snapshot.salt, 64)).toString('hex')
    : password;
  return safeEqual(user, userName) && safeEqual(actual, expected) && saved === snapshot;
}

export async function changePassword(user, current, next) {
  const snapshot = saved;
  if (!file || !(await checkCredentials(user, current))) return false;
  const salt = crypto.randomBytes(24).toString('hex');
  const hash = (await derive(next, salt, 64)).toString('hex');
  // Dua tab bisa mencoba menyimpan serentak. Hanya yang pertama boleh berhasil.
  if (snapshot !== saved) return false;
  const record = { salt, hash };
  const temp = file + '.' + crypto.randomUUID();
  fs.writeFileSync(temp, JSON.stringify(record), { mode: 0o600, flag: 'wx' });
  fs.renameSync(temp, file);
  saved = record;
  return true;
}

export function issueSession(user) {
  const payload = Buffer.from(JSON.stringify({ u: user, version: saved?.salt, exp: Date.now() + TTL_MS })).toString('base64url');
  return `${payload}.${sign(payload)}`;
}

function verify(token) {
  const [payload, sig] = String(token || '').split('.');
  if (!payload || !sig || !safeEqual(sig, sign(payload))) return null;
  try {
    const s = JSON.parse(Buffer.from(payload, 'base64url').toString());
    return s.version === saved?.salt && s.exp > Date.now() ? s : null;
  } catch { return null; }
}

/** Sesi dari cookie, atau dari header Authorization: Bearer (cadangan bila
 * browser menolak cookie). Token yang sama, tanda tangan yang sama. */
export function readSession(cookieHeader, authHeader) {
  const m = new RegExp(`(?:^|;\\s*)${COOKIE}=([^;]+)`).exec(cookieHeader || '');
  const fromCookie = m ? verify(m[1]) : null;
  if (fromCookie) return fromCookie;
  const b = /^Bearer (.+)$/.exec(authHeader || '');
  return b ? verify(b[1]) : null;
}

export function cookieHeader(value, maxAgeSec, subpath = false, https = false) {
  const secure = https || process.env.COOKIE_SECURE === 'true' ? '; Secure' : '';
  return `${COOKIE}=${value}; Path=${subpath ? '/admin/' : '/'}; HttpOnly; SameSite=Strict; Max-Age=${maxAgeSec}${secure}`;
}

// Pembatas percobaan login per IP: 8 gagal / 10 menit.
const fails = new Map();
export function loginBlocked(ip) {
  const e = fails.get(ip);
  return !!e && e.count >= 8 && Date.now() - e.first < 600000;
}
export function noteLogin(ip, ok) {
  if (ok) return fails.delete(ip);
  const e = fails.get(ip);
  if (!e || Date.now() - e.first > 600000) fails.set(ip, { count: 1, first: Date.now() });
  else e.count += 1;
}
