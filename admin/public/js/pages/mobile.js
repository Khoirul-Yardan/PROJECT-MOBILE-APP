import { api, esc, h, pageHead, toast } from '../lib.js';

const defaultApp = 'https://nawala.hcm-lab.id/app';

function appAddress(raw) {
  if (!raw) return defaultApp;
  try {
    const url = new URL(raw);
    if (url.protocol === 'https:' && !url.username && !url.password && !url.port
        && !url.search && !url.hash && ['/', '/app', '/app/'].includes(url.pathname)) {
      return url.origin + '/app';
    }
  } catch { /* Input belum lengkap. */ }
  return '';
}

export default async function mobile(root) {
  root.append(pageHead('Sistem', 'URL aplikasi mobile', 'Ganti alamat web yang dibuka APK saat domain berubah.'));
  const config = await api('/mobile');
  const card = h(`<section class="card"><h3>Alamat tujuan</h3>
    <p class="muted">Berlaku saat aplikasi dibuka kembali atau tombol Coba lagi ditekan. Sesi yang sedang terbuka tidak dipindahkan.</p>
    <form style="margin-top:24px">
      <div class="field"><label for="mobile-url">URL web aplikasi</label>
        <input id="mobile-url" type="url" maxlength="2048" placeholder="${defaultApp}" value="${esc(appAddress(config.url))}" autocomplete="off">
        <p class="hint">Masukkan domain HTTPS dengan atau tanpa /app. APK langsung membuka halaman masuk.</p>
        <a id="open-mobile" target="_blank" rel="noopener noreferrer">Buka halaman masuk ?</a></div>
      <div class="field inline"><input id="mobile-enabled" type="checkbox" ${config.enabled ? 'checked' : ''}>
        <label for="mobile-enabled">Gunakan alamat ini di aplikasi mobile</label></div>
      <p class="error-text" role="alert" hidden></p>
      <button class="btn btn-primary" type="submit">Simpan URL mobile</button>
      <p class="small muted" role="status" data-result></p>
    </form></section>`);
  root.append(card, h(`<section class="card"><h3>Pembaruan APK satu kali</h3>
    <p class="muted">Pasang APK yang mendukung pengaturan ini terlebih dahulu. Setelah itu, perubahan URL cukup dilakukan di sini. Jika dimatikan, aplikasi kembali memakai alamat bawaan APK. Bila koneksi konfigurasi terputus, aplikasi memakai alamat terakhir yang tersimpan.</p>
    <p class="small muted">Perubahan domain dapat meminta pengguna login kembali.</p></section>`));
  const input = card.querySelector('#mobile-url');
  const open = card.querySelector('#open-mobile');
  function updateLink() {
    const address = appAddress(input.value.trim());
    open.hidden = !address;
    if (address) open.href = address + '/#/login';
    else open.removeAttribute('href');
  }
  input.addEventListener('input', updateLink);
  updateLink();
  card.querySelector('form').onsubmit = async (e) => {
    e.preventDefault();
    const button = card.querySelector('button');
    const error = card.querySelector('.error-text');
    error.hidden = true; button.disabled = true;
    card.querySelector('[data-result]').textContent = '';
    try {
      const saved = await api('/mobile', { method: 'PUT', body: {
        enabled: card.querySelector('#mobile-enabled').checked,
        url: input.value,
      } });
      input.value = appAddress(saved.url);
      updateLink();
      card.querySelector('[data-result]').textContent = saved.enabled ? `Tersimpan di ${input.value}` : 'Alamat bawaan APK akan digunakan.';
      toast('Pengaturan mobile tersimpan');
    } catch (ex) { error.textContent = ex.message; error.hidden = false; }
    finally { button.disabled = false; }
  };
}
