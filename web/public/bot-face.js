import { h, escapeHtml } from './ui.js';

const faces = [
  ['🤖','Robot','#16559e','#9ccaff'], ['🦉','Burung hantu','#804300','#ffd18b'],
  ['🐳','Paus','#006564','#72e4de'], ['🦊','Rubah','#a23522','#ffbba6'],
  ['🐼','Panda','#4c5067','#ced6f4'], ['🪻','Lavender','#6e3792','#dfb7ff'],
];
export const styles = ['Seimbang','Ringkas dalam poin','Ramah dan sederhana','Teliti saat memeriksa kelengkapan'];
const key = (uid,id) => 'nawala.face.' + JSON.stringify([uid,id]);
export function botFace(uid, id) {
  let data;
  try { data = JSON.parse(localStorage.getItem(key(uid,id))); } catch { /* gunakan bawaan */ }
  const index = Number.isInteger(data?.index) && faces[data.index] ? data.index : 0;
  const [emoji,,light,dark] = faces[index];
  return { index, emoji, light, dark, name:String(data?.name || '').slice(0,24),
    style:styles.includes(data?.style) ? data.style : styles[0] };
}

export function faceEditor(uid, id) {
  const initial = botFace(uid,id);
  const box = h('<details class="face-editor card"><summary>Wajah dan karakter bot</summary>' +
    '<div class="face-options">' + faces.map(([emoji,name],i) =>
      '<button type="button" aria-label="'+name+'" data-face="'+i+'">'+emoji+'</button>').join('') +
    '</div><label>Nama panggilan<input maxlength="24" placeholder="Nama bawaan"></label>' +
    '<label>Gaya jawaban<select>'+styles.map(s=>'<option>'+escapeHtml(s)+'</option>').join('')+
    '</select></label><p class="field-hint">Warna jawaban mengikuti wajah. Disimpan di perangkat ini untuk akun Anda.</p></details>');
  const name = box.querySelector('input');
  const style = box.querySelector('select');
  name.value = initial.name;
  style.value = initial.style;
  let index = initial.index;
  let changed = false;
  box.addEventListener('input', () => { changed = true; });
  const buttons = box.querySelectorAll('button');
  function select(i) {
    index = i;
    buttons.forEach((b,j) => b.setAttribute('aria-pressed', String(i===j)));
  }
  buttons.forEach((b,i) => b.onclick = () => { changed = true; select(i); });
  select(index);
  return { box, save(target = id) {
    if (!uid || !changed) return;
    localStorage.setItem(key(uid,target), JSON.stringify({ index, name:name.value.trim(), style:style.value }));
  }};
}
