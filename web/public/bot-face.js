import { h, escapeHtml } from './ui.js';

export const faces = [
  ['Biru laut','#def0ff','#143351'],
  ['Bulan','#efe5ff','#35254d'],
  ['Kacamata','#ffefd4','#44321e'],
  ['Bintang','#ffe4ef','#482338'],
  ['Robot','#d5f6ee','#113c39'],
];
export const portrait = index => `<img class="bot-portrait" src="assets/bot-face-${index}.webp" decoding="async" width="36" height="36" alt="">`;
export const styles = ['Seimbang','Ringkas dalam poin','Ramah dan sederhana','Teliti saat memeriksa kelengkapan'];
const key = (uid,id) => 'nawala.face.' + JSON.stringify([uid,id]);
export function botFace(uid, bot) {
  const id = bot?.id ?? bot;
  const shared = bot?.shared || String(id).startsWith('shared:');
  let data;
  try { if (!shared) data = JSON.parse(localStorage.getItem(key(uid,id))); } catch { /* gunakan bawaan */ }
  const chosen = shared ? bot?.face : data?.index;
  const fallback = Array.from(String(id)).reduce((n,c) => (n*31+c.codePointAt(0)) % faces.length, 0);
  const index = Number.isInteger(chosen) && faces[chosen] ? chosen : fallback;
  const [,light,dark] = faces[index];
  return { index, image:portrait(index), light, dark, name:String(data?.name || '').slice(0,24),
    style:styles.includes(data?.style) ? data.style : styles[0] };
}

export function faceEditor(uid, id) {
  if (String(id).startsWith('shared:')) throw new Error('Wajah bot bawaan dikelola admin.');
  const initial = botFace(uid,id);
  const box = h('<details class="face-editor card"><summary>Wajah dan karakter bot</summary>' +
    '<div class="face-options">' + faces.map(([name],i) =>
      '<button type="button" aria-label="'+name+'" data-face="'+i+'">'+portrait(i)+'</button>').join('') +
    '</div><label>Nama panggilan<input maxlength="24" placeholder="Nama bawaan"></label>' +
    '<label>Gaya jawaban<select>'+styles.map(s=>'<option>'+escapeHtml(s)+'</option>').join('')+
    '</select></label><p class="field-hint">Warna latar jawaban mengikuti wajah. Disimpan di perangkat ini untuk akun Anda.</p></details>');
  const name = box.querySelector('input');
  const style = box.querySelector('select');
  name.value = initial.name;
  style.value = initial.style;
  let index = id ? initial.index : 0;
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
    if (!uid || (!changed && (id || !box.open)) || String(target).startsWith('shared:')) return;
    localStorage.setItem(key(uid,target), JSON.stringify({ index, name:name.value.trim(), style:style.value }));
  }};
}
