from playwright.sync_api import sync_playwright
import sys,json,pathlib,urllib.request
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).parent
changes=[('PROGRAM STUDI SARJANA TERAPAN','PROGRAM DIPLOMA TIGA'),('Ketua Program Studi Sarjana Terapan','Ketua Program Studi Diploma Tiga'),('memperoleh Gelar Sarjana Terapan Komputer (S.Tr.Kom.)','menyelesaikan Program Diploma Tiga Teknik Informatika'),('memperoleh gelar Sarjana Terapan Komputer','menyelesaikan Program Diploma Tiga Teknik Informatika')]
changes.insert(0,('Ketua PROGRAM DIPLOMA TIGA','Ketua Program Studi Diploma Tiga'))
changes += [
 ('20 orang: 10 remaja dan 10 dewasa; tiap kelompok 5 perempuan dan 5 laki-laki','20 unit audio: 8 rekaman manusia dan 12 audio sintetis berbasis TTS. Label usia dan jenis kelamin audio sintetis merupakan atribut skenario, bukan demografi peserta manusia.'),
 ('35, 50, 60, dan 65 dB pada 12 peserta; 8 peserta di ruangan biasa','Arsip uji20-aai-20261202: D35/D50/D60 merupakan kondisi simulasi derau pada audio TTS; kebisingan ruangan pada 8 rekaman manusia tidak diukur langsung.'),
 ('Data penelitian terdiri atas audio 20 peserta, transkrip STT, hasil koreksi tiap metode, naskah acuan, dan kejernihan suara sebelum dan sesudah praproses dalam dB. Setiap peserta diberi kode (peserta 1 sampai 20) dan hanya membacakan satu dialog, tanpa identitas pasien nyata. Praproses memakai filter 80 Hz, pengurangan derau, dan penyama volume.','Berdasarkan manifest uji20-aai-20261202, dataset terdiri atas 20 unit audio, yaitu 8 rekaman manusia dan 12 audio sintetis berbasis text-to-speech (TTS), beserta transkrip STT, keluaran koreksi, dan acuan. Audio TTS tidak dihitung sebagai peserta manusia. Dialog memakai skenario fiktif. Praproses meliputi filter, pengurangan derau, dan normalisasi volume. SNR dihitung dari sinyal audio dan dibedakan dari tingkat tekanan bunyi ruangan.'),
 ('Peserta 7–10, 12–15, dan 17–20 direkam pada empat tingkat derau (35, 50, 60, dan 65 dB). Tiap tingkat diuji dua cara, yaitu jarak 50 cm dengan suara normal dan jarak 100 cm dengan suara pelan, lalu hasilnya dirata-rata. Delapan peserta lain direkam di ruangan biasa tanpa pengukuran derau.','Pada manifest uji20-aai-20261202, audio sintetis memiliki kondisi D35, D50, atau D60 yang dibentuk melalui simulasi akustik dan penambahan derau digital. Label tersebut merupakan parameter simulasi, bukan bukti pengukuran dB SPL di ruangan. Delapan rekaman manusia tidak dilengkapi pengukuran langsung kebisingan lingkungan. Paket lama dengan kondisi D65 dan variasi jarak harus dilaporkan terpisah dari manifest ini.'),
 ('Tabel 4.1 memuat parameter pengujian 20 peserta.','Tabel 4.1 memuat parameter 20 unit audio. Catatan audit: hasil numerik lama pada tabel dan gambar bab ini belum diselaraskan dengan manifest uji20-aai-20261202 dan tidak boleh diperlakukan sebagai hasil final dataset campuran. Arsip lokal menghasilkan WER ternormalisasi 7,7459% menjadi 6,0418%; hasil 18,1% menjadi 13,8% pada versi lama dan 9,5% menjadi 7,7% pada PDF 2 Desember memakai sumber/protokol berbeda. Angka tersebut tidak digabungkan. Acuan N01–N06 masih berstatus DRAF sehingga validitas hasil tetap memerlukan pemeriksaan audio.'),
 ('Bab ini memuat parameter, karakteristik data, dan hasil pengujian 20 peserta berdasarkan Bab 3.','Bab ini memuat parameter, karakteristik data, dan hasil pengujian audio berdasarkan Bab 3. Dataset campuran terdiri atas 20 unit audio, bukan 20 peserta manusia. Hasil lama yang belum direkonsiliasi ditandai sebagai belum final.'),
 ('Pengujian memakai 20 peserta dengan satu dialog per peserta; 12 peserta direkam pada tingkat derau 35, 50, 60, dan 65 dB.','Manifest lokal memuat 20 unit audio: 8 rekaman manusia dan 12 audio TTS dengan kondisi derau simulasi. Jumlah tersebut bukan jumlah peserta manusia. Angka hasil pada abstrak ini masih berasal dari protokol lama dan belum boleh dianggap sebagai hasil final manifest lokal.'),
 ('Testing used 20 participants with one fictional dialogue each; 12 participants were recorded at noise levels of 35, 50, 60, and 65 dB.','The local manifest contains 20 audio test units: 8 human recordings and 12 TTS-generated recordings with simulated noise. These are not 20 human participants. The numerical results retained in this abstract belong to an earlier protocol and must not be treated as final results for the local manifest.'),
 ('proposal proyek akhir','proyek akhir'),
]
if '--comments' in sys.argv:
 changes=[('20 peserta','20 unit audio'),('20 participants','20 audio test units'),('12 peserta direkam','12 audio TTS disimulasikan'),('Delapan peserta direkam di ruangan biasa tanpa pengukuran derau, sedangkan 12 peserta direkam dengan derau latar 35, 50, 60, dan 65 dB.','Delapan rekaman manusia berasal dari ruangan tanpa pengukuran langsung kebisingan. Dua belas audio TTS memakai simulasi derau; label tingkat bunyi bukan hasil pengukuran ruangan. Kondisi D35/D50/D60 pada manifest lokal dibedakan dari paket eksperimen lama yang juga memakai D65.'),('Lampiran A. Daftar Peserta Pengujian','Lampiran A. Daftar Unit Audio Pengujian')]
