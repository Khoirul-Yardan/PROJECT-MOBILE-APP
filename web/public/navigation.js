import { h, icon, logoSvg } from './ui.js';
import { navigate } from './router.js';
import { cachedWorkspaceMode } from './workspace-mode.js';

const MEDIS_ITEMS = [
  ['/home', 'home', 'Beranda'],
  ['/bots', 'bot', 'Bot'],
  ['/bpjs', 'document', 'Dokumentasi'],
  ['/chat', 'chat', 'Chat'],
  ['/settings', 'more', 'Lainnya'],
];

const UMUM_ITEMS = [
  ['/home', 'home', 'Beranda'],
  ['/chat', 'chat', 'Chat'],
  ['/history', 'clock', 'Riwayat'],
  ['/settings', 'more', 'Lainnya'],
];

// The bottom nav lives here, not in Flutter — the native shell is just a
// WebView + a bridge for the things that must stay native (credentials,
// VPN connection, Bot BPJS's mic). That means this same nav renders
// identically whether the page is opened in a plain desktop browser (for
// fast iteration without a device) or inside the app's WebView.
export function mountNavigation() {
  const nav = h(`<nav class="web-nav" aria-label="Navigasi utama" hidden><div class="nav-brand">${logoSvg(34)}<strong>NAWALA</strong><span>Ruang kerja cerdas.</span></div></nav>`);
  const brand = nav.querySelector('.nav-brand');
  let activeMode = null;

  function renderButtons(mode) {
    if (mode === activeMode) return;
    activeMode = mode;
    brand.querySelector('img').replaceWith(h(logoSvg(34, mode)));
    brand.querySelector('span').textContent = mode === 'medis' ? 'Ruang Medis' : 'Ruang Umum';
    nav.querySelectorAll('button').forEach((b) => b.remove());
    const items = mode === 'umum' ? UMUM_ITEMS : MEDIS_ITEMS;
    for (const [path, mark, label] of items) {
      const button = h(`<button type="button" data-path="${path}">${icon(mark)}<span>${label}</span></button>`);
      button.onclick = () => {
        nav.querySelectorAll('button').forEach((b) => {
          if (b === button) b.setAttribute('aria-current', 'page');
          else b.removeAttribute('aria-current');
        });
        navigate(path);
      };
      nav.appendChild(button);
    }
    if (brand && !nav.contains(brand)) nav.prepend(brand);
  }

  document.body.appendChild(nav);

  function sync() {
    renderButtons(cachedWorkspaceMode());
    const path = (location.hash || '#/home').slice(1).split('?')[0];
    nav.hidden = path === '/login' || path === '/p' || path === '/welcome';
    const logo = nav.hidden ? 'nawala-gabungan.png'
      : activeMode === 'medis' ? 'medis-emblem.png' : 'nawala-emblem.png?v=2';
    document.querySelector('link[rel="icon"]').href = 'assets/' + logo;
    document.body.classList.toggle('has-web-nav', !nav.hidden);
    document.body.classList.toggle('is-chat', path === '/chat');
    const selected = path.startsWith('/settings')
      ? '/settings'
      : path.startsWith('/vpn')
        ? '/settings'
        : path === '/papan-komunikasi'
          ? '/bots'
          : path;
    nav.querySelectorAll('button').forEach((button) => {
      if (button.dataset.path === selected) button.setAttribute('aria-current', 'page');
      else button.removeAttribute('aria-current');
    });
  }

  window.addEventListener('hashchange', sync);
  window.addEventListener('nawala:mode-changed', sync);
  sync();
}
