const examples = [
  ['Anamnesis di Android', 'Perawat bertanya, "Apa yang Bapak rasakan hari ini?"', '"Saya mual, Bu." / "Sejak tadi pagi."', 'Dengan izin pasien, Bot Dokumentasi Anamnesis merekam percakapan.'],
  ['Transkrip dan draf', 'Diarisasi memisahkan giliran bicara. Peran ditandai sesuai konteks.', 'Pasien merasa mual sejak pagi.', 'Perawat membandingkan draf dengan transkrip asli dan memperbaikinya bila perlu.'],
  ['Pemeriksaan dokter', 'Perawat menyerahkan dokumen yang sudah ditinjau kepada dokter di luar NAWALA.', 'Dokter memeriksa dan memvalidasi informasi klinis.', 'Dokumen mendukung administrasi BPJS. NAWALA tidak menetapkan diagnosis atau menyetujui klaim.'],
];
const steps = [...document.querySelectorAll('.step')];
function selectStep(index) {
  steps.forEach((button, i) => {
    button.classList.toggle('active', index === i);
    button.setAttribute('aria-pressed', String(index === i));
  });
  const [title, source, text, detail] = examples[index];
  document.querySelector('#step-count').textContent = `${index+1} dari ${steps.length}`;
  document.querySelector('#step-preview').innerHTML = `<h3>${title}</h3><p>${source}</p><p><b>${text}</b></p><div class="preview-detail">${detail}</div>`;
}
steps.forEach((button,i) => button.addEventListener('click', () => {
  selectStep(i);
  fadeIn(document.querySelector('#step-preview'));
}));
selectStep(0);

// Pengunjung menentukan kapan berpindah gambar. Hanya isi dialog yang digulir.
const viewer = document.querySelector('#screen-viewer');
const cards = [...document.querySelectorAll('.screen-card')];
// Native lazy loading can start far below the fold on slow mobile networks.
function loadScreens() {
  for (const card of cards) {
    const img = card.querySelector('img');
    if (!img.hasAttribute('src')) img.src = img.dataset.src;
  }
}
if ('IntersectionObserver' in window) {
  const observer = new IntersectionObserver(entries => {
    if (!entries.some(entry => entry.isIntersecting)) return;
    observer.disconnect();
    loadScreens();
  }, { rootMargin:'320px 0px' });
  observer.observe(document.querySelector('.screen-gallery'));
} else loadScreens();

const screenImage = viewer.querySelector('img');
const motion = matchMedia('(prefers-reduced-motion: reduce)');
let selected = 0;
function fadeIn(node) {
  if (motion.matches || !node.animate) return;
  node.getAnimations().forEach(animation => animation.cancel());
  node.animate([{ opacity: .45 }, { opacity: 1 }], { duration: 180, easing: 'ease-out' });
}
function showScreen(index) {
  selected = (index + cards.length) % cards.length;
  const card = cards[selected];
  const name = card.querySelector('strong').textContent;
  viewer.querySelector('#screen-name').textContent = name;
  viewer.querySelector('[role=status]').textContent = `${selected+1} dari ${cards.length}`;
  screenImage.alt = name + '. ' + card.querySelector('span').textContent;
  screenImage.src = card.querySelector('img').dataset.src;
  viewer.querySelector('.screen-full').scrollTop = 0;
  fadeIn(screenImage);
}
cards.forEach((card, index) => {
  card.addEventListener('click', () => {
    showScreen(index);
    viewer.showModal();
  });
});
viewer.querySelectorAll('[data-offset]').forEach(button => {
  button.onclick = () => showScreen(selected + Number(button.dataset.offset));
});
viewer.addEventListener('keydown', event => {
  if (event.key === 'ArrowLeft') showScreen(selected - 1);
  if (event.key === 'ArrowRight') showScreen(selected + 1);
});
viewer.addEventListener('click', event => {
  if (event.target === viewer) viewer.close();
});
