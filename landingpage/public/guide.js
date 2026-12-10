(() => {
  const root = document.getElementById('guide');
  const panel = document.getElementById('guide-panel');
  const launcher = document.getElementById('guide-launcher');
  const heading = document.getElementById('guide-heading');
  const transcript = document.getElementById('guide-transcript');
  const status = document.getElementById('guide-status');
  const play = document.getElementById('guide-play');
  const replay = document.getElementById('guide-replay');
  const follow = document.getElementById('guide-follow');
  const motion = document.getElementById('guide-motion');
  const speed = document.getElementById('guide-speed');
  const compact = document.getElementById('guide-compact');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const audio = new Audio();
  audio.preload = 'none';
  audio.volume = 0.85;
  let sections = [];
  let current = null;
  let open = false;
  let loading = null;
  let generation = 0;
  let settleTimer;
  let walkTimer;
  let scrollFrame;
  let lastY = scrollY;
  let playedSection = null;
  let mode = 'idle';

  function setStatus(text) {
    if (status.textContent !== text) status.textContent = text;
  }

  function setMode(value) {
    mode = value;
    root.dataset.speaking = String(value === 'playing');
    play.textContent = value === 'playing' ? 'Jeda' : value === 'paused' ? 'Lanjutkan' : 'Dengarkan';
  }

  function stop() {
    generation += 1;
    audio.pause();
    audio.removeAttribute('src');
    audio.load();
    setMode('idle');
  }

  function allowMotion() {
    motion.checked = !reduced.matches;
    motion.disabled = reduced.matches;
    root.classList.toggle('guide-still', !motion.checked);
  }
  allowMotion();
  reduced.addEventListener('change', allowMotion);
  motion.addEventListener('change', () => root.classList.toggle('guide-still', !motion.checked));

  function setCompact(value) {
    root.classList.toggle('guide-compact', value);
    compact.setAttribute('aria-pressed', String(value));
    compact.textContent = value ? 'Perbesar' : 'Ringkas';
  }
  compact.addEventListener('click', () => setCompact(!root.classList.contains('guide-compact')));

  function visibleSection() {
    const readingLine = Math.min(innerHeight * 0.36, 320);
    let selected = sections[0];
    for (const section of sections) {
      const element = document.getElementById(section.id);
      if (element && element.getBoundingClientRect().top <= readingLine) selected = section;
    }
    return selected;
  }

  function render(section) {
    if (!section || section.id === current?.id) return;
    stop();
    current = section;
    heading.textContent = section.title;
    transcript.textContent = section.text;
    document.getElementById('guide-position').textContent = `BAGIAN ${sections.indexOf(section) + 1} DARI ${sections.length}`;
    document.getElementById('guide-jump').href = `#${section.id}`;
    play.disabled = !section.audio;
    replay.disabled = !section.audio;
    follow.disabled = !section.audio;
    setStatus(section.audio ? 'Siap dibacakan. Suara buatan AI.' : 'Audio belum tersedia. Penjelasan tetap bisa dibaca.');
  }

  async function speak({ restart = false } = {}) {
    if (!open || !current?.audio || document.hidden) return;
    if (mode === 'playing' && !restart) {
      audio.pause();
      setMode('paused');
      follow.checked = false;
      setStatus('Dijeda. Penjelasan otomatis ikut dimatikan.');
      return;
    }
    if (restart || mode !== 'paused') {
      stop();
      audio.src = current.audio;
    }
    const request = generation;
    audio.playbackRate = Number(speed.value);
    setStatus('Menyiapkan suara…');
    try {
      await audio.play();
      if (request !== generation || !open) return;
      setMode('playing');
      playedSection = current.id;
      setStatus('Sedang menjelaskan. Suara buatan AI.');
    } catch (error) {
      if (request !== generation || !open) return;
      setMode('idle');
      follow.checked = false;
      setStatus(error.name === 'NotAllowedError'
        ? 'Ketuk Dengarkan untuk mengizinkan suara.'
        : 'Suara belum bisa diputar. Baca penjelasan atau coba lagi.');
    }
  }

  async function loadSections() {
    if (sections.length) return;
    if (!loading) {
      loading = fetch('guide/narration.json', { cache: 'no-cache' })
        .then((response) => {
          if (!response.ok) throw new Error('Narration unavailable');
          return response.json();
        })
        .then((data) => {
          // Only known same-origin audio assets are accepted from the manifest.
          sections = data.sections.filter((section) => document.getElementById(section.id)).map((section) => ({
            id: section.id, title: String(section.title), text: String(section.text),
            audio: /^guide\/audio\/[a-z0-9-]+\.mp3$/.test(section.audio || '') ? section.audio : null,
          }));
          if (!sections.length) throw new Error('No narration');
        })
        .catch((error) => { loading = null; throw error; });
    }
    await loading;
  }

  launcher.addEventListener('click', async () => {
    open = true;
    setCompact(false);
    panel.hidden = false;
    launcher.hidden = true;
    root.dataset.open = 'true';
    launcher.setAttribute('aria-expanded', 'true');
    heading.focus({ preventScroll: true });
    try {
      await loadSections();
      if (open) render(visibleSection());
    } catch {
      transcript.textContent = 'Penjelasan belum bisa dimuat. Kamu tetap bisa menjelajahi halaman. Tutup lalu buka pemandu untuk mencoba lagi.';
      setStatus('Periksa koneksi internet, lalu coba lagi.');
    }
  });

  function close() {
    open = false;
    clearTimeout(settleTimer);
    clearTimeout(walkTimer);
    stop();
    follow.checked = false;
    setStatus('Suara berhenti. Tekan Dengarkan untuk mulai lagi.');
    root.dataset.walking = 'false';
    root.dataset.open = 'false';
    panel.hidden = true;
    launcher.hidden = false;
    launcher.setAttribute('aria-expanded', 'false');
    launcher.focus({ preventScroll: true });
  }
  document.getElementById('guide-close').addEventListener('click', close);
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && open) { event.preventDefault(); close(); }
  });
  play.addEventListener('click', () => speak());
  replay.addEventListener('click', () => speak({ restart: true }));
  speed.addEventListener('change', () => { audio.playbackRate = Number(speed.value); });
  follow.addEventListener('change', () => {
    if (follow.checked) {
      // Leave room to read and scroll the page while listening on a phone.
      if (innerWidth <= 540) {
        setCompact(true);
        compact.focus({ preventScroll: true });
      }
      if (mode !== 'playing') speak({ restart: true });
      else setStatus('Penjelasan otomatis aktif saat berganti bagian.');
    } else {
      stop();
      setStatus('Penjelasan otomatis dimatikan. Tekan Dengarkan untuk memutar.');
    }
  });
  document.getElementById('guide-jump').addEventListener('click', () => {
    // Close on small screens so the destination is not covered by the guide.
    if (innerWidth <= 540) close();
  });

  audio.addEventListener('ended', () => {
    setMode('idle');
    setStatus(follow.checked ? 'Selesai. Gulir ke bagian berikutnya untuk lanjut.' : 'Selesai. Tekan Ulangi jika ingin mendengar lagi.');
  });
  audio.addEventListener('error', () => {
    if (!open || !audio.getAttribute('src')) return;
    setMode('idle');
    follow.checked = false;
    setStatus('Audio tidak tersedia. Penjelasan teks tetap bisa dibaca.');
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      stop();
      follow.checked = false;
      clearTimeout(settleTimer);
      clearTimeout(walkTimer);
      root.dataset.walking = 'false';
      if (open) setStatus('Suara dihentikan saat berpindah tab. Tekan Dengarkan untuk lanjut.');
    }
  });

  addEventListener('scroll', () => {
    if (!open || !sections.length) return;
    clearTimeout(settleTimer);
    clearTimeout(walkTimer);
    root.dataset.direction = scrollY >= lastY ? 'down' : 'up';
    lastY = scrollY;
    root.dataset.walking = 'true';
    walkTimer = setTimeout(() => { root.dataset.walking = 'false'; }, 650);
    if (!scrollFrame) {
      scrollFrame = requestAnimationFrame(() => {
        scrollFrame = null;
        const next = visibleSection();
        if (next?.id !== current?.id) render(next);
      });
    }
    // Debounce narration, not scrolling. Fast scrolls should never queue voices.
    settleTimer = setTimeout(() => {
      if (!open || !follow.checked || document.hidden) return;
      render(visibleSection());
      if (current?.id !== playedSection && mode !== 'playing') speak({ restart: true });
    }, 900);
  }, { passive: true });
  root.hidden = false;
})();
