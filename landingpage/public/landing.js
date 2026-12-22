const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const world = document.querySelector('.demo-world');
const motionButton = document.querySelector('#motion-toggle');
const status = document.querySelector('#demo-status');
const waveform = document.querySelector('.waveform');
let paused = reducedMotion.matches;
let phase = 0;
let timer;
let frame;
let heroVisible = true;

for (let i = 0; i < 44; i += 1) {
  const bar = document.createElement('i');
  bar.style.setProperty('--height', `${12 + ((i * 17 + 11) % 39)}px`);
  bar.style.setProperty('--delay', `${-(i % 9) * 0.13}s`);
  waveform.append(bar);
}
const statuses = ['Mendengarkan percakapan', 'Menyusun transkrip', 'Draf siap untuk ditinjau'];
function showPhase() {
  world.dataset.phase = String(phase);
  status.textContent = statuses[phase];
}
function updateMotion() {
  window.clearInterval(timer);
  document.body.classList.toggle('motion-paused', paused);
  motionButton.setAttribute('aria-pressed', String(paused));
  motionButton.textContent = paused ? 'Putar animasi ▷' : 'Jeda animasi Ⅱ';
  if (paused) {
    phase = 2;
  } else {
    timer = window.setInterval(() => {
      if (document.hidden || !heroVisible) return;
      phase = (phase + 1) % 3;
      showPhase();
    }, 2800);
  }
  showPhase();
}
motionButton.addEventListener('click', () => { paused = !paused; updateMotion(); });
reducedMotion.addEventListener('change', () => { paused = reducedMotion.matches; updateMotion(); });
updateMotion();

// Offscreen demos should not consume animation work while reading lower sections.
function updateHeroVisibility() {
  world.classList.toggle('hero-idle', document.hidden || !heroVisible);
}
if ('IntersectionObserver' in window) {
  new IntersectionObserver(([entry]) => {
    heroVisible = entry.isIntersecting;
    updateHeroVisibility();
  }).observe(world);
}
document.addEventListener('visibilitychange', updateHeroVisibility);

// Movement stays inside the illustration so the main copy remains steady.
const layers = world.querySelectorAll('[data-depth]');
const artifact = world.querySelector('.artifact');
world.addEventListener('pointermove', (event) => {
  if (paused || reducedMotion.matches || event.pointerType !== 'mouse') return;
  cancelAnimationFrame(frame);
  const rect = world.getBoundingClientRect();
  const x = (event.clientX - rect.left) / rect.width - 0.5;
  const y = (event.clientY - rect.top) / rect.height - 0.5;
  frame = requestAnimationFrame(() => {
    artifact.style.setProperty('--rx', `${-5 - y * 14}deg`);
    artifact.style.setProperty('--ry', `${-13 + x * 28}deg`);
    layers.forEach((layer) => {
      layer.style.setProperty('--px', `${x * Number(layer.dataset.depth)}px`);
      layer.style.setProperty('--py', `${y * Number(layer.dataset.depth)}px`);
    });
  });
});
world.addEventListener('pointerleave', () => {
  cancelAnimationFrame(frame);
  artifact.style.removeProperty('--rx');
  artifact.style.removeProperty('--ry');
  layers.forEach((layer) => {
    layer.style.setProperty('--px', '0px');
    layer.style.setProperty('--py', '0px');
  });
});

const previews = [
  { icon: '▥', label: 'DENGARKAN DENGAN UTUH', title: 'Rekam percakapan perawat-pasien.', description: 'Mulai sesi dokumentasi di Android. Percakapan perawat–pasien menjadi sumber catatan Anda.', detail: 'PERAWAT <span>↔</span> PASIEN' },
  { icon: '≡', label: 'KONTEKS TETAP BERSAMA ANDA', title: 'Suara menjadi catatan.', description: 'NAWALA mengubah suara menjadi transkrip, lalu membantu merapikan informasi ke dalam draf. Transkrip asli tetap tersedia untuk dibandingkan.', detail: 'TRANSKRIP <span>→</span> DRAF' },
  { icon: '✓', label: 'ANDA YANG MEMEGANG KENDALI', title: 'Baca. Periksa. Sempurnakan.', description: 'Perawat meninjau dan mengedit draf sebelum membagikannya. Dokumen membantu proses verifikasi oleh dokter di luar aplikasi.', detail: 'TINJAU <span>→</span> BAGIKAN' },
];
const steps = [...document.querySelectorAll('.step')];
steps.forEach((button, index) => {
  button.addEventListener('click', () => {
    steps.forEach((step) => {
      const active = step === button;
      step.classList.toggle('active', active);
      step.setAttribute('aria-pressed', String(active));
    });
    const preview = previews[index];
    const panel = document.querySelector('#step-preview');
    panel.innerHTML = `<span class="preview-icon" aria-hidden="true">${preview.icon}</span><span class="eyebrow">${preview.label}</span><h3>${preview.title}</h3><p>${preview.description}</p><div class="preview-detail">${preview.detail}</div>`;
    panel.classList.remove('preview-enter');
    requestAnimationFrame(() => panel.classList.add('preview-enter'));
    document.querySelector('#step-count').textContent = `0${index + 1} — 03`;
  });
});
const modes = {
  umum: { label: 'RUANG 01 / UMUM', title: 'Tanya dan olah informasi.', description: 'Tempat untuk bertanya, mengeksplorasi ide, dan merapikan informasi bersama asisten AI.', items: ['Diskusi dan eksplorasi ide', 'Ringkasan dan terjemahan teks', 'Koneksi tool melalui server MCP'] },
  medis: { label: 'RUANG 02 / LAYANAN KESEHATAN', title: 'Dokumentasi untuk perawat.', description: 'Ruang untuk membantu dokumentasi percakapan perawat–pasien, dengan transkrip asli sebagai acuan peninjauan.', items: ['Dokumentasi percakapan melalui Bot BPJS', 'Anamnesis Terpandu dengan pertanyaan TTS', 'Papan komunikasi sentuh untuk pasien'] },
};
const tabs = [...document.querySelectorAll('[data-mode]')];
function selectMode(tab) {
  tabs.forEach((item) => {
    item.setAttribute('aria-selected', String(item === tab));
    item.tabIndex = item === tab ? 0 : -1;
  });
  const mode = modes[tab.dataset.mode];
  const panel = document.querySelector('#mode-panel');
  panel.setAttribute('aria-labelledby', tab.id);
  panel.innerHTML = `<span class="pixel-label">${mode.label}</span><h3>${mode.title}</h3><p>${mode.description}</p><ul>${mode.items.map((item) => `<li>${item}</li>`).join('')}</ul>`;
}
tabs.forEach((tab, index) => {
  tab.addEventListener('click', () => selectMode(tab));
  tab.addEventListener('keydown', (event) => {
    let next;
    if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
    if (event.key === 'ArrowLeft') next = (index - 1 + tabs.length) % tabs.length;
    if (event.key === 'Home') next = 0;
    if (event.key === 'End') next = tabs.length - 1;
    if (next === undefined) return;
    event.preventDefault();
    tabs[next].focus();
    selectMode(tabs[next]);
  });
});
if ('IntersectionObserver' in window && !reducedMotion.matches) {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.remove('pending');
      entry.target.classList.add('visible');
      observer.unobserve(entry.target);
    });
  }, { threshold: 0.08 });
  document.querySelectorAll('.reveal').forEach((element) => {
    element.classList.add('pending');
    observer.observe(element);
  });
}

document.querySelectorAll('[data-space]').forEach(link => {
  link.addEventListener('click', () => document.getElementById('tab-' + link.dataset.space).click());
});
