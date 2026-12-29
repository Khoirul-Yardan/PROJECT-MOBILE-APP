// Shell panel admin: login, sidebar, router hash.
import { api, h, esc, icon, toast, setToken } from './lib.js';
import dashboard from './pages/dashboard.js';
import usage from './pages/usage.js';
import resource from './pages/resource.js';
import users from './pages/users.js';
import maintenance from './pages/maintenance.js';
import system from './pages/system.js';
import keys from './pages/keys.js';
import password from './pages/password.js';
import mobile from './pages/mobile.js';

const rootEl = document.getElementById('root');
let schema = {};
let me = null;
let disposeShell = () => {};

const navigation = () => me.limited || !me.configured ? [
  { group: 'Operasional', items: [['#/dashboard', 'Dashboard', 'home']] },
  ...(me.editable ? [{ group: 'Sistem', items: [['#/password', 'Ganti kata sandi', 'shield']] }] : []),
] : [
  { group: 'Operasional', items: [['#/dashboard', 'Dashboard', 'home'], ['#/users', 'Akun pengguna', 'users'], ['#/perawat', 'Akses & menu perawat', 'tool'], ['#/maintenance', 'Maintenance', 'tool']] },
  { group: 'Konten', items: [['#/r/announcements', 'Pengumuman', 'bell'], ['#/r/rag_documents', 'Basis pengetahuan RAG', 'db']] },
  { group: 'AI', items: [['#/keys', 'API & Agent bawaan', 'shield'], ['#/usage', 'Pemakaian AI', 'layers']] },
  { group: 'Sistem', items: [...(me.editable ? [['#/password', 'Ganti kata sandi', 'shield']] : []), ['#/mobile', 'URL aplikasi mobile', 'sliders'], ['#/r/admin_audit_log', 'Audit log', 'log'], ['#/system', 'Status & Setup', 'pulse']] },
];

function afterPasswordChange() {
  setToken(null);
  history.replaceState(null, '', location.pathname);
  renderLogin('Kata sandi diperbarui. Masuk kembali dengan kata sandi baru.', true);
}

function renderLogin(message = '', success = false) {
  disposeShell();
  rootEl.replaceChildren(h(`<div class="login-wrap"><div class="login">
    <div class="card"><div class="login-brand"><img src="./logo-nw.webp" alt="" width="84" height="84">
      <div><span class="eyebrow">NAWALA</span><h1>Panel Admin</h1></div></div>
      <p class="muted" style="margin:0 0 20px">Kelola akun perawat, akses fitur, dan kondisi sistem NAWALA.</p>
      <form id="f"><div class="field"><label for="u">Nama pengguna</label><input id="u" autocomplete="username" required></div>
        <div class="field"><label for="p">Kata sandi</label><input id="p" type="password" autocomplete="current-password" required></div>
        <p class="${success ? 'muted' : 'error-text'}" id="err" ${message ? '' : 'hidden'}>${esc(message)}</p>
        <button class="btn btn-primary" style="width:100%;margin-top:6px">Masuk</button></form></div>
    <p class="muted small login-note">Akses terbatas. Semua tindakan tercatat.</p></div></div>`));
  rootEl.querySelector('#u').focus();
  rootEl.querySelector('#f').onsubmit = async (e) => {
    e.preventDefault();
    const err = rootEl.querySelector('#err');
    try {
      const r = await api('/login', { method: 'POST', body: { username: rootEl.querySelector('#u').value, password: rootEl.querySelector('#p').value } });
      setToken(r.token);
      await boot(true);
    } catch (ex) { err.className = 'error-text'; err.textContent = ex.message; err.hidden = false; }
  };
}

