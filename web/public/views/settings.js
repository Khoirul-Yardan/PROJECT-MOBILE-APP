import { h, icon, initial, escapeHtml, pageIntro, toast } from '../ui.js';
import { currentUser, signOut } from '../db.js';
import { navigate } from '../router.js';
import { MODES, getWorkspaceMode, workspaceRequest, requestWorkspaceMode } from '../workspace-mode.js';

const TILES = [
  { icon: 'document', title: 'Dokumentasi &amp; Riwayat', subtitle: 'Lihat dan ekspor dokumentasi sesi.', go: '/bpjs', medisOnly: true },
  { icon: 'spark', title: 'Basis Pengetahuan (RAG)', subtitle: 'Lihat dan pilih rujukan Chat sesuai ruang kerja.', go: '/settings/rag' },
  { icon: 'lock', title: 'API &amp; Agent', subtitle: 'Kelola asisten yang terhubung.', go: '/settings/apikeys' },
  { icon: 'layers', title: 'Server MCP', subtitle: 'Hubungkan tool eksternal via Model Context Protocol.', go: '/settings/mcp' },
  { icon: 'shield', title: 'VPN &amp; SSH', subtitle: 'Hubungkan VPN atau buka terminal server dari satu tempat.', go: '/vpn' },
  { icon: 'document', title: 'Log Aktivitas', subtitle: 'Lihat aktivitas terbaru.', go: '/settings/activity' },
  { icon: 'help', title: 'Panduan Beranda', subtitle: 'Putar ulang tur pemandu awal NAWALA.', go: '/home?tutorial=1' },
  { icon: 'users', title: 'Akun', subtitle: 'Informasi akun dan akses masuk.', go: '/settings/profile' },
];

export default async function render(root) {
  const user = await currentUser();
  const mode = getWorkspaceMode(user);
  const request = workspaceRequest(user);
  const pending = request?.status === 'pending';
  const themes = window.aiHubTheme.catalog;
  const el = h(`
    <div class="page settings-page">
      <div class="topbar"><h1>Pengaturan</h1></div>
      <button class="account-strip" id="account-link"><span class="avatar">${escapeHtml(initial(user?.email))}</span><span class="grow"><strong>Akun pribadimu</strong><span>${escapeHtml(user?.email ?? '')}</span></span><span aria-hidden="true">↗</span></button>
      <section class="card" style="margin-bottom:16px;" aria-labelledby="mode-title">
        <h3 id="mode-title" style="margin:0 0 4px;">Mode ruang kerja</h3>
        <p><strong>${MODES.find((m) => m.id === mode).title}</strong> <span class="pill pill--ok">Aktif</span></p>
        <p class="muted small">Ruang kerja ditetapkan admin. Ajukan perubahan jika kebutuhan Anda berbeda.</p>
        <p id="workspace-status" class="small" role="status">${request ? escapeHtml(`${{ pending: 'Menunggu persetujuan admin', approved: 'Disetujui admin', rejected: 'Ditolak admin', superseded: 'Mode ditetapkan langsung oleh admin' }[request.status] || 'Sudah ditinjau'} · ${MODES.find((m) => m.id === request.mode).title}`) : ''}</p>
        <form id="workspace-request" style="display:grid;gap:10px;">
          <label class="small" for="requested-mode">Ruang kerja yang diajukan</label>
          <select id="requested-mode" ${pending ? 'disabled' : ''}>${MODES.filter((m) => m.id !== mode).map((m) => `<option value="${m.id}">${m.title}</option>`).join('')}</select>
          <label class="small" for="workspace-reason">Alasan (opsional, tanpa data pasien)</label>
          <input id="workspace-reason" maxlength="300" placeholder="Contoh: diperlukan untuk pekerjaan perawat" ${pending ? 'disabled' : ''}>
          <button class="btn btn-outline" ${pending ? 'disabled' : ''}>${pending ? 'Menunggu admin' : 'Ajukan perubahan'}</button>
        </form>
      </section>
      <h2 class="section-title">Atur sesuai caramu</h2>
      <div id="tiles" class="settings-menu"></div>
      <section class="card theme-panel" aria-labelledby="theme-title">
        <h3 id="theme-title">Tema tampilan</h3>
        <p>Warna disimpan untuk ruang kerja ini. Logo dan maskot mengikuti ruang kerja akun.</p>
        <div class="theme-gallery" role="group" aria-label="Pratinjau desain tema">
          ${themes.map((theme) => `<button type="button" class="theme-option" data-choice="${theme.id}" aria-pressed="false">
            <span class="theme-preview" data-theme="${theme.id}" aria-hidden="true"><span class="preview-heading">Aa</span><span class="preview-card"><i></i><i></i></span><span class="preview-button"></span><span class="preview-nav"><i></i><i></i><i></i></span></span>
            <strong>${theme.name}</strong><span class="theme-description">${theme.description}</span><span class="theme-selected" aria-hidden="true">Terpilih</span>
          </button>`).join('')}
        </div>
        <div class="appearance" role="group" aria-label="Kecerahan tampilan">
          <button class="btn" data-light="light">Terang</button>
          <button class="btn" data-light="dark">Gelap</button>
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
    el.querySelectorAll('[data-light]').forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.light === document.documentElement.dataset.appearance));
    });
    const current = window.aiHubTheme.current();
    el.querySelectorAll('[data-choice]').forEach((button) => {
      button.setAttribute('aria-pressed', String(button.dataset.choice === current));
    });
  };
  syncTheme();
  el.querySelectorAll('[data-light]').forEach(button => {
    button.onclick = () => {
      const saved = window.aiHubTheme.setAppearance(button.dataset.light);
      syncTheme();
      el.querySelector('#theme-status').textContent = saved
        ? `Mode ${button.textContent} disimpan di perangkat ini.`
        : 'Mode diterapkan sementara.';
    };
  });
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

  el.querySelector('#workspace-request').onsubmit = async (event) => {
    event.preventDefault();
    const button = event.currentTarget.querySelector('button');
    button.disabled = true;
    try {
      const saved = await requestWorkspaceMode(el.querySelector('#requested-mode').value, el.querySelector('#workspace-reason').value);
      if (!saved) throw new Error('Mode sudah aktif. Buka ulang Pengaturan.');
      el.querySelector('#workspace-status').textContent = 'Permintaan terkirim. Menunggu persetujuan admin.';
      button.textContent = 'Menunggu admin';
      el.querySelector('#requested-mode').disabled = true;
      el.querySelector('#workspace-reason').disabled = true;
      toast('Permintaan perubahan dikirim ke admin.');
    } catch (error) {
      el.querySelector('#workspace-status').textContent = error.message;
      button.disabled = false;
    }
  };

  el.querySelector('#logout').onclick = async () => {
    await signOut();
    navigate('/login');
  };
}
