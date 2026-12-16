import { h } from './ui.js';
import { sb } from './db.js';
import { navigate } from './router.js';
import { workspaceRequest } from './workspace-mode.js';

const PENDING_KEY = 'nawala.pending_home_tutorial';
let activeTutorial = null;

const ANIM_LABELS = {
  menyapa: 'Menyapa',
  menunjuk: 'Memandu',
  berhasil: 'Siap!',
  berpikir: 'Menjelaskan',
};

function doneStorageKey(user) {
  return `nawala.home_tutorial_done.${user?.id || 'anon'}`;
}

export function markPendingHomeTutorial() {
  try { localStorage.setItem(PENDING_KEY, '1'); } catch { /* ignore */ }
}

export function shouldStartHomeTutorial(user) {
  if (activeTutorial) return false;
  try {
    if (localStorage.getItem(PENDING_KEY) === '1') return true;
  } catch { /* ignore */ }
  if (user?.user_metadata?.home_tutorial_done === false) {
    try {
      return localStorage.getItem(doneStorageKey(user)) !== '1';
    } catch {
      return true;
    }
  }
  return false;
}

async function markHomeTutorialDone(user) {
  try {
    localStorage.removeItem(PENDING_KEY);
    localStorage.setItem(doneStorageKey(user), '1');
  } catch { /* ignore */ }
  if (user?.id) {
    await sb.auth.updateUser({ data: { home_tutorial_done: true } }).catch(() => {});
  }
}

function buildSteps(mode, user) {
  const req = workspaceRequest(user);
  const medisPending = mode === 'umum' && req?.mode === 'medis' && req?.status === 'pending';

  if (mode === 'medis') {
    return [
      {
        anim: 'menyapa',
        target: '.home-greeting',
        title: 'Selamat datang di Ruang Medis NAWALA',
        body: 'Halo! Aku NAWALA, pemandumu di sini. Beranda ini dirancang untuk membantu perawat mencatat percakapan pasien dengan cepat dan tetap teraudit.',
      },
      {
        anim: 'menunjuk',
        target: '#home-actions',
        title: 'Mulai rekam atau bantu pasien bicara',
        body: 'Gunakan Bot BPJS untuk merekam percakapan perawat–pasien, Anamnesis Terpandu untuk tanya-jawab suara terstandar, atau Papan Komunikasi untuk pasien yang sulit bicara.',
      },
      {
        anim: 'berpikir',
        target: '#home-overview',
        title: 'Pantau status draf dokumentasi',
        body: 'Lihat jumlah sesi yang Siap Dikirim dan Sudah Dikirim. Transkrip asli selalu tersimpan agar bisa kamu periksa dan edit sebelum dibagikan.',
      },
      {
        anim: 'menunjuk',
        target: '.web-nav',
        title: 'Berpindah menu dengan cepat',
        body: 'Menu navigasi membawamu ke Beranda, Bot (alat klinis), Dokumentasi (tinjau & ekspor hasil), Chat AI, dan Lainnya.',
      },
      {
        anim: 'berpikir',
        target: '.web-nav [data-path="/settings"]',
        title: 'Pengaturan, API Key, & tema',
        body: 'Buka Lainnya untuk mengatur API Key pribadi, koneksi VPN, memilih tema tampilan, atau memutar ulang panduan ini kapan saja.',
      },
      {
        anim: 'berhasil',
        target: '#home-actions',
        title: 'Semua sudah siap!',
        body: 'Kamu siap memakai Ruang Medis NAWALA. Ingat, hasil AI adalah draf pendukung dokumentasi yang tetap kamu tinjau bersama transkrip aslinya.',
        doneLabel: 'Selesai & Mulai',
      },
    ];
  }

  return [
    {
      anim: 'menyapa',
      target: '.home-greeting',
      title: 'Selamat datang di Beranda NAWALA',
      body: 'Halo! Aku NAWALA, pemandu pertamamu. Di halaman Beranda ini kamu bisa melihat ringkasan aktivitas dan langsung mulai memakai asisten AI.',
      note: medisPending
        ? 'Pengajuan Mode Medis kamu sedang menunggu persetujuan admin. Sambil menunggu, seluruh fitur Mode Umum sudah siap digunakan.'
        : '',
    },
    {
      anim: 'menunjuk',
      target: '#home-actions',
      title: 'Mulai obrolan AI pertamamu',
      body: 'Ketuk Mulai Chat Baru di sini untuk langsung bertanya, merangkum bacaan, menerjemahkan teks, atau mencari ide.',
    },
    {
      anim: 'berpikir',
      target: '#home-overview',
      title: 'Ringkasan & obrolan terakhir',
      body: 'Kartu ini menampilkan jumlah obrolan tersimpan. Daftar di bawahnya memudahkanmu melanjutkan percakapan terakhir tanpa mencari ulang.',
    },
    {
      anim: 'menunjuk',
      target: '.web-nav',
      title: 'Navigasi utama aplikasi',
      body: 'Gunakan menu ini untuk berpindah antara Beranda, Chat AI, Riwayat obrolan, dan Lainnya (pengaturan).',
    },
    {
      anim: 'berpikir',
      target: '.web-nav [data-path="/settings"]',
      title: 'Atur tema, API Key, & profil',
      body: 'Masuk ke Lainnya bila ingin mengganti tema tampilan, memasang API Key pribadi (opsional), atau mengajukan perubahan mode ruang kerja.',
    },
    {
      anim: 'berhasil',
      target: '#home-actions',
      title: 'Panduan selesai, yuk mulai!',
      body: 'Sekarang kamu sudah mengenal semua bagian utama Beranda. Kamu bisa memutar ulang panduan ini kapan saja lewat ikon tanda tanya di kanan atas.',
      doneLabel: 'Selesai',
      ctaLabel: 'Mulai Chat →',
      ctaPath: '/chat',
    },
  ];
}

