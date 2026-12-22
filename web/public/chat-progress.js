// Posisi kelopak mengikuti ilustrasi 240 × 240, termasuk kemiringan kacamata.
const eyes = [
  [[93,154,20,10,-5],[158,145,20,10,-8]],
  [[84,149,22,15,8],[149,136,21,15,-12]],
  [[97,144,18,9,4],[162,149,18,9,2]],
  [[93,155,21,13,4],[151,139,20,13,-13]],
  [[69,155,15,25,10],[140,162,15,25,10]],
];

function waitingFace(face) {
  const robot = face.index === 4;
  const lids = eyes[face.index].map(([x,y,w,h,angle]) =>
    `<g transform="translate(${x} ${y}) rotate(${angle})">
      <ellipse rx="${w}" ry="${h}" fill="${robot ? '#112344' : '#ffdbcc'}"/>
      <path d="M ${-w} 0 Q 0 12 ${w} 0" fill="none" stroke-linecap="round"
        stroke="${robot ? '#52efff' : '#291d32'}" stroke-width="${robot ? 8 : 5}"/>
    </g>`).join('');
  return `${face.image}<svg viewBox="0 0 240 240" class="waiting-eyes">${lids}</svg>
    <span class="thought"><i></i><i></i><i></i></span>`;
}

// Status menjelaskan waktu tunggu, bukan mengarang proses internal model.
export function showChatProgress(container, { provider, face, startedAt, onStop }) {
  const node = document.createElement('div');
  node.className = 'chat-progress';
  node.innerHTML = `<span class="chat-progress-mark" aria-hidden="true">${waitingFace(face)}</span>
    <div class="chat-progress-copy"><strong role="status" aria-live="polite"></strong><span class="chat-progress-detail"></span></div>
    <span class="chat-progress-time" aria-hidden="true"></span>
    ${ onStop ? '<button type="button" class="btn btn-outline chat-stop-btn" style="width:auto;flex-shrink:0;align-self:center;padding:5px 12px;min-height:0;font-size:12px;">Hentikan</button>' : '' } `;
  const status = node.querySelector('strong');
  const detail = node.querySelector('.chat-progress-detail');
  const elapsed = node.querySelector('.chat-progress-time');
  const stopBtn = node.querySelector('.chat-stop-btn');
  if (stopBtn && onStop) stopBtn.onclick = () => onStop();
  function update() {
    const seconds = Math.max(0, Math.floor((Date.now() - startedAt) / 1000));
    const message = seconds >= 60 ? 'Jawaban belum diterima' : seconds >= 15 ? 'Masih menunggu jawaban…' : 'Menunggu jawaban…';
    if (status.textContent !== message) status.textContent = message;
    const hint = seconds >= 60
      ? `${ provider } belum merespons. Koneksi atau layanan mungkin sedang lambat.`
      : `${ provider } · Boleh pindah menu sambil menunggu.`;
    if (detail.textContent !== hint) detail.textContent = hint;
    elapsed.textContent = `${ Math.floor(seconds / 60) }:${ String(seconds % 60).padStart(2, '0') } `;
  }
  update();
  container.appendChild(node);
  const timer = setInterval(update, 1000);
  return () => { clearInterval(timer); node.remove(); };
}
