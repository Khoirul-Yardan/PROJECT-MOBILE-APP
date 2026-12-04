-- Baris transkrip ganda akibat tombol "Tukar peran" diketuk dua kali (K-036).
-- Aplikasi dan web sudah menyembunyikannya; skrip ini opsional, untuk
-- membersihkan database. Jalankan di Supabase SQL Editor, satu bagian demi satu.
--
-- Hanya menyasar pasangan yang benar-benar kembar: sesi, waktu, peran, dan teks
-- sama, TETAPI ditulis oleh dua penyimpanan berbeda (created_at berbeda).
-- Ucapan yang memang diulang tersimpan dalam satu penyimpanan, jadi tidak kena.

-- 1) PERIKSA dulu: jumlah baris berlebih per sesi (tidak mengubah apa pun).
with simpan as (
  select session_id, timestamp_offset_ms, speaker, text_segment, created_at, count(*) as jumlah,
         max(created_at) over (partition by session_id, timestamp_offset_ms, speaker, text_segment) as terbaru
  from public.bpjs_transcripts
  group by session_id, timestamp_offset_ms, speaker, text_segment, created_at
)
select session_id, sum(jumlah) as baris_berlebih
from simpan where created_at < terbaru
group by session_id;

-- 2) HAPUS (tidak bisa dibatalkan). Buang tanda komentar bila hasil nomor 1 sesuai.
-- with terbaru as (
--   select session_id, timestamp_offset_ms, speaker, text_segment, max(created_at) as t
--   from public.bpjs_transcripts
--   group by session_id, timestamp_offset_ms, speaker, text_segment
-- )
-- delete from public.bpjs_transcripts b
-- using terbaru x
-- where b.session_id = x.session_id and b.timestamp_offset_ms = x.timestamp_offset_ms
--   and b.speaker = x.speaker and b.text_segment = x.text_segment and b.created_at < x.t;
