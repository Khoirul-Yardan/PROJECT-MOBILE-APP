import { api, esc, h, pageHead, toast } from '../lib.js';

export default async function mobile(root) {
  root.append(pageHead('Sistem', 'URL aplikasi mobile', 'Ganti alamat web yang dibuka APK saat domain berubah.'));
  const config = await api('/mobile');
  const card = h(`<section class="card"><h3>Alamat tujuan</h3>
    <p class="muted">Berlaku saat aplikasi dibuka kembali atau tombol Coba lagi ditekan. Sesi yang sedang terbuka tidak dipindahkan.</p>
    <form style="margin-top:24px">
      <div class="field"><label for="mobile-url">URL web aplikasi</label>
        <input id="mobile-url" type="url" maxlength="2048" placeholder="https://nawala.hcm-lab.id" value="${esc(config.url)}" autocomplete="off">
        <p class="hint">Masukkan https://nawala.hcm-lab.id tanpa /app/. Aplikasi membuka halaman masuk secara otomatis.</p></div>
      <div class="field inline"><input id="mobile-enabled" type="checkbox" ${config.enabled ? 'checked' : ''}>
        <label for="mobile-enabled">Gunakan alamat ini di aplikasi mobile</label></div>
      <p class="error-text" role="alert" hidden></p>
      <button class="btn btn-primary" type="submit">Simpan URL mobile</button>
      <p class="small muted" role="status" data-result></p>
    </form></section>`);
  root.append(card, h(`<section class="card"><h3>Pembaruan APK satu kali</h3>
    <p class="muted">Pasang APK yang mendukung pengaturan ini terlebih dahulu. Setelah itu, perubahan URL cukup dilakukan di sini. Jika dimatikan, aplikasi kembali memakai alamat bawaan APK. Bila koneksi konfigurasi terputus, aplikasi memakai alamat terakhir yang tersimpan.</p>
    <p class="small muted">Perubahan domain dapat meminta pengguna login kembali.</p></section>`));
  card.querySelector('form').onsubmit = async (e) => {
    e.preventDefault();
    const button = card.querySelector('button');
    const error = card.querySelector('.error-text');
    error.hidden = true; button.disabled = true;
    card.querySelector('[data-result]').textContent = '';
    try {
      const saved = await api('/mobile', { method: 'PUT', body: {
        enabled: card.querySelector('#mobile-enabled').checked,
        url: card.querySelector('#mobile-url').value,
      } });
      card.querySelector('#mobile-url').value = saved.url;
      card.querySelector('[data-result]').textContent = saved.enabled ? `Tersimpan: ${saved.url}` : 'Alamat bawaan APK akan digunakan.';
      toast('Pengaturan mobile tersimpan');
    } catch (ex) { error.textContent = ex.message; error.hidden = false; }
    finally { button.disabled = false; }
  };
}
