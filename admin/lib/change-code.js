// Hanya dijalankan pengelola melalui docker exec.
import { issueChangeCode } from './auth.js';

const code = issueChangeCode();
if (code) {
  console.log('Kode pribadi untuk mengganti sandi bawaan, berlaku 10 menit.');
  console.log(code);
} else {
  console.log('Kata sandi pribadi sudah aktif. Tidak perlu kode tambahan.');
}
