// Tiny render/DOM helpers shared by every view — no framework, just enough
// sugar to keep the view files readable.

import { illustration } from './illustrations.js';

export function h(html) {
  const t = document.createElement('template');
  t.innerHTML = html.trim();
  return t.content.firstElementChild;
}

export function pageIntro(title, description, { art = 'providers', label = 'RUANG KERJA', tone = '' } = {}) {
  return h(`<section class="page-intro ${tone}">
    <div class="intro-copy"><span class="eyebrow">${escapeHtml(label)}</span>
    <h2>${escapeHtml(title)}</h2><p>${escapeHtml(description)}</p></div>
    ${illustration(art)}
    ${nawalaCompanion('hero')}
  </section>`);
}

export function emptyState(title, description, art = 'providers') {
  return h(`<div class="empty-state illustrated-empty">${illustration(art)}
    ${nawalaCompanion()}
    <h3>${escapeHtml(title)}</h3><p>${escapeHtml(description)}</p></div>`);
}

// CSS owns theme visibility, including switching themes without rerendering a view.
export function nawalaCompanion(pose = 'laptop') {
  return `<span class="nawala-companion ${pose === 'hero' ? 'nawala-companion--hero' : ''}" aria-hidden="true"></span>`;
}

export function header(title, { back = false } = {}) {
  const el = h(`
    <div class="topbar">
      ${back ? '<button class="icon-button back-button" id="back-btn" aria-label="Kembali"><svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m14 6-6 6 6 6M8 12h13"/></svg></button>' : ''}
      <h1 style="flex:1">${title}</h1>
    </div>
  `);
  if (back) el.querySelector('#back-btn').onclick = () => history.back();
  return el;
}

let toastTimer;
export function toast(message) {
  let el = document.getElementById('toast');
  if (!el) {
    el = h(`<div id="toast" style="position:fixed;left:50%;bottom:calc(24px + var(--nav-space, 0px));transform:translateX(-50%);
      background:#111d42;color:#ffffff;padding:10px 18px;border-radius:12px;font-size:12px;
      z-index:999;opacity:0;transition:opacity .2s;border:1px solid #334d80;"></div>`);
    document.body.appendChild(el);
  }
  el.textContent = message;
  el.style.opacity = '1';
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (el.style.opacity = '0'), 2600);
}

export function initial(name) {
  return name && name.length ? name[0].toUpperCase() : '?';
}

// Nama helper dipertahankan agar pemanggil lama tetap kompatibel.
export function logoSvg(size = 44, mode = 'umum') {
  return `<img class="brand-emblem" src="assets/${mode === 'gabungan' ? 'nawala-gabungan.png' : mode === 'medis' ? 'medis-emblem.png' : 'nawala-emblem.png?v=2'}" width="${size}" height="${size}" alt="Logo NAWALA${mode === 'medis' ? ' Medis' : ''}" />`;
}

export function escapeHtml(value) {
  const el = document.createElement('span');
  el.textContent = String(value ?? '');
  return el.innerHTML;
}

const ICONS = {
  home: '<path d="m3 10 9-7 9 7v10H15v-7H9v7H3z"/>',
  chat: '<path d="M21 11a8 8 0 0 1-8 8H7l-4 3V11a9 9 0 0 1 18 0Z"/><path d="M8 10h8M8 14h5"/>',
  layers: '<path d="m12 3 10 5-10 5L2 8zM2 12l10 5 10-5M2 16l10 5 10-5"/>',
  bot: '<rect x="4" y="7" width="16" height="14" rx="4"/><path d="M12 3v4M1 12v4m22-4v4M8 12v2m8-2v2m-7 3h6"/>',
  shield: '<path d="m12 3 8 3v6c0 5-8 9-8 9s-8-4-8-9V6z"/><path d="m8 12 3 3 5-6"/>',
  users: '<circle cx="9" cy="7" r="3"/><path d="M2 21v-3a7 7 0 0 1 14 0v3M17 4a3 3 0 0 1 0 6m2 4a6 6 0 0 1 3 5v2"/>',
  more: '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
  bell: '<path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4"/>',
  document: '<path d="M14 2H5v20h14V7zM14 2v6h5M8 12h8m-8 4h6"/>',
  code: '<path d="m8 7-5 5 5 5m8-10 5 5-5 5M14 4l-4 16"/>',
  edit: '<path d="m15 4 5 5M4 20l5-1L21 7a3.5 3.5 0 0 0-5-5L4 14z"/>',
  chart: '<path d="M3 3v18h18M7 16v-5m5 5V7m5 9V4"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7 2v6m10-6v6M3 11h18M7 15h3m4 0h3"/>',
  spark: '<path d="m12 2 3 7 7 3-7 3-3 7-3-7-7-3 7-3z"/>',
  lock: '<rect x="5" y="10" width="14" height="12" rx="3"/><path d="M8 10V6a4 4 0 0 1 8 0v4m-4 5v3"/>',
  close: '<path d="M18 6 6 18M6 6l12 12"/>',
  trash: '<path d="M4 7h16M9 7V4h6v3m-9 0 1 13h10l1-13"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l4 2"/>',
  download: '<path d="M12 3v12m0 0-4-4m4 4 4-4M5 17v2a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-2"/>',
  help: '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.2a2.5 2.5 0 0 1 5 .3c0 1.5-2.5 2-2.5 3.4"/><circle cx="12" cy="16.4" r=".9" fill="currentColor" stroke="none"/>',
};
export function icon(name) {
  const themed = { home:'home', bot:'bot', document:'document', chat:'chat', clock:'history', more:'more', layers:'more' }[name];
  return `<svg class="icon" ${themed ? `data-nawala-icon="${themed}"` : ''} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ICONS.spark}</svg>`;
}
