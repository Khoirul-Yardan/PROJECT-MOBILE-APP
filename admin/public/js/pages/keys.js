// Kunci API bawaan: dipakai semua pengguna lewat relay (K-042).
import { api, esc, h, pageHead, toast, modal, confirmBox, icon } from '../lib.js';

const TYPES = [
  ['assemblyai', 'AssemblyAI (transkripsi)'],
  ['openai', 'ChatGPT / kompatibel OpenAI'],
  ['gemini', 'Gemini'],
  ['anthropic', 'Claude'],
  ['ollama', 'Ollama / LLM lokal'],
];
// "ollama" hanya pilihan di layar: disimpan sebagai openai dengan alamat lokal.
const OLLAMA_URL = 'http://host.docker.internal:11434/v1/chat/completions';

export default async function keys(root) {
  const reload = async () => { root.replaceChildren(); await keys(root); };
  root.append(pageHead('AI', 'Kunci API bawaan', 'Kunci di sini bisa dipakai semua pengguna yang login. Mereka tidak pernah menerima kuncinya. Kunci pribadi pengguna tidak tampil di panel ini. Boleh lebih dari satu kunci per jenis: bila satu habis, otomatis pindah ke kunci lain berjenis sama.',
    `<button class="btn btn-primary" id="add">${icon('plus')} Tambah kunci</button>`));
  let rows = [];
  try { rows = (await api('/keys')).rows; } catch (e) {
    root.append(h(`<div class="notice bad"><div><b>Gagal memuat</b><p>${esc(e.message)}</p><p>Cek <a href="#/system">Status &amp; Setup</a>.</p></div></div>`));
    return;
  }
  root.querySelector('#add').onclick = () => form(null, reload);
  if (!rows.length) { root.append(h('<div class="card"><p class="muted">Belum ada kunci bawaan.</p></div>')); return; }
  for (const row of rows) {
    const card = h(`<div class="card"><div class="actions" style="justify-content:space-between"><div><h3 style="margin:0">${esc(row.label)}</h3>
      <p class="muted small">${esc(TYPES.find((t) => t[0] === row.format)?.[1] || row.format)}${row.model ? ` · ${esc(row.model)}` : ''} · kunci ••••${esc(row.last4)} · ${esc(row.daily_limit)}x per pengguna per hari</p></div>
      <div class="actions"><span class="pill ${row.active ? 'ok' : ''}">${row.active ? 'Aktif' : 'Mati'}</span>
      <button class="btn btn-sm" data-test>${icon('pulse')} Tes</button><button class="btn btn-sm" data-edit>${icon('edit')} Ubah</button><button class="btn btn-sm" data-del>${icon('trash')} Hapus</button></div></div></div>`);
    card.querySelector('[data-test]').onclick = async (e) => {
      const btn = e.currentTarget;
      btn.disabled = true;
      try {
        const r = await api(`/keys/${row.id}/test`, { method: 'POST' });
        toast(`${row.label}: ${r.message}`, !r.ok);
      } catch (ex) { toast(ex.message, true); }
      btn.disabled = false;
    };
    card.querySelector('[data-edit]').onclick = () => form(row, reload);
    card.querySelector('[data-del]').onclick = async () => {
      if (!await confirmBox('Hapus kunci', `Hapus "${row.label}"? Pengguna langsung tidak bisa memakainya.`)) return;
      try { await api(`/keys/${row.id}`, { method: 'DELETE' }); toast('Kunci dihapus'); await reload(); } catch (e) { toast(e.message, true); }
    };
    root.append(card);
  }
}

function form(row, done) {
  modal(row ? 'Ubah kunci' : 'Tambah kunci', (body, close) => {
    body.innerHTML = `<form>
      <div class="field"><label for="format">Jenis</label><select id="format" ${row ? 'disabled' : ''}>${TYPES.map(([v, l]) => `<option value="${v}" ${row?.format === v ? 'selected' : ''}>${l}</option>`).join('')}</select></div>
      <div class="field"><label for="label">Nama yang dilihat pengguna</label><input id="label" maxlength="60" required value="${esc(row?.label || '')}"></div>
      <div class="field"><label for="key">Kunci API</label><input id="key" type="password" autocomplete="new-password" ${row ? 'placeholder="Kosongkan bila tidak diganti"' : 'required'}><p class="hint" data-local hidden>Boleh dikosongkan: Ollama tidak memakai kunci.</p></div>
      <div class="field" data-ai><label for="model">Model</label><input id="model" value="${esc(row?.model || '')}" placeholder="mis. gemini-2.5-flash"></div>
      <div class="field" data-ai><label for="endpoint">Alamat API (kosong = bawaan penyedia)</label><input id="endpoint" value="${esc(row?.endpoint || '')}"></div>
      <div class="field"><label for="limit">Batas per pengguna per hari</label><input id="limit" type="number" min="1" max="10000" value="${esc(row?.daily_limit ?? 50)}"></div>
      <div class="field inline"><input type="checkbox" id="active" ${row?.active !== false ? 'checked' : ''}><label for="active">Aktif</label></div>
      <p class="error-text" hidden></p>
      <div class="modal-actions"><button class="btn btn-primary" type="submit">Simpan</button></div></form>`;
    const $ = (s) => body.querySelector(s);
    const sync = () => {
      const type = $('#format').value;
      body.querySelectorAll('[data-ai]').forEach((el) => { el.hidden = type === 'assemblyai'; });
      body.querySelector('[data-local]').hidden = type !== 'ollama';
      if (row) return;
      $('#key').required = type !== 'ollama';
      $('#model').placeholder = type === 'ollama' ? 'persis seperti di "ollama list"' : 'mis. gemini-2.5-flash';
      if (type === 'ollama') $('#endpoint').value = OLLAMA_URL;
      else if ($('#endpoint').value === OLLAMA_URL) $('#endpoint').value = '';
    };
    $('#format').onchange = sync;
    sync();
    $('form').onsubmit = async (e) => {
      e.preventDefault();
      const data = { label: $('#label').value, model: $('#model').value, daily_limit: Number($('#limit').value), active: $('#active').checked };
      if (!row) data.format = $('#format').value === 'ollama' ? 'openai' : $('#format').value;
      if (!row || $('#endpoint').value !== row.endpoint) data.endpoint = $('#endpoint').value;
      if ($('#key').value) data.key = $('#key').value;
      try {
        await api(row ? `/keys/${row.id}` : '/keys', { method: row ? 'PATCH' : 'POST', body: data });
        close(); toast('Tersimpan'); await done();
      } catch (ex) { $('.error-text').textContent = ex.message; $('.error-text').hidden = false; }
    };
  });
}
