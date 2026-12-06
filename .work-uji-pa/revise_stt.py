from pathlib import Path
import sys, shutil, zipfile
ROOT=Path(__file__).resolve().parents[1]
base=(ROOT/'.work-uji-pa/build_guide.py').read_text(encoding='utf8')
exec(base.split("p('PANDUAN PENELITIAN', 'Subtitle')")[0])
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from PIL import Image, ImageDraw, ImageFont
OUT=ROOT/'docs/PAKET-UJI-PA/Rancangan-Pengujian-Khusus-STT-PA.docx'
backup=ROOT/'.work-uji-pa/Rancangan-STT-sebelum-revisi.docx'
if OUT.exists() and not backup.exists():shutil.copy2(OUT,backup)
d.core_properties.title='Pengujian STT pada Percakapan Perawat–Pasien'
d.core_properties.subject='Empat aspek penelitian, kondisi rekaman, dan cara pengukuran'
sec.header.paragraphs[0].text='PROYEK AKHIR  •  PENGUJIAN SPEECH-TO-TEXT'
def newpage(title):d.add_page_break();d.add_heading(title,1)
def link(label,url):
    para=d.add_paragraph();para.paragraph_format.space_after=Pt(8)
    lead=para.add_run('Referensi: ');lead.font.size=Pt(9)
    hl=OxmlElement('w:hyperlink');hl.set(qn('r:id'),para.part.relate_to(url,RT.HYPERLINK,is_external=True))
    r=OxmlElement('w:r');pr=OxmlElement('w:rPr');c=OxmlElement('w:color');c.set(qn('w:val'),'226C9C');pr.append(c)
    u=OxmlElement('w:u');u.set(qn('w:val'),'single');pr.append(u)
    size=OxmlElement('w:sz');size.set(qn('w:val'),'19');pr.append(size);r.append(pr)
    text=OxmlElement('w:t');text.text=label;r.append(text);hl.append(r);para._p.append(hl)

# Code-drawn explanatory diagram: three physical arrangements, not a generated photo.
im=Image.new('RGB',(1500,500),'white');draw=ImageDraw.Draw(im)
fontpath='C:/Windows/Fonts/calibri.ttf'
font=ImageFont.truetype(fontpath,27);small=ImageFont.truetype(fontpath,23);bold=ImageFont.truetype('C:/Windows/Fonts/calibrib.ttf',31)
for i,(title,dist,sub) in enumerate([('TENANG','Sekitar 50 cm','Suara biasa'),('ADA KIPAS / AC','Sekitar 50 cm','Suara biasa'),('LEBIH JAUH + PELAN','Sekitar 100 cm','Suara pasien lebih pelan')]):
    x=i*500+12;draw.rounded_rectangle((x,10,x+476,484),radius=18,fill='#EFF4F7',outline='#CFDBE2',width=2)
    draw.text((x+238,36),title,font=bold,fill='#153D58',anchor='mt')
    for xx,label in [(x+95,'Perawat'),(x+380,'Pasien')]:
        draw.ellipse((xx-25,122,xx+25,172),fill='#4988A0')
        draw.rounded_rectangle((xx-39,184,xx+39,267),radius=15,fill='#4988A0')
        draw.text((xx,283),label,font=font,fill='#153D58',anchor='mt')
    xx=x+238;draw.rounded_rectangle((xx-23,183,xx+23,261),radius=7,fill='#153D58');draw.rectangle((xx-17,194,xx+17,244),fill='white')
    draw.text((xx,283),'HP',font=small,fill='#153D58',anchor='mt')
    draw.text((x+238,331),'Mulut → mikrofon',font=small,fill='#617F91',anchor='mt')
    draw.text((x+238,363),dist,font=font,fill='#153D58',anchor='mt')
    draw.text((x+238,409),sub,font=small,fill='#153D58',anchor='mt')
img=ROOT/'.work-uji-pa/skenario-stt.png';im.save(img)

