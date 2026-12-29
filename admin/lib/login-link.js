// Hanya dijalankan pengelola melalui docker exec.
import { issueLoginLink } from './auth.js';

const link = issueLoginLink();
if (link) {
  console.log('Buka tautan pribadi ini dalam 10 menit. Tautan berlaku untuk satu login.');
  console.log(link);
} else {
  console.log('Masuk dengan kata sandi yang sudah diatur di https://nawala.hcm-lab.id/admin/');
}
