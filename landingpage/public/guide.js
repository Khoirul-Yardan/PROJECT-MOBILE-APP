(() => {
  const $ = selector => document.querySelector(selector);
  const root = $('#guide'), character = $('#guide-character');
  const links = [...document.querySelectorAll('nav a')];
  const panel = $('#resources'), play = $('#guide-play'), pause = $('#guide-motion');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const audio = new Audio();
  const status = $('#guide-status');
  const hint = 'Geser untuk ganti materi';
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
  // Penanda waktu mengikuti jeda suara pada berkas narasi lokal.
  const lessons = [
    ['Dengarkan pasien.', 'Catat ceritanya.', 'hello', '#a9e8ef', '#ffdb88',
      '<button data-panel="tampilan">Lihat aplikasi ↗</button><a href="#unduh">Unduh Android ↓</a>',
      [0, 2, 6.45, 10.25, 11.7, 13.25], 'Aku bantu mengubah percakapan perawat dan pasien menjadi catatan.'],
    ['Satu percakapan,', 'dua suara.', 'mic', '#ffd7bd', '#ff9a75',
      '<div><b>Perawat</b>Apa yang dirasakan?</div><div><b>Pasien</b>Saya mual sejak pagi.</div>',
      [0, 4.8, 8.2, 10.5, 14.1], 'Dengan izin pasien, rekam percakapan di Android. Teks asli tetap bisa dibaca.'],
    ['Dari ucapan', 'ke draf catatan.', 'notes', '#d7caff', '#b49def',
      '<div><b>Transkrip asli</b>“Saya mual sejak pagi.”</div><div><b>Draf AI</b>Mual sejak pagi.</div>',
      [0, 6, 8.9, 14.325], 'Cocokkan draf dengan transkrip asli. AI tidak menetapkan diagnosis.'],
    ['Sulit bicara?', 'Cukup sentuh.', 'water', '#a5e8d3', '#69d3bd',
      '<button data-water>Minum</button><button data-help>Bantuan</button><strong id="choice" role="status">Coba pilih kartu</strong>',
      [0, 7.25, 12.1, 15.15], 'Pasien bisa memilih kartu untuk menyampaikan kebutuhan.'],
    ['Periksa dulu,', 'baru bagikan.', 'check', '#ffdf8d', '#ffc052',
      '<button data-panel="steps">1. Rekam</button><button data-panel="steps">2. Baca</button><button data-panel="steps">3. Tinjau</button>',
      [0, 2, 8.8, 12.2, 14.5, 17], 'Perawat memeriksa dan memperbaiki catatan. Dokter memverifikasi diagnosis di luar aplikasi.'],
    ['Mulai pakai', 'NAWALA.', 'phone', '#a6d8ff', '#6eb6ff',
      '<a class="apk" download="NAWALA.apk">Unduh Android ↓</a><button data-panel="install">Cara pasang</button>',
      [0, 4.5, 9, 13.3, 15.325], 'Rekam di Android atau buka versi web untuk meninjau catatan.'],
  ];
  let index = -1, narration = [], voice = false, paused = false, elapsed = 0, generation = 0;
  let resumeAfterPanel = false;
  const id = i => links[i].hash.slice(1);
  const current = () => narration.find(item => item.id === id(index));
  const fromHash = () => location.hash === '#fitur' ? 1 : Math.max(0, links.findIndex(a => a.hash === location.hash));
  function updateButtons() {
    play.textContent = voice ? 'Matikan suara' : 'Dengarkan';
    play.setAttribute('aria-pressed', voice);
    character.setAttribute('aria-label', voice ? 'Matikan suara' : 'Dengarkan maskot');
    pause.textContent = paused ? '▶' : 'Ⅱ';
    pause.setAttribute('aria-label', paused ? 'Lanjutkan materi' : 'Jeda materi');
    root.classList.toggle('guide-still', paused || reduced.matches);
    root.dataset.speaking = String(!paused);
  }
  function stop() {
    generation++;
    restBeak();
    audio.pause();
    root.dataset.speaking = 'false';
  }
  function run() {
    stop();
    updateButtons();
    const entry = current();
    const [, , , , , , cues, summary] = lessons[index];
    const lines = [];
    const times = [];
    // Pecah kalimat panjang agar tak menutupi kontrol pada layar pendek.
    entry?.text.split(/(?<=\.)\s+/).forEach((sentence, i) => {
      const split = sentence.length > 72 ? sentence.lastIndexOf(' ', Math.ceil(sentence.length * .56)) : -1;
      times.push(cues[i]);
      if (split > 0) {
        lines.push(sentence.slice(0, split), sentence.slice(split + 1));
        times.push(cues[i] + (cues[i+1] - cues[i]) * split / sentence.length);
      } else lines.push(sentence);
    });
    const end = cues.at(-1);
    const request = generation;
    const start = performance.now() - elapsed * 1000;
    const caption = $('#guide-caption');
    let last = -1;
    function tick(now) {
      elapsed = voice ? audio.currentTime : Math.max(0, now - start) / 1000;
      let n = 0;
      while (n < times.length - 1 && elapsed >= times[n+1]) n++;
      if (n !== last) {
        last = n;
        caption.textContent = lines[n] || summary;
      }
      document.body.style.setProperty('--time', Math.min(1,elapsed/end));
      if (!reduced.matches) {
        const sample = envelopes[entry?.audio]?.[Math.floor(elapsed * 40)];
        openness += (parseInt(sample || '0',16)/15 - openness)*.52;
        articulate(openness);
      }
      if (voice ? !audio.ended : elapsed < end) frame = requestAnimationFrame(tick);
      else {
        restBeak();
        root.dataset.speaking = 'false';
        caption.textContent = summary;
        status.textContent = hint;
        paused = true;
        updateButtons();
      }
    }
    if (paused) return;
    status.textContent = voice ? 'Narasi suara AI' : hint;
    if (!voice) return tick(performance.now());
    if (!entry) return;
    if (audio.getAttribute('src') !== entry.audio) audio.src = entry.audio;
    audio.currentTime = elapsed;
    audio.play().then(() => {
      if (request === generation) tick(performance.now());
    }).catch(() => {
      if (request !== generation) return;
      voice = false;
      run();
      status.textContent = 'Suara tidak tersedia. Ikuti teks.';
    });
  }
  function replay() {
    elapsed = 0;
    paused = false;
    run();
  }
  function show(i) {
    if (panel.open) panel.close();
    const direction = i < index ? -1 : 1;
    index = (i + lessons.length) % lessons.length;
    const [title, accent, item, sky, disc, example, , summary] = lessons[index];
    root.dataset.section = id(index);
    root.dataset.item = item;
    document.body.style.setProperty('--sky-color', sky);
    document.body.style.setProperty('--disc', disc);
    links.forEach((a,j) => j === index ? a.setAttribute('aria-current','step') : a.removeAttribute('aria-current'));
    const active = links[index];
    $('nav').scrollLeft = active.offsetLeft - ($('nav').clientWidth - active.clientWidth)/2;
    $('.chapter').textContent = '0' + (index+1) + ' / 06   ·   ' + active.textContent;
    $('h1').innerHTML = title + '<br><em>' + accent + '</em>';
    $('.example').innerHTML = example;
    if ($('.apk')) $('.apk').href = $('#install a[download]').href;
    $('#guide-next').textContent = index === 5 ? 'Ke awal ↺' : 'Lanjut →';
    $('#guide-caption').textContent = summary;
    document.body.style.setProperty('--time', 0);
    elapsed = 0;
    paused = (reduced.matches && !voice) || panel.open;
    run();
    if (reduced.matches) return;
    const ease = 'cubic-bezier(.22,.82,.25,1)';
    function move(selector, frames, duration, delay = 0) {
      const node = $(selector);
      node.getAnimations().filter(a => !a.animationName).forEach(a => a.cancel());
      node.animate(frames, {duration, delay, easing:ease, fill:'backwards'});
    }
    move('.guide-walker', [
      {transform:'translateX('+direction*45+'%) rotate('+direction*14+'deg)',opacity:0},
      {transform:'translate(-4%,-6%) rotate(-5deg)',opacity:1,offset:.62},
      {transform:'none'}], 760);
    move('.props', [{transform:'scale(.05) rotate(-75deg)'},{transform:'scale(1.12)'},{transform:'none'}],640,230);
    move('.intro', [{opacity:0,transform:'translateY('+direction*52+'px)'},{opacity:1,transform:'none'}],510);
    move('.example', [{opacity:0,transform:'translate(18%,-25%) rotate(5deg)'},{opacity:1,transform:'none'}],550,350);
    move('.orbit', [{transform:'rotate(-120deg) scale(.55)'},{transform:'none'}],950);
  }
  function go(i) {
    const next = (i + lessons.length) % lessons.length;
    history.replaceState(null,'',links[next].hash);
    show(i);
  }
  function toggle() {
    if (elapsed >= lessons[index][6].at(-1) - .1 || audio.ended && voice) elapsed = 0;
    paused = !paused;
    run();
  }
  function toggleVoice() {
    voice = !voice;
    if (voice) replay();
    else run();
  }
  character.onclick = play.onclick = toggleVoice;
  pause.onclick = toggle;
  $('#guide-replay').onclick = replay;
  $('#previous').onclick = () => go(index-1);
  $('#guide-next').onclick = () => go(index+1);
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href^="#"]');
    if (link && links.some(a => a.hash === link.hash)) {
      event.preventDefault();
      go(links.findIndex(a => a.hash === link.hash));
    }
    const button = event.target.closest('[data-panel]');
    if (button) {
      resumeAfterPanel = !paused;
      if (resumeAfterPanel) toggle();
      for (const section of panel.children) {
        if (section.matches('section')) section.hidden = section.id !== button.dataset.panel;
      }
      if (button.dataset.panel === 'steps') selectStep([...$('.example').children].indexOf(button));
      panel.showModal();
      panel.scrollTop = 0;
    }
    if (event.target.closest('[data-water],[data-help]')) {
      const water = event.target.hasAttribute('data-water');
      $('#choice').textContent = water ? 'Saya ingin minum.' : 'Saya perlu bantuan.';
      root.dataset.item = water ? 'water' : 'check';
    }
  });
  addEventListener('hashchange', () => show(fromHash()));
  addEventListener('keydown', e => {
    if (panel.open || e.altKey || e.ctrlKey || e.metaKey || e.repeat) return;
    if (['ArrowLeft','ArrowUp','PageUp','ArrowRight','ArrowDown','PageDown'].includes(e.key)) {
      e.preventDefault();
      go(index + (['ArrowLeft','ArrowUp','PageUp'].includes(e.key) ? -1 : 1));
    }
  });
  // Satu gerakan trackpad sering mengirim puluhan event selama deselerasi.
  let total = 0, lastWheel = 0, locked = false;
  addEventListener('wheel', e => {
    if (panel.open || e.ctrlKey || e.target.closest('nav') || document.documentElement.scrollHeight > innerHeight + 2) return;
    e.preventDefault();
    if (e.timeStamp - lastWheel > 190) { total = 0; locked = false; }
    lastWheel = e.timeStamp;
    if (locked) return;
    total += (Math.abs(e.deltaX)>Math.abs(e.deltaY) ? e.deltaX : e.deltaY) * (e.deltaMode ? 32 : 1);
    if (Math.abs(total) >= 44) { locked = true; go(index + Math.sign(total)); }
  }, {passive:false});
  const main = $('main');
  new ResizeObserver(() => {
    main.classList.toggle('fits', document.documentElement.scrollHeight <= innerHeight + 2);
  }).observe(document.body);
  let drag;
  main.addEventListener('pointerdown', e => {
    if (e.pointerType === 'mouse' && e.button === 0 && !e.target.closest('button,a')) drag = e;
  });
  addEventListener('pointerup', e => {
    if (!drag) return;
    const distance = drag.clientX - e.clientX;
    drag = null;
    if (Math.abs(distance) > 75 && !getSelection().toString()) go(index + Math.sign(distance));
  });
  let touch;
  $('main').addEventListener('touchstart', e => {
    touch = e.touches.length === 1 ? e.touches[0] : null;
  }, {passive:true});
  $('main').addEventListener('touchcancel', () => { touch = null; });
  $('main').addEventListener('touchend', e => {
    if (!touch || e.touches.length || visualViewport?.scale > 1) return;
    const x = touch.clientX - e.changedTouches[0].clientX;
    const y = touch.clientY - e.changedTouches[0].clientY;
    touch = null;
    const vertical = Math.abs(y) > Math.abs(x);
    if (vertical && document.documentElement.scrollHeight > innerHeight + 2) return;
    const delta = vertical ? y : x;
    if (Math.abs(delta) > 42) go(index + Math.sign(delta));
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && !paused) toggle();
  });
  reduced.addEventListener('change', () => show(index));
  panel.addEventListener('close', () => {
    if (resumeAfterPanel && paused && !document.hidden) toggle();
    resumeAfterPanel = false;
  });
  play.disabled = character.disabled = true;
  show(fromHash());
  fetch('guide/narration.json').then(r => r.json()).then(data => {
    narration = data.sections;
    play.disabled = character.disabled = false;
    if (!paused) run();
  }).catch(() => { status.textContent = 'Panduan teks'; });
})();