d.add_heading('Apa yang diteliti pada STT\ndalam Proyek Akhir ini?',0)
p('Penelitian ini menguji seberapa tepat Speech-to-Text (STT) mengubah percakapan perawat–pasien berbahasa Indonesia menjadi transkrip. Pengujian dilakukan melalui dialog simulasi, kemudian hasil STT dibandingkan dengan transkrip manual dari audio yang sama.')
p('Isi percakapan mengikuti pengkajian: keluhan pasien, lokasi keluhan, waktu mulai, angka yang dilaporkan, riwayat yang diketahui atau belum diketahui, serta jawaban terhadap pertanyaan perawat. Naskah simulasi perlu ditinjau perawat atau dosen keperawatan sebelum digunakan.')
table(['Empat aspek yang diteliti','Pertanyaan yang dijawab','Hasil yang dilaporkan'],[
('WER: kesalahan kata','Seberapa banyak kata salah, hilang, atau ditambahkan?','Persentase kesalahan kata; semakin rendah semakin baik.'),
('Ketepatan atribusi peran','Apakah ucapan dikaitkan kepada perawat atau pasien yang benar?','Persentase kata cocok dengan peran benar, disertai cakupan penilaian.'),
('Kesalahan informasi penting','Apakah kesalahan STT mengubah negasi, angka, waktu, atau ketidakpastian?','Jumlah dan persentase informasi salah/hilang, beserta contohnya.'),
('Perubahan WER antarkondisi','Apakah hasil memburuk ketika ada kebisingan atau pasien lebih jauh dan pelan?','Selisih WER dibanding kondisi tenang.')],[4.5,6,6.1])
head('Kondisi suara diukur agar perbandingannya jelas')
p('Kebisingan dalam dBA, jarak mikrofon dalam sentimeter, bahasa, dan durasi rekaman merupakan data kondisi pengujian. WER dan ketiga ukuran lainnya adalah hasil penilaian. Jadi, penelitian tidak sekadar menyebut “ruangan bising”, tetapi mencatat keadaan rekamannya.')
link('Studi evaluasi transkripsi dan diarization pada percakapan klinis — Tran dkk.','https://scholarlycommons.henryford.com/research_articles/60/')
note('Fokus dokumen ini adalah transkrip STT dan atribusi pembicara. Ketepatan diagnosis maupun mutu ringkasan LLM tidak dinilai di sini. Semua angka contoh pada penjelasan metrik adalah ilustrasi, bukan hasil eksperimen utama.')

newpage('Ketepatan kata dan peran pembicara')
head('WER — seberapa banyak kata keliru?')
p('Bandingkan transkrip STT dengan transkrip manual yang telah diperiksa dari audio. Hitung kata yang diganti, kata yang hilang, dan kata tambahan.')
p('WER = (kata salah + kata hilang + kata tambahan) ÷ jumlah kata referensi × 100%')
table(['Referensi dari audio','Contoh keluaran STT','Hitungan ilustrasi'],[
('Saya tidak demam.','Saya demam.','Satu kata hilang dari tiga kata: WER = 1/3 × 100% = 33,33%.')],[5.3,4.7,6.6])
p('Semakin rendah WER, semakin sedikit kesalahan kata. Untuk beberapa rekaman, jumlahkan seluruh kesalahan dan seluruh kata referensi sebelum menghitung persentase. Gunakan aturan huruf kecil, tanda baca, angka, dan kata pengisi yang sama pada kedua teks; jangan memperbaiki ejaan STT sebelum penilaian.')
p('Jika menampilkan 100% − WER, beri nama “skor akurasi kata turunan”, bukan akurasi klinis. Ukuran utama tetap WER. Nilai keyakinan dari layanan STT juga tidak sama dengan akurasi yang diukur terhadap referensi.')
link('Rumus WER dan normalisasi teks — dokumentasi evaluasi AssemblyAI','https://www.assemblyai.com/docs/pre-recorded-audio/evaluations')
head('Ketepatan atribusi peran — siapa yang mengucapkan?')
p('Diarization memisahkan ucapan menurut pembicara. Atribusi peran menentukan kelompok itu sebagai perawat atau pasien berdasarkan konteks sesi. Dalam PA ini, penilaiannya mengikuti kata STT yang cocok dengan referensi dan dapat diberi label peran acuan.')
p('Ketepatan atribusi = kata cocok dengan peran benar ÷ seluruh kata cocok yang dapat dinilai × 100%')
p('Contoh ilustrasi: dari 20 kata yang cocok dan dapat dinilai, 18 memiliki peran benar. Ketepatan atribusi = 18/20 × 100% = 90%. Bila referensi seluruhnya 25 kata, cakupan penilaian = 20/25 × 100% = 80%. Kedua angka perlu ditampilkan agar nilai peran yang tinggi tidak menutupi kata yang gagal dikenali.')
p('Contoh kesalahan: pertanyaan “Ada mual?” milik perawat justru diberi label pasien. Dua pembicara yang berhasil terdeteksi belum membuktikan perannya selalu benar. Periksa label awal sebelum koreksi manusia atau bantuan LLM.')
link('Pemisahan kelompok pembicara — penjelasan speaker diarization','https://www.assemblyai.com/docs/pre-recorded-audio/label-speakers')
note('Ukuran atribusi ini mengikuti rancangan PA; bukan DER yang menghitung kesalahan berdasarkan durasi audio. Bila tidak ada kata cocok yang dapat dinilai, hasil ditulis “tidak dapat dihitung”.')

