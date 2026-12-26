import { mascot } from '../mascot.js';
import { h, logoSvg } from '../ui.js';
import { navigate } from '../router.js';
import { requestWorkspaceMode } from '../workspace-mode.js';
import { signOut } from '../db.js';

export default function welcome(root) {
  const el = h(`<main class="nurse-auth"><section class="card">
    ${logoSvg(52)}<span class="nurse-mascot" aria-hidden="true">${mascot()}</span>
    <h1>Selamat datang, Perawat</h1>
    <p>Admin meninjau akses sebelum Anda dapat mendokumentasikan percakapan pasien. Ingin panduan saat akses aktif?</p>
    <button class="btn btn-primary" data-exp="baru">Ya, tampilkan panduan</button>
    <button class="btn btn-outline" data-exp="terbiasa">Lewati panduan</button>
    <p role="status"></p><button class="btn-text" id="exit">Keluar</button>
  </section></main>`);
  root.append(el);
  el.querySelector('#exit').onclick = () => signOut();
  const buttons = el.querySelectorAll('[data-exp]');
  for (const b of buttons) b.onclick = async () => {
    buttons.forEach(item => item.disabled = true);
    try {
      await requestWorkspaceMode('medis', '', b.dataset.exp);
      navigate('/home');
    } catch {
      el.querySelector('[role=status]').textContent = 'Belum dapat menyimpan. Cek koneksi atau hubungi admin.';
      buttons.forEach(item => item.disabled = false);
    }
  };
}
