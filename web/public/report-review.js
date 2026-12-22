import { sb } from './db.js';
import { h } from './ui.js';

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
      for (const header of view.querySelectorAll('.lap-identity .lap-field')) {
        const label = header.querySelector('.lap-label').textContent;
        if ((key==='umur' && label==='Umur') || (key==='ruangan' && label==='Ruangan')) {
          header.querySelector('.lap-value').textContent = value;
        }
      }
    });
  }
  for (const table of view.querySelectorAll('table[data-table]')) {
    const id = table.dataset.table;
    const body = table.tBodies[0];
    const headers = Array.from(table.tHead.rows[0].cells,c=>c.textContent);
    function setup(row) {
      const index = row.sectionRowIndex;
      Array.from(row.cells).forEach((cell,i)=>{
        if (cell.dataset.draftKey || (!id && i<3)) return;
        if (id && !i) { cell.textContent = String(index+1); return; }
        editable(cell,headers[i]+' · '+(id ? 'baris '+(index+1) : row.cells[1].textContent),value=>{
          if (!id) {
            review[row.cells[2].dataset.draftKey+(i===3?'_sebelum_mrs':'_saat_mrs')] = value;
            return;
          }
          if (!Array.isArray(review[id])) review[id] = [];
          review[id][index] = Array.from(row.cells,c=>c.dataset.draftKey ? '' : c.innerText.trim());
        });
      });
    }
    Array.from(body.rows).forEach(setup);
    if (!id) continue;
    const add = h('<button class="btn-text no-print" type="button">+ Tambah baris</button>');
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
  if (error || !user || user.id !== session.perawat_id || user.app_metadata?.workspace_mode !== 'medis'
      || !doc?.id || doc.session_id!==session.id || !doc.updated_at) throw new Error('Sesi belum dapat diverifikasi.');
  const structured = {...doc.dokumentasi_terstruktur, pk_tinjauan_web:structuredClone(review)};
  const result = await sb.from('bpjs_documents')
    .update({dokumentasi_terstruktur:structured,updated_at:new Date().toISOString()})
    .eq('id',doc.id).eq('session_id',session.id).eq('updated_at',doc.updated_at)
    .select('updated_at').maybeSingle();
  if (result.error || !result.data) throw new Error('Penyimpanan gagal atau dokumen telah berubah.');
  doc.updated_at = result.data.updated_at;
  doc.dokumentasi_terstruktur = structured;
}
