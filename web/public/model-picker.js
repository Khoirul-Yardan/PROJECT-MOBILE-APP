import { catalog, chatModel } from './model-catalog.js';
import { h, icon } from './ui.js';
import { availableModels, setProviderModel } from './ai.js';

export function modelLabel(entry) {
  if (!entry.model || entry.model === 'auto') return entry._resolvedModel ? `Otomatis · ${entry._resolvedModel}` : 'Otomatis';
  return entry.model;
}

/** A native dialog becomes a bottom sheet on phones, with focus/escape support. */
export function openModelPicker(entry) {
  return new Promise((resolve) => {
    const gemini = entry.format === 'gemini';
    // Any 'openai'-wire-format provider (ChatGPT, OpenRouter, Hermes, ...)
    // exposes GET /v1/models, so it gets the same pick-don't-type dropdown
    // as Gemini — only the "Otomatis" auto-fallback option is Gemini-only
    // (there's no server-side model-swap-on-failure for the others).
    const vendor = catalog(entry);
    const hasList = vendor === 'Claude' || gemini || entry.format === 'openai' || entry.format === 'mastra';
    const dialog = h(`<dialog class="model-sheet" aria-labelledby="model-title">
      <form class="model-form">
        <div class="sheet-heading"><div><span class="eyebrow">ASISTEN AI</span><h2 id="model-title">Pilih model</h2></div>
          <button type="button" class="icon-button" data-close aria-label="Tutup pilihan model">${icon('close')}</button></div>
        <p class="model-provider muted small"></p>
        <div class="field" id="model-search-field" hidden><label for="model-search">Cari model</label><input type="search" id="model-search" autocomplete="off" placeholder="Nama atau ID model"></div>
        <div class="field" ${hasList ? '' : 'hidden'}><label for="model-select">Model</label><select id="model-select"></select></div>
        <div class="field" id="custom-model-field"><label for="model-id">ID model</label><input id="model-id" autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="Masukkan ID model dari provider" /></div>
        <p class="field-hint">${gemini ? 'Model pilihanmu dipakai lebih dulu. Jika sudah tidak tersedia, sistem mencoba model chat lain dari daftar Gemini.' : hasList ? 'Pilih model chat dari layanan yang terhubung.' : 'Gunakan ID model yang tersedia pada provider ini. Pilihan disimpan untuk percakapan berikutnya.'}</p>
        <p class="model-load-status muted small" role="status" aria-live="polite"></p>
        <button type="button" class="btn btn-outline" id="refresh-models" ${hasList ? '' : 'hidden'}>Perbarui daftar model</button>
        <p class="error-text" role="alert" id="model-error" hidden></p>
        <button class="btn btn-primary" id="save-model" type="submit">Simpan model</button>
      </form>
    </dialog>`);
    const select = dialog.querySelector('#model-select');
    const input = dialog.querySelector('#model-id');
    const search = dialog.querySelector('#model-search');
    search.oninput = () => renderOptions(select.value);
    const customField = dialog.querySelector('#custom-model-field');
    const refresh = dialog.querySelector('#refresh-models');
    const status = dialog.querySelector('.model-load-status');
    const errorEl = dialog.querySelector('#model-error');
    const save = dialog.querySelector('#save-model');
    const close = dialog.querySelector('[data-close]');
    dialog.querySelector('#model-title').textContent = 'Pilih model '+entry.label;
    dialog.querySelector('.model-provider').textContent = vendor === 'custom' ? entry.label
      : vendor === 'Groq' && entry.id === 'groq' ? 'Model percakapan Llama di Groq' : 'Model percakapan dari '+vendor;
    input.placeholder = 'ID model '+entry.label;
    input.value = entry.model === 'auto' ? '' : entry.model || '';
    let closed = false;
    let saved = false;
    let saving = false;
    let requestId = 0;
    let models = [];

    function renderOptions(value = entry.model || (gemini ? 'auto' : '')) {
      select.replaceChildren();
      if (gemini) select.add(new Option('Otomatis (disarankan)', 'auto'));
      const query = search.value.trim().toLowerCase();
      const filtered = models.filter(m=>!query || (m.id+' '+m.label).toLowerCase().includes(query));
      for (const model of filtered) select.add(new Option(model.label === model.id ? model.id : `${model.label} · ${model.id}`, model.id));
      if (!query && value && value !== 'auto' && value !== '__custom' && (vendor === 'custom' || chatModel(entry,{id:value})) && !models.some((m) => m.id === value)) {
        select.add(new Option(`${value} (tersimpan)`, value));
      }
      select.add(new Option('Ketik ID model sendiri…', '__custom'));
      if (Array.from(select.options).some(o=>o.value === value)) select.value = value;
      customField.hidden = hasList && select.value !== '__custom';
    }
    async function refreshModels() {
      const id = ++requestId;
      refresh.disabled = true;
      status.textContent = 'Memuat daftar model…';
      try {
        const found = await availableModels(entry);
        if (closed || id !== requestId) return;
        models = found;
        search.value = '';
        dialog.querySelector('#model-search-field').hidden = found.length <= 10;
        renderOptions(select.value === '__custom' && !input.value ? '' : select.value);
        status.textContent = found.length ? `${found.length} model ditemukan. Ketersediaan dikonfirmasi saat pesan dikirim.` : 'Belum ada model terdaftar. Kamu tetap bisa memasukkan ID model.';
      } catch (error) {
        if (!closed && id === requestId) status.textContent = `Daftar belum bisa dimuat. ${error.message}`;
      } finally {
        if (!closed && id === requestId) refresh.disabled = saving;
      }
    }
    select.onchange = () => { customField.hidden = select.value !== '__custom'; if (!customField.hidden) input.focus(); };
    refresh.onclick = refreshModels;
    close.onclick = () => dialog.close();
    dialog.addEventListener('cancel', (event) => { if (saving) event.preventDefault(); });
    const onRoute = () => dialog.close();
    window.addEventListener('hashchange', onRoute);
    dialog.addEventListener('close', () => {
      closed = true;
      window.removeEventListener('hashchange', onRoute);
      dialog.remove();
      resolve(saved);
    }, { once: true });
    dialog.querySelector('form').onsubmit = async (event) => {
      event.preventDefault();
      if (saving) return;
      const model = hasList && select.value !== '__custom' ? select.value : input.value;
      saving = true;
      ++requestId; // Ignore any model-list request completing during save.
      save.disabled = close.disabled = select.disabled = input.disabled = refresh.disabled = true;
      save.textContent = 'Menyimpan…';
      errorEl.hidden = true;
      try {
        await setProviderModel(entry, model);
        saved = true;
        dialog.close();
      } catch (error) {
        errorEl.textContent = error.message || 'Model belum tersimpan. Coba lagi.';
        errorEl.hidden = false;
      } finally {
        saving = false;
        save.disabled = close.disabled = select.disabled = input.disabled = refresh.disabled = false;
        save.textContent = 'Simpan model';
      }
    };
    if (hasList) renderOptions();
    document.body.appendChild(dialog);
    dialog.showModal();
    if (hasList) refreshModels();
  });
}
