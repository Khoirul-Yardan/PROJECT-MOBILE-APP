// Kunci API bawaan: dipakai semua pengguna lewat relay (K-042).
import { api, esc, h, pageHead, toast, modal, confirmBox, icon } from '../lib.js';

const TYPES = [
  ['agentic', 'Mastra Platform'],
  ['assemblyai', 'AssemblyAI (transkripsi)'],
  ['openai', 'ChatGPT / kompatibel OpenAI'],
  ['gemini', 'Gemini'],
  ['anthropic', 'Claude'],
  ['ollama', 'Ollama / LLM lokal'],
];
// "ollama" hanya pilihan di layar: disimpan sebagai openai dengan alamat lokal.
const OLLAMA_URL = 'http://host.docker.internal:11434/v1/chat/completions';
const MODELS = {
  gemini: ['gemini-2.5-flash', 'gemini-2.5-flash-lite', 'gemini-2.5-pro', 'gemini-3.1-flash-lite', 'gemini-3.5-flash'],
  openai: ['gpt-4o-mini', 'gpt-4o', 'gpt-4.1-mini', 'gpt-4.1'],
  anthropic: ['claude-sonnet-4-5', 'claude-haiku-4-5', 'claude-opus-4-5'],
  ollama: ['llama3.2', 'qwen2.5', 'gemma3'],
};

export default async function keys(root) {
  const reload = async () => { root.replaceChildren(); await keys(root); };
  root.append(pageHead('AI', 'API & Agent bawaan', 'Sediakan AI dan agent untuk pengguna yang login. Token tersimpan terenkripsi dan tetap berada di server. Kunci LLM sejenis dapat saling menjadi cadangan; setiap agent tetap terpisah.',
    `<button class="btn btn-primary" id="add">${icon('plus')} Tambah kunci</button>`));
  let rows = [];
  try { rows = (await api('/keys')).rows; } catch (e) {
    root.append(h(`<div class="notice bad"><div><b>Gagal memuat</b><p>${esc(e.message)}</p><p>Cek <a href="#/system">Status &amp; Setup</a>.</p></div></div>`));
    return;
  }
  root.querySelector('#add').onclick = () => form(null, reload);
  if (!rows.length) { root.append(h('<div class="card"><p class="muted">Belum ada kunci bawaan.</p></div>')); return; }
  const groups = new Map();
  for (const row of rows) {
    const key = row.format || 'other';
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(row);
  }
  for (const [format, list] of groups) {
    const typeLabel = TYPES.find((t) => t[0] === format)?.[1] || format;
    const activeCount = list.filter((r) => r.active).length;
    const poolNote = ['mastra-agent', 'agentic'].includes(format) ? 'Setiap agent tampil terpisah; token hanya digunakan oleh server.' : format === 'assemblyai'
      ? `${activeCount} kunci aktif (otomatis cadangan bila habis)`
      : `${activeCount} kunci aktif · tampil sebagai 1 pilihan di sisi pengguna`;
    const groupBox = h(`<div class="card" style="padding:14px 16px;">
      <div class="actions" style="justify-content:space-between;margin-bottom:10px;padding-bottom:8px;border-bottom:1px solid var(--line, #e5e7eb)">
        <div><h3 style="margin:0">${esc(typeLabel)}</h3><p class="muted small" style="margin:2px 0 0">${esc(poolNote)}</p></div>
        <span class="pill ${activeCount ? 'ok' : ''}">${list.length} kunci</span>
      </div>
      <div class="pool-rows" style="display:grid;gap:10px;"></div>
    </div>`);
    const poolRows = groupBox.querySelector('.pool-rows');
    for (const row of list) {
      const item = h(`<div class="actions" style="justify-content:space-between;padding:8px 10px;border-radius:10px;background:rgba(0,0,0,.025);">
        <div><strong>${esc(row.label)}</strong>
          <p class="muted small" style="margin:2px 0 0">${row.model ? `${esc(row.model)} · ` : ''}kunci ••••${esc(row.last4)} · ${esc(row.daily_limit)}x/user/hari</p></div>
        <div class="actions"><span class="pill ${row.active ? 'ok' : ''}">${row.active ? 'Aktif' : 'Mati'}</span>
          <button class="btn btn-sm" data-test>${icon('pulse')} Tes</button><button class="btn btn-sm" data-edit>${icon('edit')} Ubah</button><button class="btn btn-sm" data-del>${icon('trash')} Hapus</button></div></div>`);
      item.querySelector('[data-test]').onclick = async (e) => {
        const btn = e.currentTarget;
        btn.disabled = true;
        try {
          const r = await api(`/keys/${row.id}/test`, { method: 'POST' });
          toast(`${row.label}: ${r.message}`, !r.ok);
        } catch (ex) { toast(ex.message, true); }
        btn.disabled = false;
      };
      item.querySelector('[data-edit]').onclick = () => form(row, reload);
      item.querySelector('[data-del]').onclick = async () => {
        if (!await confirmBox('Hapus kunci', `Hapus "${row.label}"? Pengguna langsung tidak bisa memakainya.`)) return;
        try { await api(`/keys/${row.id}`, { method: 'DELETE' }); toast('Kunci dihapus'); await reload(); } catch (e) { toast(e.message, true); }
      };
      poolRows.append(item);
    }
    root.append(groupBox);
  }
}

