import { bridgeUrl } from './claude-model.ts';

// Bridge Claude berjalan terpisah di laptop; kontainer bisa sehat padahal
// bridge mati, sehingga Chat hanya menampilkan "agent gagal merespons".

/** true bila ada yang menjawab di port bridge (status apa pun). */
export async function bridgeReady(url = bridgeUrl(), request: typeof fetch = fetch) {
  try {
    await request(url, { method: 'GET', signal: AbortSignal.timeout(2500) });
    return true;
  } catch { return false; }
}

export const bridgeOffNote = '_Bridge Claude di laptop belum menyala, jadi jawaban ini dari Gemini._';
export const bridgeOffHelp = 'Mastra tersambung, tetapi bridge Claude di laptop belum menyala. '
  + 'Jalankan di laptop: powershell -ExecutionPolicy Bypass -File mastra-test/jalankan.ps1';

type Options = { ready: () => Promise<boolean>; claude: () => Promise<string>; gemini?: () => Promise<string> };

/** Claude bila bridge menyala; selain itu Gemini milik pemilik, selalu diberi tahu. */
export async function replyWithFallback({ ready, claude, gemini }: Options) {
  if (await ready()) return claude();
  if (gemini) {
    try { return `${bridgeOffNote}\n\n${await gemini()}`; }
    catch { /* isi galat penyedia tidak diteruskan */ }
  }
  return bridgeOffHelp;
}
