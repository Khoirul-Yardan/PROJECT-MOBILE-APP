import { createTool } from '@mastra/core/tools';
import { z } from 'zod';

// Menu sistem yang boleh dibuka dari Chat. Daftar putih: /login dan /p (tampilan
// pasien) sengaja tidak ada. Rute mengikuti web/public/app.js.
export const menus = {
  beranda: { rute: '/home', arti: 'Beranda NAWALA' },
  chat: { rute: '/chat', arti: 'Chat dengan agent/AI' },
  riwayat: { rute: '/history', arti: 'Riwayat percakapan' },
  bot: { rute: '/bots', arti: 'Daftar bot, termasuk Bot BPJS dan Anamnesis Terpandu' },
  tinjau_bpjs: { rute: '/bpjs', arti: 'Dokumentasi & Riwayat (hasil Bot BPJS, Anamnesis Terpandu, Papan Komunikasi)' },
  papan_komunikasi: { rute: '/papan-komunikasi', arti: 'Papan komunikasi' },
  vpn: { rute: '/vpn', arti: 'VPN' },
  terminal: { rute: '/terminal', arti: 'Terminal' },
  pengaturan: { rute: '/settings', arti: 'Pengaturan' },
  profil: { rute: '/settings/profile', arti: 'Profil akun' },
  kunci_api: { rute: '/settings/apikeys', arti: 'Kunci API dan koneksi agent' },
  aktivitas: { rute: '/settings/activity', arti: 'Aktivitas akun' },
} as const;
export type MenuId = keyof typeof menus;

// Penanda di akhir balasan. Web (Chat) membacanya, membuang dari tampilan, lalu
// berpindah halaman hanya bila rute ada di daftar putihnya sendiri.
export const markerFor = (rute: string) => `[[aihub-buka:${rute}]]`;

export const bukaMenuTool = createTool({
  id: 'buka_menu',
  description: 'Buka salah satu menu sistem NAWALA untuk pengguna. Menu: '
    + Object.entries(menus).map(([id, m]) => `${id} (${m.arti})`).join('; ') + '. Pakai saat pengguna meminta membuka/pindah ke suatu halaman.',
  inputSchema: z.object({ menu: z.enum(Object.keys(menus) as [MenuId, ...MenuId[]]) }),
  outputSchema: z.object({ rute: z.string(), pesan: z.string() }),
  execute: async ({ menu }) => ({ rute: menus[menu].rute, pesan: `Menu ${menus[menu].arti} akan dibuka.` }),
});

// Cermin bagian PENGKAJIAN dari app/lib/services/bpjs_format.dart (K-017).
// Bila format di Dart berubah, ubah di sini juga.
export const pengkajianBagian = [
  'Keluhan utama', 'Riwayat penyakit sekarang', 'Riwayat penyakit dahulu', 'Riwayat penyakit keluarga dan lingkungan',
  'Nutrisi / metabolisme', 'Eliminasi', 'Aktivitas', 'Istirahat / tidur', 'Kebersihan diri', 'Kebiasaan merokok / alkohol',
  'Obat yang sudah digunakan (menurut pasien)', 'Data subjektif (pernyataan pasien)', 'Belum tergali dalam percakapan',
];
export const pengkajianAturan = [
  'Isi hanya dari transkrip yang diberikan pengguna; bila tidak dibicarakan tulis persis "Tidak disebutkan dalam percakapan."',
  'Pertahankan angka, penyangkalan ("tidak", "belum") dan ketidakpastian ("kurang tahu") apa adanya.',
  'Bila pembicara mengoreksi diri, tulis nilai akhir dan sebut koreksinya.',
  'DILARANG menetapkan diagnosis medis/keperawatan, menyimpulkan penyebab, atau menyarankan obat/tindakan.',
  'Jangan mengarang pemeriksaan fisik, tanda vital, atau hasil laboratorium. Identitas, pemeriksaan fisik, penunjang, diagnosa keperawatan dan perencanaan dibiarkan kosong untuk perawat.',
  'Tampilkan transkrip asli di bawah dokumen agar dapat diaudit, dan ingatkan bahwa perawat perlu memeriksa dan mengedit sebelum dibagikan.',
];

