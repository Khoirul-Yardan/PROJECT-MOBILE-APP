import { h, toast } from './ui.js';
import { faceEditor, botFace } from './bot-face.js';
import { takeDocument } from './chat-document.js';
import { fileText } from './chat-files.js';
import { currentUser, fetchNurseBpjsSessions, fetchBpjsDocument, fetchBpjsTranscript } from './db.js';
import { dedupeTranscript, formatDate, humanize, speakerLabel } from './dokumen-format.js';

export async function nurseText(session, reviewed) {
  const [doc, rows] = await Promise.all([fetchBpjsDocument(session.id), fetchBpjsTranscript(session.id)]);
  const transcript = dedupeTranscript(rows, doc?.alur_percakapan).rows;
  const fields = Object.entries(reviewed || doc?.dokumentasi_terstruktur || {})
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

export function chatExtras({ el, uid, medical, input, active, providers, redraw }) {
  const open = el.querySelector('#chat-add');
  const summary = el.querySelector('#chat-context');
  let current = { team:[], attachment:'' };
  const reset = () => { current = { team:[], attachment:'' }; summary.hidden = true; };
  function show() {
    summary.hidden = !current.team.length && !current.attachment;
    summary.textContent = [current.attachment && '1 lampiran', ...current.team.map(t => botFace(uid,t.id).emoji+' '+t.label)].filter(Boolean).join(' · ') + '  ✎';
  }
  async function edit(sessionId) {
    const lead = active();
    const selected = sessionId === 'selected' ? takeDocument(uid) : null;
    if (sessionId === 'selected') sessionId = selected?.id;
    if (!lead || open.disabled) return;
    const dialog = h('<dialog class="chat-sheet" aria-label="Atur pesan"><header><h2>Atur pesan</h2><button class="icon-button" aria-label="Tutup">×</button></header>' +
      '<div class="sheet-body"><h3>Lampiran</h3><label class="btn btn-outline file-pick">Pilih berkas<input type="file" accept=".pdf,.docx,.txt,.csv,.tsv,.md"></label>' +
      '<p class="field-hint">PDF teks, DOCX, TXT, Markdown atau CSV hingga 8 MB. Hanya teks yang Anda tinjau akan dikirim.</p>' +
      (medical ? '<label>Dokumentasi saya<select id="nurse-session"><option value="">Pilih sesi perawat</option></select></label>' : '') +
      '<p role="status" class="small"></p><div class="review"><label>Tinjau dan samarkan identitas<textarea rows="6" spellcheck="false"></textarea></label>' +
      '<div class="row"><button class="btn-text" id="remove-file">Lepas</button><button class="btn-text" id="summarize">Minta ringkasan</button></div></div>' +
      '<h3>Tim bot</h3><p class="field-hint"></p><div class="team-list"></div><div class="face-host"></div></div>' +
      '<footer><p class="small recipients"></p><button class="btn btn-primary" id="apply-context">Gunakan untuk satu pesan</button></footer></dialog>');
    el.append(dialog);
    dialog.onclose = () => dialog.remove();
    dialog.querySelector('header button').onclick = () => dialog.close();
    const preview = dialog.querySelector('textarea');
    const review = dialog.querySelector('.review');
    const status = dialog.querySelector('[role=status]');
    const apply = dialog.querySelector('#apply-context');
    const list = dialog.querySelector('.team-list');
    const picker = dialog.querySelector('select');
    const file = dialog.querySelector('input');
    const editor = faceEditor(uid,lead.id);
    dialog.querySelector('.face-host').append(editor.box);
    list.previousElementSibling.textContent = providers().length > 1
      ? lead.label+' menyusun jawaban akhir. Pilih hingga dua rekan untuk meninjau pertanyaan. Setiap bot memakai kuota sendiri.'
      : 'Hubungkan AI atau agen lain untuk bekerja bersama.';
    const team = new Set(current.team);
    preview.value = current.attachment;
    let loading = false;
    let prompt = '';
    function update() {
      review.hidden = !preview.value && document.activeElement !== preview;
      status.textContent = loading ? 'Membaca dokumen…' : preview.value ? preview.value.length+' / 10.000 karakter. Hapus bagian yang tidak dibutuhkan.' : '';
      apply.disabled = loading || preview.value.length > 10000;
      file.disabled = loading;
      if (picker) picker.disabled = loading;
      const names = [lead,...team].map(t=>t.label).join(', ');
      dialog.querySelector('.recipients').textContent = (team.size || preview.value)
        ? 'Pertanyaan dan lampiran dikirim ke '+names+'. Tanpa riwayat lama. Penyedia dapat menyimpan data.'
        : 'Bot aktif · '+lead.label;
    }
    for (const bot of providers().filter(t=>t.id!==lead.id)) {
      const row = h('<label><input type="checkbox"><span></span></label>');
      const face = botFace(uid,bot.id);
      row.querySelector('span').textContent = face.emoji+' '+(face.name ? face.name+' · ' : '')+bot.label;
      const check = row.querySelector('input');
      check.checked = team.has(bot);
      check.onchange = () => {
        if (check.checked && team.size >= 2) { check.checked = false; toast('Pilih maksimal dua rekan.'); return; }
        if (check.checked) team.add(bot); else team.delete(bot);
        update();
      };
      list.append(row);
    }
    async function load(read) {
      loading = true;
      preview.value = '';
      update();
      let error;
      try { preview.value = await read(); }
      catch (e) { error = e.name === 'Error' ? e.message : 'Berkas tidak dapat dibaca. Coba dokumen tanpa sandi.'; }
      finally { loading = false; update(); }
      if (error) status.textContent = error;
    }
    file.onchange = () => {
      const f = file.files[0];
      if (!f) return;
      if (picker) picker.value = '';
      load(()=>fileText(f));
      file.value = '';
    };
    preview.oninput = update;
    dialog.querySelector('#remove-file').onclick = () => {
      if (picker) picker.value = '';
      preview.value = prompt = '';
      update();
    };
    dialog.querySelector('#summarize').onclick = () => {
      prompt = 'Ringkas isi lampiran, pisahkan fakta dari informasi yang masih perlu dikonfirmasi.';
      apply.click();
    };
    apply.onclick = () => {
      try { editor.save(); } catch { toast('Wajah bot belum dapat disimpan.'); }
      current = { team:[...team], attachment:preview.value.trim() };
      if (prompt) input.value = prompt;
      show();
      redraw();
      dialog.close();
      input.focus();
    };
    update();
    dialog.showModal();
    if (picker) {
      try {
        const sessions = (await fetchNurseBpjsSessions()).filter(s => s.perawat_id === uid);
        if (!dialog.open || (await currentUser())?.id !== uid) return;
        for (const s of sessions) picker.add(new Option(formatDate(s.created_at)+' · '+s.pasien_nama, s.id));
        if (!sessions.length) picker.options[0].text = 'Belum ada sesi';
        picker.onchange = () => {
          const session = sessions.find(s=>s.id===picker.value);
          if (session) load(()=>nurseText(session, selected?.id === session.id ? selected.data : null));
          else { preview.value = ''; update(); }
        };
        if (sessionId && sessions.some(s=>s.id===sessionId)) { picker.value = sessionId; picker.onchange(); }
      } catch { status.textContent = 'Dokumentasi belum bisa dimuat.'; }
    }
  }
  open.onclick = summary.onclick = () => edit();
  return { edit, reset, get:()=>current };
}
