import { h, logoSvg, icon } from '../ui.js';
import { sb } from '../db.js';
import { navigate } from '../router.js';
import { requestWorkspaceMode } from '../workspace-mode.js';

export default async function render(root) {
  let step = 1;
  let chosenMode = 'umum';
  let experienceLevel = 'pemula';
  let disposed = false;

  const el = h(`
    <div class="page nw-welcome">
      <style>
        .nw-welcome {
          min-height: calc(100dvh - 56px);
          max-width: 480px;
          margin: 0 auto;
          display: flex;
          flex-direction: column;
          justify-content: center;
          gap: 16px;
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
        }
        .nw-w-bar {
          width: 28px;
          height: 6px;
          border-radius: 999px;
          background: var(--line);
          transition: background .2s ease, width .2s ease;
        }
        .nw-w-bar.is-active {
          width: 38px;
          background: var(--accent);
        }
        .nw-w-bar.is-done {
          background: var(--accent);
          opacity: .55;
        }
        .nw-w-card {
          background: var(--surface);
          border: 1.5px solid var(--line-strong);
          border-radius: var(--radius-lg);
          padding: 24px 20px;
          box-shadow: var(--shadow);
          animation: nw-w-in .18s ease;
        }
        .nw-w-card h1 {
          margin: 6px 0 6px;
          font-size: 22px;
          line-height: 1.25;
          letter-spacing: -.02em;
        }
        .nw-w-sub {
          margin: 0 0 18px;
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
          gap: 14px;
          width: 100%;
          padding: 15px 14px;
          text-align: left;
          background: var(--surface);
          border: 1.5px solid var(--line-strong);
          border-radius: var(--radius);
          box-shadow: var(--shadow);
          transition: border-color .16s ease, background .16s ease, transform .12s ease;
        }
        .nw-w-opt:active {
          transform: translateY(1px);
          background: var(--surface-sunken);
        }
        .nw-w-opt.is-picked {
          border-color: var(--accent);
          background: var(--accent-tint);
        }
        .nw-w-ico {
          width: 44px;
          height: 44px;
          border-radius: 13px;
          border: 1px solid var(--line-strong);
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
            <span>Penyiapan singkat akun baru</span>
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
        <h1>Pilih fokus penggunaan Anda</h1>
        <p class="nw-w-sub">Akun baru dimulai dengan ruang kerja Umum. Pilihan Medis diajukan kepada admin; perubahan berikutnya juga memerlukan persetujuan.</p>
        <div class="nw-w-options">
          <button type="button" class="nw-w-opt" data-pick="umum">
            <span class="nw-w-ico nw-w-ico--butter">${icon('chat')}</span>
            <span class="nw-w-copy">
              <strong>Penggunaan umum &amp; harian</strong>
              <p>Tanya jawab AI, cari ide, ringkas bacaan, dan bantu tugas sehari-hari dengan tampilan simpel.</p>
              <span class="nw-w-tag">Cocok untuk umum &amp; pelajar</span>
            </span>
            <span class="nw-w-arrow" aria-hidden="true">→</span>
          </button>
          <button type="button" class="nw-w-opt" data-pick="medis">
            <span class="nw-w-ico nw-w-ico--mint">${icon('document')}</span>
            <span class="nw-w-copy">
              <strong>Layanan kesehatan / medis</strong>
              <p>Rekam percakapan perawat dan pasien menjadi draf dokumentasi rapi serta akses Papan Komunikasi.</p>
              <span class="nw-w-tag">Cocok untuk perawat &amp; klinik</span>
            </span>
            <span class="nw-w-arrow" aria-hidden="true">→</span>
          </button>
        </div>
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
        <h1>Seberapa sering memakai asisten AI?</h1>
        <p class="nw-w-sub">Membantu kami menyiapkan pengalaman awal yang paling nyaman untuk Anda.</p>
        <div class="nw-w-options">
          <button type="button" class="nw-w-opt" data-exp="pemula">
            <span class="nw-w-ico nw-w-ico--sky">${icon('spark')}</span>
            <span class="nw-w-copy">
              <strong>Baru mencoba atau sesekali</strong>
              <p>Mengutamakan tampilan yang ringkas, jelas, dan mudah langsung diikuti.</p>
            </span>
            <span class="nw-w-arrow" aria-hidden="true">→</span>
          </button>
          <button type="button" class="nw-w-opt" data-exp="terbiasa">
            <span class="nw-w-ico nw-w-ico--lilac">${icon('layers')}</span>
            <span class="nw-w-copy">
              <strong>Sudah terbiasa</strong>
              <p>Sering memakai AI untuk merangkum, berdiskusi, dan menyusun catatan cepat.</p>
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
        <div class="nw-w-logo">${logoSvg(68)}</div>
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
        data: { experience_level: experienceLevel, onboarded: true },
      });
      if (error) throw error;
      try { localStorage.removeItem('nawala.pending_welcome'); } catch { /* ignore */ }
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