function findVisibleTarget(selector) {
  if (!selector) return null;
  const target = document.querySelector(selector);
  if (!target) return null;
  const rect = target.getBoundingClientRect();
  return rect.width > 0 && rect.height > 0 ? target : null;
}

function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

export function startHomeTutorial({ mode = 'umum', user = null } = {}) {
  activeTutorial?.dispose();
  const existing = document.getElementById('nw-home-tutorial');
  if (existing) existing.remove();

  const steps = buildSteps(mode, user);
  // The guide belongs to the application, so it survives disposal of Home.
  const destinations = mode === 'medis'
    ? ['/home', '/bots', '/bpjs', '/settings', '/vpn', '/home']
    : ['/home', '/chat', '/history', '/settings', '/vpn', '/home'];
  steps.forEach((step, i) => { step.path = destinations[i]; });
  steps[1].target = '#app .topbar';
  steps[1].body = mode === 'medis'
    ? 'Di halaman Bot, pilih rekaman percakapan perawat-pasien, Anamnesis Terpandu, atau Papan Komunikasi. Panduan ini tidak memulai rekaman.'
    : 'Ini halaman Chat AI. Pilih asisten, tulis pertanyaan, lalu kirim saat kamu siap. Panduan ini tidak mengirim pesan.';
  steps[2].target = '#app .topbar';
  steps[2].title = mode === 'medis' ? 'Tinjau dokumentasi pasien' : 'Buka kembali riwayat chat';
  steps[2].body = mode === 'medis'
    ? 'Buka sesi untuk memeriksa transkrip asli dan menyunting draf sebelum dibagikan. Verifikasi dokter dilakukan di luar aplikasi.'
    : 'Halaman Riwayat menyimpan daftar obrolan. Pilih obrolan untuk melanjutkannya.';
  steps[3].target = '#app .topbar';
  steps[3].title = 'Pengaturan aplikasi';
  steps[3].body = 'Di Lainnya kamu bisa mengatur profil, tema, API Key pribadi, dan memutar ulang panduan aplikasi.';
  steps[4].target = '#app .topbar';
  steps[4].title = 'VPN dan Terminal SSH';
  steps[4].body = 'Tambahkan profil server milikmu sebelum menghubungkan VPN. Terminal SSH membuka sesi ke server. Koneksi asli tersedia di Android; panduan ini tidak menghubungkan apa pun.';
  steps[5].body = 'Kamu sudah menjelajahi halaman utama. Panduan dapat diputar ulang lewat tombol bantuan di Beranda atau menu Lainnya.';
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let stepIndex = 0;
  let closed = false;
  let motionPaused = reducedMotion.matches;
  let rafId = 0;
  let scrollTimer = 0;

  const layer = h(`
    <div id="nw-home-tutorial" class="nw-tut-layer" role="dialog" aria-modal="true" aria-labelledby="nw-tut-title">
      <div class="nw-tut-backdrop" aria-hidden="true"></div>
      <div class="nw-tut-spotlight" id="nw-tut-spot" hidden></div>
      <section class="nw-tut-card" id="nw-tut-card">
        <div class="nw-tut-stage">
          <button type="button" class="nw-tut-motion" id="nw-tut-motion" aria-pressed="true" aria-label="Jeda animasi maskot" title="Jeda animasi maskot">⏸</button>
          <div class="nw-tut-avatar-wrap">
            <div class="nw-guide-sprite" id="nw-tut-sprite" data-anim="menyapa" aria-hidden="true"></div>
            <span class="nw-guide-shadow" aria-hidden="true"></span>
          </div>
          <span class="nw-tut-mood" id="nw-tut-mood">Menyapa</span>
        </div>
        <div class="nw-tut-content">
          <div class="nw-tut-head">
            <span class="nw-tut-step" id="nw-tut-step">LANGKAH 1 DARI ${steps.length}</span>
            <button type="button" class="nw-tut-skip" id="nw-tut-skip">Lewati</button>
          </div>
          <h3 class="nw-tut-title" id="nw-tut-title"></h3>
          <p class="nw-tut-body" id="nw-tut-body"></p>
          <p class="nw-tut-note" id="nw-tut-note" hidden></p>
          <div class="nw-tut-dots" id="nw-tut-dots" aria-hidden="true"></div>
          <div class="nw-tut-actions">
            <button type="button" class="btn btn-outline nw-tut-prev" id="nw-tut-prev" hidden>← Kembali</button>
            <button type="button" class="btn btn-outline nw-tut-cta" id="nw-tut-cta" hidden></button>
            <button type="button" class="btn btn-primary nw-tut-next" id="nw-tut-next">Lanjut →</button>
          </div>
        </div>
      </section>
    </div>
  `);
  document.body.appendChild(layer);

  const backdropEl = layer.querySelector('.nw-tut-backdrop');
  const spotEl = layer.querySelector('#nw-tut-spot');
  const cardEl = layer.querySelector('#nw-tut-card');
  const spriteEl = layer.querySelector('#nw-tut-sprite');
  const moodEl = layer.querySelector('#nw-tut-mood');
  const motionBtn = layer.querySelector('#nw-tut-motion');
  const stepEl = layer.querySelector('#nw-tut-step');
  const titleEl = layer.querySelector('#nw-tut-title');
  const bodyEl = layer.querySelector('#nw-tut-body');
  const noteEl = layer.querySelector('#nw-tut-note');
  const dotsEl = layer.querySelector('#nw-tut-dots');
  const skipBtn = layer.querySelector('#nw-tut-skip');
  const prevBtn = layer.querySelector('#nw-tut-prev');
  const ctaBtn = layer.querySelector('#nw-tut-cta');
  const nextBtn = layer.querySelector('#nw-tut-next');

  function syncMotionUI() {
    const paused = motionPaused || reducedMotion.matches;
    layer.classList.toggle('is-motion-paused', paused);
    motionBtn.disabled = reducedMotion.matches;
    motionBtn.setAttribute('aria-pressed', String(!paused));
    motionBtn.textContent = paused ? '▶' : '⏸';
    motionBtn.setAttribute('aria-label', paused ? 'Putar animasi maskot' : 'Jeda animasi maskot');
    motionBtn.title = paused ? 'Putar animasi maskot' : 'Jeda animasi maskot';
  }

  function restartSprite(anim) {
    spriteEl.dataset.anim = anim;
    moodEl.textContent = ANIM_LABELS[anim] || 'Memandu';
    if (!layer.classList.contains('is-motion-paused')) {
      spriteEl.style.animation = 'none';
      void spriteEl.offsetWidth;
      spriteEl.style.animation = '';
    }
  }

  function positionElements() {
    if (closed) return;
    const step = steps[stepIndex];
    const target = findVisibleTarget(step.target);
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const margin = vw < 420 ? 10 : 16;

    cardEl.style.width = `${Math.min(vw - margin * 2, vw >= 900 ? 480 : 430)}px`;
    const cardW = cardEl.offsetWidth;
    const cardH = cardEl.offsetHeight;

    if (!target) {
      spotEl.hidden = true;
      backdropEl.hidden = false;
      cardEl.style.left = `${Math.round((vw - cardW) / 2)}px`;
      cardEl.style.top = `${Math.round(clamp((vh - cardH) / 2, margin, vh - cardH - margin))}px`;
      return;
    }

    const r = target.getBoundingClientRect();
    const pad = 6;
    const sx = clamp(r.left - pad, 4, vw - 12);
    const sy = clamp(r.top - pad, 4, vh - 12);
    const sw = clamp(r.width + pad * 2, 24, vw - sx - 4);
    const sh = clamp(r.height + pad * 2, 24, vh - sy - 4);

    spotEl.hidden = false;
    backdropEl.hidden = true;
    spotEl.style.left = `${Math.round(sx)}px`;
    spotEl.style.top = `${Math.round(sy)}px`;
    spotEl.style.width = `${Math.round(sw)}px`;
    spotEl.style.height = `${Math.round(sh)}px`;

    // On desktop, place card beside the fixed left navigation rail when highlighting nav items.
    if (vw >= 1024 && target.closest('.web-nav')) {
      const navRect = document.querySelector('.web-nav')?.getBoundingClientRect() || r;
      const left = clamp(navRect.right + 20, margin, vw - cardW - margin);
      const top = clamp(r.top - 16, margin, vh - cardH - margin);
      cardEl.style.left = `${Math.round(left)}px`;
      cardEl.style.top = `${Math.round(top)}px`;
      return;
    }

    const spaceBelow = vh - (sy + sh) - margin;
    const spaceAbove = sy - margin;
    let top;
    if (spaceBelow >= cardH + 12) {
      top = sy + sh + 12;
    } else if (spaceAbove >= cardH + 12) {
      top = sy - cardH - 12;
    } else if (spaceBelow >= spaceAbove) {
      top = vh - cardH - margin;
    } else {
      top = margin;
    }

    const desiredLeft = vw >= 1024 ? r.left + (r.width - cardW) / 2 : (vw - cardW) / 2;
    const left = clamp(desiredLeft, margin, vw - cardW - margin);
    cardEl.style.left = `${Math.round(left)}px`;
    cardEl.style.top = `${Math.round(clamp(top, margin, vh - cardH - margin))}px`;
  }

  function schedulePosition() {
    cancelAnimationFrame(rafId);
    rafId = requestAnimationFrame(positionElements);
  }

  function renderStep() {
    if (closed) return;
    const step = steps[stepIndex];
    if (location.hash.slice(1).split('?')[0] !== step.path) {
      nextBtn.disabled = prevBtn.disabled = true;
      navigate(step.path);
      return;
    }
    nextBtn.disabled = prevBtn.disabled = false;
    const total = steps.length;
    const isLast = stepIndex === total - 1;

    stepEl.textContent = `LANGKAH ${stepIndex + 1} DARI ${total}`;
    titleEl.textContent = step.title;
    bodyEl.textContent = step.body;
    if (step.note) {
      noteEl.textContent = step.note;
      noteEl.hidden = false;
    } else {
      noteEl.textContent = '';
      noteEl.hidden = true;
    }
    restartSprite(step.anim);

    dotsEl.innerHTML = steps
      .map((_, i) => `<span class="nw-tut-dot${i === stepIndex ? ' is-active' : i < stepIndex ? ' is-done' : ''}"></span>`)
      .join('');

    prevBtn.hidden = stepIndex === 0;
    nextBtn.textContent = isLast ? (step.doneLabel || 'Selesai') : 'Lanjut →';
    if (isLast && step.ctaLabel && step.ctaPath) {
      ctaBtn.textContent = step.ctaLabel;
      ctaBtn.hidden = false;
      ctaBtn.onclick = async () => {
        await finish(true);
        navigate(step.ctaPath);
      };
    } else {
      ctaBtn.hidden = true;
      ctaBtn.onclick = null;
    }

    const target = findVisibleTarget(step.target);
    clearTimeout(scrollTimer);
    if (target && !target.closest('.web-nav')) {
      const r = target.getBoundingClientRect();
      const outOfView = r.top < 16 || r.bottom > window.innerHeight - 110;
      if (outOfView) {
        target.scrollIntoView({ behavior: 'instant', block: 'center' });
      }
    }
    positionElements();
    schedulePosition();
  }

  async function finish(persist = true) {
    if (closed) return;
    closed = true;
    disposeListeners();
    layer.remove();
    activeTutorial = null;
    if (persist) await markHomeTutorialDone(user);
  }

  function onKeyDown(event) {
    if (closed) return;
    if (event.key === 'Escape') {
      event.preventDefault();
      finish(true);
    } else if (event.key === 'ArrowRight' && !nextBtn.disabled && stepIndex < steps.length - 1) {
      stepIndex++;
      renderStep();
    } else if (event.key === 'ArrowLeft' && !prevBtn.disabled && stepIndex > 0) {
      stepIndex--;
      renderStep();
    }
  }

  function onReducedChange() {
    motionPaused = reducedMotion.matches;
    syncMotionUI();
  }

  function disposeListeners() {
    window.removeEventListener('nawala:route-ready', onRouteReady);
    cancelAnimationFrame(rafId);
    clearTimeout(scrollTimer);
    window.removeEventListener('resize', schedulePosition);
    window.removeEventListener('scroll', schedulePosition, true);
    window.removeEventListener('keydown', onKeyDown);
    reducedMotion.removeEventListener('change', onReducedChange);
  }

  function onRouteReady(event) {
    if (event.detail.path !== steps[stepIndex].path) { finish(false); return; }
    renderStep();
  }

  motionBtn.onclick = () => {
    if (reducedMotion.matches) return;
    motionPaused = !motionPaused;
    syncMotionUI();
  };
  skipBtn.onclick = () => finish(true);
  prevBtn.onclick = () => {
    if (stepIndex > 0) {
      stepIndex--;
      renderStep();
    }
  };
  nextBtn.onclick = () => {
    if (stepIndex < steps.length - 1) {
      stepIndex++;
      renderStep();
    } else {
      finish(true);
    }
  };

  window.addEventListener('resize', schedulePosition);
  window.addEventListener('nawala:route-ready', onRouteReady);
  window.addEventListener('scroll', schedulePosition, true);
  window.addEventListener('keydown', onKeyDown);
  reducedMotion.addEventListener('change', onReducedChange);

  syncMotionUI();
  renderStep();
  nextBtn.focus({ preventScroll: true });

  activeTutorial = {
    dispose() {
      if (closed) return;
      closed = true;
      disposeListeners();
      layer.remove();
      activeTutorial = null;
    },
  };
  return activeTutorial;
}
