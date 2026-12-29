// Konfigurasi publik hanya memuat alamat aplikasi, tidak pernah kredensial.
export function cleanMobileConfig(body) {
  if (typeof body?.enabled !== 'boolean' || typeof body?.url !== 'string') {
    throw new Error('Pengaturan URL mobile tidak valid');
  }
  const raw = body.url.trim();
  if (raw.length > 2048) throw new Error('URL terlalu panjang');
  if (!raw && !body.enabled) return { enabled: false, url: '' };
  let url;
  try { url = new URL(raw); } catch { throw new Error('Isi URL HTTPS yang lengkap'); }
  if (url.protocol !== 'https:' || !url.hostname.includes('.') || url.username || url.password || url.search || url.hash
      || url.port || !/^https:\/\/[^/?#:@]+(?:\/|\/app\/?)?$/i.test(raw) || !['/', '/app', '/app/'].includes(url.pathname) || /[\\\s]/.test(raw)) {
    throw new Error('Gunakan alamat HTTPS seperti https://nawala.hcm-lab.id/app tanpa port, parameter, atau kredensial.');
  }
  // APK menambahkan /app/#/login sendiri dan memakai origin untuk /relay/.
  return { enabled: body.enabled, url: url.origin };
}
