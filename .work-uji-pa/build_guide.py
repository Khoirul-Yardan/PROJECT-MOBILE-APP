from pathlib import Path
import sys, json, csv
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'docs/.work-speech/lib'))
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT = ROOT/'docs/PAKET-UJI-PA/Panduan-Eksperimen-STT-dan-LLM-PA.docx'
d=Document(); sec=d.sections[0]
sec.page_width=Cm(21); sec.page_height=Cm(29.7)
sec.top_margin=Cm(2); sec.bottom_margin=Cm(1.9)
sec.left_margin=Cm(2.2); sec.right_margin=Cm(2.2)
sec.header_distance=Cm(.85); sec.footer_distance=Cm(.85)
normal=d.styles['Normal']; normal.font.name='Calibri'; normal.font.size=Pt(11)
normal.paragraph_format.space_after=Pt(7); normal.paragraph_format.line_spacing=1.12
for name,size in [('Title',30),('Heading 1',21),('Heading 2',13)]:
    s=d.styles[name]; s.font.name='Calibri';s.font.size=Pt(size);s.font.color.rgb=RGBColor.from_string('153D58')
    s.paragraph_format.space_after=Pt(10)
h=sec.header.paragraphs[0];h.text='AI HUB  /  PANDUAN EKSPERIMEN PA';h.style='Caption'
h.runs[0].font.color.rgb=RGBColor.from_string('547080')
f=sec.footer.paragraphs[0];f.text='Rancangan untuk pilot dan tinjauan pembimbing  •  24 Oktober 2026     |     '
f.runs[0].font.size=Pt(8)
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');f._p.append(field)
d.core_properties.title='Panduan Eksperimen STT dan LLM untuk Dokumentasi Percakapan Perawat–Pasien'
d.core_properties.subject='Rancangan eksperimen, audit data smoke, skenario dan penilaian PA'
d.core_properties.author='AI Hub'

def p(t,style=None): return d.add_paragraph(t,style)
def head(t): d.add_heading(t,2)
def page(n,t):
    d.add_page_break();p(f'BAGIAN {n:02d}', 'Subtitle');d.add_heading(t,1)
def table(headers,rows,widths=None):
    t=d.add_table(rows=1, cols=len(headers));t.autofit=False
    if widths:
        for c,w in zip(t.columns,widths):c.width=Cm(w)
    for c,txt in zip(t.rows[0].cells,headers): c.text=txt
    for row in rows:
        cells=t.add_row().cells
        for c,txt in zip(cells,row):c.text=str(txt)
    for i,row in enumerate(t.rows):
        pr=row._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
        if i==0:pr.append(OxmlElement('w:tblHeader'))
        for j,c in enumerate(row.cells):
            if widths:c.width=Cm(widths[j])
            tcPr=c._tc.get_or_add_tcPr();shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'153D58' if i==0 else ('EFF4F7' if i%2 else 'FFFFFF'));tcPr.append(shade)
            for para in c.paragraphs:
                para.paragraph_format.space_after=Pt(5);para.paragraph_format.space_before=Pt(5);para.paragraph_format.line_spacing=1.02
                for r in para.runs:
                    r.font.size=Pt(10)
                    if i==0:r.bold=True;r.font.color.rgb=RGBColor(255,255,255)
    p('')
    return t
def note(t):
    x=p(t); x.paragraph_format.space_before=Pt(6)
    for r in x.runs:r.italic=True;r.font.color.rgb=RGBColor.from_string('46606D')

p('PANDUAN PENELITIAN', 'Subtitle')
d.add_heading('Apa yang diuji\ndan bagaimana\nmengujinya?',0)
p('Eksperimen STT dan LLM untuk dokumentasi percakapan perawat–pasien', 'Subtitle')
p('Pendamping Bab 3, Bab 4, dan paket pengambilan data Proyek Akhir AI Hub.')
table(['Keputusan utama','Pelaksanaan yang disarankan'],[
('Objek utama','Dialog simulasi manusia: satu pemeran perawat dan satu pemeran pasien.'),
('Pembanding','Catatan manual dari STT versus draf LLM yang diperiksa dan disunting, dari masukan STT yang sama.'),
('Data inti','6 rekaman pilot terpisah; 36 rekaman utama; 72 tugas dokumentasi.'),
('Posisi uji kalimat','Penilaian per tuturan dari dialog utama; klip terisolasi sebagai tambahan terkontrol.'),
('Status dua berkas contoh','Smoke test sintetis. Berguna untuk memeriksa alur, belum layak sebagai hasil utama PA.')],[4.1,12.5])
head('Cara membaca')
p('Mulai dari Bagian 1–3 untuk memahami keputusan. Bagian 4–8 menjelaskan desain, skenario, dan metrik. Bagian 9–12 dipakai saat pelaksanaan dan pelaporan. Bagian 13 memuat dasar sumber.')
note('Versi 1.0 • 24 Oktober 2026. Dokumen ini adalah rancangan operasional, bukan laporan bahwa eksperimen utama sudah dilakukan. Semua contoh percakapan fiktif. Jumlah sampel dan rubrik perlu ditinjau pembimbing serta tenaga keperawatan sebelum dibekukan.')

