(() => {
  const root = document.getElementById('guide');
  const launcher = document.getElementById('guide-launcher');
  const character = document.getElementById('guide-character');
  const heading = document.getElementById('guide-heading');
  const caption = document.getElementById('guide-caption');
  const transcript = document.getElementById('guide-transcript');
  const status = document.getElementById('guide-status');
  const play = document.getElementById('guide-play');
  const replay = document.getElementById('guide-replay');
  const motion = document.getElementById('guide-motion');
  const nextButton = document.getElementById('guide-next');
  const script = document.getElementById('guide-script');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const audio = new Audio();
  audio.preload = 'none';
  audio.volume = .85;
  const stops = {
    top: { side: 'left', short: 'Aku bisa menemanimu mengenal NAWALA. Ketuk aku untuk mendengar, lalu gulir halaman.', next: 'Lihat dokumentasi' },
    'fitur-rekam': { side: 'left', short: 'Rekam percakapan perawat dan pasien. Baca transkrip aslinya, lalu periksa draf sebelum dibagikan.', next: 'Asisten AI' },
    'fitur-ai': { side: 'left', short: 'Asisten AI membantu bertanya, merangkum teks, dan mengembangkan ide. Coba minta penjelasan yang lebih sederhana.', next: 'Komunikasi pasien' },
    'fitur-komunikasi': { side: 'right', short: 'Pasien bisa menyampaikan kebutuhan melalui papan sentuh. Pertanyaan suara terstandar tersedia di Anamnesis Terpandu.', next: 'Cara kerjanya' },
    'cara-kerja': { side: 'left', short: 'Rekam, susun catatan, lalu tinjau. Coba tekan salah satu langkah untuk melihat contohnya.', next: 'Pilih mode' },
    mode: { side: 'right', short: 'Pilih tab penggunaan umum atau layanan kesehatan untuk melihat perbedaannya.', next: 'Cara mulai' },
    unduh: { side: 'left', short: 'Pilih Android untuk fitur mikrofon, atau buka versi web langsung dari browser.', next: 'Ke awal' },
  };
  let sections = [], current = null, loading = null;
  let visible = true, voiceEnabled = false, generation = 0, mode = 'idle';
  let settleTimer, walkTimer, scrollFrame, playedSection = null, travel = null;
  const docks = new Map();
  const previews = new Map();
  const moods = { top:'menyapa', 'fitur-rekam':'menunjuk', 'fitur-ai':'berpikir', 'fitur-komunikasi':'menunjuk', 'cara-kerja':'berpikir', mode:'menyapa', unduh:'berhasil' };
  // Classes let static mobile cards share the guide styling without duplicate IDs.
  root.querySelectorAll('[id]').forEach(node => node.classList.add(node.id));
  const hosts = { top: '.hero-copy', 'cara-kerja': '#cara-kerja .section', mode: '#mode', unduh: '#unduh' };
  for (const [id, stop] of Object.entries(stops)) {
    let dock = document.querySelector(`[data-guide-dock="${id}"]`);
    if (!dock) {
      dock = document.createElement('div');
      dock.className = 'guide-dock';
      dock.dataset.guideDock = id;
      dock.dataset.guideLabel = 'NAWALA / Pemandu halaman';
      document.querySelector(hosts[id]).append(dock);
    }
    docks.set(id, dock);
  }

  // Keep the desktop narrator beside the preview, while mobile keeps its reading order.
  const desktopLayout = matchMedia('(min-width: 851px)');
  function placeSectionDocks() {
    const desktopHosts = { 'cara-kerja': '#cara-kerja .workflow', mode: '#mode .mode-layout', unduh: '#unduh .download-box' };
    for (const [id, selector] of Object.entries(desktopHosts)) {
      document.querySelector(desktopLayout.matches ? selector : hosts[id]).append(docks.get(id));
    }
  }
  placeSectionDocks();
  desktopLayout.addEventListener('change', () => { placeSectionDocks(); place(); });

  function preparePreviews() {
    for (const section of sections) {
      if (previews.has(section.id)) continue;
      const preview = root.cloneNode(true);
      preview.removeAttribute('id');
      preview.classList.add('guide-preview');
      preview.hidden = false;
      preview.dataset.anim = moods[section.id];
      preview.dataset.side = stops[section.id].side;
      preview.querySelectorAll('[id]').forEach(node => {
        node.dataset.control = node.id;
        node.removeAttribute('id');
        node.removeAttribute('aria-live');
        if (node.tagName === 'BUTTON') node.disabled = false;
      });
      preview.querySelector('.guide-heading').textContent = section.title;
      preview.querySelector('.guide-caption').textContent = stops[section.id].short;
      preview.querySelector('.guide-transcript').textContent = section.text;
      preview.querySelector('.guide-status').textContent = 'Suara belum aktif';
      preview.querySelector('.guide-next').textContent = `${stops[section.id].next} →`;
      preview.querySelector('details').open = false;
      preview.addEventListener('click', event => {
        const control = event.target.closest('button, summary');
        if (!control) return;
        event.preventDefault();
        visible = true;
        root.hidden = false;
        launcher.hidden = true;
        render(section);
        place();
        if (control.tagName === 'SUMMARY') script.open = true;
        else document.getElementById(control.dataset.control)?.click();
      });
      docks.get(section.id).append(preview);
      previews.set(section.id, preview);
    }
  }

  function setStatus(text) { if (status.textContent !== text) status.textContent = text; }
  function voiceUI() {
    play.setAttribute('aria-pressed', String(voiceEnabled));
    play.textContent = voiceEnabled ? 'Suara aktif' : 'Dengarkan';
    play.setAttribute('aria-label', voiceEnabled ? 'Matikan suara pemandu' : 'Aktifkan suara pemandu mengikuti halaman');
    character.setAttribute('aria-label', voiceEnabled ? 'Matikan suara maskot NAWALA' : 'Ketuk maskot untuk mendengarkan penjelasan');
  }
  function stop() {
    generation++;
    audio.pause();
    audio.removeAttribute('src');
    audio.load();
    mode = 'idle';
    root.dataset.speaking = 'false';
  }
  function setMotion(on) {
    const enabled = on && !reduced.matches;
    root.classList.toggle('guide-still', !enabled);
    motion.setAttribute('aria-pressed', String(enabled));
    motion.setAttribute('aria-label', enabled ? 'Jeda gerak maskot' : 'Aktifkan gerak maskot');
    motion.title = enabled ? 'Jeda gerak maskot' : 'Aktifkan gerak maskot';
    motion.disabled = reduced.matches;
    if (!enabled) travel?.cancel();
  }
  setMotion(!reduced.matches);
  reduced.addEventListener('change', () => setMotion(!reduced.matches));
  motion.addEventListener('click', () => setMotion(root.classList.contains('guide-still')));

  function sizeDock() {
    // Mobile docks keep their height even when the guide moves to another section.
    if (!desktopLayout.matches) return;
    const dock = docks.get(current?.id || 'top');
    if (dock && visible) dock.style.minHeight = `${Math.max(innerWidth <= 540 ? 210 : 250, root.offsetHeight + 8)}px`;
  }
  function place({ walk = false } = {}) {
    if (!visible) return;
    const id = current?.id || 'top';
    const dock = docks.get(id);
    const previous = root.getBoundingClientRect();
    const moved = root.parentElement !== dock;
    const focus = root.contains(document.activeElement) ? document.activeElement : null;
    travel?.cancel();
    docks.forEach((slot, key) => {
      slot.classList.toggle('has-guide', key === id);
      document.getElementById(key)?.setAttribute('data-guide-active', String(key === id));
    });
    previews.forEach((preview, key) => { preview.inert = key === id; });
    if (moved) {
      dock.append(root);
      focus?.focus({ preventScroll: true });
    }
    root.dataset.side = stops[id].side;
    sizeDock();
    const target = root.getBoundingClientRect();
    root.dataset.direction = target.left < previous.left ? 'left' : 'right';
    // Walk only between nearby anchors; long jumps would drag the bubble across reading content.
    const distance = Math.hypot(target.left - previous.left, target.top - previous.top);
    const canWalk = !reduced.matches && !root.classList.contains('guide-still') && !document.body.classList.contains('motion-paused');
    if (walk && moved && canWalk && distance < 520 &&
        previous.bottom > 90 && previous.top < innerHeight && target.bottom > 90 && target.top < innerHeight) {
      travel = root.animate([
        { transform: `translate(${previous.left - target.left}px, ${previous.top - target.top}px)` },
        { transform: 'translate(0, 0)' },
      ], { duration: 420, easing: 'cubic-bezier(.4,0,.2,1)' });
    } else if (walk && moved && canWalk) {
      // Far anchors: appear in place so the yellow bubble never crosses body copy.
      travel = root.animate([
        { opacity: .35, transform: 'translateY(8px)' },
        { opacity: 1, transform: 'none' },
      ], { duration: 240, easing: 'ease-out' });
    }
    if (walk) {
      clearTimeout(walkTimer);
      root.dataset.walking = 'true';
      walkTimer = setTimeout(() => { root.dataset.walking = 'false'; }, 1150);
    }
  }
  function dockVisible() {
    const rect = root.getBoundingClientRect();
    return rect.bottom > 100 && rect.top < innerHeight - 70;
  }
  function visibleSection() {
    let selected = sections[0];
    const line = Math.min(Math.max(innerHeight * .6, 260), 520);
    for (const section of sections) {
      if (document.getElementById(section.id).getBoundingClientRect().top <= line) selected = section;
    }
    return selected;
  }
  function render(section) {
    if (!section || section.id === current?.id) return;
    stop();
    // A section change invalidates the "already narrated here" flag; otherwise a
    // stopped playback from an earlier visit can suppress the next narration.
    playedSection = null;
    current = section;
    root.dataset.section = section.id;
    root.dataset.anim = moods[section.id];
    heading.textContent = section.title;
    caption.textContent = stops[section.id].short;
    transcript.textContent = section.text;
    nextButton.textContent = `${stops[section.id].next} →`;
    play.disabled = !section.audio;
    replay.disabled = !section.audio;
    setStatus(voiceEnabled ? 'Sebentar, aku ke sana…' : 'Ketuk aku untuk mendengar');
    place({ walk: true });
  }
  async function speak() {
    if (!visible || !voiceEnabled || !current?.audio || document.hidden) return;
    stop();
    const request = generation;
    audio.src = current.audio;
    mode = 'loading';
    setStatus('Menyiapkan suara…');
    try {
      await audio.play();
      if (request !== generation || !visible || !voiceEnabled) return;
      mode = 'playing';
      root.dataset.speaking = 'true';
      playedSection = current.id;
      caption.textContent = stops[current.id].short;
      setStatus('Aku sedang menjelaskan · suara AI');
    } catch (error) {
      if (request !== generation || !visible) return;
      voiceEnabled = false;
      mode = 'idle';
      voiceUI();
      setStatus(error.name === 'NotAllowedError' ? 'Ketuk aku lagi untuk mengizinkan suara.' : 'Suara belum tersedia. Teks tetap bisa dibaca.');
    }
  }
  async function load() {
    if (sections.length) return;
    if (!loading) loading = fetch('guide/narration.json', { cache: 'no-cache' })
      .then(response => { if (!response.ok) throw new Error('Unavailable'); return response.json(); })
      .then(data => {
        sections = data.sections.filter(s => stops[s.id] && document.getElementById(s.id)).map(s => ({
          id: s.id, title: String(s.title), text: String(s.text),
          audio: /^guide\/audio\/[a-z0-9-]+\.mp3$/.test(s.audio || '') ? s.audio : null,
        }));
        if (!sections.length) throw new Error('Empty');
        preparePreviews();
      }).catch(error => { loading = null; throw error; });
    await loading;
  }
  async function initialize() {
    try { await load(); if (visible) render(visibleSection()); }
    catch {
      caption.textContent = 'Penjelasan belum bisa dimuat. Ketuk aku untuk mencoba lagi.';
      setStatus('Periksa koneksi internet.');
    }
  }
  async function toggleVoice() {
    if (voiceEnabled) {
      voiceEnabled = false;
      clearTimeout(settleTimer);
      stop();
      voiceUI();
      setStatus('Suara dimatikan. Aku tetap menemanimu.');
      return;
    }
    if (!sections.length) await initialize();
    if (!current?.audio) return;
    voiceEnabled = true;
    voiceUI();
    speak();
  }
  character.addEventListener('click', toggleVoice);
  play.addEventListener('click', toggleVoice);
  replay.addEventListener('click', () => { voiceEnabled = true; voiceUI(); speak(); });
  function close() {
    visible = false;
    voiceEnabled = false;
    clearTimeout(settleTimer); clearTimeout(walkTimer);
    stop(); voiceUI();
    root.hidden = true;
    root.dataset.walking = 'false';
    root.parentElement?.classList.remove('has-guide');
    previews.forEach(preview => { preview.inert = false; });
    root.parentElement?.style.removeProperty('min-height');
    launcher.hidden = false;
    launcher.focus({ preventScroll: true });
  }
  document.getElementById('guide-close').addEventListener('click', close);
  document.addEventListener('keydown', event => { if (event.key === 'Escape' && visible) { event.preventDefault(); close(); } });
  launcher.addEventListener('click', () => {
    visible = true;
    root.hidden = false;
    launcher.hidden = true;
    render(visibleSection());
    place();
    setStatus('Ketuk aku untuk mendengar');
    character.focus({ preventScroll: true });
    if (!sections.length) initialize();
  });
  nextButton.addEventListener('click', () => {
    if (!sections.length) return;
    const next = sections[(sections.indexOf(current) + 1) % sections.length];
    stop();
    document.getElementById(next.id).scrollIntoView({ behavior: reduced.matches ? 'instant' : 'smooth', block: 'start' });
  });
  document.querySelectorAll('[data-guide-target]').forEach(button => {
    button.addEventListener('click', async () => {
      if (!sections.length) await initialize();
      const section = sections.find(item => item.id === button.dataset.guideTarget);
      if (!section) return;
      visible = true;
      root.hidden = false;
      launcher.hidden = true;
      render(section);
      place({ walk: true });
      voiceEnabled = true;
      voiceUI();
      docks.get(section.id).scrollIntoView({ behavior: reduced.matches ? 'instant' : 'smooth', block: 'center' });
      speak();
    });
  });
  audio.addEventListener('ended', () => {
    mode = 'idle'; root.dataset.speaking = 'false';
    caption.textContent = current.id === 'unduh' ? 'Sudah sampai akhir. Kamu bisa mulai memakai NAWALA atau menjelajahi halaman lagi.' : 'Bagian ini sudah selesai. Mau ikut aku ke bagian berikutnya?';
    setStatus('Gulir halaman atau tekan tombol lanjut.');
    place();
  });
  audio.addEventListener('error', () => {
    if (!visible || !audio.getAttribute('src')) return;
    voiceEnabled = false; mode = 'idle'; root.dataset.speaking = 'false'; voiceUI();
    setStatus('Audio tidak tersedia. Teks tetap bisa dibaca.');
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      voiceEnabled = false; stop(); voiceUI();
      clearTimeout(settleTimer); clearTimeout(walkTimer); root.dataset.walking = 'false';
      setStatus('Suara berhenti. Ketuk aku untuk lanjut.');
    }
  });
  addEventListener('scroll', () => {
    if (!visible || !sections.length) return;
    clearTimeout(settleTimer);
    if (!scrollFrame) scrollFrame = requestAnimationFrame(() => {
      scrollFrame = null;
      render(visibleSection());
    });
    settleTimer = setTimeout(() => {
      if (!visible || !voiceEnabled || document.hidden) return;
      render(visibleSection());
      if (dockVisible() && current?.id !== playedSection && mode !== 'playing' && mode !== 'loading') speak();
    }, 1200);
  }, { passive: true });
  addEventListener('resize', () => place());
  if ('ResizeObserver' in window) new ResizeObserver(sizeDock).observe(root);
  script.addEventListener('toggle', sizeDock);
  root.hidden = false;
  place();
  initialize();
})();
