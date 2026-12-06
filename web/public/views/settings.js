import { h, icon, initial, escapeHtml, pageIntro, toast } from '../ui.js';
import { currentUser, signOut } from '../db.js';
import { navigate } from '../router.js';
import { MODES, getWorkspaceMode, setWorkspaceMode } from '../workspace-mode.js';

const TILES = [
  { icon: 'document', title: 'Dokumentasi &amp; Riwayat', subtitle: 'Lihat dan ekspor dokumentasi sesi.', go: '/bpjs', medisOnly: true },
  { icon: 'spark', title: 'Basis Pengetahuan (RAG)', subtitle: 'Pilih rujukan Perawat atau Dokter untuk Chat.', go: '/settings/rag', medisOnly: true },
  { icon: 'lock', title: 'API &amp; Agent', subtitle: 'Kelola asisten yang terhubung.', go: '/settings/apikeys' },
  { icon: 'layers', title: 'Server MCP', subtitle: 'Hubungkan tool eksternal via Model Context Protocol.', go: '/settings/mcp' },
  { icon: 'shield', title: 'VPN', subtitle: 'Kelola koneksi dan akses aman.', go: '/vpn' },
  { icon: 'layers', title: 'Terminal', subtitle: 'Akses server lewat SSH setelah VPN tersambung.', go: '/terminal' },
  { icon: 'document', title: 'Log Aktivitas', subtitle: 'Lihat aktivitas terbaru.', go: '/settings/activity' },
  { icon: 'users', title: 'Akun', subtitle: 'Informasi akun dan akses masuk.', go: '/settings/profile' },
];

export default async function render(root) {
  const user = await currentUser();
  let mode = getWorkspaceMode(user);
  const themes = window.aiHubTheme.catalog;
  const el = h(`
    <div class="page settings-page">
      <div class="topbar"><h1>Pengaturan</h1></div>
      <button class="account-strip" id="account-link"><span class="avatar">${escapeHtml(initial(user?.email))}</span><span class="grow"><strong>Akun pribadimu</strong><span>${escapeHtml(user?.email ?? '')}</span></span><span aria-hidden="true">↗</span></button>
      <section class="card" style="margin-bottom:16px;" aria-labelledby="mode-title">
        <h3 id="mode-title" style="margin:0 0 4px;">Mode ruang kerja</h3>
        <p class="muted small" style="margin:0 0 10px;">Sesuaikan tampilan Beranda dan menu navigasi dengan kebutuhanmu.</p>
        <div style="display:grid;gap:8px;">
          ${MODES.map((m) => `<button type="button" class="card tappable row" data-mode="${m.id}" aria-pressed="${String(m.id === mode)}" style="padding:10px 12px;text-align:left;justify-content:space-between;">
            <span><strong style="display:block;font-size:14px;">${m.title}</strong><small class="muted">${m.description}</small></span>
            <span class="pill ${m.id === mode ? 'pill--ok' : ''}" data-mode-pill>${m.id === mode ? 'Aktif' : 'Pilih'}</span>
          </button>`).join('')}
        </div>
      </section>
      <h2 class="section-title">Atur sesuai caramu</h2>
      <div id="tiles" class="settings-menu"></div>
      <section class="card theme-panel" aria-labelledby="theme-title">
        <h3 id="theme-title">Tema tampilan</h3>
        <p>Ketuk desain pilihanmu. Setiap tema membawa suasana, susunan beranda, dan gaya menu yang berbeda.</p>
        <div class="theme-gallery" role="group" aria-label="Pratinjau desain tema">
          ${themes.map((theme) => `<button type="button" class="theme-option" data-choice="${theme.id}" aria-pressed="false">
            <span class="theme-preview" data-theme="${theme.id}" aria-hidden="true"><span class="preview-heading">Aa</span><span class="preview-card"><i></i><i></i></span><span class="preview-button"></span><span class="preview-nav"><i></i><i></i><i></i></span></span>
            <strong>${theme.name}</strong><span class="theme-description">${theme.description}</span><span class="theme-selected" aria-hidden="true">Terpilih</span>
          </button>`).join('')}
        </div>
        <p class="field-hint">Tema berlaku pada halaman utama aplikasi. Layar perekaman tetap menggunakan tampilan bawaan.</p>
        <p id="theme-status" class="field-hint" role="status">Pilihan disimpan di perangkat ini.</p>
      </section>
      <button id="logout" class="btn btn-danger-outline" style="margin-top:8px;">Keluar</button>
      <p class="app-signature">NAWALA <span>Ruang untuk ide &amp; pekerjaanmu.</span></p>
    </div>
  `);
  root.appendChild(el);
  el.querySelector('.topbar').after(pageIntro('Ruangmu, caramu.', 'Kelola asisten, koneksi, dan akun dalam satu tempat.', { label: 'PERSONALISASI', tone: 'intro-lilac' }));
  el.querySelector('#account-link').onclick = () => navigate('/settings/profile');

  const tilesEl = el.querySelector('#tiles');
  const syncTheme = () => {
    const current = window.aiHubTheme.current();
    el.querySelectorAll('[data-choice]').forEach((button) => {
      button.setAttribute('aria-pressed', String(button.dataset.choice === current));
    });
  };
  syncTheme();
  const chooseTheme = (value) => {
    const saved = window.aiHubTheme.set(value);
    syncTheme();
    el.querySelector('#theme-status').textContent = saved
      ? `Tema ${themes.find((theme) => theme.id === window.aiHubTheme.current()).name} diterapkan dan disimpan.`
      : 'Tema diterapkan sementara. Penyimpanan perangkat tidak tersedia.';
  };
  el.querySelectorAll('[data-choice]').forEach((button) => {
    button.onclick = () => chooseTheme(button.dataset.choice);
  });
  const renderTiles = () => {
    tilesEl.replaceChildren();
    TILES.filter((t) => mode === 'medis' || !t.medisOnly).forEach((t) => {
      const card = h(`
        <button type="button" class="settings-item row">
          <div class="feature-icon">${icon(t.icon)}</div>
          <div style="flex:1;">
            <div class="item-title">${t.title}</div>
            <div class="muted small">${t.subtitle}</div>
          </div>
          <span aria-hidden="true">›</span>
        </button>
      `);
      card.onclick = () => navigate(t.go);
      tilesEl.appendChild(card);
    });
  };
  renderTiles();

  el.querySelectorAll('[data-mode]').forEach((btn) => {
    btn.onclick = async () => {
      mode = await setWorkspaceMode(btn.dataset.mode);
      el.querySelectorAll('[data-mode]').forEach((b) => {
        const active = b.dataset.mode === mode;
        b.setAttribute('aria-pressed', String(active));
        const pill = b.querySelector('[data-mode-pill]');
        pill.className = `pill ${active ? 'pill--ok' : ''}`;
        pill.textContent = active ? 'Aktif' : 'Pilih';
      });
      renderTiles();
      toast(`Mode ${mode === 'umum' ? 'Penggunaan Umum' : 'Tenaga Medis / RS'} aktif.`);
    };
  });

  el.querySelector('#logout').onclick = async () => {
    await signOut();
    navigate('/login');
  };
}
