import { mascot } from './mascot.js';
import { h } from './ui.js';
import { sb } from './db.js';
import { navigate } from './router.js';
import { menuVisible } from './workspace-mode.js';
import { Native } from './bridge.js';

let activeTutorial = null;

function doneStorageKey(user) {
  return `nawala.home_tutorial_done.${user?.id || 'anon'}`;
}

export function shouldStartHomeTutorial(user) {
  if (activeTutorial) return false;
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
    localStorage.setItem(doneStorageKey(user), '1');
  } catch { /* ignore */ }
  if (user?.id) {
    await sb.auth.updateUser({ data: { home_tutorial_done: true } }).catch(() => {});
  }
}

function buildSteps(user) {
  const nav = path => `.web-nav [data-path="${path}"]`;
  return [
    {path:'/home', target:'.home-greeting', anim:'menyapa',
      title:'Selamat datang, perawat!',
      body:'Di Beranda, pilih kegiatan atau lihat catatan pasien terbaru. Ikuti panduan singkat ini untuk mengenal setiap menu.'},
    {path:'/bots', target:nav('/bots'), anim:'menunjuk',
      title:'Pilih alat di menu Bot',
      body:Native.attached ? 'Rekam percakapan dengan izin pasien di Bot Dokumentasi Anamnesis. Jika pasien sulit bicara, buka Papan Komunikasi.' :
        'Buka Papan Komunikasi dan berikan perangkat kepada pasien untuk memilih gambar. Perekaman tersedia di aplikasi Android.'},
    {path:'/bpjs', target:nav('/bpjs'), anim:'berpikir',
      title:'Periksa catatan pasien',
      body:'Cari nama atau kode pasien di Catatan. Cocokkan draf dengan transkrip asli dan perbaiki sebelum dibagikan.'},
    {path:'/chat', target:nav('/chat'), anim:'obrolan',
      title:'Mulai percakapan di Chat',
      body:'Pilih asisten dan tulis pertanyaan umum. Hindari mengirim data pribadi pasien. Gunakan ikon jam untuk membuka riwayat.'},
    {path:'/settings', target:nav('/settings'), anim:'pilih',
      title:'Sesuaikan tampilan',
      body:'Di Lainnya, pilih tema terang atau gelap, atur profil, atau putar ulang panduan ini.'},
    {path:'/vpn', target:'#app .topbar', anim:'aman',
      title:'Koneksi VPN dan SSH',
      body:'Jika tempat kerja Anda memerlukan VPN, buka Lainnya, lalu VPN & SSH di Android. Panduan ini tidak memulai koneksi.'},
    {path:'/home', target:'#home-tutorial-btn', anim:'berhasil',
      title:'Butuh bantuan lagi?',
      body:'Pilih tanda tanya di kanan atas Beranda untuk mengulang panduan.', doneLabel:'Selesai'},
  ].filter(step => step.path === '/home' || step.path === '/settings' || menuVisible(user,step.path));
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

export function startHomeTutorial({ user = null } = {}) {
  activeTutorial?.dispose();
  const existing = document.getElementById('nw-home-tutorial');
  if (existing) existing.remove();

  const steps = buildSteps(user);
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let stepIndex = 0;
  let closed = false;
  let motionPaused = reducedMotion.matches;
  let poseComplete = false;
  let rafId = 0;
  let scrollTimer = 0;

  const layer = h(`
    <div id="nw-home-tutorial" class="nw-tut-layer" role="dialog" aria-modal="true" aria-labelledby="nw-tut-title" aria-describedby="nw-tut-body">
      <div class="nw-tut-backdrop" aria-hidden="true"></div>
      <div class="nw-tut-spotlight" id="nw-tut-spot" hidden></div>
      <section class="nw-tut-card" id="nw-tut-card">
        <div class="nw-tut-stage">
          <button type="button" class="nw-tut-motion" id="nw-tut-motion" aria-pressed="true" aria-label="Jeda animasi maskot" title="Jeda animasi maskot">⏸</button>
          <div class="nw-tut-avatar-wrap">
            <div class="nw-guide-sprite" id="nw-tut-sprite" data-anim="menyapa" aria-hidden="true">${mascot()}</div>
            <span class="nw-guide-shadow" aria-hidden="true"></span>
          </div>
        </div>
        <div class="nw-tut-content">
          <div class="nw-tut-head">
            <span class="nw-tut-step" id="nw-tut-step">LANGKAH 1 DARI ${steps.length}</span>
            <button type="button" class="nw-tut-skip" id="nw-tut-skip">Lewati</button>
          </div>
          <h3 class="nw-tut-title" id="nw-tut-title" aria-live="polite"></h3>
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
    if (poseComplete && !paused) {
      motionBtn.textContent = '↻';
      motionBtn.title = 'Ulangi gerakan maskot';
      motionBtn.setAttribute('aria-label',motionBtn.title);
      motionBtn.setAttribute('aria-pressed','false');
      return;
    }
    motionBtn.setAttribute('aria-pressed', String(!paused));
    motionBtn.textContent = paused ? '▶' : '⏸';
    motionBtn.setAttribute('aria-label', paused ? 'Putar animasi maskot' : 'Jeda animasi maskot');
    motionBtn.title = paused ? 'Putar animasi maskot' : 'Jeda animasi maskot';
  }

  function showPose(step) {
    if (spriteEl.dataset.anim !== step.anim) {
      poseComplete = false;
      syncMotionUI();
      spriteEl.dataset.anim = step.anim;
      // Mulai gerak untuk materi baru tanpa mengukur ulang tata letak.
      spriteEl.querySelector('.nw-bird').getAnimations({subtree:true}).forEach(a => { a.currentTime = 0; });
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
    showPose(step);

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
    if (!layer.contains(document.activeElement)) nextBtn.focus({preventScroll:true});
    schedulePosition();
  }

  async function finish(persist = true) {
    if (closed) return;
    closed = true;
    disposeListeners();
    layer.remove();
    activeTutorial = null;
    if (persist) {
      const back = document.querySelector('#home-tutorial-btn') || document.querySelector('.web-nav [aria-current=page]');
      back?.focus({preventScroll:true});
      await markHomeTutorialDone(user);
    }
  }

  function onKeyDown(event) {
    if (closed) return;
    if (event.key === 'Tab') {
      const buttons = [...layer.querySelectorAll('button:not([hidden]):enabled')];
      const index = buttons.indexOf(document.activeElement);
      event.preventDefault();
      buttons[(index + (event.shiftKey ? -1 : 1) + buttons.length) % buttons.length]?.focus();
    } else if (event.key === 'Escape') {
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

  spriteEl.addEventListener('animationend', e => {
    if (e.target.classList.contains('nw-wing')) {
      poseComplete = true;
      syncMotionUI();
    }
  });
  motionBtn.onclick = () => {
    if (reducedMotion.matches) return;
    if (poseComplete && !motionPaused) {
      poseComplete = false;
      spriteEl.querySelector('.nw-bird').getAnimations({subtree:true}).forEach(a => {
        a.currentTime = 0;
        a.play();
      });
    } else motionPaused = !motionPaused;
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