page(1,'Fokus PA: kualitas dokumentasi')
p('Pertanyaan utama yang paling sesuai dengan naskah PA adalah: “Dengan transkrip masukan yang sama, apakah bantuan LLM membantu penyusunan catatan yang lengkap, sesuai sumber, dan lebih cepat diselesaikan?” Pengujian STT menjelaskan mutu masukan bagi proses tersebut. [1, 4]')
table(['Lapisan','Pertanyaan','Ukuran utama'],[
('STT','Apakah ucapan menjadi kata yang benar?','WER dan kesalahan negasi, angka, satuan, ketidakpastian.'),
('Atribusi peran','Apakah kata dikaitkan kepada perawat/pasien yang benar?','Ketepatan peran pada kata cocok; cakupan kata yang dapat dinilai.'),
('Draf LLM','Apakah fakta tersusun tanpa tambahan atau perubahan makna?','Kelengkapan, skor kesesuaian, konsistensi faktual.'),
('Kerja dokumentasi','Bagaimana kualitas dan waktu catatan akhir dengan/tanpa LLM?','Catatan final, waktu kerja manusia, waktu mesin, koreksi.'),
('Fungsional','Apakah alur tetap dapat dipakai saat gagal dan saat diekspor?','Kasus lulus/diuji, data terselamatkan, waktu pemulihan.')],[2.5,6.4,7.7])
head('Mengapa tidak hanya menguji banyak kalimat?')
p('Kalimat terisolasi dapat menunjukkan kesalahan kata. Namun, tugas PA juga memerlukan konteks: siapa yang bertanya, siapa yang menjawab, angka mana yang dikoreksi, dan informasi mana yang belum diketahui. Semua itu lebih tepat diuji pada dialog utuh.')
head('Batas kesimpulan')
p('Penelitian ini menilai dokumentasi sebagai bahan tinjauan dokter. LLM tidak menetapkan diagnosis atau saran obat. Dokter tidak menjadi pembicara yang direkam dan verifikasi diagnosis tetap di luar aplikasi. Hasil simulasi tidak langsung membuktikan manfaat klinis pada pasien nyata.')
note('Nama fitur “Bot BPJS” tidak mengubah objek evaluasi menjadi akurasi diagnosis, kode penyakit, atau kelayakan klaim BPJS.')

page(2,'Apa arti CSV dan JSON Anda?')
p('Dua berkas memiliki archive_id yang sama: 1792634835681594_217c472a. CSV berisi urutan tahap dan durasi; JSON menyimpan metadata, respons STT, prompt, serta keluaran setiap tahap. Keduanya merupakan satu sesi, bukan dua sampel. [2]')
table(['Bukti pada arsip','Arti untuk penelitian'],[
('recording_code = SMOKE-SYNTH-20261022-01; study_phase = pilot','Secara eksplisit sesi latihan/uji teknis.'),
('speaker_codes = SYNTH-ZIRA-DAVID; audio source = import','Suara sintetis yang diimpor, bukan rekaman dialog manusia.'),
('Catatan menyatakan synthetic integration smoke only; not PA data','Jangan gabungkan sesi ini ke eksperimen utama.'),
('C0 dan distance_cm_reported = 50, tetapi catatan menyebut distance not applicable','Angka jarak merupakan metadata isian; bukan bukti pengukuran mikrofon pada manusia.'),
('Durasi layanan 18 detik; speech_model_used = universal-2','Durasi menurut penyedia dan model aktual sesi ini; bukan asumsi universal-3-5-pro.'),
('baseline_final: completed, tetapi lima kolom kosong','Selesai secara status teknis tidak sama dengan catatan yang selesai disusun.'),
('reviewer_id = SMOKE-AUTOMATION pada kedua tugas','Timer tidak mewakili pekerjaan seorang perawat.'),
('Tidak ada event referensi manual/penilaian fakta pada JSON','WER dan kualitas isi belum dapat dihitung secara sah dari dua berkas ini saja.')],[7.2,9.4])
p('Hash masukan STT sama pada baseline dan proses LLM: ini mendukung keterlacakan masukan bersama. Namun, kesamaan hash saja tidak membuktikan peserta, penugasan, dan pekerjaan dokumentasinya sudah sah.')
note('Catatan HANDOFF 22 Oktober juga menyebut sesi dilanjutkan setelah koreksi APK, sedangkan metadata sesi tetap versi awal. Arsip ini cocok untuk riwayat debugging, bukan satu konfigurasi eksperimen yang dibekukan. [4]')