newpage('Kesalahan informasi penting')
p('WER menghitung semua kesalahan kata, tetapi tidak membedakan besarnya perubahan makna. Kehilangan satu kata “tidak” dapat membalik informasi pasien. Karena itu, transkrip juga diperiksa pada empat kelompok informasi berikut.')
table(['Informasi yang diperiksa','Contoh ucapan fiktif','Kesalahan yang dicari'],[
('Negasi atau penyangkalan','“Saya tidak muntah.”','Kata tidak hilang sehingga tertulis pasien muntah.'),
('Angka, satuan, dan koreksi','“Tujuh, eh maksud saya empat dari sepuluh.”','Angka atau frasa koreksi hilang/salah. STT mentah seharusnya mempertahankan ucapan dan koreksinya.'),
('Waktu keluhan','“Batuk sejak dua hari yang lalu.”','Dua hari berubah menjadi dua minggu, atau keterangan waktunya hilang.'),
('Ketidakpastian','“Saya belum tahu apakah punya alergi obat.”','Belum tahu berubah menjadi tidak punya alergi atau punya alergi secara pasti.')],[4.3,6.1,6.2])
head('Cara menghitung')
p('Tentukan unit informasi dari audio: satu pernyataan bermakna, misalnya “tidak muntah”. Tandai apakah informasi tersebut tetap benar, salah, atau hilang pada transkrip STT.')
p('Tingkat kesalahan informasi = jumlah informasi salah atau hilang ÷ jumlah informasi acuan pada kategori tersebut × 100%')
p('Contoh ilustrasi: ada 10 pernyataan negasi pada seluruh audio. Dua berubah makna dan satu hilang. Tingkat kesalahan negasi = (2+1)/10 × 100% = 30%. Informasi tambahan tanpa sumber dicatat terpisah sebagai jumlah, misalnya ada satu penyangkalan yang tidak pernah diucapkan.')
head('Bukti yang disimpan')
p('Untuk setiap kesalahan, simpan kutipan referensi, keluaran STT, kategori, dan penjelasan singkat perubahan maknanya. Satu informasi dihitung sekali dalam kategori yang sama. Jika kategori tidak muncul pada audio, persentasenya tidak dihitung. Jangan menjumlah persentase antarkategori karena satu ucapan dapat memuat lebih dari satu jenis informasi.')
link('Mengapa WER saja belum menggambarkan perubahan makna — WER is Unaware, Ellis dkk.','https://aclanthology.org/2026.iwsds-1.39/')
note('Pengelompokan negasi, angka, waktu, dan ketidakpastian di atas merupakan penyesuaian untuk PA ini. Penelitian rujukan mendukung perlunya pemeriksaan makna, tetapi tidak otomatis memvalidasi rubrik lokal sebagai ukuran keselamatan klinis. Penilaian dilakukan oleh manusia berdasarkan audio.')