function form(row, done) {
  // Entri lama tetap bisa dimatikan/diperbaiki tanpa berubah protokol diam-diam.
  // Untuk koneksi baru, hanya Mastra Platform yang ditawarkan.
  const types = row ? [[row.format, TYPES.find(([id]) => id === row.format)?.[1] || 'Koneksi lama']] : TYPES;
  modal(row ? 'Ubah kunci' : 'Tambah kunci', (body, close) => {
    body.innerHTML = `<form>
      <div class="field"><label for="format">Jenis</label><select id="format" ${row ? 'disabled' : ''}>${types.map(([v, l]) => `<option value="${v}" ${row?.format === v ? 'selected' : ''}>${l}</option>`).join('')}</select></div>
      <div class="field" data-label><label for="label">Nama yang dilihat pengguna</label><input id="label" maxlength="60" value="${esc(row?.label || '')}"></div>
      <div class="field"><label for="key">Kunci API</label><input id="key" type="password" autocomplete="new-password" ${row ? 'placeholder="Kosongkan bila tidak diganti"' : 'required'}><p class="hint" data-local hidden>Boleh dikosongkan: Ollama tidak memakai kunci.</p></div>
      <div class="field" data-ai data-model><label for="model-select">Model</label><select id="model-select"></select><input id="model-custom" value="${esc(row?.model || '')}" placeholder="Ketik nama model..." hidden style="margin-top:8px"></div>
      <div class="field" data-ai><label for="endpoint">Alamat API (kosong = bawaan penyedia)</label><input id="endpoint" value="${esc(row?.endpoint || '')}"></div>
      <div class="field"><label for="limit">Batas per pengguna per hari</label><input id="limit" type="number" min="1" max="10000" value="${esc(row?.daily_limit ?? 50)}"></div>
      <div class="field inline"><input type="checkbox" id="active" ${row?.active !== false ? 'checked' : ''}><label for="active">Aktif</label></div>
      <p class="error-text" hidden></p>
      <div class="modal-actions"><button class="btn btn-primary" type="submit">Simpan</button></div></form>`;
    const $ = (s) => body.querySelector(s);
    const syncModelCustom = () => {
      const custom = $('#model-select').value === '__custom';
      $('#model-custom').hidden = !custom;
      $('#model-custom').required = custom && !['assemblyai', 'mastra-agent', 'agentic'].includes($('#format').value);
    };
    const fillModels = (type, currentModel) => {
      const list = MODELS[type] || [];
      const sel = $('#model-select');
      sel.innerHTML = list.map((m) => `<option value="${esc(m)}">${esc(m)}</option>`).join('')
        + '<option value="__custom">Lainnya (ketik manual)...</option>';
      if (currentModel && list.includes(currentModel)) sel.value = currentModel;
      else if (currentModel) { sel.value = '__custom'; $('#model-custom').value = currentModel; }
      else sel.value = list[0] || '__custom';
      syncModelCustom();
    };
    $('#model-select').onchange = syncModelCustom;
    const sync = () => {
      const type = $('#format').value;
      const isAssembly = type === 'assemblyai';
      const isAgent = ['mastra-agent', 'agentic'].includes(type);
      body.querySelectorAll('[data-ai]').forEach((el) => { el.hidden = isAssembly; });
      $('[data-model]').hidden = isAssembly || isAgent;
      $('label[for="key"]').textContent = isAgent ? 'Token agent Mastra' : 'Kunci API';
      $('label[for="endpoint"]').textContent = isAgent ? 'Endpoint agent (tanpa /run atau /chat)' : 'Alamat API (kosong = bawaan penyedia)';
      $('#endpoint').placeholder = type === 'agentic' ? 'https://agentic-platform-api.hcm-lab.id/v1/agents/klaim-bpjs' : type === 'mastra-agent' ? 'https://server/ai-hub/agents/ai-hub' : '';
      $('#endpoint').required = isAgent;
      $('[data-label]').hidden = isAssembly;
      $('#label').required = !isAssembly;
      body.querySelector('[data-local]').hidden = type !== 'ollama';
      fillModels(type, row?.model || '');
      if (row) return;
      $('#key').required = type !== 'ollama';
      $('#model-custom').placeholder = type === 'ollama' ? 'persis seperti di "ollama list"' : 'mis. gemini-2.5-flash';
      if (type === 'ollama') $('#endpoint').value = OLLAMA_URL;
      else if ($('#endpoint').value === OLLAMA_URL) $('#endpoint').value = '';
    };
    $('#format').onchange = sync;
    sync();
    $('form').onsubmit = async (e) => {
      e.preventDefault();
      const type = $('#format').value;
      const label = type === 'assemblyai' ? ($('#label').value.trim() || 'AssemblyAI') : $('#label').value;
      const model = ['mastra-agent', 'agentic'].includes(type) ? '' : $('#model-select').value === '__custom' ? $('#model-custom').value : $('#model-select').value;
      const data = { label, model, daily_limit: Number($('#limit').value), active: $('#active').checked };
      if (!row) data.format = type === 'ollama' ? 'openai' : type;
      if (!row || $('#endpoint').value !== row.endpoint) data.endpoint = $('#endpoint').value;
      if ($('#key').value) data.key = $('#key').value;
      try {
        await api(row ? `/keys/${row.id}` : '/keys', { method: row ? 'PATCH' : 'POST', body: data });
        close(); toast('Tersimpan'); await done();
      } catch (ex) { $('.error-text').textContent = ex.message; $('.error-text').hidden = false; }
    };
  });
}