page(3,'Angka yang boleh dan belum boleh dipakai')
table(['Tahap tercatat','Hasil','Interpretasi yang sah'],[
('STT A1','26,150 detik; sukses','Durasi tahap STT sesi sintetis ini.'),
('LLM percobaan 1','0,495 detik; gagal','OpenRouter / openrouter/auto; catat kegagalan.'),
('LLM percobaan 2','0,340 detik; gagal','Gemini / gemini-flash-latest; catat kegagalan.'),
('LLM percobaan 3','60,710 detik; sukses','Draf tersedia; belum merupakan skor kualitas.'),
('Baseline final','22,286 detik; otomatis; isi kosong','Bukan waktu menyusun catatan manual oleh perawat.'),
('Proposed final','62,019 detik; otomatis','Bukan waktu koreksi oleh perawat. Isinya sama dengan draf awal.')],[4.1,5,7.5])
p('Ketiga percobaan LLM memakai hash prompt dan input yang sama, tetapi penyedia/model berganti. Keberhasilan 1 dari 3 percobaan di sini hanya deskripsi debugging satu sesi; bukan estimasi reliabilitas model atau aplikasi.')
head('Mengapa ringkasan terlihat bagus belum membuktikan akurasi?')
p('STT mentah memuat bentuk seperti “KALUHAN”, “SIJAK”, “DUAHARI”, dan “MINAMOBA”. Draf LLM menuliskannya sebagai bahasa yang lebih wajar. Tanpa mendengar audio asli dan membuat referensi independen, belum dapat dipastikan apakah perubahan itu perbaikan benar atau tebakan. Kerapian bahasa harus dipisahkan dari kebenaran fakta.')
head('Kalimat yang dapat dipakai pada laporan pilot')
p('“Uji integrasi menggunakan audio sintetis berhasil menghasilkan keluaran STT dan, setelah dua kegagalan permintaan LLM, menghasilkan draf dokumentasi. Arsip ini digunakan untuk memeriksa pencatatan tahapan dan keluaran. Arsip tidak digunakan untuk menilai WER, kualitas dokumentasi utama, atau waktu kerja perawat.”')
note('Jangan menghitung penghematan waktu dari 22,286 versus 62,019 detik. Jangan menyatakan kualitas 100% hanya karena JSON terbentuk atau statusnya completed. Jangan menghitung waktu total dengan menggabungkan jeda debugging yang panjang sebagai alur eksperimen normal.')

page(4,'Desain eksperimen yang dipakai')
table(['Komponen','Rencana inti sesuai naskah PA'],[
('Pilot manusia','2 skenario latihan berbeda × 3 kondisi = 6 rekaman; tidak masuk analisis utama.'),
('Rekaman utama','12 skenario × C0/C1/C2 = 36 rekaman; tiga pasangan pemeran, masing-masing empat skenario.'),
('Penyusun catatan','6 orang; status perawat/mahasiswa keperawatan dicatat secara jujur.'),
('Tugas dokumentasi','36 baseline + 36 proposed = 72 tugas; setiap penyusun mengerjakan 6 + 6 tugas.'),
('Penilai mutu','2 penilai independen, idealnya bukan penyusun catatan yang dinilai; simpan skor awal dan konsensus.'),
('Format akhir','ringkasan; keluhan_utama; durasi_gejala; riwayat_kesehatan; hasil_anamnesis.')],[4.2,12.4])
head('Alur satu rekaman')
p('Audio manusia → STT mentah T0 → bekukan teks, label awal, dan hash masukan. Dari T0 yang sama, siapkan dua tugas berikut.')
table(['Baseline: tanpa bantuan LLM','Proposed: dengan bantuan LLM'],[
('Penyusun A membaca T0 lalu mengisi lima kolom secara manual. Simpan catatan final B1 dan waktu kerja.','LLM menerima T0 lalu menghasilkan draf D0. Penyusun B memeriksa dan menyunting menjadi D1. Simpan D0, D1, dan waktu kerja.'),
('Tidak melihat draf LLM atau fakta acuan untuk penilaian.','Tetap dapat melihat transkrip asli. Fakta acuan penilaian juga tidak diberikan sebagai jawaban.')],[8.3,8.3])
p('Satu orang tidak mengerjakan rekaman identik pada kedua kondisi. Gunakan penugasan.csv, isi urutan acak dan seimbang sebelum uji, serta beri jeda istirahat. Akses mendengar ulang audio harus sama pada kedua kondisi. Relabel LLM disimpan sebagai T1 untuk analisis tambahan; jangan memasukkannya diam-diam ke baseline.')
note('36 rekaman bukan 36 pasien. 72 tugas bukan 72 sampel independen. Jumlah ini merupakan rancangan praktis studi kecil, bukan hasil perhitungan daya statistik. [1, 3]')