if '--cleanup' in sys.argv:
 changes=[
 ('bukan 20 unit audio manusia','bukan 20 peserta manusia'),
 ('Delapan peserta direkam di ruangan biasa tanpa pengukuran derau, sedangkan 12 audio TTS disimulasikan dengan derau latar 35, 50, 60, dan 65 dB.','Delapan rekaman manusia tidak memiliki pengukuran langsung kebisingan ruangan. Dua belas audio TTS pada manifest uji20-aai-20261202 memakai simulasi derau D35/D50/D60. Paket lama yang juga memakai D65 dilaporkan terpisah dan bukan bukti pengukuran ruangan.'),
 ('Tabel A.1 merangkum 20 unit audio pengujian menurut kelompok. Setiap peserta membacakan satu dialog yang dibuat untuk penelitian ini, bukan kutipan buku atau data pasien. Sebanyak 12 audio TTS disimulasikan pada derau 35, 50, 60, dan 65 dB, sedangkan 8 peserta lain direkam di ruangan biasa.','Dataset memuat 20 unit audio: 8 rekaman manusia dan 12 audio TTS dengan dialog fiktif. Atribut usia dan jenis kelamin audio TTS merupakan karakter skenario, bukan demografi manusia. Tabel A.1 masih merupakan pengelompokan versi lama dan perlu diselaraskan dengan kode manifest uji20-aai-20261202. Kondisi D35/D50/D60 merupakan simulasi; delapan rekaman manusia tidak memiliki pengukuran langsung kebisingan ruangan.'),
 ('Tabel A.1 Daftar peserta pengujian','Tabel A.1 Daftar unit audio pengujian'),
 ]
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,channel='chrome');page=b.new_page()
 page.goto('https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit?tab=t.0',wait_until='domcontentloaded',timeout=60000)
 page.locator('input[aria-label="Ukuran font"]').wait_for(state='visible',timeout=60000)
 page.wait_for_timeout(2000);page.keyboard.press('Control+h');page.wait_for_timeout(1000)
 print('START',page.locator('body').inner_text()[-1200:],flush=True)
 for old,new in changes:
  page.get_by_role('textbox',name='Cari',exact=True).fill(old)
  page.get_by_role('textbox',name='Ganti dengan',exact=True).fill(new)
  page.wait_for_timeout(1000)
  bt=page.get_by_role('button',name='Ganti semua',exact=True)
  print('REPLACE',old,'disabled=',bt.get_attribute('aria-disabled'),flush=True)
  if not bt.is_enabled() or bt.get_attribute('aria-disabled')=='true':continue
  if '0 dari 0' in page.locator('[role=dialog]').first.inner_text():
   print('NO MATCH',flush=True);continue
  bt.click(timeout=5000);page.wait_for_timeout(1200)
  print(page.locator('[role=dialog]').all_inner_texts(),flush=True)
 page.keyboard.press('Escape');page.keyboard.press('Escape');page.wait_for_timeout(5000)
 if '--comments' in sys.argv:
  comments=[
   'Catatan audit 15 Desember 2026 — UNIT ANALISIS: jumlah 20 dipertahankan sebagai unit audio, terdiri atas 8 rekaman manusia dan 12 audio TTS menurut manifest uji20-aai-20261202. TTS tidak dihitung sebagai manusia atau demografi peserta. Jumlah pemeran manusia unik belum dibuktikan oleh manifest. Pisahkan hasil kelompok manusia dan sintetis dalam pembahasan.',
   'Catatan audit 15 Desember 2026 — AKUSTIK: D35/D50/D60 pada manifest merupakan kondisi simulasi derau digital. SNR (dB) dan noise floor (dBFS) dari rekaman berbeda dari dB SPL/dB(A) ruangan. Jangan mengklaim pengukuran ruangan, alat ukur, kalibrasi, atau kondisi ruang nyata tanpa log pengukuran. Paket lama dengan D65/variasi jarak tidak otomatis menjadi protokol manifest ini.',
   'Catatan audit 15 Desember 2026 — BELUM FINAL: hasil lama 18,1% menjadi 13,8%, PDF 2 Desember 9,5% menjadi 7,7%, dan arsip lokal 7,7459% menjadi 6,0418% tidak boleh dicampur. Tabel/gambar/kesimpulan lama masih perlu diselaraskan dengan satu versi sumber. Enam acuan N01–N06 berstatus DRAF. Hasil lokal manusia saja: 12,4286% menjadi 11,7564%, tiga rekaman memburuk; sintetis: 4,6241% menjadi 2,2320%. Kecocokan hitungan bukan bukti validitas acuan atau keamanan klinis.',
   'Catatan audit 15 Desember 2026 — REFERENSI DAN BATAS KLAIM: audit menemukan metadata ePuskesmas perlu memakai penulis pertama N. A. Khatim (arXiv:2409.17054); entri Tran perlu dicocokkan dengan PubMed 37128439. Daftar pustaka dan sitasi masih perlu sinkronisasi menyeluruh di versi daring. RLS/enkripsi bukan bukti kepatuhan hukum menyeluruh. Evaluasi kelengkapan, kesesuaian isi, konsistensi faktual, dan waktu dokumentasi belum lengkap; LLM tidak menetapkan diagnosis dan dokter menelaah di luar aplikasi.'
  ]
  for comment in comments:
   page.keyboard.press('Control+Home');page.keyboard.press('Control+Alt+m');page.wait_for_timeout(1000)
   box=page.locator('.docos-input-textarea:visible')
   if not box.count():
    print('COMMENT_FIELDS',page.locator('textarea,[contenteditable=true]').evaluate_all('els=>els.map(e=>({tag:e.tagName,cls:e.className,placeholder:e.getAttribute("placeholder"),label:e.getAttribute("aria-label")}))'),flush=True)
    page.screenshot(path=str(R/'comment-fields.png'));raise RuntimeError('Comment input not found')
   box.last.fill(comment)
   box.last.press('Control+Enter')
   page.wait_for_timeout(2000)
   print('COMMENT_RESULT',comment[:70],comment in page.locator('body').inner_text(),page.locator('.docos-input-textarea:visible').count(),flush=True)
   print('COMMENT_BUTTONS',page.get_by_role('button').evaluate_all('els=>els.filter(e=>/komentar|kirim|comment/i.test(e.innerText+e.getAttribute("aria-label"))).map(e=>({text:e.innerText,label:e.getAttribute("aria-label"),disabled:e.getAttribute("aria-disabled")}))'),flush=True)
   page.keyboard.press('Escape')
  page.wait_for_timeout(5000)
 page.screenshot(path=str(R/'edit-result.png'))
 b.close()
 txt=urllib.request.urlopen('https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/export?format=txt',timeout=60).read().decode('utf-8-sig')
 (R/'live-after.txt').write_text(txt,encoding='utf-8')
 print('VERIFICATION',[(old[:70],old in txt,new in txt) for old,new in changes],flush=True)