function renderShell() {
  disposeShell();
  const shell = h(`<div class="shell"><aside class="sidebar" id="sidebar" aria-label="Navigasi admin">
    <button class="btn btn-sm menu-toggle" id="close-menu" style="margin-bottom:14px">${icon('menu')} Tutup menu</button>
    <div class="brand"><img src="./logo-nw.webp" alt="" width="54" height="54" style="object-fit:contain"><div>NAWALA<small>PANEL ADMIN</small></div></div>
    <nav class="nav">${navigation().map((g) => `<div class="nav-group">${esc(g.group)}</div>${g.items.map(([href, label, ic]) => `<a href="${href}" data-href="${href}">${icon(ic)}<span>${esc(label)}</span></a>`).join('')}`).join('')}</nav>
    <div class="sidebar-foot"><div class="small muted" style="margin-bottom:8px">Masuk sebagai <b>${esc(me.user)}</b></div>
      <button class="btn btn-sm" id="logout">${icon('out')} Keluar</button></div>
  </aside><button class="nav-backdrop" id="menu-backdrop" aria-label="Tutup menu" tabindex="-1"></button><main class="main"><button class="btn btn-sm menu-toggle" id="menu" aria-label="Buka menu navigasi" aria-controls="sidebar" aria-expanded="false" style="margin-bottom:14px">${icon('menu')} Menu</button><div id="view"></div></main></div>`);
  shell.querySelector('#logout').onclick = async () => { await api('/logout', { method: 'POST' }).catch(() => {}); setToken(null); renderLogin(); };
  const menu = shell.querySelector('#menu');
  const sidebar = shell.querySelector('.sidebar');
  const mobile = window.matchMedia('(max-width:900px)');
  const setMenu = (open) => {
    shell.classList.toggle('nav-open', open);
    menu.setAttribute('aria-expanded', String(open));
    sidebar.inert = mobile.matches && !open;
    shell.querySelector('.main').inert = mobile.matches && open;
  };
  const closeMenu = () => { setMenu(false); if (mobile.matches) menu.focus(); };
  menu.onclick = () => { setMenu(true); shell.querySelector('#close-menu').focus(); };
  shell.querySelector('#close-menu').onclick = closeMenu;
  shell.querySelector('#menu-backdrop').onclick = closeMenu;
  sidebar.addEventListener('click', (e) => { if (e.target.closest('a')) closeMenu(); });
  shell.addEventListener('keydown', (e) => { if (e.key === 'Escape' && shell.classList.contains('nav-open')) closeMenu(); });
  const resetMenu = () => setMenu(false);
  mobile.addEventListener('change', resetMenu);
  disposeShell = () => mobile.removeEventListener('change', resetMenu);
  setMenu(false);
  rootEl.replaceChildren(shell);
}

let token = 0;
async function route() {
  const view = rootEl.querySelector('#view');
  if (!view) return;
  const hash = location.hash || '#/dashboard';
  rootEl.querySelectorAll('.nav a').forEach((a) => a.classList.toggle('active', a.dataset.href === hash));
  const my = ++token;
  const box = document.createElement('div');
  const [, kind, arg] = hash.split('/');
  try {
    if (kind === 'password' && me.editable) password(box, afterPasswordChange, me.limited);
    else if (me.limited) {
      box.append(h(`<section class="card"><h1>Dashboard</h1>
        <p>Anda masuk dengan kata sandi bawaan.</p>
        <p class="muted">Untuk mengelola akun dan data, buka Sistem ? Ganti kata sandi lalu masuk kembali dengan sandi pribadi.</p>
        <p>Supabase ${me.configured ? 'sudah dikonfigurasi' : 'belum dikonfigurasi'}.</p>
        <a class="btn" href="/" target="_blank" rel="noopener">Beranda</a>
        <a class="btn btn-primary" href="/app/" target="_blank" rel="noopener">Buka aplikasi</a>
      </section>`));
    } else if (!me.configured) {
      box.append(h(`<section class="card"><h1>Dashboard</h1>
        <p>Anda sudah masuk. Supabase belum terhubung.</p>
        <p class="muted">Untuk mengelola data pengguna dan pengaturan aplikasi, isi <code>SUPABASE_SERVICE_KEY</code> di <code>web/.env</code> pada server lalu jalankan ulang Docker.</p>
        ${me.editable ? '<p>Kata sandi panel dapat diubah lewat menu Sistem → Ganti kata sandi.</p>' : ''}
      </section>`));
    } else if (kind === 'r') await resource(box, arg, schema);
    else if (kind === 'users' || kind === 'perawat') await users(box, kind === 'perawat');
    else if (kind === 'usage') await usage(box);
    else if (kind === 'maintenance') await maintenance(box);
    else if (kind === 'system') await system(box);
    else if (kind === 'keys') await keys(box);
    else if (kind === 'mobile') await mobile(box);
    else await dashboard(box);
  } catch (e) {
    box.innerHTML = `<div class="notice bad"><div><b>Halaman gagal dimuat</b><p>${esc(e.message)}</p></div></div>`;
  }
  if (my === token) { view.replaceChildren(box); window.scrollTo(0, 0); }
}

async function boot(justLoggedIn = false) {
  try {
    me = await api('/me');
  } catch { return renderLogin(); }
  // Password benar tapi sesi tidak terbaca = browser menolak cookie (jendela
  // pratinjau/iframe, cookie diblokir, atau alamat berbeda). Jangan diam saja.
  if (!me.user) {
    return renderLogin(justLoggedIn
      ? 'Password benar, tetapi browser memblokir cookie dan penyimpanan sesi. Buka panel di tab browser biasa dan izinkan cookie untuk situs ini.'
      : '');
  }
  if (justLoggedIn && location.hash === '#/password') {
    history.replaceState(null, '', location.pathname);
  }
  if (me.configured && !me.limited) {
    try { schema = await api('/schema'); } catch (e) { toast(e.message, true); }
  }
  renderShell();
  await route();
}

window.addEventListener('hashchange', route);
window.addEventListener('admin:unauth', () => renderLogin('Sesi berakhir, silakan masuk lagi.'));
boot();