page(5,'Skenario dan kondisi rekaman')
p('Skenario adalah isi/fenomena dialog. Kondisi adalah keadaan perekamannya. S01-C1 berarti skenario S01 direkam pada kondisi C1; bukan jenis diagnosis atau kelompok LLM. [3]')
table(['Kode','Fokus dialog','Kesalahan yang dicari'],[
('S01','Keluhan terbuka dan negasi','“Tidak muntah” berubah menjadi muntah.'),
('S02','Koreksi angka dan lokasi nyeri','Angka tujuh tetap dipakai setelah dikoreksi empat.'),
('S03','Pasien bertanya, perawat menjawab','Peran ditentukan hanya karena kalimat tanya.'),
('S04','Tidak tahu berbeda dengan tidak','Alergi tidak diketahui berubah menjadi tidak ada.'),
('S05','Pengulangan dan kata pengisi','Pengulangan dihitung sebagai fakta berbeda.'),
('S06','Istilah awam dan klarifikasi','Keluhan awam ditafsirkan sebagai diagnosis.'),
('S07','Perawat mengulang, pasien membetulkan','Pengulangan perawat mengalahkan koreksi pasien.'),
('S08','Obat yang namanya tidak diketahui','Nama obat diisi tanpa pernah diucapkan.'),
('S09','Kronologi dan negasi waktu','Waktu dulu dan sekarang tertukar.'),
('S10','Jawaban pendek dan interupsi','Jawaban hilang atau salah dikaitkan.'),
('S11','Teach-back penyampaian pesan','Ucapan ulang atau maksud pesan berubah.'),
('S12','Diam bukan jawaban tidak','Jeda dianggap sebagai penyangkalan.')],[1.4,6.5,8.7])
table(['Kondisi','Pelaksanaan','Batas interpretasi'],[
('C0','Tenang, sekitar 50 cm, suara biasa.','Acuan tiap skenario.'),
('C1','Jarak sama, kipas/AC dicatat.','Bukan SNR tertentu tanpa pengukuran.'),
('C2','Sekitar 100 cm, suara pasien lebih pelan.','Gabungan jarak dan volume; tidak mengisolasi salah satunya.')],[1.8,7,7.8])
note('Gunakan logat alami dan naskah yang telah ditinjau. Catat durasi sebenarnya; jangan menambah fakta atau memaksakan suara demi mengejar durasi. Urutan kondisi diseimbangkan antarrekaman.')

page(6,'Posisi uji STT per kalimat')
head('Wajib untuk analisis inti: tuturan dalam dialog')
p('Proses 36 audio dialog utuh. Setelah itu, dua penyusun referensi membagi audio menjadi tuturan acuan: rentang ucapan satu pembicara, dengan waktu mulai–selesai. Satu tuturan dapat berupa “Tidak”, satu kalimat, atau beberapa klausa. Gunakan ID seperti S01-C0-U04. Jangan membagi hanya berdasarkan tanda titik hasil STT.')
p('Cara ini tetap menguji konteks asli aplikasi. Kesalahan per tuturan dapat ditelusuri ke WER dialog, label peran, dan fakta yang masuk ke draf. Aturan alignment dan penempatan sisipan harus ditetapkan agar tidak ada kata yang dihitung dua kali atau dibuang.')
head('Tambahan terarah: klip satu penutur')
p('Jika ingin menjawab pertanyaan “Apakah tempo/volume tertentu membuat STT lebih sulit?”, gunakan klip berpasangan dengan teks dan penutur sama. Rekomendasi awal yang ringan adalah 48 klip: K04–K07 × 4 penutur × 3 kondisi B0/TL/TC. Angka ini usulan subset praktis dari paket yang ada, bukan kewajiban baru atau ukuran sampel tervalidasi.')
table(['Blok','Cara pakai','Prioritas'],[
('B0 / TL / TC','Normal / lambat / cepat; ukur WPM aktual. Target pilot 0,75× dan 1,25× tempo pribadi.','Tambahan pertama jika fokusnya tempo.'),
('VL / PE','Suara pelan / penekanan kata; jarak dan teks sama.','Opsional, pilih sebelum pengujian.'),
('BI / JI','Indonesia percakapan / campur Jawa–Indonesia; tinjau dengan penutur bilingual.','JI memerlukan penyesuaian batas bahasa pada naskah PA.'),
('N15 / N10','Turunan audio dengan SNR terukur 15/10 dB.','Opsional; bukan C1 kipas dan bukan dBA ruangan.')],[2.5,9.1,5])
p('Paket penuh memiliki 144 rekaman manusia dan 32 turunan noise opsional. Tidak perlu menjalankan seluruhnya untuk menjawab pertanyaan inti PA. Untuk satu penutur, pisahkan konfigurasi tanpa diarization dari konfigurasi dialog dua pembicara; jangan menggabungkan skornya.')
note('WPM = 60 × jumlah kata referensi / durasi tuturan dalam detik. Durasi <3, 3–15, dan >15 detik adalah kategori operasional lokal, bukan ambang universal mutu STT. [4]')

