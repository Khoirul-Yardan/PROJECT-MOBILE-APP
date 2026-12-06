// Status menjelaskan waktu tunggu, bukan mengarang proses internal model.
export function showChatProgress(container, { provider, startedAt, onStop }) {
  const node = document.createElement('div');
  node.className = 'chat-progress';
  node.innerHTML = `<span class="chat-progress-mark" aria-hidden="true"><i></i><i></i><i></i></span>
    <div class="chat-progress-copy"><strong role="status" aria-live="polite"></strong><span class="chat-progress-detail"></span></div>
    <span class="chat-progress-time" aria-hidden="true"></span>
    ${ onStop ? '<button type="button" class="btn btn-outline chat-stop-btn" style="width:auto;flex-shrink:0;align-self:center;padding:5px 12px;min-height:0;font-size:12px;">Stop</button>' : '' } `;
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
      ? `${ provider } belum merespons.Permintaan masih menunggu; koneksi atau provider mungkin sedang lambat.`
      : `${ provider } · Kamu bisa membuka menu lain sambil menunggu.`;
    if (detail.textContent !== hint) detail.textContent = hint;
    elapsed.textContent = `${ Math.floor(seconds / 60) }:${ String(seconds % 60).padStart(2, '0') } `;
  }
  update();
  container.appendChild(node);
  const timer = setInterval(update, 1000);
  return () => { clearInterval(timer); node.remove(); };
}
