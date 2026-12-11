// Public API Agentic Platform /v1, sesuai dokumentasi platform. Hanya hasil
// akhir diteruskan; step telemetry dan isi error tidak keluar ke klien/log.
const crypto = require('node:crypto');

function requestBody(userId, keyId, messages, secret) {
  const resource = 'nawala-' + crypto.createHmac('sha256', secret).update(`${userId}:${keyId}`).digest('hex');
  // Riwayat dikirim eksplisit; thread baru mencegah memori tersilang antar
  // pengguna/tab dan tidak bergantung pada dukungan memory agent eksternal.
  const query = messages.length === 1 ? messages[0].content
    : messages.map(m => `[${m.role}]\n${m.content}`).join('\n\n');
  return { threadId: `${resource}-${crypto.randomUUID()}`, resource, input: { query } };
}

function completedText(data) {
  const output = data?.output;
  if (typeof output === 'string' && output.trim()) return output;
  if (output && typeof output === 'object') {
    for (const field of ['text', 'answer', 'response', 'result']) {
      if (typeof output[field] === 'string' && output[field].trim()) return output[field];
    }
    return JSON.stringify(output, null, 2);
  }
  throw new Error('Agent tidak mengembalikan hasil akhir.');
}

async function readResult(response) {
  if (!response.headers.get('content-type')?.includes('text/event-stream') || !response.body) {
    throw new Error('Agent tidak mengembalikan stream yang sesuai.');
  }
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '', size = 0;
  function event(block) {
    const lines = block.split(/\r?\n/);
    const name = lines.find(l => l.startsWith('event:'))?.slice(6).trim();
    if (['run.suspended', 'approval.required'].includes(name)) {
      throw new Error('Agent meminta persetujuan. Buka platform pemilik agent untuk meninjaunya; NAWALA tidak menyetujui otomatis.');
    }
    if (['run.error', 'run.failed', 'error'].includes(name)) throw new Error('Eksekusi agent gagal. Hubungi admin.');
    if (name !== 'run.completed') return null;
    const data = lines.filter(l => l.startsWith('data:')).map(l => l.slice(5).trimStart()).join('\n');
    try { return completedText(JSON.parse(data)); } catch { throw new Error('Hasil akhir agent tidak valid.'); }
  }
  try {
    for (;;) {
      const { value, done } = await reader.read();
      if (value) size += value.byteLength;
      if (size > 2 * 1024 * 1024) throw new Error('Respons agent terlalu besar.');
      buffer += decoder.decode(value, { stream: !done });
      let match;
      while ((match = /\r?\n\r?\n/.exec(buffer))) {
        const block = buffer.slice(0, match.index);
        buffer = buffer.slice(match.index + match[0].length);
        const text = event(block);
        if (text !== null) return text;
      }
      if (done) {
        const text = event(buffer);
        if (text !== null) return text;
        throw new Error('Koneksi agent berakhir sebelum hasil selesai.');
      }
    }
  } finally { await reader.cancel().catch(() => {}); reader.releaseLock(); }
}
module.exports = { requestBody, readResult };