page(7,'Mengukur kata dan peran pembicara')
head('1. Buat acuan dari audio yang benar-benar dikirim')
p('Dua penyusun mendengarkan audio secara independen sebelum melihat STT, membuat transkrip verbatim dan label peran, lalu menyelesaikan perbedaan. Naskah simulasi hanya bahan pemeran; jika ucapan berubah, referensi mengikuti audio. Simpan versi verbatim, versi normalisasi, dan jejak perubahan.')
head('2. Hitung WER pada STT mentah')
p('WER = (S + D + I) / N × 100%. S = kata diganti, D = kata hilang, I = kata tambahan, N = kata referensi. WER gabungan = jumlah seluruh S+D+I dibagi jumlah seluruh N. Jangan merata-ratakan persentase klip dengan panjang berbeda sebagai WER gabungan. [5]')
p('Contoh hitungan buatan: referensi “saya tidak demam” dan STT “saya demam” menghasilkan D=1, N=3, WER=33,33%. Satu kata yang hilang membalik makna; karena itu negasi juga diaudit sebagai fakta. Contoh ini bukan skor berkas Anda.')
table(['Aturan normalisasi','Ketentuan sebelum uji'],[
('Huruf, tanda baca, label','Huruf kecil; abaikan tanda baca, timestamp, label peran untuk WER leksikal.'),
('Angka dan satuan','Gunakan kamus tetap untuk bentuk setara, misalnya 4 ↔ empat. Jaga desimal dan satuan.'),
('Negasi dan koreksi','Pertahankan tidak, belum, koreksi angka, dan pengulangan bermakna.'),
('Kata pengisi / tak terdengar','Bekukan daftar filler; bagian tak terdengar/overlap yang dikecualikan dilaporkan beserta jumlah dan alasannya.')],[4.4,12.2])
head('3. Ikuti definisi atribusi pada naskah PA')
p('KA = kata cocok dengan peran benar / seluruh kata cocok yang dapat diberi label acuan × 100%. Kata cocok ditentukan lewat alignment STT–referensi. Laporkan penyebut dan cakupannya terhadap N; kata salah/hilang tetap masuk WER. Jika penyebut nol, KA = N/A. Nilai label awal, sesudah relabel, dan sesudah koreksi secara terpisah. [1]')
p('Jika menambahkan ketepatan per tuturan, beri nama dan penyebut tersendiri. Jangan menamakannya KA utama, WDER, atau DER. Diarization memberi kelompok pembicara; pemetaan menjadi perawat/pasien memerlukan konteks sesi. [6]')
note('WER bukan ukuran ringkasan LLM. STT berhasil tetapi kosong terhadap referensi berisi kata dapat dihitung sebagai seluruh kata hilang; gagal API tanpa hipotesis diberi N/A dan dilaporkan sebagai kegagalan, bukan WER=0.')

page(8,'Menilai kualitas dokumentasi')
p('Nilai tiga keluaran terpisah: B1 (catatan akhir tanpa LLM), D0 (draf awal LLM), dan D1 (catatan akhir setelah koreksi). Fakta acuan diambil dari audio yang telah diverifikasi. Penilaian berbasis fakta dan penghilangan/tambahan informasi mempunyai dasar pada penelitian evaluasi catatan otomatis; rubrik berikut adalah operasionalisasi lokal PA. [1, 7]')
table(['Ukuran','Cara menilai'],[
('Kelengkapan','Fakta acuan yang tercakup benar / semua fakta relevan acuan × 100%. Hitung setiap fakta sekali, bukan jumlah kolom yang terisi.'),
('Konsistensi faktual','Klaim faktual unik yang didukung / seluruh klaim faktual unik keluaran × 100%. Pecah klaim majemuk; gabungkan duplikasi identik lintas kolom.'),
('Kesalahan klaim','Pisahkan jumlah klaim bertentangan dari klaim tidak didukung. Pernyataan yang saling bertentangan tidak boleh digabung sebagai duplikasi.'),
('Kesesuaian isi 0–3','3: makna inti utuh; 2: kekurangan kecil; 1: ada perubahan makna penting; 0: menyesatkan/bertentangan secara mendasar atau tidak dapat digunakan.'),
('Koreksi manusia','Catat fakta ditambah/dihapus/diperbaiki, peran dibetulkan, serta edit bahasa. Tetapkan unit hitung; satu perbaikan fakta dihitung sekali.')],[4.1,12.5])
head('Contoh penilaian fiktif S04')
p('Andaikan audio mengonfirmasi empat fakta: gatal lengan kanan; sejak dua hari lalu; alergi obat tidak diketahui; belum minum obat hari ini. Draf berbunyi: “Gatal lengan kanan sejak dua hari, tidak ada alergi obat, belum minum obat hari ini, suhu 36,5 derajat.”')
p('Terdapat tiga fakta acuan tercakup benar dari empat: kelengkapan 75%. Ada lima klaim unik keluaran: tiga didukung, satu bertentangan (“tidak ada alergi”), satu tidak didukung (suhu). Konsistensi faktual 3/5 = 60%. Angka ini hanya ilustrasi cara menghitung.')
p('Catatan kosong memiliki kelengkapan 0% bila acuan berisi fakta, sedangkan konsistensi faktual N/A karena tidak ada klaim. Catatan sangat singkat bisa 100% konsisten tetapi tidak lengkap. Kedua ukuran harus selalu dibaca bersama.')
note('Dua penilai menerima keluaran berkode tanpa label kondisi. Simpan skor independen sebelum konsensus; weighted kappa linear hanya untuk skor ordinal bila layak. Jangan menyebut kategori kesalahan sebagai risiko klinis tervalidasi tanpa penilai dan kerangka yang sesuai.')

