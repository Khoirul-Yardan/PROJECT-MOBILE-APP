import { h, logoSvg } from '../ui.js';
import { sb } from '../db.js';
import { navigate } from '../router.js';
import { setWorkspaceMode } from '../workspace-mode.js';

export default async function render(root) {
  let step = 1;
  let chosenMode = 'umum';
  let experienceLevel = 'pemula';
  let disposed = false;

  const el = h(`
    <div class="page welcome-page" style="min-height:85vh;display:grid;place-items:center;padding:24px 16px;">
      <style>
        .welcome-card { width:100%; max-width:460px; padding:28px 24px; animation: welcome-fade .35s ease; }
        .welcome-stage { text-align:center; max-width:420px; animation: welcome-fade .5s ease; }
        .welcome-logo { display:inline-block; animation: welcome-pulse 2.2s ease-in-out infinite; }
        .welcome-title { font-size:26px; margin:16px 0 8px; animation: welcome-rise .6s ease; }
        .welcome-sub { font-size:14px; color:var(--ink-muted); min-height:22px; transition:opacity .35s ease; }
        .welcome-dots { display:flex; justify-content:center; gap:6px; margin-top:20px; }
        .welcome-dots i { width:7px; height:7px; border-radius:50%; background:var(--accent); opacity:.35; animation: welcome-dot 1.2s infinite ease-in-out; }
        .welcome-dots i:nth-child(2) { animation-delay:.2s; }
        .welcome-dots i:nth-child(3) { animation-delay:.4s; }
        @keyframes welcome-fade { from { opacity:0; transform:translateY(8px); } to { opacity:1; transform:none; } }
        @keyframes welcome-rise { from { opacity:0; transform:translateY(14px); } to { opacity:1; transform:none; } }
        @keyframes welcome-pulse { 0%,100% { transform:scale(1); } 50% { transform:scale(1.06); } }
        @keyframes welcome-dot { 0%,80%,100% { opacity:.3; transform:scale(.9); } 40% { opacity:1; transform:scale(1.2); } }
      </style>
      <div id="welcome-host" style="width:100%;display:grid;place-items:center;"></div>
    </div>
  `);
  root.appendChild(el);
  const host = el.querySelector('#welcome-host');

  function renderStep1() {
    host.innerHTML = `
      <div class="card welcome-card">
        <span class="eyebrow">LANGKAH 1 DARI 2</span>
        <h1 style="margin:6px 0 6px;font-size:22px;">Kenalan sebentar</h1>
        <p class="muted small" style="margin:0 0 16px;">Aktivitas Anda saat ini lebih dekat ke mana?</p>
        <div style="display:grid;gap:10px;">
          <button type="button" class="card tappable" data-pick="umum" style="text-align:left;padding:14px;">
            <strong style="display:block;font-size:15px;">Pekerjaan umum, studi, atau pribadi</strong>
            <span class="muted small" style="display:block;margin-top:3px;">Untuk diskusi ide, menulis, dan bantuan harian.</span>
          </button>
          <button type="button" class="card tappable" data-pick="medis" style="text-align:left;padding:14px;">
            <strong style="display:block;font-size:15px;">Layanan kesehatan / fasilitas medis</strong>
            <span class="muted small" style="display:block;margin-top:3px;">Untuk mendukung pencatatan dan komunikasi di layanan kesehatan.</span>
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
    host.innerHTML = `
      <div class="card welcome-card">
        <span class="eyebrow">LANGKAH 2 DARI 2</span>
        <h1 style="margin:6px 0 6px;font-size:22px;">Pengalaman Anda</h1>
        <p class="muted small" style="margin:0 0 16px;">Apakah Anda pernah memakai asisten AI atau aplikasi pencatat sebelumnya?</p>
        <div style="display:grid;gap:10px;">
          <button type="button" class="card tappable" data-exp="pemula" style="text-align:left;padding:14px;">
            <strong style="display:block;font-size:15px;">Baru mencoba / sesekali</strong>
            <span class="muted small" style="display:block;margin-top:3px;">Ingin tampilan yang ringkas dan mudah diikuti.</span>
          </button>
          <button type="button" class="card tappable" data-exp="terbiasa" style="text-align:left;padding:14px;">
            <strong style="display:block;font-size:15px;">Sudah terbiasa</strong>
            <span class="muted small" style="display:block;margin-top:3px;">Sering memakai untuk merangkum dan menyusun catatan.</span>
          </button>
        </div>
        <button type="button" class="btn-text" id="w-back" style="margin-top:12px;">← Kembali</button>
      </div>`;
    host.querySelector('#w-back').onclick = () => { step = 1; renderStep1(); };
    host.querySelectorAll('[data-exp]').forEach((b) => {
      b.onclick = () => {
        experienceLevel = b.dataset.exp;
        runWelcomeAnimation();
      };
    });
  }

  async function runWelcomeAnimation() {
    host.innerHTML = `
      <div class="welcome-stage">
        <div class="welcome-logo">${logoSvg(76)}</div>
        <h1 class="welcome-title">Selamat datang di NAWALA</h1>
        <p class="welcome-sub" id="welcome-msg">Menyiapkan ruang kerja untuk Anda…</p>
        <div class="welcome-dots" aria-hidden="true"><i></i><i></i><i></i></div>
      </div>`;
    const msgEl = host.querySelector('#welcome-msg');

    const savePromise = (async () => {
      try { localStorage.removeItem('nawala.pending_welcome'); } catch { /* ignore */ }
      await setWorkspaceMode(chosenMode, { syncRemote: false, syncRag: true });
      await sb.auth.updateUser({
        data: { workspace_mode: chosenMode, experience_level: experienceLevel, onboarded: true },
      }).catch(() => {});
    })();

    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    await wait(1100);
    if (disposed) return;
    msgEl.style.opacity = '0';
    await wait(220);
    if (disposed) return;
    msgEl.textContent = chosenMode === 'medis'
      ? 'Menyesuaikan alat pencatatan & dokumentasi…'
      : 'Menyiapkan asisten chat & catatan harian…';
    msgEl.style.opacity = '1';

    await Promise.all([savePromise, wait(1200)]);
    if (disposed) return;
    msgEl.textContent = 'Semuanya siap!';
    await wait(550);
    if (!disposed) navigate('/home');
  }

  renderStep1();
  return { dispose() { disposed = true; } };
}

