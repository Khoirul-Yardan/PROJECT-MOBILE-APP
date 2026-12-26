import { h, icon, pageIntro, escapeHtml } from '../ui.js';
import { Native } from '../bridge.js';
import { navigate } from '../router.js';
import { illustration } from '../illustrations.js';
import { getRemoteBots } from '../remote-config.js';

// Bot tambahan dari Panel Admin. Teks disisipkan lewat innerHTML di bawah,
// jadi di-escape di sini; target hanya boleh rute internal atau http(s).
function remoteItems() {
  return getRemoteBots().map((b) => {
    const isRoute = b.kind === 'route' && /^\/[a-z0-9\-/]*$/i.test(b.target);
    const isLink = b.kind === 'link' && /^https?:\/\//i.test(b.target);
    if (!isRoute && !isLink) return null;
    return {
      icon: b.icon || 'bot',
      art: 'bot',
      title: escapeHtml(b.title),
      subtitle: escapeHtml(b.subtitle),
      available: true,
      open: () => (isRoute ? navigate(b.target) : window.open(b.target, '_blank', 'noopener')),
    };
  }).filter(Boolean);
}

const ITEMS = [
  {
    icon: 'bot',
    art: 'bot',
    image: 'bpjs',
    androidOnly: true,
    title: 'Bot Dokumentasi Anamnesis',
    subtitle: 'Rekam percakapan dan susun draf catatan.',
    available: true,
    open: () => Native.openBotBpjs(),
  },
  {
    icon: 'chat',
    art: 'providers',
    image: 'papan',
    title: 'Papan Komunikasi',
    subtitle: 'Pasien menyampaikan kebutuhan dengan menyentuh ikon.',
    available: true,
    open: () => navigate('/papan-komunikasi'),
  },
  {
    icon: 'bot',
    art: 'chat',
    image: 'anamnesis',
    androidOnly: true,
    title: 'Bot Voice Transkrip',
    subtitle: 'Aplikasi membacakan pertanyaan dan mencatat jawaban pasien.',
    available: true,
    open: () => Native.openAnamnesisTerpandu(),
  },
];

export default async function render(root) {
  const el = h(`
    <div class="page bots-page">
      <div class="topbar"><h1>Bot Perawat</h1></div>
      <div id="grid" class="agent-grid"></div>
      <button type="button" class="card tappable" id="bpjs-review-link" style="margin-top:14px;text-align:left;">
        <div class="row">
          <span class="feature-icon">${icon('document')}</span>
          <div class="grow">
            <div class="item-title">Dokumentasi &amp; Riwayat</div>
            <div class="muted small">Cari dan periksa semua data: Bot Dokumentasi Anamnesis, Bot Voice Transkrip, dan Papan Komunikasi.</div>
          </div>
        </div>
      </button>
    </div>
  `);
  root.appendChild(el);
  el.querySelector('.topbar').after(pageIntro('Pilih alat', 'Catat percakapan atau bantu pasien menyampaikan kebutuhan.', { art: 'bot', label: 'PENDAMPING PERAWAT', tone: 'intro-mint' }));

  el.querySelector('#bpjs-review-link').onclick = () => navigate('/bpjs');

  const gridEl = el.querySelector('#grid');
  const items = [...ITEMS, ...remoteItems()];
  if (!Native.attached) items.sort((a,b) => Number(!!a.androidOnly) - Number(!!b.androidOnly));
  items.forEach((item) => {
    const needsApp = item.androidOnly && !Native.attached;
    const card = h(`
      <button type="button" class="card tappable agent-card">
        ${item.image ? `<span class="bot-art" data-bot="${item.image}"><img src="assets/bot-perawat.webp" alt="" width="1260" height="420"></span>` : illustration(item.art)}
        <div class="agent-heading">
          <span class="pill ${needsApp ? 'pill--warn' : 'pill--ok'}">${needsApp ? 'Khusus Android' : 'Aktif'}</span>
        </div>
        <h3>${item.title}</h3>
        <p>${item.subtitle}</p>
        <span class="card-action">${needsApp ? 'Tersedia di aplikasi Android' : 'Buka bot ↗'}</span>
      </button>
    `);
    if (needsApp) card.disabled = true;
    else card.onclick = () => openItem(item, el);
    gridEl.appendChild(card);
  });
}

async function openItem(item, el) {
  const detailEl = el.querySelector('#detail') || el.appendChild(h('<div id="detail"></div>'));
  if (!item.available) {
    detailEl.innerHTML = `<p class="small muted" style="margin-top:14px;">${item.title} belum tersedia.</p>`;
    return;
  }
  // Bot Dokumentasi Anamnesis and Bot Voice Transkrip need the microphone (+ TTS) — those stay
  // 100% native for OS-level permission handling and reliable audio, so the
  // web layer just asks the shell to open the native screen. Papan Komunikasi
  // is plain web and simply navigates to its own route.
  detailEl.innerHTML = '';
  await item.open();
}
