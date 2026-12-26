(() => {
  const $ = selector => document.querySelector(selector);
  const root = $('#guide'), character = $('#guide-character');
  const links = [...document.querySelectorAll('nav a')];
  const panel = $('#resources'), play = $('#guide-play'), pause = $('#guide-motion');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const audio = new Audio();
  const status = $('#guide-status');
  const hint = 'Geser untuk berpindah adegan';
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
  // Batas potongan berada di jeda antarkalimat rekaman Gemini lokal.
  const film = [
    {
      title:'Dari percakapan ke catatan keperawatan', item:'hello', end:6.32,
      subtitles:[[0,'Halo, aku pemandu NAWALA.'],[2,'Aplikasi ini membantu mengubah percakapan perawat dan pasien menjadi catatan.']],
      beats:[[0,'Halo! Aku NAWALA.','guide'],[2.6,'Boleh saya rekam percakapan kita?','nurse'],[4.9,'Boleh, Bu.','patient']],
    },
    {
      title:'Bot BPJS · Rekam dengan izin pasien', item:'mic', end:4.68,
      subtitles:[[0,'NAWALA membantu merekam percakapan perawat dan pasien.']],
      beats:[[0,'Apa yang dirasakan hari ini?','nurse'],[2.1,'Saya mual sejak pagi.','patient']],
    },
    {
      title:'Papan komunikasi pasien', item:'water', end:7.08,
      subtitles:[[0,'Papan komunikasi sentuh membantu pasien menyampaikan kebutuhan,'],[4,'misalnya meminta minum atau bantuan.']],
      beats:[[0,'Sulit bicara? Sentuh kartunya.','guide'],[3.5,'Saya haus, minta minum.','patient']],
      actions:'<button data-water>Haus</button><button data-help>Panggil suster</button>',
    },
    {
      title:'Anamnesis Terpandu', item:'phone', source:'fitur-komunikasi', start:7.08, end:8.07,
      subtitles:[[0,'Anamnesis Terpandu menyediakan pertanyaan terstandar melalui suara.'],[4.95,'Pilih bantuan yang sesuai dengan kebutuhan komunikasi pasien.']],
      beats:[[0,'Suara aplikasi · Apa keluhan Anda?','tts'],[2.3,'Saya mual.','patient'],[3.8,'Suara aplikasi · Sejak kapan?','tts'],[5.85,'Sejak pagi.','patient']],
    },
    {
      title:'Draf dokumen keperawatan', item:'notes', source:'fitur-rekam', start:4.68, end:5.58,
      subtitles:[[0,'Suara diubah menjadi transkrip dan draf catatan.'],[3.48,'Transkrip asli tetap bisa dibaca.']],
      beats:[[0,'Saya mual sejak pagi.','patient'],[1.25,'','paper'],[2.3,'','symptom'],[3.6,'','onset']],
    },
    {
      title:'Tinjau sebelum berbagi', item:'check', source:'fitur-rekam', start:10.26, end:3.84,
      subtitles:[[0,'Perawat perlu memeriksa dan memperbaiki hasilnya sebelum dibagikan.']],
      beats:[[0,'','review']],
      actions:'<button data-panel="steps">Lihat langkah</button>',
    },
    {
      title:'Mulai bersama NAWALA', item:'phone', end:8.67,
      subtitles:[[0,'Untuk merekam dengan mikrofon ponsel, pilih Unduh APK Android.'],[4.4,'Kalau ingin membuka aplikasi lewat browser, pilih Buka versi web.']],
      beats:[[0,'Rekam di Android','guide'],[4.4,'Tinjau catatan di web','guide']],
      actions:'<a class="apk" download="NAWALA.apk">Unduh Android ↓</a><button data-panel="install">Cara pasang</button>',
    },
  ];
  let index = -1, narration = [], tracks = {}, voice = !reduced.matches, paused = false, elapsed = 0, generation = 0;
  let position = -105, origin = position;
  const stops = [0, 14, 36, 6, 0, 0, 20];
  let resumeAfterPanel = false, finished = false, choice = '';
  const id = i => links[i].hash.slice(1);
  const fromHash = () => location.hash === '#fitur' ? 1 : Math.max(0, links.findIndex(a => a.hash === location.hash));
  const lineAt = (cues,time) => cues.reduce((last,cue) => cue[0] <= time ? cue : last, cues[0]);
  // Simulasi memakai data fiktif. Tidak ada akses mikrofon atau sesi pengguna.
  const mic = '<svg viewBox="0 0 32 32"><rect x="11" y="3" width="10" height="17" rx="5"/><path d="M6 14a10 10 0 0 0 20 0M16 24v5M11 29h10"/></svg>';
  const bars = '<div class="signal">' + '<i></i>'.repeat(13) + '</div>';
  const demoFrames = [
    [
      ['Tampilan aplikasi', 'Ketuk Tampilan di kanan atas halaman ini. Pilih gambar untuk memperbesarnya.',
        '<div class="mock-top">NAWALA <b class="target">Tampilan</b></div><div class="mock-home">Lihat layar aplikasi</div>'],
      ['Beranda', 'Di HP, ketuk Bot di menu bawah. Di komputer, cari Bot di sisi kiri.',
        '<div class="mock-home">Selamat datang, Perawat!</div><div class="mock-nav">Beranda <b class="target">Bot</b> Dokumentasi</div>'],
      ['Bot Perawat', 'Pilih satu dari tiga alat. Papan Komunikasi juga bisa dipakai di web.',
        '<span>Bot BPJS</span><span>Papan Komunikasi</span><span>Anamnesis Terpandu</span>'],
    ],
    [
      ['Bot Perawat', 'Di aplikasi Android, buka Bot lalu ketuk kartu Bot BPJS yang paling atas.',
        '<span class="target">Bot BPJS</span><span>Papan Komunikasi</span><span>Anamnesis Terpandu</span>'],
      ['Bot BPJS', 'Dengan izin pasien, ketuk mikrofon di tengah untuk mulai merekam.',
        '<div class="round target">'+mic+'</div><b>Tekan untuk mulai merekam</b>'],
      ['Bot BPJS', 'Setelah percakapan selesai, ketuk tombol berhenti untuk memproses rekaman.',
        bars+'<div class="round stop target">■</div><b>Merekam sesi…</b>'],
    ],
    [
      ['Bot Perawat', 'Buka Bot, lalu pilih Papan Komunikasi. Bisa di web maupun Android.',
        '<span>Bot BPJS</span><span class="target">Papan Komunikasi</span><span>Anamnesis Terpandu</span>'],
      ['Papan Komunikasi', 'Pasien cukup mengetuk kartu Haus di tab Papan.',
        '<div class="mock-grid"><span>Nyeri</span><span>Sesak napas</span><span class="target">🥤 Haus</span><span>Lapar</span></div>'],
      ['Pilihan pasien', 'Papan menampilkan pilihan pasien dan membacakannya bila suara tersedia.',
        '<strong class="spoken">“Saya haus, minta minum.”</strong>'+bars],
    ],
    [
      ['Bot Perawat', 'Di Android, buka Bot dan pilih Anamnesis Terpandu.',
        '<span>Bot BPJS</span><span>Papan Komunikasi</span><span class="target">Anamnesis Terpandu</span>'],
      ['Anamnesis Terpandu', 'Ketuk Mulai anamnesis. Aplikasi membacakan pertanyaan satu per satu.',
        '<b>Pertanyaan suara</b>'+bars+'<span class="target">Mulai anamnesis</span>'],
      ['Suara aplikasi', 'Setelah pertanyaan, ketuk mikrofon untuk merekam jawaban. Ketuk lagi untuk selesai.',
        '<strong>Apa keluhan Anda?</strong><div class="round target">'+mic+'</div>'],
      ['Jawaban pasien', 'Periksa teks jawaban. Perbaiki jika salah dengar, lalu ketuk Lanjut.',
        '<div class="typed">Saya mual.</div><span class="target">Lanjut →</span>'],
    ],
    [
      ['Dokumentasi', 'Di HP, ketuk Dokumentasi di bawah. Di komputer, pilih Dokumentasi di kiri.',
        '<div class="mock-home">Catatan terbaru</div><div class="mock-nav">Beranda Bot <b class="target">Dokumentasi</b></div>'],
      ['Dokumentasi', 'Pilih sesi untuk melihat transkrip, jawaban anamnesis, atau riwayat Papan.',
        '<span class="target">Bot BPJS · Hari ini</span><span>Anamnesis Terpandu</span><span>Papan Komunikasi</span>'],
    ],
    [
      ['Pratinjau laporan', 'Cocokkan draf dengan teks asli. Perawat bisa memperbaikinya sebelum berbagi.',
        '<b>“Saya mual sejak pagi.”</b><div class="typed">Mual sejak pagi.</div>'],
      ['Di browser', 'Di web, pilih Cetak / Simpan PDF. Ekspor berkas PDF dan DOCX langsung tersedia di Android.',
        '<span class="target">Cetak / Simpan PDF</span>'],
    ],
    [
      ['Lainnya', 'Di menu Lainnya, atur tema tampilan atau buka informasi akun.',
        '<div class="mock-home">Tema tampilan · Akun</div><div class="mock-nav">Bot Dokumentasi <b class="target">Lainnya</b></div>'],
      ['Panduan Beranda', 'Di Beranda, ketuk tanda tanya di kanan atas untuk membuka panduan lagi.',
        '<div class="mock-top">NAWALA <b class="target">?</b></div><div class="mock-home">Panduan beranda</div>'],
    ],
  ];
  const reactions = [
    [],
    ['Saya buka Bot BPJS.', 'Boleh saya rekam?', 'Saya mual sejak pagi.'],
    ['Silakan pilih kartu.', 'Saya pilih Haus.', 'Saya haus, minta minum.'],
    ['Mari mulai.', 'Dengarkan pertanyaannya.', 'Saya mual.', 'Saya cek jawabannya.'],
    [], [], [],
  ];
  const demo = $('.demo');
  const finger = $('.finger');
  const demoButton = $('.try-demo');
  let demoTime = null, lastFrame = -1;
  const stepSeconds = 3.65;
  function drawDemo() {
    const frames = demoFrames[index];
    const n = Math.min(frames.length-1,Math.floor(demoTime / stepSeconds));
    if (n === lastFrame) return;
    lastFrame = n;
    const [title,caption,body] = frames[n];
    const line = reactions[index][n];
    const actor = $('.actor');
    actor.hidden = !line;
    if (line) {
      const patient = index === 2 ? n > 0 : n === 2;
      actor.classList.toggle('patient-speaking',patient);
      actor.querySelector('span').textContent = line;
    }
    $('.device-title').textContent = title;
    $('.device-body').innerHTML = body;
    $('#guide-caption').textContent = caption;
    $('.balloon').textContent = '';
    root.dataset.beat = 'demo';
    root.dataset.action = ['menu','record','tap','speak','find','verify','finish'][index];
    demo.hidden = false;
    if (index === 0 && n === 0) root.dataset.action = 'gallery';
    const target = $('.device .target');

    finger.hidden = !target;
    if (target) target.appendChild(finger);
    demoButton.textContent = 'Lewati contoh →';
    status.textContent = 'Contoh ' + (n+1) + ' dari ' + frames.length;
  }
  function resetDemo() {
    demoTime = null;
    lastFrame = -1;
    demo.hidden = true;
    delete root.dataset.action;
    demoButton.textContent = 'Lihat contoh';
    demoButton.hidden = false;
  }
  function complete() {
    audio.pause();
    restBeak();
    if (index < film.length-1 && !reduced.matches) return go(index+1);
    paused = true;
    finished = index === film.length-1;
    updateButtons();
    if (finished) {
      status.textContent = 'Cerita selesai';
      demoButton.hidden = true;
      document.body.style.setProperty('--time',1);
      openPanel('install');
    }
  }
  function startDemo() {
    generation++;
    cancelAnimationFrame(frame);
    audio.pause();
    restBeak();
    paused = false;
    updateButtons();
    root.dataset.speaking = 'false';
    if (demoTime === null) {
      // Pengunjung bisa langsung memilih contoh sebelum maskot selesai berjalan.
      paint(film[index].end);
      closeDialogue();
      demoTime = 0;
    }
    const begin = performance.now() - demoTime * 1000;
    const duration = demoFrames[index].length * stepSeconds;
    function advance(now) {
      if (paused) return;
      demoTime = Math.max(0,(now - begin)/1000);
      if (demoTime >= duration) return complete();
      drawDemo();
      document.body.style.setProperty('--time',(index + .55 + .45*demoTime/duration)/film.length);
      frame = requestAnimationFrame(advance);
    }
    advance(performance.now());
  }
  demoButton.onclick = () => {
    if (demoTime === null) startDemo();
    else {
      cancelAnimationFrame(frame);
      if (reduced.matches && index < film.length-1) go(index+1);
      else complete();
    }
  };
  const names = {nurse:'Perawat', patient:'Pasien', tts:'Suara aplikasi'};
  const speakerTag = $('.speaker-tag');
  const splitView = $('.diarization');
  let splitMode = '';
  function closeDialogue() {
    delete root.dataset.speaker;
    root.style.removeProperty('--talk');
    splitView.hidden = speakerTag.hidden = true;
    splitMode = '';
  }
  function drawTurns(track, labelled) {
    // Simulasi memakai waktu klip sintetis. Tidak ada identifikasi suara pengunjung.
    const turns = track.cues.filter(c => c.role === 'nurse' || c.role === 'patient');
    const start = turns[0].at;
    const duration = turns.at(-1).until - start;
    const lanes = $('.lanes'), transcript = $('.turns');
    lanes.replaceChildren();
    transcript.replaceChildren();
    for (const role of ['nurse','patient']) {
      const lane = document.createElement('div');
      lane.className = 'lane';
      lane.innerHTML = '<b></b><div class="soundline"></div>';
      lane.firstChild.textContent = role === 'nurse' ? 'Pembicara 1' : 'Pembicara 2';
      lanes.append(lane);
    }
    turns.forEach((turn,i) => {
      const patient = turn.role === 'patient';
      const wave = document.createElement('span');
      wave.style.left = (turn.at-start)/duration*100+'%';
      wave.style.width = (turn.until-turn.at)/duration*100+'%';
      wave.style.setProperty('--after',i*.84+'s');
      const samples = track.levels.slice(Math.round(turn.at*40),Math.round(turn.until*40));
      for (let k = 0; k < 16; k++) {
        const bar = document.createElement('i');
        const at = Math.floor(k*samples.length/16);
        const peak = Math.max(0,...Array.from(samples.slice(at,at+5),v=>parseInt(v,16)));
        bar.style.height = peak/15*100+'%';
        wave.append(bar);
      }
      lanes.children[Number(patient)].lastChild.append(wave);
      const line = document.createElement('div');
      line.className = 'turn '+turn.role;
      line.style.setProperty('--after',i*.84+'s');
      const label = document.createElement('b');
      label.textContent = labelled ? names[turn.role] : 'Pembicara '+(patient ? 2 : 1);
      line.append(label,document.createTextNode(turn.text));
      transcript.append(line);
    });
    $('.diarization h2').textContent = labelled ? 'Dari konteks ke peran' : 'Siapa bicara, kapan?';
  }
  function dialogueAt(track, time) {
    const cue = track.cues.reduce((last,c) => c.at <= time ? c : last,track.cues[0]);
    const role = cue.role;
    const person = names[role];
    const split = role === 'split' || role === 'labels';
    if (person) {
      if (root.dataset.speaker !== role) root.dataset.speaker = role;
      if (speakerTag.textContent !== person) speakerTag.textContent = person;
    } else if (root.dataset.speaker) delete root.dataset.speaker;
    speakerTag.hidden = !person;
    splitView.hidden = !split;
    if (split && splitMode !== role) drawTurns(track, role === 'labels');
    splitMode = split ? role : '';
    const progress = (time-cue.at)/(cue.until-cue.at);
    const part = cue.parts && lineAt(cue.parts,progress);
    const beat = part?.[2] || role;
    const text = part?.[1] || cue.text;
    const caption = person ? person+' · '+cue.text : text;
    const bubble = person ? cue.text : cue.bubble || '';
    return [bubble,beat,caption];
  }
  function paint(time) {
    const scene = film[index];
    const track = tracks[id(index)];
    const [text,role,subtitle] = track ? dialogueAt(track,time)
      : [...lineAt(scene.beats,time).slice(1),lineAt(scene.subtitles,time)[1]];
    if (root.dataset.beat !== role) root.dataset.beat = role;
    const speech = choice || text;
    const balloon = $('.balloon');
    if (balloon.textContent !== speech) {
      balloon.textContent = speech;
      if (!reduced.matches && speech) balloon.animate([
        {opacity:0,transform:'translateY(12px) scale(.85)'},{opacity:1,transform:'none'}
      ], {duration:340,easing:'ease-out'});
    }
    const caption = $('#guide-caption');
    const displayText = choice ? 'Papan Komunikasi ? '+choice : subtitle;
    if (caption.textContent !== displayText) caption.textContent = displayText;
    const share = index === 0 && track ? 1 : .55;
    document.body.style.setProperty('--time',(index + share*Math.min(1,time/scene.end))/film.length);
    // Langkah mengikuti perpindahan maskot di lantai.
    const distance = stops[index] - origin;
    const walk = distance ? Math.min(1,time / Math.max(.55,Math.abs(distance)*.017)) : 1;
    position = origin + distance * walk;
    root.classList.toggle('walking', !reduced.matches && walk < 1);
    if (!reduced.matches) {
      const angle = walk * Math.PI * (Math.abs(distance) > 60 ? 6 : 2);
      const phase = Math.sin(angle) * Math.sign(distance);
      character.style.setProperty('--travel', position+'%');
      character.style.setProperty('--bob', -Math.abs(phase)*3.5+'%');
      character.style.setProperty('--stride', phase*32+'deg');
      character.style.setProperty('--lift', Math.max(0,phase)*-18+'px');
      character.style.setProperty('--back', Math.min(0,phase)*18+'px');
    }
  }
  function updateButtons() {
    play.textContent = voice ? 'Bisukan' : play.classList.contains('needs-tap') ? 'Buka suara' : 'Dengarkan';
    play.setAttribute('aria-pressed', voice);
    character.setAttribute('aria-label', voice ? 'Matikan suara' : 'Dengarkan cerita');
    pause.textContent = finished ? '↺' : paused ? '▶' : 'Ⅱ';
    pause.setAttribute('aria-label', finished ? 'Putar dari awal' : paused ? 'Lanjutkan cerita' : 'Jeda cerita');
    root.classList.toggle('guide-still', paused || reduced.matches);
    root.dataset.speaking = String(!paused);
  }
  function run() {
    const request = ++generation;
    restBeak();
    audio.pause();
    updateButtons();
    const scene = film[index];
    const track = tracks[id(index)];
    const entry = track || narration.find(item => item.id === (scene.source || id(index)));
    const offset = track ? 0 : scene.start || 0;
    const start = performance.now() - elapsed * 1000;
    function tick(now) {
      if (request !== generation) return;
      elapsed = Math.max(0,voice ? audio.currentTime-offset : (now-start)/1000);
      if (elapsed >= scene.end || (voice && audio.ended)) {
        if (!reduced.matches) {
          // Langsung lanjut dari izin pasien ke percakapan tanpa memotongnya dengan menu.
          if (index === 0 && track) return go(1);
          return startDemo();
        }

        elapsed = scene.end;
        paint(elapsed);
        complete();
        return;
      }
      paint(elapsed);
      if (!reduced.matches) {
        const sample = (track?.levels || envelopes[entry?.audio])?.[Math.floor((elapsed+offset)*40)];
        openness += (parseInt(sample || '0',16)/15 - openness)*.52;
        if (root.dataset.speaker) {
          root.style.setProperty('--talk',openness.toFixed(2));
          articulate(0);
        } else articulate(openness);
      }
      frame = requestAnimationFrame(tick);
    }
    if (paused) return;
    if (demoTime !== null) return startDemo();
    status.textContent = voice ? 'Simulasi · suara AI' : hint;
    if (!voice || !entry) return tick(performance.now());
    if (audio.getAttribute('src') !== entry.audio) audio.src = entry.audio;
    audio.currentTime = elapsed + offset;
    audio.play().then(() => {
      if (request === generation) tick(performance.now());
    }).catch(error => {
      if (request !== generation) return;
      voice = false;
      const blocked = error.name === 'NotAllowedError';
      play.classList.toggle('needs-tap',blocked);
      run();
      status.textContent = blocked ? 'Ketuk untuk mendengarkan' : 'Suara tidak tersedia. Ikuti teks.';
    });
  }
  function replay() {
    resetDemo();
    finished = false;
    elapsed = 0;
    paused = false;
    choice = '';
    origin = position;
    run();
  }
  function show(i) {
    resetDemo();
    closeDialogue();
    if (panel.open) panel.close();
    origin = position;
    index = (i + film.length) % film.length;
    const scene = film[index];
    root.dataset.section = id(index);
    root.dataset.item = scene.item;
    links.forEach((a,j) => j === index ? a.setAttribute('aria-current','step') : a.removeAttribute('aria-current'));
    const active = links[index];
    $('nav').scrollLeft = active.offsetLeft - ($('nav').clientWidth - active.clientWidth)/2;
    $('h1').textContent = scene.title;
    $('.example').innerHTML = scene.actions || '';
    if ($('.apk')) $('.apk').href = $('#install a[download]').href;
    $('#guide-next').textContent = index === film.length-1 ? 'Ke awal ↺' : 'Lanjut →';
    finished = false;
    choice = '';
    elapsed = 0;
    paused = reduced.matches && !voice;
    paint(paused && scene.item === 'notes' ? 4 : 0);
    run();
  }
  function go(i) {
    const next = (i + film.length) % film.length;
    history.replaceState(null,'',links[next].hash);
    show(i);
  }
  function toggle() {
    if (finished) return go(0);
    if (demoTime !== null && paused && demoTime >= demoFrames[index].length * stepSeconds) return replay();
    if (elapsed >= film[index].end) elapsed = 0;
    paused = !paused;
    if (!paused && choice) { choice = ''; root.dataset.item = film[index].item; }
    run();
  }
  function toggleVoice() {
    play.classList.remove('needs-tap');
    voice = !voice;
    if (voice && finished) go(0);
    else if (voice) replay();
    else run();
  }
  character.onclick = play.onclick = toggleVoice;
  pause.onclick = toggle;
  $('#guide-replay').onclick = replay;
  $('#previous').onclick = () => go(index-1);
  $('#guide-next').onclick = () => go(index+1);
  function openPanel(name) {
    resumeAfterPanel = !paused;
    if (resumeAfterPanel) toggle();
    for (const section of panel.children) {
      if (section.matches('section')) section.hidden = section.id !== name;
    }
    if (name === 'steps') selectStep(2);
    if (name === 'install') $('.install-steps').open = true;
    panel.setAttribute('aria-label', {tampilan:'Tampilan aplikasi',steps:'Cara kerja',install:'Android dan versi web'}[name]);
    panel.showModal();
    panel.scrollTop = 0;
  }
  $('.watch-again').onclick = () => {
    resumeAfterPanel = false;
    panel.close();
    go(0);
  };
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href^="#"]');
    if (link && links.some(a => a.hash === link.hash)) {
      event.preventDefault();
      go(links.findIndex(a => a.hash === link.hash));
    }
    const button = event.target.closest('[data-panel]');
    if (button) openPanel(button.dataset.panel);
    if (event.target.closest('[data-water],[data-help]')) {
      if (demoTime !== null) replay();
      if (!paused) toggle();
      const water = event.target.hasAttribute('data-water');
      choice = water ? 'Saya haus, minta minum.' : 'Tolong panggil suster.';
      paint(elapsed);
      root.dataset.speaker = 'tts';
      speakerTag.textContent = names.tts;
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
  reduced.addEventListener('change', () => { voice = false; show(index); });
  panel.addEventListener('close', () => {
    if (resumeAfterPanel && paused && !document.hidden) toggle();
    resumeAfterPanel = false;
  });
  play.disabled = character.disabled = true;
  async function readGuide(file, fallback) {
    try {
      const response = await fetch('guide/'+file, {cache:'no-cache'});
      if (response.ok) return await response.json();
    } catch { /* Teks bawaan tetap dapat dibaca. */ }
    return fallback;
  }
  Promise.all([readGuide('narration.json',{sections:[]}),readGuide('dialogues.json',{})]).then(([data,dialogues]) => {
    narration = data.sections;
    tracks = dialogues;
    film.forEach((scene,i) => {
      if (tracks[id(i)]) scene.end = tracks[id(i)].end;
    });
    play.disabled = character.disabled = false;
    show(fromHash());
  });
})();