newpage('Skenario kondisi dan perubahan WER')
p('Dialog yang sama direkam pada tiga keadaan. Perangkat, pasangan pemeran, dan pengaturan STT dipertahankan. Urutan kondisi diseimbangkan agar hasil tidak hanya dipengaruhi latihan atau kelelahan.')
d.add_picture(str(img),width=Cm(16.6))
x=p('Ilustrasi penempatan, bukan skala sebenarnya. Ukur jarak mulut setiap pemeran ke mikrofon; jangan memakai jarak antarpemeran sebagai jarak rekam.','Caption')
table(['Kondisi','Pengaturan','Data yang dicatat'],[
('Tenang','Sekitar 50 cm dari mikrofon; suara biasa.','Jarak kedua pemeran, kebisingan latar aktual, durasi.'),
('Ada kipas atau AC','Posisi sama; suara biasa; sumber bising menyala.','Sumber dan pengaturan bising, jaraknya, kebisingan aktual.'),
('Lebih jauh dan pelan','Sekitar 100 cm; suara pasien lebih pelan.','Jarak, kebisingan, dan cara memastikan pasien berbicara lebih pelan.')],[3.7,6.3,6.6])
head('Bagaimana membandingkan hasilnya?')
p('Perubahan WER = WER pada kondisi uji − WER pada kondisi tenang.')
p('Contoh ilustrasi: WER tenang 10%, sedangkan dengan kipas 15%. Perubahan WER = +5 poin persentase. Artinya, tingkat kesalahan bertambah pada kondisi yang diuji. Pasangkan berdasarkan skenario dan pemeran yang sama; laporkan juga kegagalan dan pasangan yang tidak lengkap.')
p('Kondisi lebih jauh dan pelan mengubah dua hal sekaligus. Hasilnya menunjukkan pengaruh kondisi gabungan, bukan pengaruh jarak saja. Jika kelak ingin menguji jarak secara khusus, pertahankan volume suara biasa dan ubah hanya jaraknya.')
link('Dasar pengujian variasi kebisingan dan penutur — ASR-GLUE, Feng dkk.','https://arxiv.org/html/2108.13048v2')
note('Pengaturan tiga kondisi ini mengikuti rancangan PA, bukan menyalin seluruh eksperimen ASR-GLUE. Angka kebisingan dan WER baru diisi setelah diukur.')

newpage('Desibel dan data kondisi yang diukur')
head('dBA: seberapa bising lingkungan perekaman?')
p('Gunakan pengukur tingkat suara untuk mencatat kebisingan di dekat mikrofon perekam. Pilih ukuran LAeq dalam dBA bila tersedia: tingkat suara setara selama interval pengukuran. Catat alat, durasi pengukuran, lokasi, dan status kalibrasinya.')
p('Usulan prosedur: ukur kebisingan latar selama 30 detik sebelum dialog, saat pemeran diam. Ulangi dengan posisi alat tetap pada setiap kondisi; 30 detik adalah pilihan prosedur lokal yang diperiksa saat pilot. Jika alat juga mengukur selama dialog, pisahkan nilainya karena hasil itu berisi suara percakapan dan kebisingan sekaligus.')
table(['Data kondisi','Satuan / pencatatan','Kegunaannya'],[
('Kebisingan latar','LAeq dalam dBA; sebelum dialog.','Menjelaskan tingkat bising yang benar-benar diuji.'),
('Jarak mikrofon','Sentimeter dari mulut masing-masing pemeran.','Membedakan posisi dekat dan jauh.'),
('Suara pasien','Biasa/pelan; cek pada pilot. Tingkat suara terukur hanya bila alat dan prosedurnya tersedia.','Tidak menganggap instruksi “pelan” sebagai angka desibel.'),
('Bahasa dan logat','Indonesia; ragam baku/percakapan dan logat alami dicatat.','Menjelaskan karakteristik penutur, bukan skor tersendiri.'),
('Durasi dan tempo','Detik audio; kata per menit bila diperlukan.','Membantu menjelaskan perbedaan panjang dan kecepatan ucapan.')],[4.1,6.1,6.4])
head('dBA berbeda dengan SNR')
p('dBA menjelaskan tingkat suara terukur di lingkungan. SNR dalam dB membandingkan daya ucapan dengan daya kebisingan: 10 × log₁₀(daya ucapan ÷ daya kebisingan). SNR lebih tinggi berarti ucapan lebih dominan terhadap bising. Rekaman dengan SNR 15 dB biasanya lebih bersih daripada 10 dB jika sumber dan proses pencampurannya sama.')
p('Untuk eksperimen inti, cukup catat dBA aktual dan jarak. SNR menjadi tambahan bila memakai audio ucapan dan noise yang terpisah serta pencampuran terukur. Jangan menyebut kipas sebagai “SNR 10 dB”, atau mengurangi dua bacaan dBA sembarang untuk memperoleh SNR. Angka SNR 15/10 dB adalah contoh kondisi tambahan, bukan data kita.')
link('Pengukuran suara dan keterbatasan aplikasi telepon — NIOSH Sound Level Meter','https://www.cdc.gov/niosh/noise/about/app.html')
note('Utamakan alat terkalibrasi. Aplikasi telepon yang belum diverifikasi hanya memberikan estimasi; tuliskan keterbatasannya. NIOSH tidak dapat memverifikasi akurasi aplikasi Android secara umum. Belum ada nilai dBA/SNR terukur pada data contoh kita; jangan mengisinya dengan perkiraan.')

