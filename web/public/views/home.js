import { h, icon, escapeHtml, initial, logoSvg, nawalaCompanion } from '../ui.js';
import { myProfile, fetchNurseBpjsSessions, watchBpjsSessions } from '../db.js';
import { listConversations } from '../chat-history.js';
import { Native } from '../bridge.js';
import { navigate } from '../router.js';
import { getWorkspaceMode, workspaceRequest } from '../workspace-mode.js';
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
  const name = user?.email?.split('@')[0] || 'Pengguna';
  const hour = new Date().getHours();
  const greeting = hour < 11 ? 'Selamat pagi' : hour < 15 ? 'Selamat siang' : hour < 18 ? 'Selamat sore' : 'Selamat malam';

  const el = h(`
    <div class="page home-page">
      <div class="topbar">
        <h1 class="home-brand">${logoSvg(48, mode)}<span><span class="wordmark">NAWALA</span><span class="home-brand-sub">${mode === 'umum' ? 'Mode Umum' : 'Mode Medis / RS'}</span></span></h1>
        <div class="row" style="gap:6px;">
          <button type="button" class="icon-button" id="home-tutorial-btn" aria-label="Panduan beranda" title="Panduan beranda">${icon('help')}</button>
          <button type="button" class="icon-button" data-go="/settings/activity" aria-label="Lihat aktivitas">${icon('bell')}</button>
          <button type="button" class="avatar" data-go="/settings/profile" aria-label="Buka profil">${escapeHtml(initial(name))}</button>
        </div>
      </div>
      ${waiting ? `<button class="btn btn-outline" data-go="/settings" style="width:100%;height:auto;white-space:normal;margin-bottom:12px">
        ${logoSvg(32, 'medis')} Akses Medis menunggu persetujuan admin. Lihat status
      </button>` : ''}
      <section class="home-greeting">
        <div>
          <p class="greeting-line">${greeting},</p>
          <h2>${escapeHtml(name)}</h2>
          <p class="muted small">${mode === 'umum' ? 'Tanya jawab, cari ide, dan lanjutkan obrolan AI Anda di satu tempat.' : 'Rekam percakapan perawat–pasien, lalu tinjau draf sebelum dibagikan.'}</p>
        </div>
        ${nawalaCompanion(mode === 'medis' ? 'hero' : 'laptop')}
      </section>
      <div id="home-overview" class="row" style="gap:10px;margin-bottom:18px;"></div>
      <div class="collection-heading"><h2>${mode === 'umum' ? 'Mulai cepat' : 'Mulai dokumentasi'}</h2>${mode === 'umum' ? '<span class="collection-note">Langsung tanya AI.</span>' : ''}</div>
      <div id="home-actions" style="display:grid;gap:10px;margin-bottom:22px;"></div>
      <div class="row-between">
        <h2 class="section-title" style="margin:0;">${mode === 'umum' ? 'Obrolan AI terakhir' : 'Dokumentasi pasien terbaru'}</h2>
        <button class="btn-text" data-go="${mode === 'umum' ? '/history' : '/bpjs'}">Lihat semua</button>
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
    tutorialCtrl = startHomeTutorial({ mode, user });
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

  if (mode === 'umum') {
    const startChat = h(`
      <button type="button" class="card tappable row" style="text-align:left;justify-content:space-between;">
        <div class="row"><span class="feature-icon tone-blue">${icon('chat')}</span><div><strong>Mulai Chat Baru</strong><p class="muted small" style="margin:2px 0 0;">Tanya jawab atau diskusi ide dengan AI.</p></div></div>
        <span aria-hidden="true">→</span>
      </button>`);
    startChat.onclick = () => navigate('/chat');
    actionsEl.appendChild(startChat);

    listConversations().catch(() => []).then(convs => {
      if (disposed) return;

      overviewEl.innerHTML = `
        <button type="button" class="card tappable grow" data-ov="/history" style="text-align:left;padding:14px;">
          <strong style="display:block;font-size:13px;">Obrolan tersimpan</strong>
          <span class="muted small" style="display:block;margin-top:2px;">Riwayat diskusi AI Anda</span>
          <strong style="display:block;font-size:20px;margin-top:8px;">${convs.length} obrolan</strong>
        </button>
        <button type="button" class="card tappable grow" data-ov="/chat" style="text-align:left;padding:14px;">
          <strong style="display:block;font-size:13px;">Asisten AI</strong>
          <span class="muted small" style="display:block;margin-top:2px;">Siap menjawab pertanyaan</span>
          <strong style="display:block;font-size:15px;margin-top:10px;">Buka Chat ↗</strong>
        </button>`;
      overviewEl.querySelectorAll('[data-ov]').forEach((b) => { b.onclick = () => navigate(b.dataset.ov); });

      recentEl.replaceChildren();
      if (!convs.length) {
        recentEl.appendChild(h('<div class="empty-state">Belum ada obrolan. Ketuk "Mulai Chat Baru" untuk memulai.</div>'));
      } else {
        for (const c of convs.slice(0, 3)) {
          const item = h(`
            <button type="button" class="card tappable row" style="width:100%;text-align:left;margin-top:8px;">
              <span class="feature-icon tone-blue">${icon('chat')}</span>
              <div class="grow">
                <strong style="display:block;">${escapeHtml(c.label)}</strong>
                <span class="muted small">${escapeHtml((c.lastMessage || '').slice(0, 70))}</span>
              </div>
              <span class="muted small">${escapeHtml(fmtTime(c.lastAt))}</span>
            </button>`);
          item.onclick = () => navigate(`/chat?provider=${encodeURIComponent(c.id)}&session=${encodeURIComponent(c.sessionId)}`);
          recentEl.appendChild(item);
        }
      }
    });
    maybeAutoStartTutorial();
    return { dispose() { disposed = true; } };
  }

  // Mode Tenaga Medis / RS
  const quickBpjs = h(`
    <button type="button" class="card tappable row" style="text-align:left;justify-content:space-between;">
      <div class="row"><img class="quick-art" src="assets/medis-bpjs.png" alt=""><div><strong>Rekam percakapan</strong><p class="muted small" style="margin:2px 0 0;">Bot BPJS membuat transkrip dan draf catatan.</p></div></div>
      <span aria-hidden="true">→</span>
    </button>`);
  quickBpjs.onclick = () => Native.openBotBpjs();

  const quickRow = h(`
    <div class="row" style="gap:10px;">
      <button type="button" class="card tappable grow" id="quick-anamnesis" style="text-align:left;padding:12px 14px;">
        <img class="quick-art" src="assets/medis-anamnesis.png" alt=""><strong>Anamnesis Terpandu</strong>
        <p class="muted small" style="margin:2px 0 0;">Panduan tanya-jawab keluhan lewat suara</p>
      </button>
      <button type="button" class="card tappable grow" id="quick-papan" style="text-align:left;padding:12px 14px;">
        <img class="quick-art" src="assets/medis-papan.png" alt=""><strong>Papan Komunikasi Pasien</strong>
        <p class="muted small" style="margin:2px 0 0;">Pasien sentuh keluhan jika sulit bicara</p>
      </button>
    </div>`);
  quickRow.querySelector('#quick-anamnesis').onclick = () => Native.openAnamnesisTerpandu();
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
      recentEl.appendChild(h('<div class="empty-state">Belum ada dokumentasi sesi. Ketuk "Rekam percakapan" untuk memulai.</div>'));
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