page(9,'Langkah pelaksanaan di lapangan')
table(['Tahap','Tindakan dan keluaran yang harus tersedia'],[
('1. Tinjau bahan','Perawat/dosen meninjau 12 skenario, fakta, rubrik, dan kewajaran bahasa. Catat peninjau, tanggal, versi.'),
('2. Siapkan pemeran','Tiga pasangan dewasa, identitas berkode, persetujuan rekam/pemrosesan eksternal; tidak memakai data pasien nyata.'),
('3. Jalankan pilot','Enam dialog latihan. Periksa rekam/impor, hash, arsip audio, STT, draf, timer, ekspor, dan buka ulang pada APK yang terpasang.'),
('4. Bekukan konfigurasi','Versi APK/kode, model aktual STT, bahasa, rute API, provider/model LLM, prompt/hash, sampling, perangkat, normalisasi, retry.'),
('5. Ambil data utama','Rekam 36 dialog sesuai manifest. Catat kondisi nyata dan penyimpangan; simpan audio asli privat.'),
('6. Siapkan acuan','Transkripsi dan fakta acuan independen; penilai tidak menyalin hasil STT atau naskah tanpa mendengar audio.'),
('7. Jalankan pipeline','Satu T0 per rekaman; arsip respons, label, input/hash. Simpan D0 sebelum pemeriksaan manusia.'),
('8. Bagikan 72 tugas','Gunakan lembar penugasan; penyusun berbeda untuk rekaman sama; baseline tidak melihat D0. Catat waktu aktual.'),
('9. Nilai dan analisis','Dua penilai; B1/D0/D1 terpisah; tabel per kondisi/skenario/penyusun; kegagalan tetap masuk inventaris.')],[3.8,12.8])
head('Aturan retry yang disarankan untuk dibekukan setelah pilot')
p('Simpan percobaan pertama apa pun hasilnya. Contoh kebijakan: maksimal satu retry untuk gangguan teknis sementara, dengan provider/model/prompt tetap. Respons salah isi tetapi berhasil tidak diulang untuk mencari hasil lebih baik. Timeout, jeda retry, dan alasan penghentian ditentukan dari pilot; catat setiap attempt_id. Jika perlu mengganti model, hentikan blok dan beri versi eksperimen baru.')
p('Arsip contoh memakai alias openrouter/auto dan gemini-flash-latest. Untuk eksperimen, pilih ID model stabil bila tersedia serta simpan model aktual yang dilaporkan. Jika versi tidak diungkap layanan, tuliskan keterbatasan itu. Jangan menganggap alias menjamin model tetap.')
note('Jumlah tugas tidak otomatis terkelola oleh aplikasi. Dokumen lokal menyebut penugasan enam orang dan penilaian buta masih memerlukan pengaturan eksternal. Kesiapan kode harus dibuktikan kembali pada pilot perangkat. [4]')

page(10,'Waktu, arsip, dan uji fungsi')
table(['Ukuran waktu','Awal → akhir','Cara membaca'],[
('Waktu STT','Mulai permintaan/pemrosesan → T0 siap.','Catat apakah upload dan polling termasuk; bukan inferensi murni.'),
('Waktu LLM','Mulai permintaan → D0 siap.','Relabel terpisah; retry dan waktu tunggu dicatat.'),
('Kerja baseline','T0 dibuka peserta → B1 dinyatakan siap.','Membaca, menyusun, memeriksa, dan menyunting.'),
('Kerja proposed','D0/T0 dibuka peserta → D1 dinyatakan siap.','Pemeriksaan dan koreksi; jangan mulai sesudah peserta membaca.'),
('Waktu total alur','Awal STT → catatan siap pada alur yang diukur.','Cap waktu aktual. Bila tugas dilakukan terpisah, laporkan komponennya; jangan memakai jeda jadwal sebagai waktu sistem.')],[3.4,6.1,7.1])
head('Satu folder privat per rekaman')
p('Minimal: manifest sesi; audio asli dan SHA-256; respons STT mentah/T0; referensi verbatim dan normalisasi; batas tuturan dan peran acuan; fakta acuan; input/hash LLM dan prompt/hash; D0; B1 dan D1; event/timer; skor dua penilai; konsensus; catatan kegagalan. Simpan semua attempt, termasuk yang gagal. Jangan mengarsipkan API key.')
head('Uji U01 dan U04 tetap dipisahkan dari dataset kualitas')
p('Laksanakan kasus fungsi pada data fiktif terpisah. Paket lokal menyarankan tiga percobaan per kasus; catat versi dan langkah reproduksi. Keberhasilan ditentukan dari isi/data yang dapat dibuka ulang, bukan hanya pesan sukses.')
table(['Kelompok','Kasus dan bukti'],[
('U01: pemulihan','Izin mikrofon ditolak; jaringan/STT gagal; LLM gagal; aplikasi ditutup; audio rusak; penyimpanan gagal. Catat status, sumber yang pulih, kehilangan data, durasi.'),
('U04: hasil akhir','Sunting–buka ulang; salin; ekspor PDF/DOCX; cocokkan isi. Periksa akses akun lain tanpa mengubah kebijakan akses.'),
('Batas modul','Pertanyaan TTS di Anamnesis Terpandu bukan suara perawat manusia. Hasilnya tidak digabung sebagai dialog utama PA.')],[3.5,13.1])
note('Untuk data utama, arsip audio dan keluaran diperlukan agar skor dapat diperiksa ulang. Dua berkas JSON/CSV saja tidak menggantikan audio, acuan manusia, dan lembar penilaian.')

