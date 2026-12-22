import { h, toast } from './ui.js';
import { editableKeys, looksLikeDialogue, prepareSummary } from './report-draft.js';
import { takeDocument } from './chat-document.js';
import { fileText } from './chat-files.js';
import { currentUser, fetchNurseBpjsSessions, fetchBpjsDocument, fetchBpjsTranscript } from './db.js';
import { dedupeTranscript, formatDate, humanize, speakerLabel } from './dokumen-format.js';

export async function nurseText(session, reviewed) {
  const [doc, rows] = await Promise.all([fetchBpjsDocument(session.id), fetchBpjsTranscript(session.id)]);
  const transcript = dedupeTranscript(rows, doc?.alur_percakapan).rows;
  const current = {...(reviewed || doc?.dokumentasi_terstruktur)};
  if (!reviewed) {
    const saved = current.pk_tinjauan_web;
    if (!doc?.perbandingan?.disunting_perawat && looksLikeDialogue(current.ringkasan,transcript.map(t=>({text:t.text_segment})))) {
      prepareSummary(current, transcript.map(t=>({speaker:t.speaker,text:t.text_segment})));
    }
    for (const changes of [saved?.proposed,saved?.corrections]) {
      for (const [key,value] of Object.entries(changes || {})) if (editableKeys.has(key)) current[key]=value;
    }
  }
  const fields = Object.entries(current)
    .filter(([key,value]) => typeof value === 'string' && value.trim()
      && !/(nama|alamat|no_rm|registrasi|tanggal_lahir|nik|telepon|email|identitas)/i.test(key))
    .map(([k,v]) => humanize(k.replace(/^pk_/,'')) + ': ' + v);
  const lines = transcript.map(t => speakerLabel(t.speaker) + ': ' + t.text_segment);
  let text = [fields.length && 'Draf untuk diperiksa\n'+fields.join('\n'), lines.length && 'Transkrip\n'+lines.join('\n')].filter(Boolean).join('\n\n');
  for (const name of [session.pasien_nama,session.dokter_nama]) {
    if (name?.trim()) text = text.replaceAll(name,'[nama disamarkan]');
  }
  if (!text) throw new Error('Sesi ini belum memiliki dokumentasi atau transkrip.');
  return text;
}