newpage('Pelaksanaan dan bentuk hasil penelitian')
head('Rencana pengambilan data')
p('Gunakan 12 skenario percakapan pada tiga kondisi, sehingga direncanakan 36 rekaman. Tiga pasangan pemeran menjalankan masing-masing empat skenario. Sebelum itu, lakukan enam rekaman latihan dari dua skenario terpisah. Jumlah ini adalah rancangan praktis yang perlu ditinjau pembimbing, bukan 36 pasien independen.')
p('Dua penyusun membuat transkrip dan label pembicara dari audio secara independen, lalu menyelesaikan perbedaan. Referensi mengikuti ucapan yang benar-benar terdengar. Simpan audio dan keluaran STT asli; semua penghitungan dilakukan sebelum penyuntingan atau pengolahan LLM.')
head('Tabel utama yang nantinya diisi')
table(['Kondisi rekaman','Bising latar (dBA)','WER (%)','Peran benar; cakupan (%)','Informasi salah/hilang'],[
('Tenang','Belum diukur','—','—','—'),
('Ada kipas/AC','Belum diukur','—','—','—'),
('Lebih jauh dan pelan','Belum diukur','—','—','—')],[3.4,3.2,2.4,4.2,3.4])
p('Sertakan jumlah rekaman berhasil/gagal, jumlah kata referensi, pembilang dan penyebut setiap ukuran. Laporkan perubahan WER terhadap kondisi tenang. Rincian kesalahan informasi ditampilkan per kategori, disertai kutipan. Waktu STT dapat dicatat sebagai data tambahan, bukan pengganti ketepatan transkrip.')
head('Posisi data contoh yang sudah kita miliki')
p('Data kita saat ini berasal dari uji teknis menggunakan suara sintetis. Hasil STT memuat “APA KALUHAN ANDA HARIINI” dan waktu proses tercatat 26,150 detik. Contoh ini berguna untuk memperlihatkan keluaran sistem. Belum ada acuan manusia tervalidasi, pengukuran dBA, maupun pasangan kondisi yang cukup untuk menyimpulkan akurasi PA.')
head('Penjelasan singkat kepada dosen')
p('“Saya meneliti ketepatan STT dalam mencatat dialog simulasi perawat–pasien. Ada empat penilaian: WER untuk kesalahan kata, ketepatan atribusi peran untuk membedakan ucapan perawat dan pasien, kesalahan informasi penting, serta perubahan WER pada kondisi suara berbeda. Kebisingan dan jarak diukur agar kondisi pengujian dapat dijelaskan. Hasil STT dibandingkan dengan transkrip manual dari audio yang sama.”')
link('Acuan rancangan dan definisi atribusi peran — naskah PA pengguna','https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit')
note('Bahasa utama tetap Indonesia. Campur Jawa–Indonesia, variasi tempo khusus, dan pencampuran noise dengan SNR tertentu merupakan perluasan terpisah jika diperlukan. Seluruh percakapan fiktif dan naskah ditinjau sebelum pengambilan data.')
try:
    d.save(OUT)
except PermissionError:
    OUT=OUT.with_name('Rancangan-Pengujian-Khusus-STT-PA-Revisi.docx')
    d.save(OUT)
assert zipfile.ZipFile(OUT).testzip() is None
print(OUT);print('Tables',len(d.tables),'Hyperlinks',len([r for r in d.part.rels.values() if r.reltype==RT.HYPERLINK]))
