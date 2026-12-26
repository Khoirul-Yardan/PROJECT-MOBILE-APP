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
          <button type="button" class="icon-button" id="home-tutorial-btn" aria-label="Panduan beranda" title="Panduan beranda">${icon('help')}</button>
          <button type="button" class="icon-button" data-go="/settings/activity" aria-label="Lihat aktivitas">${icon('bell')}</button>
          <button type="button" class="avatar" data-go="/settings/profile" aria-label="Buka profil">${escapeHtml(initial(name))}</button>
        </div>
      </div>
      <section class="home-greeting">
        <div>
          <p class="greeting-line">${greeting},</p>
          <h2>${escapeHtml(name)}</h2>
          <p class="muted small">${Native.attached ? 'Rekam percakapan perawat–pasien, lalu tinjau draf sebelum dibagikan.' : 'Gunakan Papan Komunikasi atau tinjau catatan pasien. Untuk merekam, gunakan aplikasi Android.'}</p>
        </div>
        ${nawalaCompanion('hero')}
      </section>
      <div id="home-overview" class="row" style="gap:10px;margin-bottom:18px;"></div>
      <div class="collection-heading"><h2>Mulai dokumentasi</h2></div>
      <div id="home-actions" style="display:grid;gap:10px;margin-bottom:22px;"></div>
      <div class="row-between">
        <h2 class="section-title" style="margin:0;">Dokumentasi pasien terbaru</h2>
        <button class="btn-text" data-go="/bpjs">Lihat semua</button>
      </div>
      <div id="home-recent" aria-live="polite"><p class="muted small">Memuat...</p></div>
    </div>`);
  root.appendChild(el);
  el.querySelectorAll('[data-go]').forEach((button) => {
    button.onclick = () => navigate(button.dataset.go);
  });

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

  const quickBpjs = h(`
    <button type="button" class="card tappable row" style="text-align:left;justify-content:space-between;">
      <div class="row"><span class="feature-icon">${icon('document')}</span><div><strong>Bot Dokumentasi Anamnesis</strong><p class="muted small" style="margin:2px 0 0;">Rekam percakapan untuk membuat transkrip dan draf catatan.</p></div></div>
      <span aria-hidden="true">→</span>
    </button>`);
  if (Native.attached) quickBpjs.onclick = () => Native.openBotBpjs();

  const quickRow = h(`
    <div class="row" style="gap:10px;">
      <button type="button" class="card tappable grow" id="quick-anamnesis" style="text-align:left;padding:12px 14px;">
        <span class="feature-icon">${icon('bot')}</span><strong>Bot Voice Transkrip</strong>
        <p class="muted small" style="margin:2px 0 0;">Aplikasi bertanya dan mencatat jawaban pasien.</p>
      </button>
      <button type="button" class="card tappable grow" id="quick-papan" style="text-align:left;padding:12px 14px;">
        <span class="feature-icon">${icon('chat')}</span><strong>Papan Komunikasi Pasien</strong>
        <p class="muted small" style="margin:2px 0 0;">Pasien memilih gambar untuk menyampaikan kebutuhan.</p>
      </button>
    </div>`);
  const guided = quickRow.querySelector('#quick-anamnesis');
  if (Native.attached) guided.onclick = () => Native.openAnamnesisTerpandu();
  else {
    quickBpjs.lastElementChild.remove();
    for (const button of [quickBpjs, guided]) {
      button.disabled = true;
      button.querySelector('p').textContent = 'Khusus aplikasi Android';
    }
  }
  quickRow.querySelector('#quick-papan').onclick = () => navigate('/papan-komunikasi');
  actionsEl.append(quickBpjs, quickRow);

  async function refreshMedis() {
    const sessions = await fetchNurseBpjsSessions().catch(() => []);
    if (disposed) return;
    const readyCount = sessions.filter((s) => s.status === 'siap_dikirim').length;
    const sentCount = sessions.filter((s) => s.status === 'terkirim').length;
    overviewEl.innerHTML = `
      <button type="button" class="card tappable grow session-count" data-ov="/bpjs" style="text-align:left;padding:14px;">
        <strong style="display:block;font-size:13px;">Siap dikirim</strong>
        <span class="muted small" style="display:block;margin-top:2px;">Tinjau dan bagikan</span>
        <strong style="display:block;font-size:20px;margin-top:8px;">${readyCount} sesi</strong>
      </button>
      <button type="button" class="card tappable grow session-count" data-ov="/bpjs" style="text-align:left;padding:14px;">
        <strong style="display:block;font-size:13px;">Sudah dikirim</strong>
        <span class="muted small" style="display:block;margin-top:2px;">Lihat riwayat</span>
        <strong style="display:block;font-size:20px;margin-top:8px;">${sentCount} sesi</strong>
      </button>`;
    overviewEl.querySelectorAll('[data-ov]').forEach((b) => { b.onclick = () => navigate(b.dataset.ov); });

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
  return { dispose() { disposed = true; unwatch(); } };
}
