# Aktivasi Gmail NAWALA

Perubahan lokal tidak mengubah proyek Supabase. Sebelum aktivasi, periksa akun lama selain Gmail dengan admin. Alamat tersebut tidak akan bisa masuk melalui web. Jangan membuat akun pengganti untuk memindahkan catatan pasien.

## Kode pemulihan

Di Supabase Auth, gunakan SMTP yang sudah diverifikasi untuk penerima di luar tim. Buka Email Templates lalu Reset Password. Gunakan subjek “Kode pemulihan NAWALA” dan isi berikut.

```html
<h2>Pulihkan akses NAWALA</h2>
<p>Masukkan kode berikut di halaman pemulihan NAWALA.</p>
<p><strong>{{ .Token }}</strong></p>
<p>Jangan berikan kode ini kepada siapa pun. Jika Anda tidak meminta pemulihan, abaikan pesan ini.</p>
```

Uji dengan Gmail milik penguji. Pastikan kode salah ditolak, kode benar membuka formulir kata sandi baru, dan sesudah menyimpan pengguna harus masuk lagi. Jangan mencatat kode atau kata sandi. Jika lupa alamat Gmail yang digunakan, hubungi admin melalui prosedur verifikasi identitas organisasi.

## Pembatasan pendaftaran di server

Validasi web dan panel admin tidak membatasi klien lain yang memanggil Auth secara langsung. Setelah persetujuan pengelola proyek, tinjau hook yang ada. Gabungkan aturan berikut jika sudah ada hook Before User Created, agar kebijakan lain tetap berlaku. Contoh untuk proyek tanpa hook tersebut menggunakan fungsi berikut di SQL Editor.

```sql
create or replace function public.nawala_gmail_only(event jsonb)
returns jsonb language plpgsql stable set search_path = '' as $$
begin
  if coalesce(event->'user'->>'email', '') !~* '^[a-z0-9]+([.][a-z0-9]+)*([+][a-z0-9._-]+)?@gmail[.]com$' then
    return jsonb_build_object('error', jsonb_build_object(
      'http_code', 403, 'message', 'Gunakan alamat @gmail.com.'
    ));
  end if;
  return '{}'::jsonb;
end;
$$;
revoke execute on function public.nawala_gmail_only(jsonb) from public, anon, authenticated;
grant execute on function public.nawala_gmail_only(jsonb) to supabase_auth_admin;
```

Hubungkan fungsi tersebut di Authentication → Hooks → Before User Created. Uji pendaftaran Gmail dan penolakan domain lain di lingkungan pengujian. Hook ini hanya memeriksa pembuatan pengguna. Ia tidak mencabut sesi lama atau mengubah RLS.

Rujukan Supabase tersedia di [templat email](https://supabase.com/docs/guides/auth/auth-email-templates), [SMTP](https://supabase.com/docs/guides/auth/auth-smtp) dan [Before User Created](https://supabase.com/docs/guides/auth/auth-hooks/before-user-created-hook).
