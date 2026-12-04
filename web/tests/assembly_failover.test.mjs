// Pindah kunci AssemblyAI (K-043): `node --test web/tests/assembly_failover.test.mjs`.
import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import { createRequire } from 'node:module';

test('kunci habis: unggah ulang dan lanjut memakai kunci berikutnya', async (t) => {
  const log = [];
  const fake = http.createServer(async (req, res) => {
    let body = '';
    for await (const c of req) body += c;
    const key = req.headers.authorization;
    log.push(`${req.method} ${req.url} ${key}`);
    const send = (status, data) => { res.writeHead(status); res.end(JSON.stringify(data)); };
    if (req.url === '/upload') return send(200, { upload_url: `milik-${key}` });
    if (req.url === '/transcript') {
      if (key === 'k1') return send(400, { error: 'Your account balance is negative.' });
      return JSON.parse(body).audio_url === `milik-${key}` ? send(200, { id: 't1' }) : send(400, { error: 'bad url' });
    }
    return send(200, { status: 'completed' });
  });
  await new Promise((r) => fake.listen(0, '127.0.0.1', r));
  t.after(() => fake.close());
  process.env.ASSEMBLYAI_BASE = `http://127.0.0.1:${fake.address().port}`;
  const a = createRequire(import.meta.url)('../relay/assembly.js');
  const keys = ['k1', 'k2'];

  const up = JSON.parse((await a.upload(keys, Buffer.from('audio'))).text);
  assert.equal((await a.createTranscript(keys, up.upload_url)).status, 200);
  assert.equal((await a.getTranscript(keys, 't1')).status, 200);
  assert.equal(log.at(-1), 'GET /transcript/t1 k2');

  // Rekaman berikutnya langsung memakai kunci kedua.
  log.length = 0;
  await a.upload(keys, Buffer.from('audio'));
  assert.deepEqual(log, ['POST /upload k2']);
});
