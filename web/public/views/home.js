import { h, icon, escapeHtml, initial, logoSvg, nawalaCompanion } from '../ui.js';
import { myProfile, fetchNurseBpjsSessions, watchBpjsSessions } from '../db.js';
import { Native } from '../bridge.js';
import { navigate } from '../router.js';
import { getWorkspaceMode, workspaceRequest, requestWorkspaceMode } from '../workspace-mode.js';
import { startHomeTutorial, shouldStartHomeTutorial } from '../home-tutorial.js';

const STATUS_LABEL = {
  recording: 'Merekam',
  processing: 'Diproses',
  siap_dikirim: 'Siap Dikirim',
  terkirim: 'Sudah Dikirim',
};

function fmtTime(iso) {
  return new Date(iso).toLocaleString('id-ID', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
}

export default async function render(root, user) {
  const mode = getWorkspaceMode(user);
  const request = workspaceRequest(user);
  const waiting = mode === 'umum' && request?.mode === 'medis' && request.status === 'pending';
  if (mode !== 'medis') {
    const panel = h(`<div class="page"><section class="card">
      ${logoSvg(60)}<h1>Akses perawat</h1>${nawalaCompanion('hero')}
      <p role="status">${waiting ? 'Pengajuan sedang ditinjau admin.' : request?.status === 'rejected' ? 'Pengajuan ditolak. Hubungi admin untuk klarifikasi.' : 'Ajukan akses untuk mulai mendokumentasikan percakapan pasien.'}</p>
      <button class="btn btn-primary">${waiting ? 'Periksa status' : 'Ajukan akses perawat'}</button>
      <p><a href="#/settings">Lainnya dan pengaturan akun</a></p>
    </section></div>`);
    root.append(panel);
    panel.querySelector('button').onclick = async event => {
      if (waiting) return location.reload();
      const button = event.currentTarget;
      button.disabled = true;
      try {
        await requestWorkspaceMode('medis');
        location.reload();
      } catch {
        panel.querySelector('[role=status]').textContent = 'Periksa koneksi atau hubungi admin untuk memeriksa pengajuan.';
        button.disabled = false;
      }
    };
    return;
  }
  const name = user?.email?.split('@')[0] || 'Perawat';
  const hour = new Date().getHours();
  const greeting = hour < 11 ? 'Selamat pagi' : hour < 15 ? 'Selamat siang' : hour < 18 ? 'Selamat sore' : 'Selamat malam';

  const el = h(`
    <div class="page home-page">
      <div class="topbar">
        <h1 class="home-brand">${logoSvg(48, mode)}<span><span class="wordmark">NAWALA</span><span class="home-brand-sub">Perawat</span></span></h1>
        <div class="row" style="gap:6px;">
          <button type="button" class="icon-button" id="home-tutorial-btn" aria-label="Panduan beranda" title="Panduan beranda">${icon('help')}<span>Panduan</span></button>
          <button type="button" class="icon-button" data-go="/settings/activity" aria-label="Lihat aktivitas">${icon('bell')}</button>
          <button type="button" class="avatar" data-go="/settings/profile" aria-label="Buka profil">${escapeHtml(initial(name))}</button>
        </div>
      </div>
      <section class="home-greeting">
        <div>
          <p class="greeting-line">${greeting},</p>
          <h2>${escapeHtml(name)}</h2>
          <p class="muted small">${Native.attached ? 'Rekam percakapan perawat–pasien, lalu tinjau draf sebelum dibagikan.' : 'Bantu pasien menyampaikan kebutuhan atau periksa catatan sebelumnya.'}</p>
        </div>
        ${nawalaCompanion('hero')}
      </section>

      <div class="collection-heading"><h2>Pilih kegiatan</h2></div>
      <div id="home-actions"></div>
      <div id="home-overview" class="row"></div>
      <div class="row-between">
        <h2 class="section-title" style="margin:0;">Catatan terbaru</h2>
        <button class="btn-text" data-go="/bpjs">Lihat semua</button>
      </div>
      <div id="home-recent" aria-live="polite"><p class="muted small">Memuat...</p></div>
    </div>`);
  root.appendChild(el);
  el.querySelectorAll('[data-go]').forEach((button) => {
    button.onclick = () => navigate(button.dataset.go);
  });

  const desktop = matchMedia('(min-width:1024px)');
  function updateHeading() {
    el.querySelector('.wordmark').textContent = desktop.matches ? 'Beranda' : 'NAWALA';
  }
  updateHeading();
  desktop.addEventListener('change', updateHeading);
  const overviewEl = el.querySelector('#home-overview');
  const actionsEl = el.querySelector('#home-actions');
  const recentEl = el.querySelector('#home-recent');
  const tutorialBtn = el.querySelector('#home-tutorial-btn');
  let disposed = false;
  myProfile(user).then(profile => {
    if (disposed || !profile?.display_name) return;
    el.querySelector('.home-greeting h2').textContent = profile.display_name;
    el.querySelector('.avatar').textContent = initial(profile.display_name);
  }).catch(() => {});
  let tutorialCtrl = null;

  function openTutorial() {
    if (disposed) return;
    tutorialCtrl?.dispose?.();
    tutorialCtrl = startHomeTutorial({ user });
  }

  function maybeAutoStartTutorial() {
    if (disposed) return;
    const query = location.hash.split('?')[1] || '';
    const requested = new URLSearchParams(query).get('tutorial') === '1';
    if (!requested && !shouldStartHomeTutorial(user)) return;
    if (requested) {
      try { history.replaceState(null, '', '#/home'); } catch { /* ignore */ }
    }
    requestAnimationFrame(() => {
      if (!disposed) openTutorial();
    });
  }

  tutorialBtn.onclick = openTutorial;

  function action(id, mark, title, detail, open) {
    const button = h(`<button type="button" class="card task" id="${id}">
      <div class="task-main"><span class="feature-icon">${icon(mark)}</span>
      <span><strong>${title}</strong><span class="task-detail">${detail}</span></span></div>
      <span aria-hidden="true">${open ? '›' : icon('lock')}</span></button>`);
    button.disabled = !open;
    button.onclick = open;
    actionsEl.append(button);
  }
  function board() {
    action('quick-papan', 'chat', 'Papan Komunikasi', 'Pasien memilih gambar untuk menyampaikan kebutuhan.', () => navigate('/papan-komunikasi'));
  }
  if (!Native.attached) {
    board();
    action('quick-notes', 'document', 'Catatan pasien', 'Cari, periksa, dan perbaiki draf.', () => navigate('/bpjs'));
    actionsEl.append(h('<h3 class="android-only">Khusus aplikasi Android</h3>'));
  }
  action('quick-record', 'document', 'Bot Dokumentasi Anamnesis', 'Rekam percakapan dengan izin pasien.', Native.attached ? () => Native.openBotBpjs() : null);
  if (Native.attached) board();
  action('quick-anamnesis', 'bot', 'Bot Voice Transkrip', 'Aplikasi bertanya dan mencatat jawaban pasien.', Native.attached ? () => Native.openAnamnesisTerpandu() : null);

  async function refreshMedis() {
    const sessions = await fetchNurseBpjsSessions().catch(() => null);
    if (disposed) return;
    if (!sessions) {
      recentEl.textContent = 'Catatan belum dapat dimuat. Periksa koneksi Anda.';
      return;
    }
    const readyCount = sessions.filter((s) => s.status === 'siap_dikirim').length;
    const sentCount = sessions.filter((s) => s.status === 'terkirim').length;
    overviewEl.innerHTML = `
      <span><b>${readyCount}</b> siap dikirim</span>
      <span><b>${sentCount}</b> sudah dikirim</span>`;

    recentEl.replaceChildren();
    if (!sessions.length) {
      recentEl.appendChild(h('<div class="empty-state">Belum ada dokumentasi sesi. Untuk merekam, buka Bot Dokumentasi Anamnesis di aplikasi Android.</div>'));
      return;
    }
    for (const s of sessions.slice(0, 3)) {
      const label = STATUS_LABEL[s.status] || s.status || 'Sesi';
      const tone = s.status === 'terkirim' ? 'pill--ok' : 'pill--warn';
      const item = h(`
        <button type="button" class="card tappable row" style="width:100%;text-align:left;margin-top:8px;">
          <span class="feature-icon">${icon('document')}</span>
          <div class="grow">
            <strong style="display:block;">Pasien: ${escapeHtml(s.pasien_nama || '-')}</strong>
            <span class="muted small">Tujuan: ${escapeHtml(s.dokter_nama || 'Dokter')} · ${escapeHtml(fmtTime(s.created_at))}</span>
          </div>
          <span class="pill ${tone}">${escapeHtml(label)}</span>
        </button>`);
      item.onclick = () => navigate('/bpjs');
      recentEl.appendChild(item);
    }
  }

  refreshMedis();
  const unwatch = watchBpjsSessions(() => refreshMedis());
  maybeAutoStartTutorial();
  return { dispose() { disposed = true; desktop.removeEventListener('change', updateHeading); unwatch(); } };
}
