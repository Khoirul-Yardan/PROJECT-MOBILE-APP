// AI bawaan (K-042): jalankan dengan `node --test web/tests/shared_keys.test.mjs`.
// Supabase dan penyedia AI tiruan; tidak memakai kunci atau database nyata.
import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import { createRequire } from 'node:module';

const SECRET = 'rahasia-uji-0123456789';
const ID = '11111111-1111-1111-1111-111111111111';

test('kunci tidak keluar ke klien dan hanya untuk pengguna login', async (t) => {
  const { encrypt } = await import('../../admin/lib/shared-keys.js');
  let used = 0;
  let habis = false;
  let seen;
  const row = { id: ID, label: 'GPT', format: 'openai', model: 'model-admin', daily_limit: 1, encrypted_key: encrypt('sk-asli', SECRET) };
  const spare = { ...row, id: '22222222-2222-2222-2222-222222222222', model: 'model-cadangan', encrypted_key: encrypt('sk-cadangan', SECRET) };
  // Kunci internet: tidak boleh jadi cadangan bagi LLM lokal.
  const cloud = { ...row, id: '33333333-3333-3333-3333-333333333333', model: 'model-internet', endpoint: 'https://internet.invalid/chat' };
  const fake = http.createServer(async (req, res) => {
    let body = '';
    for await (const c of req) body += c;
    const send = (status, data) => { res.writeHead(status); res.end(JSON.stringify(data)); };
    if (req.url === '/auth/v1/user') return req.headers.authorization === 'Bearer token-sah' ? send(200, { id: 'u1' }) : send(401, {});
    if (req.url.startsWith('/rest/v1/rpc/')) return send(200, ++used);
    if (req.url.startsWith('/rest/v1/shared_ai_keys')) return send(200, req.url.includes('format=eq.openai') ? [row, cloud, spare] : [row]);
    if (habis && req.headers.authorization === 'Bearer sk-asli') return send(429, { error: 'quota' });
    seen = { auth: req.headers.authorization, body: JSON.parse(body) };
    return send(200, { ok: true });
  });
  await new Promise((r) => fake.listen(0, '127.0.0.1', r));
  const base = `http://127.0.0.1:${fake.address().port}`;
  row.endpoint = spare.endpoint = `${base}/chat`;
  Object.assign(process.env, { SUPABASE_URL: base, SUPABASE_SERVICE_KEY: 'x'.repeat(40), SHARED_KEY_SECRET: SECRET });
  const { handleShared } = createRequire(import.meta.url)('../relay/shared.js');
  const relay = http.createServer((req, res) => handleShared(req, res, req.url));
  await new Promise((r) => relay.listen(0, '127.0.0.1', r));
  t.after(() => { relay.close(); fake.close(); });
  const call = (path, token, body) => fetch(`http://127.0.0.1:${relay.address().port}${path}`, {
    method: body ? 'POST' : 'GET', headers: { authorization: `Bearer ${token}` }, body: body && JSON.stringify(body),
  });

  assert.equal((await call('/shared', 'palsu')).status, 401);
  const list = await (await call('/shared', 'token-sah')).text();
  assert.ok(list.includes('model-admin'));
  assert.ok(!list.includes('sk-asli') && !list.includes(row.encrypted_key));

  row.label = 'GPT [wajah:4]';
  const tagged = await (await call('/shared', 'token-sah')).json();
  assert.equal(tagged.keys[0].face, 3);
  assert.equal(tagged.keys[0].label, 'GPT');

  const chat = { model: 'model-mahal', messages: [{ role: 'user', content: 'hai' }], tools: [1] };
  assert.equal((await call(`/shared/${ID}`, 'token-sah', chat)).status, 200);
  assert.deepEqual(seen, { auth: 'Bearer sk-asli', body: { model: 'model-admin', messages: chat.messages } });
  // Dua slot lokal memberikan kuota gabungan 2; slot internet tidak dihitung.
  assert.equal((await call(`/shared/${ID}`, 'token-sah', chat)).status, 200);
  assert.equal((await call(`/shared/${ID}`, 'token-sah', chat)).status, 429);

  // Kunci pertama habis di penyedia: pindah ke kunci cadangan sejenis.
  row.daily_limit = 10;
  habis = true;
  assert.equal((await call(`/shared/${ID}`, 'token-sah', chat)).status, 200);
  assert.deepEqual(seen, { auth: 'Bearer sk-cadangan', body: { model: 'model-cadangan', messages: chat.messages } });
});