page(11,'Tabel hasil dan cara menarik kesimpulan')
p('Berikut format ringkas, seluruh tanda “—” berarti belum diukur. Sertakan pembilang, penyebut, jumlah gagal, dan jumlah yang tidak dapat dinilai. Tabel rinci disimpan pada lembar kerja. [1, 3]')
table(['Kondisi','Direncanakan','Valid/gagal','S / D / I / N','WER','KA; cakupan'],[
('C0','12','—','—','—','—'),('C1','12','—','—','—','—'),('C2','12','—','—','—','—')],[2,2.8,2.7,3.8,1.8,3.5])
table(['Ukuran','B1 tanpa LLM','D0 draf LLM','D1 final + LLM'],[
('Fakta benar / acuan; %','—','—','—'),('Klaim didukung / seluruh klaim; %','—','—','—'),('Klaim bertentangan / tanpa dukungan','—','—','—'),('Skor kesesuaian isi 0–3','—','—','—'),('Waktu kerja manusia','—','N/A','—'),('Waktu LLM','N/A','—','Dilaporkan terpisah'),('Jumlah koreksi dari D0','N/A','N/A','—')],[6.7,3.3,3.3,3.3])
head('Analisis yang realistis untuk studi kecil')
p('Utamakan jumlah, median, IQR, dan rincian per kondisi, skenario, serta penyusun. Untuk kondisi rekaman, laporkan ΔWER = WER kondisi − WER C0 dalam poin persentase pada pasangan skenario yang sama. C2 tetap kondisi gabungan; dialog rekaman ulang tidak identik secara akustik maupun pilihan kata.')
p('Untuk dokumentasi, buat ringkasan baseline dan proposed per penyusun pada tugas berimbang, kemudian laporkan selisihnya. Enam penyusun memberi enam ringkasan berpasangan, bukan 72 observasi independen. Wilcoxon bersifat eksploratif dan hanya dipakai jika kesetaraan tugas serta kelayakan data ditinjau. Tidak signifikan bukan bukti setara.')
p('Hasil lebih cepat tetapi lebih banyak klaim salah harus dilaporkan sebagai pertukaran kualitas–waktu. Jika kualitas membaik tanpa waktu lebih singkat, simpulkan hanya perbaikan kualitas yang ditemukan. Jika jumlah gagal tinggi, laporkan juga hasil pada seluruh percobaan dan cakupan analisis yang berhasil.')
note('Jangan menetapkan ambang WER “baik” atau klaim LLM pasti unggul setelah melihat hasil. Tetapkan ukuran utama dan kriteria fungsi sebelum eksperimen; batas manfaat klinis tidak diuji di sini.')

page(12,'Yang dipersiapkan sekarang')
head('Urutan kerja paling masuk akal')
p('Pertama, simpan dua berkas Anda sebagai bukti smoke/pilot teknis. Berikutnya lakukan pilot dialog manusia, rapikan aturan, lalu jalankan 36 percakapan inti dan 72 tugas. Uji klip terisolasi menyusul sesuai pertanyaan tambahan yang disetujui. Tidak perlu memperbanyak model atau seluruh variasi sekaligus.')
table(['Bahan yang sudah tersedia','Cara memakainya'],[
('NASKAH-SIMULASI.md; skenario.json','Bahan 12 dialog untuk ditinjau, bukan transkrip final.'),
('manifest-rekaman.csv','Isi kondisi, perangkat, audio, hash, durasi, pemeriksa.'),
('penugasan.csv','72 slot; isi urutan sebelum pelaksanaan dan catat penyusun nyata.'),
('fakta-acuan.csv','Sesuaikan per rekaman setelah mendengar audio; pertahankan jejak versi.'),
('hasil-kosong.csv; penilaian-fakta-kosong.csv; penilaian-klaim-kosong.csv','Salin ke arsip privat, isi dari pengukuran; jangan menjalankan generator ulang pada hasil terisi.'),
('UJI-PER-KALIMAT/','Pilih blok tambahan; paket penuh tidak wajib.')],[7.8,8.8])
head('Penyelarasan naskah PA')
p('Bab 3.2.12: rinci penugasan, pembekuan T0, aturan retry, referensi dan normalisasi. Bab 3.2.13: pertahankan bantuan LLM sebagai variabel utama. Bab 3.2.14: nyatakan C2 gabungan dan batas simulasi; sesuaikan cakupan bahasa hanya jika JI benar-benar diuji.')
p('Bab 4: tempatkan sesi sintetis pada uji integrasi/pilot. Isi hasil utama hanya setelah pengukuran manusia. Bedakan versi kode yang dahulu ditelaah, versi APK saat pilot, dan versi eksperimen yang dibekukan. Lampiran memuat skenario final, manifest, penugasan, rubrik, serta kamus normalisasi.')
head('Hal yang dibawa ke pembimbing')
p('Konfirmasi kecukupan 36 rekaman/6 penyusun; kelayakan status peserta; peninjau naskah dan dua penilai; aturan akses audio; ukuran utama; serta pilihan blok tambahan. Bila sumber daya belum cukup, selesaikan pilot dan laporkan batasnya—jangan mengganti tugas manusia dengan timer otomatis lalu menyebutnya hasil utama.')
note('Panduan ini dibuat atas permintaan dokumentasi pengguna. Tidak mengubah aplikasi, naskah Google Docs, atau status bahwa eksperimen utama belum dilaksanakan.')