export function chatExtras({ el, uid, medical, input, active }) {
  const open = el.querySelector('#chat-add');
  const summary = el.querySelector('#chat-context');
  const reviewButton = summary.querySelector('#review-file');
  let attachment = '';
  let suggested = '';
  function reset() {
    attachment = '';
    summary.hidden = true;
    if (suggested && input.value === suggested) {
      input.value = '';
      input.dispatchEvent(new Event('input'));
    }
    suggested = '';
  }
  summary.querySelector('#clear-file').onclick = () => { reset(); input.focus(); };
  async function edit(sessionId) {
    const lead = active();
    const selected = sessionId === 'selected' ? takeDocument(uid) : null;
    if (sessionId === 'selected' && !selected) return;
    if (selected) sessionId = selected.id;
    if (!lead || open.disabled) return;
    const dialog = h('<dialog class="chat-sheet" aria-label="Lampiran"><header><h2>Lampiran</h2><button class="icon-button" aria-label="Tutup">×</button></header>' +
      '<div class="sheet-body"><label class="btn btn-outline file-pick">Pilih berkas<input type="file" accept=".pdf,.docx,.txt,.csv,.tsv,.md"></label>' +
      '<p class="field-hint">PDF teks, DOCX, TXT, Markdown atau CSV hingga 8 MB. Hanya teks yang Anda tinjau akan dikirim.</p>' +
      (medical ? '<label>Dokumentasi saya<select id="nurse-session"><option value="">Pilih sesi perawat</option></select></label>' : '') +
      '<p role="status" class="small"></p><div class="review"><label>Tinjau dan samarkan identitas<textarea rows="6" spellcheck="false"></textarea></label>' +
      '<div class="row"><button class="btn-text" id="remove-file">× Hapus lampiran</button><button class="btn-text" id="summarize">Minta ringkasan</button></div></div>' +
      '</div>' +
      '<footer><p class="small recipients"></p><button class="btn btn-primary" id="apply-context">Lampirkan ke pesan</button></footer></dialog>');
    el.append(dialog);
    dialog.onclose = () => dialog.remove();
    dialog.querySelector('header button').onclick = () => dialog.close();
    const preview = dialog.querySelector('textarea');
    const review = dialog.querySelector('.review');
    const status = dialog.querySelector('[role=status]');
    const apply = dialog.querySelector('#apply-context');
    const remove = dialog.querySelector('#remove-file');
    const picker = dialog.querySelector('select');
    const file = dialog.querySelector('input');
    preview.value = attachment;
    let version = 0;
    let label = reviewButton.textContent;
    let loading = false;
    let prompt = '';
    function update() {
      review.hidden = !loading && !preview.value && !attachment && document.activeElement !== preview;
      preview.disabled = loading;
      dialog.querySelector('#summarize').disabled = loading || !preview.value.trim() || preview.value.length > 10000;
      status.textContent = loading ? 'Membaca dokumen…' : preview.value ? preview.value.length+' / 10.000 karakter. Hapus bagian yang tidak dibutuhkan.' : '';
      apply.disabled = loading || !preview.value.trim() || preview.value.length > 10000;
      file.disabled = loading;
      if (picker) picker.disabled = loading;
      const names = (lead.members || [lead]).map(t=>t.label).join(', ');
      dialog.querySelector('.recipients').textContent = 'Penerima: '+names+'. Penyedia dapat menyimpan data.';
    }
    async function load(read, title) {
      const token = ++version;
      loading = true;
      label = title;
      preview.value = '';
      update();
      let error;
      try {
        const text = await read();
        if (token !== version || !dialog.open) return;
        preview.value = text;
      } catch { error = 'Dokumen tidak terbaca. Pilih berkas lain atau PDF berisi teks tanpa sandi.'; }
      if (token !== version || !dialog.open) return;
      loading = false;
      update();
      if (error) status.textContent = error;
    }
    file.onchange = () => {
      const f = file.files[0];
      if (!f) return;
      if (picker) picker.value = '';
      load(()=>fileText(f), f.name);
      file.value = '';
    };
    preview.oninput = update;
    remove.onclick = () => {
      version++;
      reset();
      dialog.close();
      input.focus();
    };
    dialog.querySelector('#summarize').onclick = () => {
      prompt = 'Ringkas isi lampiran, pisahkan fakta dari informasi yang masih perlu dikonfirmasi.';
      apply.click();
    };
    apply.onclick = () => {
      attachment = preview.value.trim();
      reviewButton.textContent = label;
      summary.hidden = false;
      if (prompt) {
        input.value = suggested = prompt;
        input.dispatchEvent(new Event('input'));
      }
      dialog.close();
      input.focus();
    };
    update();
    dialog.showModal();
    if (picker) {
      const initialVersion = version;
      try {
        const sessions = (await fetchNurseBpjsSessions()).filter(s => s.perawat_id === uid);
        if (!dialog.open || (await currentUser())?.id !== uid) return;
        for (const s of sessions) picker.add(new Option(formatDate(s.created_at)+' · '+s.pasien_nama, s.id));
        if (!sessions.length) picker.options[0].text = 'Belum ada sesi';
        picker.onchange = () => {
          const session = sessions.find(s=>s.id===picker.value);
          if (session) load(()=>nurseText(session, selected?.id === session.id ? selected.data : null), 'Dokumentasi perawat');
          else { preview.value = ''; update(); }
        };
        if (initialVersion === version && sessionId && sessions.some(s=>s.id===sessionId)) { picker.value = sessionId; picker.onchange(); }
      } catch { status.textContent = 'Dokumentasi belum bisa dimuat.'; }
    }
  }
  open.onclick = reviewButton.onclick = () => edit();
  return { edit, reset, get:()=>attachment };
}
