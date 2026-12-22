import { h, toast, escapeHtml } from './ui.js';
import { botFace } from './bot-face.js';
import { navigate } from './router.js';

// Jangan menampilkan pesan galat mentah dari penyedia di percakapan tim.
export function teamError(error) {
  if (error?.status === 429) return 'Batas penggunaan tercapai. Coba lagi nanti.';
  if ([401,403].includes(error?.status)) return 'Akses ditolak. Periksa sesi atau izin bot.';
  if ([400,413,422].includes(error?.status)) return 'Permintaan ditolak. Periksa format dan panjang pesan.';
  if (error?.name === 'TimeoutError' || [408,504].includes(error?.status)) return 'Waktu tunggu habis. Coba lagi nanti.';
  if (error?.status >= 500) return 'Layanan bot gagal merespons. Periksa koneksi bot.';
  if (error?.name === 'EmptyReply') return 'Bot tidak mengirim teks jawaban.';
  return 'Permintaan gagal. Coba buka chat bot ini untuk memeriksa koneksinya.';
}

export function teamRole(bot, position) {
  if (!position) return { title:'Ketua', task:'Susun satu jawaban terpadu langsung kepada pengguna tanpa mengulang pendapat tiap anggota. Untuk sapaan, balas singkat.' };
  if (['agentic','mastra-agent','mastra','a2a'].includes(bot.format)) {
    return { title:'Spesialis alur kerja', task:'Periksa langkah dan kelengkapan sesuai kemampuan agen. Jangan menjalankan tindakan eksternal.' };
  }
  if (bot.format === 'anthropic' || /claude/i.test(bot.model || '') || position === 2) {
    return { title:'Peninjau', task:'Tinjau ketepatan, ambiguitas, dan informasi yang belum didukung sumber.' };
  }
  return { title:'Analis', task:'Identifikasi kebutuhan pengguna dan rangkum fakta relevan dari sumber.' };
}

// Hanya nama dan ID anggota disimpan. Isi chat tim tetap di memori.
export function groupPicker({ uid, medical, bots, choose, forget }) {
  const key = 'nawala.groups.' + JSON.stringify([uid,medical]);
  let groups = [];
  try {
    const rows = JSON.parse(localStorage.getItem(key) || '[]');
    groups = rows.filter(r => typeof r?.label === 'string' && typeof r.id === 'string'
      && r.id.startsWith('group:') && Array.isArray(r.ids) && [2,3].includes(r.ids.length)
      && new Set(r.ids).size === r.ids.length);
  } catch { /* Penyimpanan lokal bersifat opsional. */ }

  function resolve(row) {
    const members = row.ids.map(id=>bots().find(b=>b.id===id));
    if (!members.every(Boolean)) return null;
    return { id:row.id, label:row.label, members, format:'group' };
  }
  function persist(rows) {
    try { localStorage.setItem(key,JSON.stringify(rows)); }
    catch { toast('Grup hanya tersedia selama halaman ini dibuka.'); }
    groups = rows;
  }
  function open() {
    const dialog = h(`<dialog class="chat-sheet team-sheet" aria-label="Tim bot">
      <header><h2>Tim bot</h2><button class="icon-button" aria-label="Tutup">×</button></header>
      <div class="sheet-body">
        <div class="group-list"></div>
        <h3>Buat grup</h3>
        <p class="field-hint">Pilih 2–3 bot. Pilih ketua lebih dulu. Ketua menyatukan jawaban. Setiap bot menggunakan kuota sendiri.</p>
        <div class="team-list"></div>
        <label>Nama grup<input id="group-name" maxlength="32" autocomplete="off" placeholder="Misalnya, Tim Ringkasan"></label>
        <p class="field-hint">Nama dan anggota tersimpan di perangkat ini. Hindari nama pasien.</p>
      </div>
      <footer><button class="btn btn-primary" id="create-group" disabled>Buat grup</button></footer>
    </dialog>`);
    document.body.append(dialog);
    dialog.onclose = () => dialog.remove();
    dialog.querySelector('header button').onclick = () => dialog.close();
    const saved = dialog.querySelector('.group-list');
    const list = dialog.querySelector('.team-list');
    const name = dialog.querySelector('#group-name');
    const create = dialog.querySelector('#create-group');
    const selected = [];
    const refresh = () => {
      create.disabled = selected.length < 2 || !name.value.trim();
      list.querySelectorAll('input').forEach((box,i) => {
        box.checked = selected.includes(bots()[i]);
        box.disabled = !box.checked && selected.length === 3;
        box.parentElement.querySelector('small').textContent = box.checked ? teamRole(bots()[i],selected.indexOf(bots()[i])).title : '';
      });
    };
    for (const row of groups) {
      const group = resolve(row);
      const item = h('<div class="row"><button class="btn btn-outline grow"></button><button class="icon-button" aria-label="Hapus grup">×</button></div>');
      const [use,remove] = item.querySelectorAll('button');
      use.textContent = row.label + (group ? '' : ' · anggota belum terhubung');
      use.disabled = !group;
      use.onclick = () => { dialog.close(); choose(group); };
      remove.onclick = () => {
        if (!confirm('Hapus grup '+row.label+' dari perangkat ini?')) return;
        persist(groups.filter(g=>g.id!==row.id));
        item.remove();
        forget(row.id);
      };
      saved.append(item);
    }
    if (bots().length < 2) {
      list.innerHTML = '<button class="btn btn-outline">Hubungkan bot lain</button>';
      list.firstChild.onclick = () => { dialog.close(); navigate('/settings/apikeys'); };
      name.parentElement.hidden = true;
      create.hidden = true;
    } else for (const bot of bots()) {
      const face = botFace(uid,bot);
      const row = h(`<label><input type="checkbox">${face.image}<span>${escapeHtml(face.name || bot.label)}</span><small></small></label>`);
      row.querySelector('input').onchange = e => {
        if (e.target.checked) selected.push(bot);
        else selected.splice(selected.indexOf(bot),1);
        refresh();
      };
      list.append(row);
    }
    name.oninput = refresh;
    create.onclick = () => {
      if (groups.some(g=>g.label.toLowerCase()===name.value.trim().toLowerCase())) {
        name.setCustomValidity('Nama grup sudah dipakai.');
        name.reportValidity();
        return;
      }
      const row = { id:'group:'+crypto.randomUUID(), label:name.value.trim(), ids:selected.map(b=>b.id) };
      persist([row,...groups]);
      dialog.close();
      choose(resolve(row));
    };
    name.addEventListener('input',()=>name.setCustomValidity(''));
    dialog.showModal();
  }
  return { open, list:()=>groups.map(resolve).filter(Boolean) };
}
