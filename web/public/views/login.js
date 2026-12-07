import { h, toast, logoSvg } from '../ui.js';
import { signInWithEmail, signUpWithEmail } from '../db.js';
import { navigate } from '../router.js';
import { getWorkspaceMode, setWorkspaceMode } from '../workspace-mode.js';

export default async function render(root) {
  let isRegister = false;
  let loading = false;

  const el = h(`
    <div class="page login-page">
      <section class="login-showcase">
        <div class="brand-mark login-brand">${logoSvg(52)}<span>NAWALA</span><span class="edition-tag">RUANG IDEMU</span></div>
        <h2>Ide besar.<br>Mulai dari sini.</h2>
        <p>Asisten AI, pekerjaan, dan koneksi.<br>Satu ruang untuk semuanya.</p>
        <div class="login-tags"><span>Berpikir</span><span>Berkarya</span><span>Terhubung</span></div>
      </section>
      <section class="login-form">
      <span class="eyebrow">SELAMAT DATANG KEMBALI</span>
      <h1 id="title" class="login-title">Masuk</h1>
      <p class="muted login-intro">Gunakan akun asli agar percakapan dan sesi dokumentasi tersimpan aman untukmu.</p>
      <div class="field">
        <label for="email">Email</label>
        <input id="email" type="email" autocomplete="email" placeholder="nama@instansi.go.id" />
      </div>
      <div class="field">
        <label for="password">Kata sandi</label>
        <input id="password" type="password" autocomplete="current-password" placeholder="Minimal 6 karakter" />
      </div>
      <p id="error" class="error-text" role="alert" style="display:none;"></p>
      <button id="submit" class="btn btn-primary">Masuk</button>
      <button id="toggle" class="btn btn-text login-toggle">
        Belum punya akun? Daftar
      </button>
      </section>
    </div>
  `);
  root.appendChild(el);

  const titleEl = el.querySelector('#title');
  const submitEl = el.querySelector('#submit');
  const toggleEl = el.querySelector('#toggle');
  const errorEl = el.querySelector('#error');

  function refresh() {
    titleEl.textContent = isRegister ? 'Buat akun' : 'Masuk';
    submitEl.textContent = loading ? 'Menyimpan…' : isRegister ? 'Buat akun' : 'Masuk';
    submitEl.disabled = loading;
    toggleEl.disabled = loading;
    el.querySelector('#password').autocomplete = isRegister ? 'new-password' : 'current-password';
    toggleEl.textContent = isRegister
      ? 'Sudah punya akun? Masuk'
      : 'Belum punya akun? Daftar';
  }

  toggleEl.onclick = () => {
    isRegister = !isRegister;
    errorEl.style.display = 'none';
    refresh();
  };

  submitEl.onclick = async () => {
    const email = el.querySelector('#email').value.trim();
    const password = el.querySelector('#password').value;
    if (!email.includes('@')) {
      errorEl.textContent = 'Masukkan email yang valid.';
      errorEl.style.display = 'block';
      return;
    }
    if (password.length < 6) {
      errorEl.textContent = 'Password minimal 6 karakter.';
      errorEl.style.display = 'block';
      return;
    }
    loading = true;
    errorEl.style.display = 'none';
    refresh();
    try {
      const { error, data } = isRegister
          ? await signUpWithEmail(email, password)
          : await signInWithEmail(email, password);
      if (error) throw error;
      if (!data.session) {
        if (isRegister) {
          try { localStorage.setItem('nawala.pending_welcome', '1'); } catch { /* ignore */ }
        }
        errorEl.textContent = isRegister
          ? 'Akun dibuat. Cek email untuk konfirmasi, lalu masuk.'
          : 'Tidak bisa masuk.';
        errorEl.style.display = 'block';
        return;
      }
      if (isRegister) {
        navigate('/welcome');
        return;
      }
      let pendingWelcome = false;
      try { pendingWelcome = localStorage.getItem('nawala.pending_welcome') === '1'; } catch { /* ignore */ }
      if (pendingWelcome && !data.user?.user_metadata?.onboarded) {
        navigate('/welcome');
        return;
      }
      const activeMode = getWorkspaceMode(data.user);
      await setWorkspaceMode(activeMode, { syncRemote: false, syncRag: false });
      toast('Berhasil masuk.');
      navigate('/home');
    } catch (e) {
      errorEl.textContent = e.message || String(e);
      errorEl.style.display = 'block';
    } finally {
      loading = false;
      refresh();
    }
  };

  refresh();
}
