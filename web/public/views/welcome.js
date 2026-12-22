import { h, logoSvg, icon } from '../ui.js';
import { sb } from '../db.js';
import { navigate } from '../router.js';
import { requestWorkspaceMode } from '../workspace-mode.js';
import { markPendingHomeTutorial } from '../home-tutorial.js';

export default async function render(root) {
  let step = 1;
  let chosenMode = 'umum';
  let experienceLevel = 'pemula';
  let disposed = false;

  const el = h(`
    <div class="page nw-account-setup">
      <style>
        .nw-account-setup {
          min-height: 0;
          max-width: 520px;
          margin: 0 auto;
          padding-block: clamp(12px, 5vh, 48px);
          display: flex;
          flex-direction: column;
          gap: 24px;
        }
        .nw-w-head {
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 12px;
        }
        .nw-w-brand {
          display: flex;
          align-items: center;
          gap: 10px;
          min-width: 0;
        }
        .nw-w-brand strong {
          display: block;
          font-size: 15px;
          letter-spacing: .05em;
          line-height: 1.1;
        }
        .nw-w-brand span {
          display: block;
          font-size: 11px;
          color: var(--ink-muted);
          margin-top: 2px;
        }
        .nw-w-progress {
          display: flex;
          align-items: center;
          gap: 6px;
          flex-shrink: 0;
        }
        .nw-w-bar {
          width: 18px;
          height: 4px;
          border-radius: 999px;
          background: var(--line);
          transition: background .2s ease, width .2s ease;
        }
        .nw-w-bar.is-active {
          width: 26px;
          background: var(--accent);
        }
        .nw-w-bar.is-done {
          background: var(--accent);
          opacity: .55;
        }
        .nw-w-card {
          background: var(--surface);
          border: 1px solid var(--line);
          border-radius: var(--radius-lg);
          padding: clamp(18px, 4vw, 30px);
          box-shadow: 0 12px 40px rgba(40,35,25,.04);
          animation: nw-w-in .18s ease;
        }
        .nw-w-card h1 {
          margin: 10px 0 10px;
          font-size: clamp(23px, 5vw, 28px);
          line-height: 1.25;
          letter-spacing: -.02em;
          text-wrap: balance;
        }
        .nw-w-sub {
          margin: 0 0 24px;
          font-size: 13.5px;
          line-height: 1.55;
          color: var(--ink-muted);
        }
        .nw-w-options {
          display: grid;
          gap: 12px;
        }
        .nw-w-opt {
          display: flex;
          align-items: flex-start;
          gap: 12px;
          width: 100%;
          padding: 15px 14px;
          text-align: left;
          background: var(--surface);
          border: 1px solid var(--line);
          border-radius: var(--radius);
          box-shadow: none;
          transition: border-color .16s ease, background .16s ease, transform .12s ease;
        }
        .nw-w-opt:active {
          transform: translateY(1px);
          background: var(--surface-sunken);
        }
        .nw-w-opt:hover, .nw-w-opt:focus-visible {
          border-color: var(--accent);
          background: var(--accent-tint);
        }
        .nw-w-opt.is-picked {
          border-color: var(--accent);
          background: var(--accent-tint);
        }
        .nw-w-ico {
          width: 36px;
          height: 36px;
          border-radius: 13px;
          border: 0;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
          color: var(--ink);
        }
        .nw-w-ico--butter { background: var(--butter); }
        .nw-w-ico--mint { background: var(--mint); }
        .nw-w-ico--sky { background: var(--sky); }
        .nw-w-ico--lilac { background: var(--lilac); }
        .nw-w-copy { flex: 1; min-width: 0; }
        .nw-w-copy strong {
          display: block;
          font-size: 15px;
          line-height: 1.3;
          color: var(--ink);
        }
        .nw-w-copy p {
          margin: 4px 0 0;
          font-size: 12.5px;
          line-height: 1.48;
          color: var(--ink-muted);
        }
        .nw-w-copy .nw-w-description { display:block; margin-top:6px; font-size:13px; line-height:1.55; color:var(--ink-muted); }
        .nw-w-help { margin:18px 0 0; padding-top:16px; border-top:1px solid var(--line); color:var(--ink-muted); font-size:12px; line-height:1.6; }
        @media(max-width:359px) {
          .nw-w-opt { padding:14px 10px; gap:9px; }
          .nw-w-arrow { display:none; }
          .nw-w-brand span { font-size:10px; }
        }
        .nw-w-tag {
          display: inline-block;
          margin-top: 8px;
          padding: 3px 9px;
          border-radius: 999px;
          background: var(--surface-sunken);
          border: 1px solid var(--line);
          font-size: 11px;
          font-weight: 600;
          color: var(--ink);
        }
        .nw-w-arrow {
          align-self: center;
          font-size: 18px;
          color: var(--accent-ink);
          flex-shrink: 0;
        }
        .nw-w-back {
          display: inline-flex;
          align-items: center;
          gap: 6px;
          margin-top: 14px;
          padding: 8px 4px;
          font-size: 13px;
          font-weight: 600;
          color: var(--accent-ink);
        }
        .nw-w-stage {
          text-align: center;
          padding: 32px 22px;
        }
        .nw-w-logo {
          display: inline-flex;
          padding: 16px;
          border-radius: 22px;
          background: var(--mint);
          border: 1.5px solid var(--line-strong);
          box-shadow: var(--shadow);
          animation: nw-w-pulse 2s ease-in-out infinite;
        }
        .nw-w-stage h1 {
          margin: 18px 0 8px;
          font-size: 24px;
        }
        .nw-w-msg {
          margin: 0 auto;
          max-width: 300px;
          font-size: 14px;
          min-height: 24px;
          color: var(--ink-muted);
          transition: opacity .25s ease;
        }
        .nw-w-meter {
          width: 100%;
          max-width: 220px;
          height: 6px;
          margin: 22px auto 0;
          border-radius: 999px;
          background: var(--surface-sunken);
          border: 1px solid var(--line);
          overflow: hidden;
        }
        .nw-w-meter-fill {
          width: 32%;
          height: 100%;
          border-radius: 999px;
          background: var(--accent);
          transition: width .45s ease;
        }
        @keyframes nw-w-in {
          from { opacity: .65; transform: translateY(6px); }
          to { opacity: 1; transform: none; }
        }
        @keyframes nw-w-pulse {
          0%, 100% { transform: scale(1); }
          50% { transform: scale(1.04); }
        }
        @media (prefers-reduced-motion: reduce) {
          .nw-w-card, .nw-w-logo { animation: none; }
        }
      </style>
      <div class="nw-w-head" id="w-head">
        <div class="nw-w-brand">
          ${logoSvg(38)}
          <div>
            <strong>NAWALA</strong>
            <span>Mari siapkan ruang Anda</span>
          </div>
        </div>
        <div class="nw-w-progress" id="w-progress" aria-hidden="true"></div>
      </div>
      <div id="welcome-host"></div>
    </div>
  `);
  root.appendChild(el);
  const headEl = el.querySelector('#w-head');
  const progressEl = el.querySelector('#w-progress');
  const host = el.querySelector('#welcome-host');

  function syncProgress(currentStep) {
    progressEl.innerHTML = [1, 2].map((n) => {
      const cls = n === currentStep ? 'is-active' : n < currentStep ? 'is-done' : '';
      return `<span class="nw-w-bar ${cls}"></span>`;
    }).join('');
  }

  function renderStep1() {
    headEl.hidden = false;
    syncProgress(1);
    host.innerHTML = `
      <div class="nw-w-card">
        <span class="eyebrow">LANGKAH 1 DARI 2</span>
        <h1>Untuk apa Anda memakai NAWALA?</h1>
        <p class="nw-w-sub">Pilih ruang yang sesuai dengan kebutuhan Anda.</p>
        <div class="nw-w-options">
          <button type="button" class="nw-w-opt" data-pick="umum">
            <span class="nw-w-ico nw-w-ico--butter">${logoSvg(36)}</span>
            <span class="nw-w-copy">
              <strong>Kebutuhan sehari-hari</strong>
              <span class="nw-w-description">Tanya AI, cari ide, dan ringkas bacaan dalam ruang Umum.</span>
            </span>
            <span class="nw-w-arrow" aria-hidden="true">→</span>
          </button>
          <button type="button" class="nw-w-opt" data-pick="medis">
            <span class="nw-w-ico nw-w-ico--mint">${logoSvg(36, 'medis')}</span>
            <span class="nw-w-copy">
              <strong>Layanan kesehatan</strong>
              <span class="nw-w-description">Dokumentasikan percakapan perawat-pasien dan gunakan Papan Komunikasi.</span>
            </span>
            <span class="nw-w-arrow" aria-hidden="true">→</span>
          </button>
        </div>
        <p class="nw-w-help">Ruang Umum langsung tersedia. Akses Medis dan perubahan ruang kerja memerlukan persetujuan admin.</p>
      </div>`;
    host.querySelectorAll('[data-pick]').forEach((b) => {
      b.onclick = () => {
        chosenMode = b.dataset.pick;
        step = 2;
        renderStep2();
      };
    });
  }

  function renderStep2() {
    headEl.hidden = false;
    syncProgress(2);
    host.innerHTML = `
      <div class="nw-w-card">
        <span class="eyebrow">LANGKAH 2 DARI 2</span>
        <h1>Sudah pernah memakai asisten AI?</h1>
        <p class="nw-w-sub">Kenali NAWALA sesuai pengalaman Anda.</p>
        <div class="nw-w-options">
          <button type="button" class="nw-w-opt" data-exp="pemula">
            <span class="nw-w-ico nw-w-ico--sky">${icon('spark')}</span>
            <span class="nw-w-copy">
              <strong>Baru mulai</strong>
              <span class="nw-w-description">Belum pernah atau baru sesekali mencoba asisten AI.</span>
            </span>
            <span class="nw-w-arrow" aria-hidden="true">→</span>
          </button>
          <button type="button" class="nw-w-opt" data-exp="terbiasa">
            <span class="nw-w-ico nw-w-ico--lilac">${icon('layers')}</span>
            <span class="nw-w-copy">
              <strong>Sudah terbiasa</strong>
              <span class="nw-w-description">Sering memakai AI untuk berdiskusi, merangkum, atau menyusun catatan.</span>
            </span>
            <span class="nw-w-arrow" aria-hidden="true">→</span>
          </button>
        </div>
        <button type="button" class="nw-w-back" id="w-back">← Kembali ke langkah 1</button>
      </div>`;
    host.querySelector('#w-back').onclick = () => {
      step = 1;
      renderStep1();
    };
    host.querySelectorAll('[data-exp]').forEach((b) => {
      b.onclick = () => {
        experienceLevel = b.dataset.exp;
        runWelcomeAnimation();
      };
    });
  }

  async function runWelcomeAnimation() {
    headEl.hidden = true;
    host.innerHTML = `
      <div class="nw-w-card nw-w-stage">
        <div class="nw-w-logo">${logoSvg(68, chosenMode)}</div>
        <h1>Selamat datang di NAWALA</h1>
        <p class="nw-w-msg" id="welcome-msg">Menyiapkan ruang kerja untuk Anda…</p>
        <div class="nw-w-meter" aria-hidden="true">
          <div class="nw-w-meter-fill" id="welcome-fill"></div>
        </div>
      </div>`;
    const msgEl = host.querySelector('#welcome-msg');
    const fillEl = host.querySelector('#welcome-fill');

    const savePromise = (async () => {
      await requestWorkspaceMode(chosenMode);
      const { error } = await sb.auth.updateUser({
        data: { experience_level: experienceLevel, onboarded: true, home_tutorial_done: false },
      });
      if (error) throw error;
      try { localStorage.removeItem('nawala.pending_welcome'); } catch { /* ignore */ }
      markPendingHomeTutorial();
      return null;
    })().catch((error) => error);

    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    await wait(900);
    if (disposed) return;
    fillEl.style.width = '68%';
    msgEl.style.opacity = '0';
    await wait(200);
    if (disposed) return;
    msgEl.textContent = chosenMode === 'medis'
      ? 'Mengajukan ruang kerja medis kepada admin…'
      : 'Menyiapkan asisten chat & catatan harian…';
    msgEl.style.opacity = '1';

    const [saveError] = await Promise.all([savePromise, wait(1000)]);
    if (disposed) return;
    if (saveError) {
      msgEl.textContent = saveError.message || 'Belum dapat menyimpan pilihan.';
      const retry = h('<button class="btn btn-outline">Kembali ke Pengaturan</button>');
      retry.onclick = () => navigate('/settings');
      msgEl.after(retry);
      return;
    }
    fillEl.style.width = '100%';
    msgEl.textContent = chosenMode === 'medis' ? 'Pilihan tersimpan. Mode aktif mengikuti persetujuan admin.' : 'Semuanya siap! Membuka beranda…';
    await wait(500);
    if (!disposed) navigate('/home');
  }

  renderStep1();
  return { dispose() { disposed = true; } };
}
