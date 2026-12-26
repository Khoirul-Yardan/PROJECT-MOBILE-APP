import { h } from './ui.js';

// Aksi yang boleh dipicu dari balasan agent Mastra. Agent menyisipkan penanda
// [[aihub-buka:/rute]] di akhir balasan (kontrak: mastra-test/src/mastra/tools/sistem.ts).
// Daftar putih ini sengaja terpisah dari server: server tidak bisa memperluas
// halaman yang boleh dibuka dari Chat. Rute lain, URL, dan /login diabaikan.
const MENUS = {
  '/home': 'Beranda',
  '/chat': 'Chat',
  '/history': 'Riwayat',
  '/bots': 'Bot',
  '/bpjs': 'Tinjau Bot Dokumentasi Anamnesis',
  '/papan-komunikasi': 'Papan komunikasi',
  '/vpn': 'VPN',
  '/terminal': 'Terminal',
  '/settings': 'Pengaturan',
  '/settings/profile': 'Profil akun',
  '/settings/apikeys': 'Kunci API dan koneksi agent',
  '/settings/activity': 'Aktivitas akun',
  '/settings/rag': 'Basis pengetahuan (RAG)',
  '/settings/mcp': 'Server MCP',
};

const MARKER = /\s*\[\[aihub-buka:([^\]\s]{1,80})\]\]\s*/g;

/** Buang penanda dari teks; kembalikan rute pertama yang ada di daftar putih. */
export function extractAgentAction(text) {
  let route = null;
  const clean = String(text).replace(MARKER, (_, found) => {
    if (!route && Object.hasOwn(MENUS, found)) route = found;
    return '\n';
  }).trim();
  return { text: clean, route, label: route ? MENUS[route] : '' };
}

/** Transkrip percakapan: minimal dua baris berawalan nama pembicara. */
export function looksLikeTranscript(text) {
  const lines = String(text).split('\n').filter((l) => /^\s*(perawat|pasien|ns|pk|keluarga)\s*[:：]/i.test(l));
  return lines.length >= 2 && !/^\s*\//.test(text);
}

const CHOICES = [
  { id: 'dokumen', title: 'Susun dokumen pengkajian', hint: '13 bagian format asuhan keperawatan; tanpa diagnosis. Perawat memeriksa dan mengedit.',
    build: (t) => `Susun dokumen pengkajian dari transkrip fiktif/anonim berikut:\n\n${t}` },
  { id: 'ringkas', title: 'Ringkas percakapan', hint: 'Ringkasan singkat isi percakapan; tanpa diagnosis dan saran obat.',
    build: (t) => `Ringkas transkrip berikut tanpa diagnosis dan tanpa saran obat:\n\n${t}` },
  { id: 'apa-adanya', title: 'Kirim apa adanya', hint: 'Teks dikirim tanpa instruksi tambahan.', build: (t) => t },
];

/** Dialog pilihan saat transkrip dikirim. Resolve ke teks akhir, atau null bila dibatalkan. */
export function chooseTranscriptAction(text) {
  return new Promise((resolve) => {
    const dialog = h(`<dialog class="model-sheet" aria-labelledby="choice-title">
      <div class="sheet-heading"><div><span class="eyebrow">TRANSKRIP TERDETEKSI</span><h2 id="choice-title">Mau diapakan?</h2></div></div>
      <p style="margin:8px 0 14px;font-size:13px;opacity:.8">Pesanmu terlihat seperti percakapan perawat–pasien. Pilih tindakannya.</p>
      <div class="choice-list" style="display:grid;gap:10px"></div>
      <button type="button" class="btn btn-outline" data-cancel style="margin-top:12px">Batal</button>
    </dialog>`);
    const list = dialog.querySelector('.choice-list');
    let result = null;
    CHOICES.forEach((c, i) => {
      const b = h(`<button type="button" class="btn ${i === 0 ? 'btn-primary' : 'btn-outline'}" style="flex-direction:column;align-items:flex-start;text-align:left;gap:2px">
        <span></span><small style="font-weight:400;opacity:.85"></small></button>`);
      b.querySelector('span').textContent = c.title;
      b.querySelector('small').textContent = c.hint;
      b.onclick = () => { result = c.build(text); dialog.close(); };
      list.appendChild(b);
    });
    dialog.querySelector('[data-cancel]').onclick = () => dialog.close();
    dialog.addEventListener('close', () => { dialog.remove(); resolve(result); });
    document.body.appendChild(dialog);
    dialog.showModal();
  });
}
