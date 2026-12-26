import { route, start, navigate } from './router.js';
import { sb, isGmail } from './db.js';
import { Native } from './bridge.js';
import { mountNavigation } from './navigation.js';
import { mountMobileViewport } from './mobile.js';
import { toast } from './ui.js';
import { initRemoteConfig } from './remote-config.js';
import { getWorkspaceMode, cachedWorkspaceMode, menuVisible } from './workspace-mode.js';

const login = async (...args) => (await import('./views/login.js')).default(...args);
const welcome = async (...args) => (await import('./views/welcome.js')).default(...args);
const home = async (...args) => (await import('./views/home.js')).default(...args);
const chat = async (...args) => (await import('./views/chat.js')).default(...args);
const historyView = async (...args) => (await import('./views/history.js')).default(...args);
const bots = async (...args) => (await import('./views/bots.js')).default(...args);
const vpn = async (...args) => (await import('./views/vpn.js')).default(...args);
const vpnConfig = async (...args) => (await import('./views/vpn-config.js')).default(...args);
const terminal = async (...args) => (await import('./views/terminal.js')).default(...args);
const settings = async (...args) => (await import('./views/settings.js')).default(...args);
const profile = async (...args) => (await import('./views/profile.js')).default(...args);
const apikeys = async (...args) => (await import('./views/apikeys.js')).default(...args);
const addApiKey = async (...args) => (await import('./views/add-api-key.js')).default(...args);
const activity = async (...args) => (await import('./views/activity.js')).default(...args);
const rag = async (...args) => (await import('./views/rag.js')).default(...args);
const mcpView = async (...args) => (await import('./views/mcp.js')).default(...args);
const bpjsReview = async (...args) => (await import('./views/bpjs-review.js')).default(...args);
const papanKomunikasi = async root => (await import('./views/papan-komunikasi.js')).default(root);
const patientView = async root => (await import('./views/papan-komunikasi.js')).patientView(root);

const PUBLIC_ROUTES = new Set(['/login']);

// Hanya untuk navigasi. Halaman klinis dan pengiriman chat tetap memeriksa server.
let verified = null;
let verifying = null;
async function navigationUser(session, clinical) {
  const local = session.user;
  if (!clinical && verified && verified.user.user_metadata?.onboarded !== false && verified.until > Date.now() && verified.user.id === local.id
      && verified.mode === local.app_metadata?.workspace_mode && verified.workspace === cachedWorkspaceMode()) return verified.user;
  if (verifying?.id !== local.id) {
    const task = { id:local.id };
    verifying = task;
    task.promise = sb.auth.getUser().then(({data,error}) => {
      if (error || !data.user || data.user.id !== local.id || verifying !== task) throw new Error('Sesi berubah.');
      verified = { workspace:data.user.app_metadata?.workspace_mode === 'medis' ? 'medis' : 'umum', user:data.user, mode:data.user.app_metadata?.workspace_mode, until:Date.now()+20000 };
      return data.user;
    }).finally(() => { if (verifying === task) verifying = null; });
  }
  return verifying.promise;
}

function guard(render) {
  return async (root) => {
    const { data } = await sb.auth.getSession();
    const path = (location.hash || '#/home').slice(1).split('?')[0];
    const loggedIn = !!data.session;
    if (loggedIn && !isGmail(data.session.user.email)) {
      await sb.auth.signOut({scope:'local'});
      Native.signOut();
      navigate('/login');
      return null;
    }
    if (!loggedIn && !PUBLIC_ROUTES.has(path)) {
      navigate('/login');
      return null;
    }
    if (loggedIn && PUBLIC_ROUTES.has(path)) {
      navigate('/home');
      return null;
    }
    let user;
    if (loggedIn) {
      try {
        const clinical = ['/bots', '/bpjs', '/papan-komunikasi'].includes(path);
        user = await navigationUser(data.session, clinical);
        if (!isGmail(user.email)) {
          await sb.auth.signOut({scope:'local'});
          Native.signOut();
          navigate('/login');
          return null;
        }
        if (user.user_metadata?.onboarded === false && path !== '/welcome') {
          navigate('/welcome');
          return null;
        }
        const mode = getWorkspaceMode(user);
        if (!menuVisible(user,path) && !['/settings','/home','/welcome'].includes(path)) {
          toast('Menu ini dinonaktifkan admin.');
          navigate('/settings');
          return null;
        }
        if (mode !== 'medis' && clinical) {
          toast('Ruang kerja medis memerlukan persetujuan admin.');
          navigate('/settings');
          return null;
        }
      } catch {
        root.textContent = 'Belum dapat memeriksa ruang kerja. Periksa koneksi lalu buka kembali halaman ini.';
        return null;
      }
    }
    return [home, settings, apikeys].includes(render) ? render(root, user) : render(root);
  };
}

route('/login', guard(login));
route('/welcome', guard(welcome));
route('/home', guard(home));
route('/chat', guard(chat));
route('/history', guard(historyView));
route('/bots', guard(bots));
route('/vpn', guard(vpn));
route('/vpn-config', guard(vpnConfig));
route('/terminal', guard(terminal));
route('/settings', guard(settings));
route('/settings/profile', guard(profile));
route('/settings/apikeys', guard(apikeys));
route('/settings/add-api-key', guard(addApiKey));
route('/settings/activity', guard(activity));
route('/settings/rag', guard(rag));
route('/settings/mcp', guard(mcpView));
route('/bpjs', guard(bpjsReview));
route('/papan-komunikasi', guard(papanKomunikasi));
// Tautan pasien/keluarga: sengaja tanpa guard (tanpa login).
route('/p', patientView);

const root = document.getElementById('app');
mountNavigation();
mountMobileViewport();
start(root, '/home');

// Maintenance, pengumuman, bot & provider tambahan dari Panel Admin (admin/).
// Sengaja tidak di-await: gagal/lambat tidak boleh menahan aplikasi.
initRemoteConfig();

// Back from an OAuth provider login (see oauth.js): exchange the code for a
// key once the Supabase session is available, then tell the user the result.
if (new URLSearchParams(location.search).has('code')) import('./oauth.js').then(m => m.finishOAuthReturn()).then((r) => {
  if (!r) return;
  toast(r.error ? `Login akun gagal: ${r.error}` : `${r.label} terhubung lewat login akun.`);
  if (!r.error) navigate('/settings/apikeys');
});

// Re-render on sign-in/out so the guard above redirects appropriately, and
// mirror the session into native (see Native.notifySession's doc comment —
// it's how the native-only Bot BPJS screen still gets an authenticated
// Supabase client for its activity_log writes, without a second login UI).
//
// Only re-render when the signed-in USER actually changes (login, logout,
// first session load). supabase-js also emits SIGNED_IN/TOKEN_REFRESHED every
// time the page regains focus — e.g. coming back from the native file picker
// or any other Android activity — and re-rendering on those wiped whatever
// form the user was in the middle of (the picked .ovpn vanished).
let lastUserId; // undefined until the first auth event arrives
sb.auth.onAuthStateChange((_event, session) => {
  const uid = session?.user?.id ?? null;
  if (_event === 'USER_UPDATED' || uid !== lastUserId) {
    verified = verifying = null;
  }
  if (uid !== lastUserId) {
    lastUserId = uid;
    window.dispatchEvent(new HashChangeEvent('hashchange'));
  }
  if (session?.refresh_token && isGmail(session.user.email)) Native.notifySession(session.refresh_token);
});
