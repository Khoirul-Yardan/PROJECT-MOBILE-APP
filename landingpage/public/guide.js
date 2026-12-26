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
    top: { title: 'Pemandu NAWALA', short: 'Halo! Yuk, lihat cara mengubah percakapan menjadi catatan perawat.', next: 'Fitur berikutnya' },
    'fitur-rekam': { title: 'Contoh percakapan', short: 'Perawat bertanya, “Apa keluhannya?” Pasien menjawab, “Saya mual sejak tadi pagi.”', next: 'Asisten AI' },
    'fitur-ai': { title: 'Contoh ringkasan', short: '“Mual sejak pagi.” Periksa apakah keluhan dan waktunya sesuai dengan jawaban pasien.', next: 'Komunikasi pasien' },
    'fitur-komunikasi': { title: 'Contoh pilihan pasien', short: 'Pasien bisa menekan “Minum” untuk memberi tahu perawat bahwa ia ingin minum.', next: 'Cara kerjanya' },
    'cara-kerja': { short: 'Rekam, susun catatan, lalu tinjau. Coba tekan salah satu langkah untuk melihat contohnya.', next: 'Cara mulai' },
    unduh: { short: 'Rekam dengan ponsel Android atau buka versi web untuk memeriksa catatan.', next: 'Ke awal' },
  };
  let sections = [], current = null, loading = null;
  let visible = true, voiceEnabled = false, generation = 0, mode = 'idle';
  let settleTimer, scrollFrame, playedSection = null;
  const docks = new Map();
  const previews = new Map();
  // The mobile placeholders share the active guide's styling without duplicate IDs.
  root.querySelectorAll('[id]').forEach(node => node.classList.add(node.id));
  const hosts = { top: '.hero-copy', 'cara-kerja': '#cara-kerja .section', unduh: '#unduh' };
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
    const desktopHosts = { 'cara-kerja': '#cara-kerja .workflow', unduh: '#unduh .download-box' };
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
      preview.querySelectorAll('[id]').forEach(node => {
        node.dataset.control = node.id;
        node.removeAttribute('id');
        node.removeAttribute('aria-live');
        if (node.tagName === 'BUTTON') node.disabled = false;
      });
      preview.querySelector('.guide-heading').textContent = section.title;
      preview.querySelector('.guide-caption').textContent = stops[section.id].short;
      preview.querySelector('.guide-transcript').textContent = section.text;
      preview.querySelector('.guide-status').textContent = 'Panduan suara tersedia';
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

  // Sample envelopes are keyed by the versioned audio filename. The clock is
  // the audio element, so seeking, buffering or a slow frame cannot cause drift.
  const jaw = character.querySelector('.jaw');
  const mouth = character.querySelector('.mouth');
  const tongue = character.querySelector('.tongue');
  let envelopes = {}, frame, openness = 0;
  fetch('guide/mouth.json').then(r => r.json()).then(data => { envelopes = data; }).catch(() => {});
  function articulate(value) {
    const y = 148 + value * 22;
    jaw.setAttribute('d', `M354 139 C374 ${y-1} 391 ${y+14} 399 ${y} L411 140 Z`);
    mouth.setAttribute('d', `M361 140 Q390 ${y+2} 396 ${y-4} L405 141 Z`);
    tongue.setAttribute('d', value > .32 ? `M375 ${y-9} Q387 ${y-13} 394 ${y-4} Q389 ${y} 375 ${y-9}` : '');
  }
  function restBeak() {
    cancelAnimationFrame(frame);
    openness = 0;
    articulate(0);
  }
  function animateSpeech() {
    cancelAnimationFrame(frame);
    if (audio.paused || audio.ended || root.classList.contains('guide-still') || document.hidden) return restBeak();
    const samples = envelopes[current.audio];
    const at = audio.currentTime * 40;
    const i = Math.floor(at);
    const level = n => parseInt(samples?.[n] || '0',16) / 15;
    const target = level(i) + (level(i+1)-level(i)) * (at-i);
    openness += (target-openness)*.52;
    articulate(openness);
    frame = requestAnimationFrame(animateSpeech);
  }
  restBeak();
  audio.addEventListener('playing', () => { root.dataset.speaking = 'true'; animateSpeech(); });
  for (const event of ['waiting','pause','ended','error']) audio.addEventListener(event, () => {
    root.dataset.speaking = 'false';
    restBeak();
  });

  // Jeda antar kalimat mengikuti rekaman top-303865dc0a5f.
  const scenes = [
    [0, 'Halo, aku pemandu NAWALA!'],
    [2, 'Aku membantu mengubah percakapan perawat dan pasien menjadi catatan.'],
    [6.45, 'Kamu tetap bisa membaca transkrip asli dan memperbaiki hasilnya.'],
    [10.25, 'Gulir pelan-pelan, ya. Aku akan menjelaskan setiap bagian.'],
  ];
  const hero = document.querySelector('.hero');
  let storyFrame, elapsed = 0;
  function story() {
    cancelAnimationFrame(storyFrame);
    if (current?.id !== 'top' || !visible || document.hidden) return;
    const silent = !voiceEnabled;
    if (silent && (root.classList.contains('guide-still') || elapsed >= 13.25)) return;
    const start = performance.now() - elapsed * 1000;
    function tick(now) {
      // Timestamp frame pertama bisa mendahului pemanggilan story().
      const time = silent ? Math.max(0, now - start) / 1000 : audio.currentTime;
      elapsed = time;
      let index = 0;
      while (scenes[index + 1]?.[0] <= time) index++;
      if (hero.dataset.scene !== String(index)) {
        hero.dataset.scene = index;
        caption.textContent = scenes[index][1];
      }
      hero.style.setProperty('--progress', Math.min(1, time / 13.25));
      if (silent) {
        const sample = envelopes[current.audio]?.[Math.floor(time * 40)];
        articulate(parseInt(sample || '0', 16) / 15);
      }
      if (time < 13.25 && (silent || !audio.ended)) storyFrame = requestAnimationFrame(tick);
      else if (silent) restBeak();
    }
    tick(performance.now());
  }
  function setStatus(text) {
    if (status.textContent !== text) status.textContent = text;
    status.classList.toggle('notice', /tidak tersedia|belum tersedia|gagal|izinkan|koneksi/i.test(text));
  }
  function voiceUI() {
    play.setAttribute('aria-pressed', String(voiceEnabled));
    play.textContent = voiceEnabled ? 'Hentikan' : 'Dengarkan';
    play.setAttribute('aria-label', voiceEnabled ? 'Hentikan suara pemandu' : 'Dengarkan penjelasan halaman');
    character.setAttribute('aria-label', voiceEnabled ? 'Matikan suara maskot NAWALA' : 'Ketuk maskot untuk mendengarkan penjelasan');
  }
  function stop() {
    generation++;
    cancelAnimationFrame(storyFrame);
    delete hero.dataset.scene;
    hero.style.removeProperty('--progress');
    elapsed = 0;
    if (current?.id === 'top') caption.textContent = stops.top.short;
    restBeak();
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
    motion.textContent = enabled ? 'Ⅱ' : '▷';
    if (!enabled) {
      restBeak();
      if (!voiceEnabled) cancelAnimationFrame(storyFrame);
    }
    else if (!audio.paused) animateSpeech();
    else story();
  }
  setMotion(!reduced.matches);
  reduced.addEventListener('change', () => setMotion(!reduced.matches));
  motion.addEventListener('click', () => setMotion(root.classList.contains('guide-still')));

  function sizeDock() {
    // Mobile docks keep their height even when the guide moves to another section.
    if (!desktopLayout.matches) return;
    const dock = docks.get(current?.id || 'top');
    if (dock && visible) dock.style.minHeight = `${root.offsetHeight}px`;
  }
  function place() {
    if (!visible) return;
    const id = current?.id || 'top';
    const dock = docks.get(id);
    const moved = root.parentElement !== dock;
    const focus = root.contains(document.activeElement) ? document.activeElement : null;

    docks.forEach((slot, key) => {
      slot.classList.toggle('has-guide', key === id);
      if (key !== id) slot.style.removeProperty('min-height');
      document.getElementById(key)?.setAttribute('data-guide-active', String(key === id));
    });
    previews.forEach((preview, key) => { preview.inert = key === id; });
    if (moved) {
      dock.append(root);
      focus?.focus({ preventScroll: true });
    }
    sizeDock();
  }
  function dockVisible() {
    const rect = root.getBoundingClientRect();
    return rect.bottom > 100 && rect.top < innerHeight - 70;
  }
  function visibleSection() {
    let selected = sections[0];
    const line = Math.min(Math.max(innerHeight * .5, 220), 460);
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
    if (script.open && current && !desktopLayout.matches) {
      previews.get(current.id).querySelector('details').open = true;
    }
    script.open = !!previews.get(section.id)?.querySelector('details').open;
    current = section;
    root.dataset.section = section.id;
    heading.textContent = section.title;
    caption.textContent = stops[section.id].short;
    transcript.textContent = section.text;
    nextButton.textContent = `${stops[section.id].next} →`;
    play.disabled = !section.audio;
    replay.disabled = !section.audio;
    setStatus(voiceEnabled ? 'Menyiapkan suara…' : 'Panduan suara tersedia');
    place();
    if (!voiceEnabled) story();
  }
  async function speak() {
    if (!visible || !voiceEnabled || !current?.audio || document.hidden) return;
    stop();
    root.classList.add('introduced');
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
      story();
      setStatus('Sedang menjelaskan · suara AI');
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
          id: s.id, title: stops[s.id].title || String(s.title), text: String(s.text),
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
      setStatus('Suara dimatikan.');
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
    clearTimeout(settleTimer);
    stop(); voiceUI();
    root.hidden = true;
    root.parentElement?.classList.remove('has-guide');
    previews.forEach(preview => { preview.inert = false; });
    root.parentElement?.style.removeProperty('min-height');
    launcher.hidden = false;
    launcher.focus({ preventScroll: true });
  }
  document.getElementById('guide-close').addEventListener('click', close);
  document.addEventListener('keydown', event => { if (event.key === 'Escape' && visible && !document.querySelector('dialog[open]')) { event.preventDefault(); close(); } });
  launcher.addEventListener('click', () => {
    visible = true;
    root.hidden = false;
    launcher.hidden = true;
    render(visibleSection());
    place();
    setStatus('Panduan suara tersedia');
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
      clearTimeout(settleTimer);
      cancelAnimationFrame(scrollFrame);
      scrollFrame = null;
      render(section);
      place();
      voiceEnabled = true;
      voiceUI();
      // Tombol suara tidak memindahkan posisi baca, terutama saat papan ketik terbuka.
      if (desktopLayout.matches) {
        docks.get(section.id).scrollIntoView({ behavior: reduced.matches ? 'instant' : 'smooth', block: 'center' });
      }
      speak();
    });
  });
  audio.addEventListener('ended', () => {
    cancelAnimationFrame(storyFrame);
    mode = 'idle'; root.dataset.speaking = 'false';
    caption.textContent = stops[current.id].short;
    setStatus('Penjelasan selesai.');
    place();
  });
  audio.addEventListener('error', () => {
    if (!visible || !audio.getAttribute('src')) return;
    stop(); voiceEnabled = false; mode = 'idle'; root.dataset.speaking = 'false'; voiceUI();
    setStatus('Audio tidak tersedia. Teks tetap bisa dibaca.');
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      voiceEnabled = false; stop(); voiceUI();
      clearTimeout(settleTimer);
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
  script.addEventListener('toggle', () => {
    if (current) previews.get(current.id).querySelector('details').open = script.open;
    sizeDock();
  });
  root.hidden = false;
  place();
  initialize();
})();
