import assert from 'node:assert/strict';
import test from 'node:test';
import { bridgeReady, replyWithFallback, bridgeOffNote, bridgeOffHelp } from '../src/mastra/cadangan.ts';

test('bridge menyala bila ada jawaban, mati bila koneksi gagal', async () => {
  assert.equal(await bridgeReady('http://x', async () => new Response('', { status: 501 })), true);
  assert.equal(await bridgeReady('http://x', async () => { throw new TypeError('fetch failed'); }), false);
});

test('Claude dipakai bila bridge menyala', async () => {
  assert.equal(await replyWithFallback({ ready: async () => true, claude: async () => 'C', gemini: async () => 'G' }), 'C');
});

test('bridge mati: Gemini dipakai dan diberi tahu; gagal semua memberi petunjuk', async () => {
  const off = { ready: async () => false, claude: async () => { throw new Error('tidak boleh dipanggil'); } };
  assert.equal(await replyWithFallback({ ...off, gemini: async () => 'G' }), `${bridgeOffNote}\n\nG`);
  assert.equal(await replyWithFallback({ ...off, gemini: async () => { throw new Error('kunci rahasia'); } }), bridgeOffHelp);
  assert.equal(await replyWithFallback(off), bridgeOffHelp);
});
