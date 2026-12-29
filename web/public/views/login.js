import { mascot } from '../mascot.js';
import { h, logoSvg } from '../ui.js';
import { isGmail, recoveryClient, signInWithEmail, signUpWithEmail } from '../db.js';
import { navigate } from '../router.js';

export default function login(root) {
  const el = h(`<main class="nurse-auth">
    <section class="card nurse-intro" aria-labelledby="welcome-title">
      <div class="row">${logoSvg(46)}<strong>NAWALA</strong></div>
      <span class="nurse-greeting" aria-hidden="true">${mascot()}</span>
      <h1 id="welcome-title" tabindex="-1">Selamat datang di NAWALA</h1>
      <p>NAWALA membantu perawat mencatat percakapan dengan pasien.</p>
      <ol>
        <li>Rekam percakapan di aplikasi Android dengan izin pasien.</li>
        <li>AI menyusun draf catatan dari percakapan.</li>
        <li>Cocokkan draf dengan transkrip asli dan perbaiki sebelum dibagikan kepada dokter.</li>
      </ol>
      <button class="btn btn-primary" id="ob-login">Masuk</button>
      <button class="btn btn-outline" id="ob-register">Buat akun perawat</button>
    </section>
    <form class="card" id="auth-form" novalidate hidden>
      <div class="row">${logoSvg(46)}<strong>NAWALA</strong></div>
      <span class="nurse-mascot" aria-hidden="true">${mascot()}</span>
      <h1 id="title" tabindex="-1"></h1><p class="muted" id="intro"></p>
      <div class="field"><label for="email">Alamat Gmail</label>
        <input id="email" type="email" autocomplete="email" placeholder="nama@gmail.com" required></div>
      <div class="field" hidden><label for="otp">Kode verifikasi dari Gmail</label>
        <input id="otp" inputmode="numeric" autocomplete="one-time-code" maxlength="10"></div>
      <div class="field"><label for="password">Kata sandi</label>
        <div style="position:relative"><input style="padding-right:74px;width:100%" id="password" type="password" autocomplete="current-password">
        <button type="button" id="pw-toggle" class="btn-text" style="position:absolute;right:8px;top:50%;transform:translateY(-50%)">Lihat</button></div></div>
      <p role="status" id="error"></p>
      <button id="submit" class="btn btn-primary"></button>
      <button type="button" class="btn-text" id="forgot">Lupa kata sandi?</button>
      <button type="button" class="btn btn-outline" id="alternate"></button>
      <button type="button" class="btn-text" id="back-intro">Tentang NAWALA</button>
    </form></main>`);
  root.append(el);
  const $ = id => el.querySelector('#' + id);
  const email = $('email'), pw = $('password'), otp = $('otp');
  let mode, busy = false, client;
  const states = {
    login: ['Masuk', 'Dokumentasi percakapan perawat dan pasien.', 'Masuk'],
    register: ['Akun perawat', 'Gunakan Gmail dan kata sandi minimal 8 karakter. Admin akan meninjau akses perawat.', 'Buat akun'],
    recover: ['Pulihkan akun', 'Masukkan Gmail yang terdaftar untuk menerima kode verifikasi.', 'Kirim kode'],
    verify: ['Periksa Gmail', 'Jika akun terdaftar, masukkan kode dari email pemulihan. Periksa juga folder spam.', 'Verifikasi kode'],
    reset: ['Kata sandi baru', 'Gunakan minimal 8 karakter.', 'Simpan kata sandi'],
  };
  function show(next, notice = '') {
    mode = next;
    $('back-intro').hidden = !['login','register'].includes(mode);
    const [title, intro, submit] = states[mode];
    $('title').textContent = title;
    $('intro').textContent = intro;
    $('submit').textContent = submit;
    $('error').textContent = notice;
    $('alternate').textContent = mode === 'login' ? 'Buat akun perawat' : 'Kembali ke masuk';
    $('forgot').hidden = !['login','verify'].includes(mode);
    $('forgot').textContent = mode === 'verify' ? 'Kirim ulang kode' : 'Lupa kata sandi?';
    email.readOnly = ['reset','verify'].includes(mode);
    otp.parentElement.hidden = mode !== 'verify';
    pw.closest('.field').hidden = ['recover','verify'].includes(mode);
    pw.autocomplete = mode === 'login' ? 'current-password' : 'new-password';
    pw.type = 'password';
    $('pw-toggle').textContent = 'Lihat';
    pw.value = otp.value = '';
  }
  function discard() {
    if (client) client.auth.signOut({scope:'local'}).catch(() => {});
    client = null;
  }
  $('alternate').onclick = () => {
    discard();
    show(mode === 'login' ? 'register' : 'login');
  };
  $('forgot').onclick = () => {
    const resend = mode === 'verify';
    show('recover');
    if (resend) $('auth-form').requestSubmit();
  };
  $('pw-toggle').onclick = () => {
    pw.type = pw.type === 'password' ? 'text' : 'password';
    $('pw-toggle').textContent = pw.type === 'text' ? 'Sembunyi' : 'Lihat';
  };
  $('auth-form').onsubmit = async event => {
    event.preventDefault();
    if (busy || $('auth-form').hidden) return;
    const address = email.value.trim().toLowerCase();
    const fail = text => { $('error').textContent = text; };
    if (!isGmail(address) || !email.validity.valid) return fail('Gunakan alamat @gmail.com.');
    if (['register','reset'].includes(mode) && pw.value.length < 8) return fail('Gunakan minimal 8 karakter.');
    if (mode === 'login' && !pw.value) return fail('Masukkan kata sandi.');
    if (mode === 'verify' && !/^\d{6,10}$/.test(otp.value.trim())) return fail('Periksa angka kode verifikasi.');
    busy = true;
    el.querySelectorAll('button,input').forEach(b => b.disabled = true);
    fail('Memproses…');
    try {
      if (mode === 'recover') {
        client ??= recoveryClient();
        const {error} = await client.auth.resetPasswordForEmail(address);
        if (error && error.status !== 404) throw error;
        show('verify');
      } else if (mode === 'verify') {
        const {data,error} = await client.auth.verifyOtp({email:address, token:otp.value.trim(), type:'recovery'});
        if (error || !data.session) throw error || new Error();
        show('reset');
      } else if (mode === 'reset') {
        const {error} = await client.auth.updateUser({password:pw.value});
        if (error) throw error;
        discard();
        show('login','Kata sandi diperbarui. Silakan masuk kembali.');
      } else {
        const {data,error} = mode === 'register'
          ? await signUpWithEmail(address,pw.value,{onboarded:false})
          : await signInWithEmail(address,pw.value);
        if (error) throw error;
        if (!data.session) return show('login','Cek Gmail untuk konfirmasi akun sebelum masuk.');
        navigate(data.user?.user_metadata?.onboarded === false ? '/welcome' : '/home');
      }
    } catch (err) {
      fail(err.status === 429 ? 'Tunggu sebentar sebelum mencoba lagi.'
        : mode === 'verify' ? 'Kode salah atau kedaluwarsa. Coba lagi atau kirim ulang.'
        : mode === 'login' ? 'Periksa Gmail, kata sandi, konfirmasi akun dan koneksi Anda.'
        : mode === 'reset' ? 'Gunakan kata sandi berbeda atau ulangi verifikasi.'
        : 'Permintaan gagal. Periksa koneksi dan coba kembali.');
    } finally {
      busy = false;
      el.querySelectorAll('button,input').forEach(b => b.disabled = false);
    }
  };
  const welcome = el.querySelector('.nurse-intro');
  function openForm(next) {
    show(next);
    welcome.hidden = true;
    $('auth-form').hidden = false;
    $('title').focus();
  }
  $('ob-login').onclick = () => openForm('login');
  $('ob-register').onclick = () => openForm('register');
  $('back-intro').onclick = () => {
    $('auth-form').reset();
    $('auth-form').hidden = true;
    welcome.hidden = false;
    $('welcome-title').focus();
  };
  if (location.pathname === '/app/') openForm('login');
  return { dispose: discard };
}
