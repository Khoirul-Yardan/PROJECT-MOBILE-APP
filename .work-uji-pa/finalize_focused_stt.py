from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
src=(ROOT/'.work-uji-pa/revise_stt.py').read_text(encoding='utf8')
src=src.replace("OUT=ROOT/'docs/PAKET-UJI-PA/Rancangan-Pengujian-Khusus-STT-PA.docx'", "OUT=ROOT/'docs/PAKET-UJI-PA/Rancangan-Pengujian-Khusus-STT-PA-Revisi.docx'")
src=src.replace("backup=ROOT/'.work-uji-pa/Rancangan-STT-sebelum-revisi.docx'", "backup=ROOT/'.work-uji-pa/Rancangan-STT-Revisi-sebelum-pelengkapan.docx'")
start=src.index('# Code-drawn explanatory diagram:')
end=src.index("d.add_heading('Apa yang diteliti")
diagram='''# One integrated diagram: physical scenarios above, evaluation flow below.
im=Image.new('RGB',(1800,720),'white');draw=ImageDraw.Draw(im)
font=ImageFont.truetype('C:/Windows/Fonts/calibri.ttf',28)
small=ImageFont.truetype('C:/Windows/Fonts/calibri.ttf',25)
bold=ImageFont.truetype('C:/Windows/Fonts/calibrib.ttf',32)
for i,(title,dist,desc) in enumerate([('TENANG','Sekitar 50 cm','Sumber bising tambahan mati'),('DENGAN KIPAS ATAU AC','Sekitar 50 cm','Pilih satu sumber; posisi tetap'),('JAUH DAN PELAN','Sekitar 100 cm','Latar tenang; pasien lebih pelan')]):
    x=i*600+12
    draw.rounded_rectangle((x,10,x+576,465),radius=18,fill='#EFF4F7',outline='#CFDBE2',width=2)
    draw.text((x+288,25),title,font=bold,fill='#153D58',anchor='mt')
    for xx,label in [(x+100,'Perawat'),(x+460,'Pasien')]:
        draw.ellipse((xx-24,155,xx+24,203),fill='#4988A0')
        draw.rounded_rectangle((xx-36,214,xx+36,282),radius=13,fill='#4988A0')
        draw.text((xx,298),label,font=font,fill='#153D58',anchor='mt')
    xx=x+288
    draw.rounded_rectangle((xx-22,204,xx+22,279),radius=7,fill='#153D58')
    draw.rectangle((xx-16,214,xx+16,263),fill='white')
    draw.text((xx,298),'HP',font=font,fill='#153D58',anchor='mt')
    if i==1:
        # Pedestal fan, visibly separate from the phone and speakers.
        cx=x+199;cy=106
        draw.ellipse((cx-30,cy-30,cx+30,cy+30),outline='#527886',width=3)
        for box in [(cx-6,cy-24,cx+10,cy),(cx-24,cy-6,cx,cy+10),(cx,cy,cx+22,cy+16)]:draw.ellipse(box,fill='#86ADB9')
        draw.ellipse((cx-5,cy-5,cx+5,cy+5),fill='#153D58')
        draw.line((cx,cy+31,cx,cy+61),fill='#527886',width=4)
        draw.line((cx-22,cy+62,cx+22,cy+62),fill='#527886',width=4)
        draw.text((x+285,98),'atau',font=small,fill='#527886',anchor='mt')
        draw.rounded_rectangle((x+342,79,x+473,122),radius=7,outline='#527886',width=3)
        draw.line((x+354,110,x+461,110),fill='#527886',width=3)
        for xx in [x+372,x+405,x+438]:draw.line((xx,126,xx-8,143),fill='#86ADB9',width=3)
        draw.text((x+408,86),'AC',font=small,fill='#153D58',anchor='mt')
    draw.text((x+288,350),'Jarak mulut ke mikrofon',font=small,fill='#527886',anchor='mt')
    draw.text((x+288,381),dist,font=font,fill='#153D58',anchor='mt')
    draw.text((x+288,425),desc,font=small,fill='#153D58',anchor='mt')
draw.text((900,490),'Setiap rekaman dinilai dengan alur yang sama',font=bold,fill='#153D58',anchor='mt')
for i,lines in enumerate([['Audio dialog','+ kondisi terukur'],['STT mentah dibanding','transkrip manual'],['Hitung kata, peran,','dan informasi penting'],['Bandingkan hasil','antar kondisi']]):
    x=20+i*450
    draw.rounded_rectangle((x,550,x+410,668),radius=14,fill='#153D58')
    for j,line in enumerate(lines):draw.text((x+205,576+j*36),line,font=font,fill='white',anchor='mt')
    if i<3:
        draw.line((x+416,610,x+438,610),fill='#4988A0',width=4)
        draw.polygon([(x+438,610),(x+428,602),(x+428,618)],fill='#4988A0')
img=ROOT/'.work-uji-pa/skenario-stt-fokus.png';im.save(img)

'''
src=src[:start]+diagram+src[end:]
src=src.replace('Kebisingan dalam dBA, jarak mikrofon dalam sentimeter, bahasa, dan durasi rekaman', 'Kebisingan dalam dBA (desibel berbobot A: ukuran tingkat suara yang memperhitungkan kepekaan pendengaran manusia), jarak mikrofon dalam sentimeter, bahasa, dan durasi rekaman')
src=src.replace('Dialog yang sama direkam pada tiga keadaan. Perangkat, pasangan pemeran, dan pengaturan STT dipertahankan. Urutan kondisi diseimbangkan agar hasil tidak hanya dipengaruhi latihan atau kelelahan.', 'Eksperimennya adalah membandingkan transkrip dari dialog yang sama pada tiga keadaan. Contoh dialog fiktif: perawat bertanya keluhan dan waktu mulai; pasien menjawab mual sejak kemarin sore dan tidak muntah. Perangkat, pasangan pemeran, serta pengaturan STT tetap; urutan kondisi diseimbangkan.')
src=src.replace("('Lebih jauh dan pelan','Sekitar 100 cm; suara pasien lebih pelan.'", "('Lebih jauh dan pelan','Sekitar 100 cm; suara pasien lebih pelan; latar kembali tenang.'")
src=src.replace("note('Pengaturan tiga kondisi ini mengikuti rancangan PA, bukan menyalin seluruh eksperimen ASR-GLUE. Angka kebisingan dan WER baru diisi setelah diukur.')", "note('Asal skenario: ASR-GLUE memberi dasar membandingkan gangguan suara, tetapi memakai noise dan reverberasi terkontrol. Kipas/AC serta jarak 50/100 cm adalah adaptasi praktis dari rancangan PA, bukan angka baku jurnal. Isi dialog berasal dari naskah simulasi proyek dan perlu tinjauan perawat/dosen. Ilustrasi ini dibuat untuk panduan, bukan gambar dari jurnal.')")
start=src.index("newpage('Desibel dan data kondisi yang diukur')")
end=src.index("newpage('Pelaksanaan dan bentuk hasil penelitian')")
src=src[:start]+'''newpage('Arti istilah dan cara mengukur kondisi')
table(['Istilah','Penjelasan sederhana','Pemakaian dalam penelitian'],[
('dB (desibel)','Satuan logaritmik untuk menyatakan perbandingan tingkat/daya suara; acuannya perlu jelas.','Jangan menulis desibel tanpa jenis pengukuran atau alatnya.'),
('dBA / dB(A) (desibel berbobot A)','Tingkat suara yang diberi pembobotan frekuensi sesuai pendekatan kepekaan telinga manusia.','Mencatat tingkat kebisingan dekat mikrofon. Nilai lebih besar berarti tingkat suara berbobot A lebih tinggi.'),
('LAeq (tingkat suara setara berbobot A)','Nilai yang mewakili energi suara selama waktu tertentu; bukan rata-rata aritmetika bacaan dBA.','Misalnya diukur selama 30 detik sebelum dialog, ketika pemeran diam.'),
('SNR (Signal-to-Noise Ratio; perbandingan sinyal terhadap bising)','Perbandingan daya ucapan yang ingin dikenali dengan daya suara pengganggu, dinyatakan dalam dB.','SNR lebih tinggi berarti ucapan lebih dominan. Tidak sama dengan dBA kebisingan ruangan.'),
('Noise (suara pengganggu)','Suara selain percakapan target, seperti kipas atau AC.','Catat sumber, pengaturan, dan posisinya agar dapat diulang.'),
('Reverberasi (dengung pantulan suara)','Suara bertahan karena memantul pada permukaan ruangan.','Catat bila ruang bergema; gunakan ruang yang sama agar tidak menjadi faktor baru.')],[4.2,6.5,5.9])
head('Pengukuran yang sederhana')
p('Siapkan HP perekam, meteran, kipas atau AC, dan dua pemeran. Ukur jarak mulut masing-masing pemeran ke mikrofon. Bila tersedia, gunakan pengukur tingkat suara terkalibrasi di dekat mikrofon; catat LAeq selama 30 detik sebelum dialog. Durasi 30 detik adalah usulan lokal untuk pilot, bukan standar universal rumah sakit.')
p('Jika hanya ada aplikasi pada HP kedua yang belum diverifikasi, beri label “estimasi kebisingan”. Jika tidak ada alat, tulis “tidak diukur” dan jelaskan kondisi serta keterbatasannya. Jangan mengambil angka dari jurnal sebagai nilai ruangan sendiri.')
head('Apakah SNR wajib dihitung?')
p('Tidak untuk tahap awal ini. SNR terukur memerlukan metode yang memisahkan ucapan dari bising, misalnya pencampuran dua sumber audio terkontrol. Rumusnya 10 × log₁₀(daya ucapan ÷ daya bising). Jangan mengurangi dua bacaan dBA sembarang untuk memperoleh SNR. Prioritas tetap empat ukuran hasil STT dan kondisi rekaman yang terdokumentasi.')
link('Fitur pengukuran LAeq/dBA dan batas aplikasi telepon — NIOSH','https://www.cdc.gov/niosh/noise/about/app.html')
note('Tidak ada nilai dBA tunggal yang menjamin STT bagus. Kebisingan rendah, ucapan jelas, mikrofon dekat, dan sedikit tumpang tindih adalah kondisi yang diperkirakan membantu; hasilnya tetap harus dibuktikan lewat penilaian transkrip.')

'''+src[end:]
start=src.index("newpage('Pelaksanaan dan bentuk hasil penelitian')")
end=src.index('try:\n    d.save(OUT)')
src=src[:start]+'''newpage('Data yang diperoleh dan hasil akhirnya')
head('Apa yang dikerjakan dan dikumpulkan?')
p('Rencana inti tetap 12 dialog × tiga kondisi = 36 rekaman, dengan tiga pasangan pemeran; enam rekaman latihan dipisahkan. Simpan audio asli, catatan kondisi, keluaran STT mentah, transkrip manual, label perawat/pasien, dan daftar informasi penting. Dua penyusun memeriksa acuan dari audio sebelum hasil dinilai. Jumlah ini rancangan praktis, bukan jumlah pasien independen.')
head('Satu contoh pengisian hasil')
p('SELURUH ANGKA BERIKUT HIPOTETIS, HANYA UNTUK BELAJAR MENGISI. Contoh ini membandingkan satu dialog pada kondisi kipas dengan dialog acuan tenang dari pasangan pemeran yang sama. Ini bukan hasil dari arsip suara sintetis yang kita miliki.')
table(['Kondisi','Bising latar','WER','Peran benar; cakupan','Negasi salah/hilang','Perubahan WER'],[
('Kipas menyala; 50 cm','55 dBA, LAeq 30 detik','15%','93,02%; 86%','1 dari 5 = 20%','+7 poin persentase')],[2.6,2.7,1.5,3.5,3,3.3])
head('Dari mana angka dalam satu baris itu?')
p('Andaikan transkrip manual berisi 100 kata. Hasil STT memiliki 10 kata salah, 4 hilang, dan 1 tambahan. WER = (10+4+1)/100 × 100% = 15%. Kata cocok = 100−10−4 = 86. Jika seluruhnya dapat dinilai dan 80 memiliki peran benar, ketepatan atribusi = 80/86 × 100% = 93,02%; cakupan = 86/100 = 86%.')
p('Andaikan ada lima informasi negasi pada audio dan satu berubah/hilang, tingkat kesalahan negasi = 1/5 = 20%. Angka ini khusus kategori negasi, bukan seluruh informasi penting. Untuk dialog acuan tenang, andaikan WER-nya 8%; perubahan WER = 15%−8% = +7 poin persentase. Bacaan 55 dBA juga contoh asumsi, bukan hasil ukur kita.')
head('Jadi, kesimpulan apa yang dihasilkan?')
p('Untuk contoh tersebut: “Pada pasangan dialog ini, kondisi kipas menghasilkan WER lebih tinggi 7 poin persentase dibanding tenang. Atribusi peran benar pada 80 dari 86 kata yang dapat dinilai, tetapi masih ada satu negasi yang salah/hilang.” Ini menunjukkan jenis kelemahan, bukan sekadar status STT berhasil.')
p('Setelah semua data terkumpul, hasil penelitian berupa: tingkat kesalahan kata per kondisi; ketepatan peran beserta cakupannya; daftar kesalahan informasi penting; dan besarnya perubahan WER. Dengan itu dapat dijelaskan kondisi mana yang memberi hasil lebih baik pada data yang diuji dan kesalahan apa yang masih perlu diperiksa perawat.')
note('Satu baris contoh tidak cukup untuk menyatakan kipas selalu menurunkan akurasi. Analisis seluruh rekaman, laporkan jumlah gagal/tidak dapat dinilai, dan periksa konsistensi antarskenario. Hasil simulasi tidak otomatis berlaku untuk seluruh poli atau IGD.')

newpage('Referensi dan asal rancangan')
p('Tautan berikut dapat dibuka langsung. Sumber ilmiah mendasari cara evaluasi; pemilihan dialog, kipas/AC, jarak, dan durasi ukur merupakan penyesuaian praktis untuk PA. Angka pada contoh tabel adalah ilustrasi buatan, bukan angka yang diambil dari jurnal.')
refs=[
('AssemblyAI — Evaluating Pre-recorded STT models','https://www.assemblyai.com/docs/pre-recorded-audio/evaluations','Sumber rumus WER dan aturan pembandingan dengan transkrip acuan.'),
('AssemblyAI — Speaker Diarization','https://www.assemblyai.com/docs/pre-recorded-audio/label-speakers','Sumber penjelasan pemisahan pembicara. Definisi atribusi perawat/pasien mengikuti naskah PA.'),
('Tran dkk. — Automatic speech recognition performance for digital scribes (AMIA 2022; terbit 2023)','https://scholarlycommons.henryford.com/research_articles/60/','Contoh evaluasi kesalahan kata dan diarization pada percakapan klinis; bukan target angka untuk PA.'),
('Ellis dkk. — WER is Unaware (IWSDS 2026)','https://aclanthology.org/2026.iwsds-1.39/','Dasar memeriksa perubahan makna selain WER. Audit negasi/angka/waktu/ketidakpastian merupakan adaptasi lokal.'),
('Feng dkk. — ASR-GLUE (versi 2022)','https://arxiv.org/html/2108.13048v2','Dasar membandingkan kondisi suara; studi memakai noise dan reverberasi terkontrol. Kipas/AC serta 50/100 cm bukan parameter baku artikel.'),
('NIOSH — Sound Level Meter App','https://www.cdc.gov/niosh/noise/about/app.html','Sumber LAeq, dBA, kalibrasi, dan keterbatasan pengukuran dengan aplikasi.'),
('Naskah Proyek Akhir pengguna','https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit','Sumber rancangan 36 dialog, kondisi rekaman, dan ketepatan atribusi pada kata yang cocok.')]
for title,url,desc in refs:
    link(title,url)
    para=p(desc);para.paragraph_format.space_after=Pt(11)
    for run in para.runs:run.font.size=Pt(10)
head('Sumber lokal contoh dialog dan data yang tersedia')
p('Dialog mual sejak kemarin sore dan tidak muntah diadaptasi dari naskah simulasi fiktif proyek; perlu tinjauan tenaga keperawatan. Arsip uji sintetis sebelumnya hanya menunjukkan keluaran dan waktu STT, belum menyediakan hasil eksperimen manusia atau nilai dBA/SNR. Dokumen ini tidak menghitung ulang arsip itu sebagai hasil utama.')
note('Diakses/diperiksa pada penyusunan panduan 24 Oktober 2026. Satu diagram dibuat khusus untuk menjelaskan rancangan; bukan foto lokasi penelitian. Tidak ada angka hasil utama yang direkayasa.')

'''+src[end:]
src=src.replace("OUT=OUT.with_name('Rancangan-Pengujian-Khusus-STT-PA-Revisi.docx')", "OUT=OUT.with_name('Rancangan-Pengujian-Khusus-STT-PA-Revisi-Diperbarui.docx')")
exec(compile(src,str(ROOT/'.work-uji-pa/revise_stt.py'),'exec'))
