(() => {
  const $ = selector => document.querySelector(selector);
  const root = $('#guide'), character = $('#guide-character');
  const links = [...document.querySelectorAll('nav a')];
  const panel = $('#resources'), play = $('#guide-play'), pause = $('#guide-motion');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const audio = new Audio();
  const network = navigator.connection;
  const saver = network?.saveData || ['slow-2g','2g'].includes(network?.effectiveType);
  let buffering;
  audio.preload = 'none';
  const status = $('#guide-status');
  const hint = 'Ikuti teks di layar';
  const welcome = $('#welcome'), chapters = $('#chapters');
  welcome.oncancel = event => event.preventDefault();
  welcome.showModal();
  history.replaceState(null,'',location.pathname + location.search);
  links.forEach((link,i) => chapters.add(new Option((i+1)+' / '+links.length+' · '+link.textContent,i)));
  chapters.onchange = () => go(chapters.selectedIndex);
  $('#start').onclick = () => {
    welcome.close();
    go(0);
    $('#guide-next').focus({preventScroll:true});
  };
  const jaw = character.querySelector('.jaw');
  const mouth = character.querySelector('.mouth');
  const tongue = character.querySelector('.tongue');
  let frame, openness = 0;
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
  // Teks singkat tetap tersedia jika berkas dialog gagal dimuat.
  const film = [
    {
      title:'Dokumentasi anamnesis dan komunikasi pasien', item:'hello', end:6.32,
      subtitles:[[0,'Halo, aku pemandu NAWALA.'],[2,'Aplikasi ini membantu mengubah percakapan perawat dan pasien menjadi catatan.']],
      beats:[[0,'Halo! Aku NAWALA.','guide'],[2.6,'Boleh saya rekam percakapan kita?','nurse'],[4.9,'Boleh, Bu.','patient']],
    },
    {
      title:'Bot Dokumentasi Anamnesis', item:'mic', end:4.68,
      subtitles:[[0,'NAWALA membantu merekam percakapan perawat dan pasien.']],
      beats:[[0,'Apa yang dirasakan hari ini?','nurse'],[2.1,'Saya mual sejak pagi.','patient']],
    },
    {
      title:'Transkrip dan diarisasi', item:'notes', end:8,
      subtitles:[[0,'Percakapan diubah menjadi teks. Diarisasi memisahkan giliran bicara.'],[4,'Peran perawat dan pasien ditentukan dari konteks.']],
      beats:[[0,'Siapa yang berbicara, dan kapan?','guide']],
    },
    {
      title:'Draf dokumen keperawatan', item:'notes', end:5.58,
      subtitles:[[0,'Suara diubah menjadi transkrip dan draf catatan.'],[3.48,'Transkrip asli tetap bisa dibaca.']],
      beats:[[0,'Saya mual sejak pagi.','patient'],[1.25,'','paper'],[2.3,'','symptom'],[3.6,'','onset']],
    },
    {
      title:'Dari perawat ke dokter', item:'check', end:10,
      subtitles:[[0,'Perawat perlu memeriksa dan memperbaiki hasilnya sebelum dibagikan.'],[5,'Dokter memvalidasi informasi klinis di luar aplikasi untuk mendukung administrasi BPJS.']],
      beats:[[0,'','review'],[5,'','handoff'],[7,'','doctor']],
      actions:'<button data-panel="steps">Lihat langkah</button>',
    },
    {
      title:'Papan Komunikasi Pasien', item:'water', end:7.08,
      subtitles:[[0,'Papan komunikasi sentuh membantu pasien menyampaikan kebutuhan,'],[4,'misalnya meminta minum atau bantuan.']],
      beats:[[0,'Sulit bicara? Sentuh kartunya.','guide'],[3.5,'Saya haus, minta minum.','patient']],
    },
    {
      title:'Mulai bersama NAWALA', item:'phone', end:8.67,
      subtitles:[[0,'Untuk merekam dengan mikrofon ponsel, pilih Unduh APK Android.'],[4.4,'Untuk mencoba Papan Komunikasi, pilih Buka web di kanan atas.']],
      beats:[[0,'Rekam di Android','guide'],[4.4,'Coba Papan Komunikasi','guide']],
      actions:'<a class="apk" download="NAWALA-1.0.4.apk">Unduh Android ↓</a><button data-panel="install">Cara pasang</button>',
    },
  ];
  let index = -1, tracks = {}, voice = !reduced.matches && !saver, paused = true, elapsed = 0, generation = 0;
  let position = -105, origin = position;
  const stops = [0, 14, 0, 0, 0, 36, 20];
  let resumeAfterPanel = false, finished = false;
  const id = i => links[i].hash.slice(1);
  const fromHash = () => ['#fitur','#anamnesis'].includes(location.hash) ? 1 : Math.max(0, links.findIndex(a => a.hash === location.hash));
  const lineAt = (cues,time) => cues.reduce((last,cue) => cue[0] <= time ? cue : last, cues[0]);
  function complete() {
    if (index < film.length-1) return go(index+1);
    clearTimeout(buffering);
    audio.onwaiting = audio.onplaying = null;
    audio.pause();
    restBeak();
    paused = true;
    finished = true;
    updateButtons();
    status.textContent = 'Cerita selesai';
    document.body.style.setProperty('--time',1);
    openPanel('install');
  }
  const names = {nurse:'Perawat', patient:'Pasien', tts:'Suara aplikasi'};
  const speakerTag = $('.speaker-tag');
  const splitView = $('.diarization');
  let splitMode = '';
  function closeDialogue() {
    root.classList.remove('preview-cue');
    delete root.dataset.speaker;
    root.style.removeProperty('--talk');
    splitView.hidden = speakerTag.hidden = true;
    splitMode = '';
  }
  function drawTurns(track, labelled) {
    // Simulasi memakai waktu klip sintetis. Tidak ada identifikasi suara pengunjung.
    // Contoh transkrip dimulai sesudah pasien menyetujui perekaman.
    const turns = track.cues.filter(c =>
      (c.role === 'nurse' || c.role === 'patient') && !['izin','boleh'].includes(c.key));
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
    root.classList.toggle('preview-cue', cue.key === 'preview');
    const progress = (time-cue.at)/(cue.until-cue.at);
    const part = cue.parts && lineAt(cue.parts,progress);
    const role = part?.[2] || cue.role;
    const person = names[role];
    const split = role === 'split' || role === 'labels';
    if (person) {
      if (root.dataset.speaker !== role) root.dataset.speaker = role;
      if (speakerTag.textContent !== person) speakerTag.textContent = person;
    } else if (root.dataset.speaker) delete root.dataset.speaker;
    speakerTag.hidden = !person;
    splitView.hidden = !split;
    if (split && splitMode !== role) drawTurns(tracks['fitur-rekam'], role === 'labels');
    splitMode = split ? role : '';
    const text = part?.[1] || cue.text;
    const caption = person ? person+' · '+cue.text : text;
    const bubble = person ? cue.text : cue.bubble || '';
    return [bubble,role,caption];
  }
  function paint(time) {
    const scene = film[index];
    const track = tracks[id(index)];
    const [speech,role,subtitle] = track ? dialogueAt(track,time)
      : [...lineAt(scene.beats,time).slice(1),lineAt(scene.subtitles,time)[1]];
    if (root.dataset.beat !== role) root.dataset.beat = role;
    const balloon = $('.balloon');
    if (balloon.textContent !== speech) {
      balloon.textContent = speech;
      if (!reduced.matches && speech) balloon.animate([
        {opacity:0,transform:'translateY(12px) scale(.85)'},{opacity:1,transform:'none'}
      ], {duration:340,easing:'ease-out'});
    }
    const caption = $('#guide-caption');
    if (caption.textContent !== subtitle) caption.textContent = subtitle;
    document.body.style.setProperty('--time',(index + Math.min(1,time/scene.end))/film.length);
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
    play.textContent = play.disabled ? 'Tanpa suara' : voice ? 'Bisukan' : play.classList.contains('needs-tap') ? 'Buka suara' : 'Dengarkan';
    play.setAttribute('aria-pressed', voice);
    character.setAttribute('aria-label', voice ? 'Matikan suara' : 'Dengarkan cerita');
    pause.textContent = finished ? '↺' : paused ? '▶' : 'Ⅱ';
    pause.setAttribute('aria-label', finished ? 'Ulangi materi terakhir' : paused ? 'Lanjutkan cerita' : 'Jeda cerita');
    root.classList.toggle('guide-still', paused || reduced.matches);
    root.dataset.speaking = String(!paused);
  }
  function run() {
    const request = ++generation;
    clearTimeout(buffering);
    buffering = null;
    audio.onwaiting = audio.onplaying = null;
    restBeak();
    audio.pause();
    updateButtons();
    const scene = film[index];
    const track = tracks[id(index)];
    const audible = voice && !!track;
    const start = performance.now() - elapsed * 1000;
    function tick(now) {
      if (request !== generation) return;
      if (audible && audio.readyState < 3 && !audio.ended) waitForSound();
      elapsed = Math.max(0,audible ? audio.currentTime : (now-start)/1000);
      if (audible ? audio.ended : elapsed >= scene.end) {
        elapsed = scene.end;
        paint(elapsed);
        complete();
        return;
      }
      paint(elapsed);
      if (!reduced.matches) {
        const sample = track?.levels?.[Math.floor(elapsed*40)];
        openness += (parseInt(sample || '0',16)/15 - openness)*.52;
        if (root.dataset.speaker) {
          root.style.setProperty('--talk',openness.toFixed(2));
          articulate(0);
        } else articulate(openness);
      }
      frame = requestAnimationFrame(tick);
    }
    if (paused) return;
    status.textContent = audible ? 'Simulasi · suara AI' : hint;
    if (!audible) return tick(performance.now());
    // Jika audio macet, lanjutkan adegan dari detik yang sama tanpa menunggu jaringan.
    function waitForSound() {
      if (request !== generation || buffering) return;
      buffering = setTimeout(() => {
        if (request !== generation || paused) return;
        voice = false;
        run();
        audio.removeAttribute('src');
        audio.load();
        status.textContent = 'Koneksi lambat. Cerita berlanjut dengan teks.';
      }, 3000);
    }
    audio.onwaiting = waitForSound;
    audio.onplaying = () => { clearTimeout(buffering); buffering = null; };
    waitForSound();
    if (audio.getAttribute('src') !== track.audio) audio.src = track.audio;
    audio.currentTime = elapsed;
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
    finished = false;
    elapsed = 0;
    paused = false;
    origin = position;
    run();
  }
  function show(i) {
    closeDialogue();
    if (panel.open) panel.close();
    origin = position;
    index = (i + film.length) % film.length;
    const scene = film[index];
    root.dataset.section = id(index);
    root.dataset.item = scene.item;
    links.forEach((a,j) => j === index ? a.setAttribute('aria-current','step') : a.removeAttribute('aria-current'));
    chapters.selectedIndex = index;
    $('#previous').disabled = index === 0;
    $('.chapter').textContent = 'Langkah '+(index+1)+' dari '+film.length;
    $('h1').textContent = scene.title;
    $('.example').innerHTML = scene.actions || '';
    if ($('.apk')) $('.apk').href = $('#install a[download]').href;
    $('#guide-next').textContent = index === film.length-1 ? 'Ke awal ↺' : 'Lanjut →';
    finished = false;
    elapsed = 0;
    paused = false;
    paint(paused && scene.item === 'notes' ? 4 : 0);
    run();
  }
  function go(i) {
    const next = (i + film.length) % film.length;
    history.replaceState(null,'',links[next].hash);
    show(i);
  }
  function toggle() {
    if (finished) return replay();
    if (elapsed >= film[index].end) elapsed = 0;
    paused = !paused;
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
  // Pertahankan unduhan biasa untuk peramban dengan memori terbatas.
  const verify = $('#verify-apk');
  if (window.crypto?.subtle) {
    verify.hidden = $('#verify-info').hidden = false;
    verify.onclick = async () => {
      const link = $('#install a[download]');
      const status = $('#apk-status');
      verify.disabled = true;
      status.textContent = 'Mengunduh APK 42 MiB...';
      try {
        const checksum = await fetch('/NAWALA.sha256', { cache: 'no-store' });
        if (!checksum.ok) throw new Error();
        const expected = (await checksum.text()).trim().split(/\s+/)[0];
        if (!/^[a-f0-9]{64}$/.test(expected) ||
            new URL(link.href).searchParams.get('v') !== expected.slice(0,12)) {
          status.textContent = 'Versi unduhan berubah. Muat ulang halaman ini.';
          return;
        }
        const response = await fetch(link.href, { cache: 'no-store' });
        if (response.status !== 200) throw new Error();
        const bytes = await response.arrayBuffer();
        status.textContent = 'Memeriksa berkas...';
        const digest = await crypto.subtle.digest('SHA-256', bytes);
        const actual = Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2,'0')).join('');
        if (actual !== expected) {
          status.textContent = 'APK tidak utuh atau berbeda versi. Berkas tidak disimpan. Coba lagi.';
          return;
        }
        const save = document.createElement('a');
        save.download = link.download;
        save.href = URL.createObjectURL(new Blob([bytes], { type:'application/vnd.android.package-archive' }));
        save.click();
        setTimeout(() => URL.revokeObjectURL(save.href), 60000);
        status.textContent = 'APK cocok dengan rilis. Buka ' + save.download + ' dari Unduhan untuk memperbarui.';
      } catch {
        status.textContent = 'Unduhan gagal. Periksa koneksi dan coba lagi.';
      } finally {
        verify.disabled = false;
      }
    };
  }
  function openPanel(name) {
    resumeAfterPanel = !paused;
    if (resumeAfterPanel) toggle();
    for (const section of panel.children) {
      if (section.matches('section')) section.hidden = section.id !== name;
    }
    if (name === 'tampilan') loadScreens();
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
  });
  addEventListener('hashchange', () => {
    if (!welcome.open && !panel.open) show(fromHash());
  });
  addEventListener('keydown', e => {
    if (welcome.open || panel.open || e.target === chapters || e.altKey || e.ctrlKey || e.metaKey || e.repeat) return;
    if (e.key === 'ArrowLeft' && index > 0) go(index-1);
    if (e.key === 'ArrowRight' && index < film.length-1) go(index+1);
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && !paused) toggle();
  });
  reduced.addEventListener('change', () => { voice = false; if (!welcome.open) show(index); });
  panel.addEventListener('close', () => {
    if (resumeAfterPanel && paused && !document.hidden) toggle();
    resumeAfterPanel = false;
  });
  play.disabled = character.disabled = true;
  async function readGuide(file, fallback) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 3500);
    try {
      const response = await fetch('guide/'+file, {signal:controller.signal});
      if (response.ok) return await response.json();
    } catch { /* Teks bawaan tetap dapat dibaca. */ }
    finally { clearTimeout(timer); }
    return fallback;
  }
  readGuide('dialogues.json?v=anamnesis2',{}).then(dialogues => {
    tracks = dialogues;
    if (!tracks.top) voice = false;
    film.forEach((scene,i) => {
      if (tracks[id(i)]) scene.end = tracks[id(i)].end;
    });
    play.disabled = character.disabled = !tracks.top;
    if (!tracks.top) play.textContent = 'Tanpa suara';
    $('#start').disabled = false;
  });
})();