page(13,'Dasar sumber dan batas penerapannya')
p('Sumber daring dibaca pada 24 Oktober 2026. Nomor berikut adalah daftar rujukan panduan ini, bukan pengganti nomor daftar pustaka dalam naskah PA.')
sources=[
('[1] Naskah PA pengguna, Bab 2.2.5, 3.2.12–3.2.14, Bab 4, Lampiran A/B.','https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit','Dasar langsung desain 36 rekaman/72 tugas, lima kolom, definisi KA dan batas penelitian.'),
('[2] Arsip yang ditelaah.','docs/PAKET-UJI-PA/1792634835681594_217c472a-tahapan.csv\ndocs/PAKET-UJI-PA/1792634835681594_217c472a-data (1).json','Bukti status smoke, metadata sintetis, tahap, durasi, model, dan keluaran; bukan bukti hasil manusia.'),
('[3] Paket evaluasi lokal.','docs/PAKET-UJI-PA/README.md; NASKAH-SIMULASI.md; manifest-rekaman.csv; penugasan.csv','Dasar skenario, kondisi, beban kerja, format penilaian; merupakan protokol lokal.'),
('[4] Panduan dan riwayat lokal.','docs/PANDUAN-PENGAMBILAN-DATA-BOT-BPJS.md\ndocs/RANCANGAN-UJI-STT-PER-KALIMAT-DAN-BOT-BPJS.md\ndocs/HANDOFF.md (entri 22 Oktober 2026)','Menjelaskan paket tuturan, batas instrumentasi, serta konteks uji sintetis dan pergantian APK.'),
('[5] AssemblyAI. Evaluating Pre-recorded STT models.','https://www.assemblyai.com/docs/pre-recorded-audio/evaluations','Dasar rumus WER dan konsistensi normalisasi; dokumentasi vendor, bukan jaminan akurasi.'),
('[6] AssemblyAI. Speaker Diarization.','https://www.assemblyai.com/docs/pre-recorded-audio/label-speakers','Dasar kelompok pembicara/utterances; label kelompok tidak otomatis merupakan peran keperawatan.'),
('[7] Ben Abacha, A., dkk. (2023). An Investigation of Evaluation Methods in Automatic Medical Note Generation. Findings of ACL, 2575–2588.','https://aclanthology.org/2023.findings-acl.161/','Dasar penilaian fakta, tambahan dan penghilangan. Rubrik PA perlu adaptasi, bukan salinan validasi klinis.'),
('[8] Tran, B. D., dkk. AMIA Annual Symposium Proceedings 2022, 1072–1080; dipublikasikan 2023. Automatic speech recognition performance for digital scribes.','https://scholarlycommons.henryford.com/research_articles/60/','Studi 36 percakapan dengan WER dan WDER. Kesamaan jumlah tidak menjadikan skor mereka pembanding langsung PA.'),
('[9] Lukac, P. J., dkk. (2025). Ambient AI Scribes in Clinical Practice: A Randomized Trial. NEJM AI, 2(12).','https://pmc.ncbi.nlm.nih.gov/articles/PMC12768499/','Mendukung pengukuran waktu dokumentasi dan perhatian pada kekeliruan. Konteks dokter berbeda; manfaatnya tidak diasumsikan berlaku pada PA.')]
for title,url,desc in sources:
    x=p(title);x.paragraph_format.space_after=Pt(2)
    for r in x.runs:r.bold=True;r.font.size=Pt(9)
    x=p(url);x.paragraph_format.space_after=Pt(2)
    for r in x.runs:r.font.size=Pt(8);r.font.color.rgb=RGBColor.from_string('235F8B')
    x=p(desc);x.paragraph_format.space_after=Pt(7)
    for r in x.runs:r.font.size=Pt(9)
note('PDF “Referensi dan Rancangan Pengujian STT – Project Mobile App” (21 Oktober 2026) digunakan sebagai peta awal, bukan sumber primer semua klaim. Jumlah sampel, target tempo, kategori durasi, dan subset 48 klip di panduan ini merupakan pilihan rancangan lokal; bukan standar universal dari jurnal.')

OUT.parent.mkdir(parents=True,exist_ok=True);d.save(OUT)
print(OUT)
print('paragraphs',len(d.paragraphs),'tables',len(d.tables))