export const susunDokumenTool = createTool({
  id: 'susun_dokumen',
  description: 'Ambil kerangka dokumentasi pengkajian (format asuhan keperawatan) dan aturan pengisiannya. Pakai hanya bila pengguna eksplisit meminta transkrip perawat-pasien (hasil STT) ditata menjadi dokumen. Setelah mendapat kerangka, isi sendiri dari transkrip pengguna.',
  inputSchema: z.object({ format: z.enum(['pengkajian']).default('pengkajian') }),
  outputSchema: z.object({ bagian: z.array(z.string()), aturan: z.array(z.string()) }),
  execute: async () => ({ bagian: pengkajianBagian, aturan: pengkajianAturan }),
});

export const sistemTools = { buka_menu: bukaMenuTool, susun_dokumen: susunDokumenTool };

type Step = { toolResults?: Array<{ payload?: { toolName?: string; result?: { rute?: string } }; toolName?: string; result?: { rute?: string } }> };
/** Penanda navigasi dari panggilan buka_menu pada satu balasan agent (maks. satu). */
export function navigationMarker(result: { toolResults?: Step['toolResults']; steps?: Step[] }) {
  const all = [...(result.toolResults ?? []), ...(result.steps ?? []).flatMap((s) => s.toolResults ?? [])];
  for (const item of all) {
    const name = item.payload?.toolName ?? item.toolName;
    const rute = item.payload?.result?.rute ?? item.result?.rute;
    if (name === 'buka_menu' && Object.values(menus).some((m) => m.rute === rute)) return markerFor(rute!);
  }
  return '';
}

// Perintah buka-menu yang jelas dijalankan langsung (tanpa LLM): cepat dan tidak
// bergantung pada kepatuhan format model. Hanya cocok bila SELURUH sisa kalimat
// adalah nama/alias satu menu; kalimat bebas tetap diserahkan ke agent.
const aliases: Record<MenuId, string[]> = {
  beranda: ['beranda', 'home', 'halaman utama'], chat: ['chat', 'obrolan'], riwayat: ['riwayat', 'riwayat chat', 'history'],
  bot: ['bot', 'bots', 'bot bpjs', 'anamnesis', 'anamnesis terpandu'], tinjau_bpjs: ['tinjau bpjs', 'review bpjs', 'hasil bpjs', 'dokumentasi', 'dokumentasi dan riwayat', 'dokumentasi & riwayat', 'riwayat bpjs'],
  papan_komunikasi: ['papan komunikasi', 'papan'], vpn: ['vpn'], terminal: ['terminal'],
  pengaturan: ['pengaturan', 'settings', 'setting'], profil: ['profil', 'akun', 'akun saya'],
  kunci_api: ['kunci api', 'api key', 'koneksi agent', 'provider'], aktivitas: ['aktivitas'],
};
const openVerb = /^(?:tolong\s+)?(?:bukakan|buka|pindah\s+ke|pergi\s+ke|masuk\s+ke|tampilkan|ke)\s+/;

export function matchMenuCommand(text: string): { menu: MenuId; rute: string; arti: string } | null {
  let s = text.toLowerCase().replace(/[.!?,]/g, ' ').replace(/\s+/g, ' ').trim();
  if (!openVerb.test(s)) return null;
  s = s.replace(openVerb, '').replace(/^(?:menu|halaman|layar)\s+/, '').replace(/\s+(?:dong|ya|saja|aja|sekarang|nawala)$/, '').trim();
  const hit = (Object.keys(aliases) as MenuId[]).find((id) => aliases[id].includes(s));
  return hit ? { menu: hit, rute: menus[hit].rute, arti: menus[hit].arti } : null;
}
