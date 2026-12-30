import { sb } from './db.js';
import { workspaceModeFor } from './workspace-mode.js';
import { h, icon } from './ui.js';

// Hanya koreksi yang dibuat perawat. Jangan mencampur pemeriksaan manual ke prompt AI.
export function bindReport(view, review, changed) {
  function editable(cell, label, set) {
    cell.contentEditable = 'plaintext-only';
    cell.setAttribute('role','textbox');
    cell.setAttribute('aria-label',label);
    cell.spellcheck = false;
    cell.oninput = () => { set(cell.innerText.trim()); changed(); };
  }
  for (const cell of view.querySelectorAll('[data-manual]')) {
    const key = cell.dataset.manual;
    editable(cell,cell.parentElement.querySelector('.lap-label').textContent,value=>{
      review[key] = value;
      for (const other of view.querySelectorAll('[data-manual]')) {
        if (other !== cell && other.dataset.manual === key) other.textContent = value;
      }
    });
  }
  for (const table of view.querySelectorAll('table[data-table]')) {
    const id = table.dataset.table;
    const body = table.tBodies[0];
    const headers = Array.from(table.tHead.rows[0].cells,c=>c.textContent);
    function sync() {
      review[id] = Array.from(body.rows,(row,i)=>Array.from(row.cells,(cell,c)=>
        c===0 ? String(i+1) : cell.dataset.draftKey ? '' : cell.innerText.trim()));
      changed();
    }
    function setup(row) {
      const index = row.sectionRowIndex;
      Array.from(row.cells).forEach((cell,i)=>{
        if (cell.dataset.draftKey || (!id && i<3)) return;
        if (id && !i) {
          cell.textContent = String(index+1);
          if (index) {
            const del = h('<button type="button" class="remove-report-row no-print">'+icon('trash')+'</button>');
            del.setAttribute('aria-label','Hapus baris '+(index+1));
            del.onclick = () => {
              if (Array.from(row.cells).slice(1).some(c=>c.innerText.trim()) &&
                  !confirm('Hapus baris '+(row.sectionRowIndex+1)+' beserta isinya?')) return;
              row.remove();
              Array.from(body.rows).forEach(setup);
              sync();
            };
            cell.append(del);
          }
          return;
        }
        editable(cell,headers[i]+' · '+(id ? 'baris '+(index+1) : row.cells[1].textContent),value=>{
          if (!id) {
            review[row.cells[2].dataset.draftKey+(i===3?'_sebelum_mrs':'_saat_mrs')] = value;
            return;
          }
          if (!Array.isArray(review[id])) review[id] = [];
          review[id][row.sectionRowIndex] = Array.from(row.cells,(c,n)=>n===0 ? String(row.sectionRowIndex+1) : c.dataset.draftKey ? '' : c.innerText.trim());
        });
      });
    }
    Array.from(body.rows).forEach(setup);
    if (!id) continue;
    const add = h('<button class="btn-text no-print add-report-row" type="button">+ Tambah baris</button>');
    add.onclick = () => {
      const row = body.insertRow();
      headers.forEach(()=>row.insertCell());
      setup(row);
      row.cells[1].focus();
    };
    table.parentElement.after(add);
  }
}

export async function saveReview(doc, session, review) {
  const {data:{user},error} = await sb.auth.getUser();
  if (error || !user || user.id !== session.perawat_id || workspaceModeFor(user) !== 'medis'
      || !doc || doc.session_id!==session.id || (!doc.isNew && (!doc.id || !doc.updated_at))) throw new Error('Sesi belum dapat diverifikasi.');
  const structured = {...(doc.originalFields ?? doc.dokumentasi_terstruktur), pk_tinjauan_web:structuredClone(review)};
  if (doc.isNew) {
    // Arsip lama kadang hanya memiliki transkrip.
    const result = await sb.from('bpjs_documents').insert({
      session_id:session.id,dokumentasi_terstruktur:structured,
    }).select('id,updated_at').single();
    if (result.error || !result.data) throw new Error('Draf belum tersimpan.');
    Object.assign(doc,result.data,{isNew:false,dokumentasi_terstruktur:structured});
    return;
  }
  const result = await sb.from('bpjs_documents')
    .update({dokumentasi_terstruktur:structured,updated_at:new Date().toISOString()})
    .eq('id',doc.id).eq('session_id',session.id).eq('updated_at',doc.updated_at)
    .select('updated_at').maybeSingle();
  if (result.error || !result.data) throw new Error('Penyimpanan gagal atau dokumen telah berubah.');
  doc.updated_at = result.data.updated_at;
  doc.dokumentasi_terstruktur = {...doc.dokumentasi_terstruktur,...structured};
}

// Satu antrean per pemilik dan sesi. Hapus dari memori setelah sinkronisasi.
const pendingReviews = new Map();

export function reviewQueue(doc,session) {
  const key = JSON.stringify([session.perawat_id,session.id]);
  if (pendingReviews.has(key)) return pendingReviews.get(key);
  const queue = {doc, dirty:false, running:null, timer:null, notify:()=>{}};
  queue.schedule = review => {
    if (!doc?.id && !doc?.isNew) return;
    pendingReviews.set(key,queue);
    queue.review = structuredClone(review);
    queue.dirty = true;
    clearTimeout(queue.timer);
    queue.timer = setTimeout(queue.flush,700);
  };
  queue.flush = () => {
    clearTimeout(queue.timer);
    if (queue.running || !queue.dirty) return queue.running;
    queue.running = (async()=>{
      try {
        while (queue.dirty) {
          queue.dirty = false;
          queue.notify('Menyimpan…',true);
          await saveReview(doc,session,queue.review);
        }
        pendingReviews.delete(key);
        queue.notify('Isian laporan tersimpan.',true);
      } catch {
        queue.dirty = true;
        queue.notify('Belum tersimpan. Periksa koneksi atau perubahan di perangkat lain. Salin laporan sebelum menutup aplikasi.',false);
      } finally { queue.running = null; }
    })();
    return queue.running;
  };
  return queue;
}
