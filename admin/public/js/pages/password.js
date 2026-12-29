import { api, h } from '../lib.js';

export default function password(root, done, initial = false) {
  const form = h(`<form class="card" style="max-width:520px">
    <h1>Ganti kata sandi</h1>
    <p class="muted">${initial ? 'Untuk membuka panel admin, ganti kata sandi awal terlebih dahulu.' : 'Semua sesi admin akan berakhir setelah perubahan disimpan.'}</p>
    <div class="field"><label for="current">Kata sandi saat ini</label>
      <input id="current" name="current" type="password" autocomplete="current-password" required></div>
    <div class="field"><label for="next">Kata sandi baru</label>
      <input id="next" name="next" type="password" autocomplete="new-password" required minlength="12" maxlength="256">
      <p class="hint">Gunakan minimal 12 karakter.</p></div>
    <div class="field"><label for="repeat">Ulangi kata sandi baru</label>
      <input id="repeat" name="repeat" type="password" autocomplete="new-password" required></div>
    <p class="error-text" role="alert" hidden></p>
    <button class="btn btn-primary">Simpan kata sandi</button>
  </form>`);
  root.append(form);
  form.onsubmit = async (event) => {
    event.preventDefault();
    const { current, next, repeat } = Object.fromEntries(new FormData(form));
    const error = form.querySelector('[role=alert]');
    const button = form.querySelector('button');
    error.hidden = true;
    button.disabled = true;
    try {
      if (next !== repeat) throw new Error('Pengulangan kata sandi belum cocok.');
      await api('/password', { method: 'PUT', body: { current, next } });
      done();
    } catch (err) {
      error.textContent = err.message;
      error.hidden = false;
    } finally { button.disabled = false; }
  };
}
