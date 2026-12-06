from pathlib import Path
import sys, json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'docs/.work-speech/lib'))
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont
OUT=ROOT/'Dokumentasi/Pengkajian-PA'
OUT.mkdir(parents=True,exist_ok=True)
ASSET=OUT/'ilustrasi'; ASSET.mkdir(exist_ok=True)
NAVY='#163B50'; TEAL='#187E83'; LIGHT='#EAF3F4'; GRAY='#526675'
font=lambda n,b=False:ImageFont.truetype('C:/Windows/Fonts/'+('calibrib.ttf' if b else 'calibri.ttf'),n)
def diagram(name,title,boxes,footer):
    im=Image.new('RGB',(1800,570),'white');dr=ImageDraw.Draw(im)
    dr.text((45,20),title,font=font(44,True),fill=NAVY)
    n=len(boxes); gap=42; w=(1710-gap*(n-1))/n
    for i,(top,body) in enumerate(boxes):
        x=45+i*(w+gap)
        dr.rounded_rectangle((x,110,x+w,430),radius=20,fill=LIGHT,outline='#BCD5DB',width=3)
        dr.ellipse((x+20,130,x+80,190),fill=TEAL)
        dr.text((x+50,157),str(i+1),anchor='mm',font=font(30,True),fill='white')
        y=212
        for line in top.split('\n'):
            dr.text((x+20,y),line,font=font(31,True),fill=NAVY);y+=38
        y+=13
        for line in body.split('\n'):
            dr.text((x+20,y),line,font=font(27),fill=GRAY);y+=33
        if i<n-1:
            xx=x+w+8;dr.line((xx,280,xx+26,280),fill=TEAL,width=5);dr.polygon([(xx+26,280),(xx+15,271),(xx+15,289)],fill=TEAL)
    for j,line in enumerate(footer.split('\n')):dr.text((45,463+j*38),line,font=font(29),fill=GRAY)
    im.save(ASSET/name)
diagram('alur-pa.png','Dari percakapan menjadi bahan telaah dokter',[
('Dialog','Perawat bertanya\nPasien menjawab'),('STT mentah','Teks + pembicara\nSumber tetap ada'),('Draf LLM','Susun fakta\nTanpa diagnosis'),('Tinjauan','Perawat koreksi\nDokter menelaah')],
'Batas aplikasi: membantu dokumentasi. Pemeriksaan dan keputusan klinis tetap pada tenaga kesehatan.\nTelaah dokter dilakukan di luar aplikasi; ekspor tidak otomatis menjadi rekam medis resmi.')
diagram('siklus-asuhan.png','Satu sesi pengkajian berada di dalam proses asuhan',[
('Pengkajian','Wawancara\n+ pemeriksaan'),('Penalaran\nperawat','Diagnosis\nkeperawatan'),('Perencanaan\ndan tindakan','Tujuan/luaran\n+ intervensi'),('Evaluasi\ndan kaji ulang','Respons pasien\n+ data terbaru')],
'SDKI membantu penetapan diagnosis oleh perawat; SLKI dan SIKI memiliki fungsi berbeda.\nPA membantu pencatatan percakapan pada pengkajian/kaji ulang, bukan mengotomatiskan seluruh asuhan.')
diagram('lintas-waktu.png','Contoh kesinambungan: tiga sesi, tiga catatan',[
('Hari 1 / 08.00','Nyeri 6 dari 10\nData awal'),('Hari 2 / 08.00','Nyeri 4 dari 10\nLaporan terbaru'),('Hari 3 / 08.00','Nyeri 2 dari 10\nLaporan terbaru')],
'Seluruh angka fiktif. Perubahan keluhan bukan bukti pasien sembuh atau siap pulang.\nCatatan lama dipertahankan; pengkajian ulang mengikuti kondisi pasien dan SOP, bukan jadwal contoh ini.')
diagram('uji-terpisah.png','Dua pertanyaan penelitian yang tidak boleh tercampur',[
('Audio acuan','Dialog manusia\n+ kondisi rekaman'),('STT → T0','Bandingkan dengan\ntranskrip manual'),('Input identik','B1: catatan manual\nD0: draf LLM'),('Catatan final','D1: draf disunting\nNilai fakta + waktu')],
'WER menilai T0. Kualitas dokumentasi menilai B1, D0, dan D1.\nT1 (relabel LLM) diarsipkan terpisah sebagai analisis tambahan; bukan hasil STT mentah.')
d=Document();sec=d.sections[0]
sec.page_width=Cm(21);sec.page_height=Cm(29.7)
sec.top_margin=Cm(1.8);sec.bottom_margin=Cm(1.8);sec.left_margin=Cm(2);sec.right_margin=Cm(2)
sec.header_distance=Cm(.7);sec.footer_distance=Cm(.7)
normal=d.styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(11)
normal.paragraph_format.space_after=Pt(7);normal.paragraph_format.line_spacing=1.08
for name,size in [('Title',32),('Heading 1',23),('Heading 2',14),('Subtitle',12)]:
    st=d.styles[name];st.font.name='Calibri';st.font.size=Pt(size);st.font.color.rgb=RGBColor.from_string('163B50')
    st.paragraph_format.space_after=Pt(9)
sec.header.paragraphs[0].text='AI HUB  /  PENGKAJIAN PERAWAT–PASIEN  /  BAHAN BIMBINGAN PA'
sec.header.paragraphs[0].style='Caption'
fp=sec.footer.paragraphs[0];fp.text='25 Oktober 2026  •  Draf untuk tinjauan perawat dan pembimbing     |     '
fp.runs[0].font.size=Pt(8)
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');fp._p.append(fld)
d.core_properties.title='Dialog Pengkajian Perawat–Pasien, SDKI, dan Rancangan Uji STT untuk PA'
d.core_properties.author='Bahan pendamping PA AI Hub'
d.core_properties.subject='Dialog simulasi, data subjektif, kesinambungan asuhan, rekam medis dan evaluasi STT–LLM'
md=[]
def p(t,style=None):
    md.append(t+'\n');return d.add_paragraph(t,style)
def h(t):md.append('## '+t+'\n');d.add_heading(t,2)
def page(t):d.add_page_break();md.append('\n# '+t+'\n');d.add_heading(t,1)
def table(headers,rows,widths=None):
    t=d.add_table(rows=1,cols=len(headers));t.autofit=False
    if widths:
        for col,w in zip(t.columns,widths):col.width=Cm(w)
    for c,txt in zip(t.rows[0].cells,headers):c.text=txt
    for row in rows:
        for c,txt in zip(t.add_row().cells,row):c.text=str(txt)
    for i,row in enumerate(t.rows):
        pr=row._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
        if i==0:pr.append(OxmlElement('w:tblHeader'))
        for j,c in enumerate(row.cells):
            if widths:c.width=Cm(widths[j])
            shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'163B50' if i==0 else ('EEF4F6' if i%2 else 'FFFFFF'));c._tc.get_or_add_tcPr().append(shade)
            for para in c.paragraphs:
                para.paragraph_format.space_after=Pt(5);para.paragraph_format.space_before=Pt(4)
                for r in para.runs:
                    r.font.size=Pt(10)
                    if i==0:r.font.bold=True;r.font.color.rgb=RGBColor(255,255,255)
    md.append('| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |')
    md.extend('| '+' | '.join(str(x).replace('\n','; ') for x in row)+' |' for row in rows);md.append('')
    d.add_paragraph().paragraph_format.space_after=Pt(0)
def fig(name,caption):
    d.add_picture(str(ASSET/name),width=Cm(17));p(caption,'Caption');md.append(f'![{caption}](ilustrasi/{name})\n')
def link(label,url):
    pa=d.add_paragraph();hy=OxmlElement('w:hyperlink');hy.set(qn('r:id'),pa.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True))
    run=OxmlElement('w:r');pr=OxmlElement('w:rPr');co=OxmlElement('w:color');co.set(qn('w:val'),'187E83');pr.append(co);run.append(pr);tx=OxmlElement('w:t');tx.text=label;run.append(tx);hy.append(run);pa._p.append(hy)
    md.append(f'[{label}]({url})\n')

p('DOKUMENTASI PENDAMPING PROYEK AKHIR','Subtitle')
d.add_heading('Dialog Pengkajian\nPerawat–Pasien',0)
p('Keterkaitan dengan SDKI, data subjektif, kesinambungan asuhan, resume medis, dan pengujian STT–LLM','Subtitle')
fig('alur-pa.png','Gambar 1. Alur konseptual PA, dibuat untuk dokumen ini berdasarkan batas proyek [I1–I4].')
h('Tujuan dokumen')
p('Menjelaskan apa yang ditanyakan perawat, data apa yang dapat diambil dari percakapan, bagaimana data itu mendukung dokumentasi, dan apa yang perlu diuji pada sistem. Disertakan dialog fiktif rawat inap, pengkajian ulang, dan rawat jalan beserta contoh catatan yang dapat ditelusuri ke ucapan sumber.')
p('Posisi SDKI: acuan diagnosis keperawatan oleh perawat. Dokumen ini menyiapkan bahan pengkajian pendukung; bukan salinan buku SDKI, instrumen SDKI tervalidasi, atau asuhan keperawatan lengkap.')
p('Versi 1.0 • 25 Oktober 2026\nSemua tokoh, waktu sesi, keluhan, dan angka kasus adalah simulasi. Belum ada hasil eksperimen baru atau validasi perawat atas naskah dialog ini.')

page('1. Jawaban utama untuk konsep PA Anda')
p('Arah PA sudah masuk akal: percakapan perawat–pasien menyediakan informasi pengkajian, STT mengubah ucapan menjadi teks, dan LLM membantu menata fakta. Perawat memeriksa catatan sebelum membagikannya; dokter menggunakan dokumentasi sebagai salah satu bahan pemeriksaan dan penilaian diagnosis. [I1–I4]')
table(['Pernyataan awal','Penjelasan yang lebih tepat'],[
('“Pengkajian masih ditulis manual.”','Masukan teman perawat merupakan temuan awal yang berguna. Catat unit, tanggal, bentuk formulir, dan proses sebenarnya sebelum menyatakan seluruh rumah sakit masih manual.'),
('“Dialog menjadi data subjektif untuk askep.”','Benar untuk pengalaman/keluhan yang dilaporkan pasien. Pertanyaan perawat bukan keluhan; hasil ukur dan observasi harus mempunyai sumber tersendiri. [R4]'),
('“Kalau di poli namanya resume.”','Resume medis rawat jalan memang ada. Namun, catatan pengkajian perawat dan resume medis mempunyai cakupan berbeda; rawat jalan tetap dapat melibatkan asuhan keperawatan. [R3, R6]'),
('“Askep tidak bisa satu hari saja.”','Tidak tepat sebagai larangan mutlak. Asuhan mengikuti episode dan kebutuhan pasien; bisa berlangsung dalam kunjungan singkat atau berhari-hari. Satu dialog tidak boleh diklaim mewakili seluruh proses. [R3, R5]'),
('“Diagnosis untuk BPJS diisi dokter.”','Dalam pedoman INA-CBG, dokter menetapkan/menuliskan diagnosis medis; koder mengodekan diagnosis serta prosedur. Diagnosis keperawatan tetap punya fungsi profesional sendiri. [R2, R3]'),
('“AI membantu diagnosis.”','Dalam PA ini artinya menyiapkan dokumentasi pendukung telaah dokter. AI tidak menyimpulkan diagnosis, menyarankan obat, atau menentukan kelayakan klaim. [I1]')],[5,12])
h('Cara menggunakan dokumen')
p('Bagian 2–5 menjelaskan istilah dan pertanyaan. Bagian 6–9 berisi dialog dan contoh catatan. Bagian 10–14 menjelaskan rekam medis, BPJS, serta pengujian. Bagian 15–18 memuat bahan laporan, validasi, sumber, dan hasil telaah dokumentasi.')

page('2. Pengkajian berada di dalam asuhan')
fig('siklus-asuhan.png','Gambar 2. Posisi bantuan dokumentasi dalam proses asuhan; skema penjelas, bukan algoritma diagnosis. [R3, R5, I1]')
table(['Istilah','Makna dan hubungannya dengan PA'],[
('Pengkajian keperawatan','Pengumpulan dan pemeriksaan data kebutuhan/respons pasien. Wawancara hanya salah satu cara; pemeriksaan fisik, observasi, dan sumber lain tetap diperlukan. [R4]'),
('Asuhan keperawatan (askep)','Proses yang meliputi pengkajian, diagnosis keperawatan, perencanaan, implementasi, dan evaluasi. Dokumentasi mengikuti pekerjaan profesional tersebut. [R3, R5]'),
('SDKI','Standar Diagnosis Keperawatan Indonesia: definisi dan indikator diagnostik. Dipakai perawat dalam penalaran diagnosis; bukan daftar pertanyaan wawancara yang wajib dibaca kata demi kata. [R7]'),
('SLKI dan SIKI','SLKI berkaitan dengan luaran; SIKI berkaitan dengan intervensi keperawatan. Keduanya disebut untuk memperjelas batas; PA ini tidak menghasilkan luaran/intervensi otomatis.'),
('Diagnosis medis','Penilaian dokter terhadap kondisi medis berdasarkan pemeriksaan yang memadai. Tidak dapat disahkan hanya karena draf aplikasi rapi. [R2]'),
('Catatan perkembangan / resume','Catatan perkembangan merekam keadaan/tindakan/respons pada waktu tertentu. Resume merangkum episode pelayanan. Keduanya tidak sama dengan satu transkrip percakapan. [R1, R6]')],[4.5,12.5])
p('Batas durasi tidak ditentukan oleh aplikasi: pengkajian ulang dilakukan sesuai kebutuhan klinis dan SOP. PA boleh meneliti satuan sesi untuk mengukur akurasi dokumentasi, asalkan tidak mengklaim menguji keberhasilan seluruh asuhan atau luaran pasien.')

page('3. Data subjektif, objektif, dan sumber ucapan')
p('Data subjektif berasal dari pengalaman atau informasi yang dilaporkan pasien. Data objektif berasal dari pengukuran atau observasi yang dapat diverifikasi. Nilai berbentuk angka tidak otomatis objektif: “nyeri enam dari sepuluh” tetap laporan subjektif pasien. [R4, R8]')
table(['Contoh fiktif','Cara mencatat','Kesalahan yang harus dicegah'],[
('Pasien: “Mual sejak kemarin sore.”','Pasien melaporkan mual sejak kemarin sore.','Mengubah waktu menjadi tiga hari.'),
('Perawat: “Ada muntah?” Pasien: “Tidak.”','Pasien menyangkal muntah.','Menganggap pertanyaan sebagai gejala positif.'),
('Pasien: “Saya tidak ingat alergi obat.”','Riwayat alergi obat belum diketahui; perlu klarifikasi.','Menulis tidak ada alergi.'),
('Pasien: “Katanya tensi saya tinggi.”','Pasien melaporkan pernah diberi tahu tekanan darahnya tinggi.','Menambahkan angka tekanan darah atau diagnosis baru.'),
('Pasien: “Nyeri enam dari sepuluh.”','Skala nyeri 6/10 menurut pasien pada sesi ini.','Menganggap angka sebagai hasil alat.'),
('Perawat benar-benar mengukur tanda vital.','Catat hasil ukur, waktu, alat/sumber sesuai prosedur resmi.','LLM mengisi tanda vital normal tanpa sumber.'),
('Pasien: “Ibu saya punya gula.”','Riwayat pada ibu pasien sesuai ucapan; istilah perlu klarifikasi.','Memindahkan penyakit keluarga menjadi penyakit pasien.')],[5.3,5.9,5.8])
h('Aturan untuk draf PA')
p('Pertahankan siapa yang menyatakan, kapan keluhan terjadi, penyangkalan, dan ketidakpastian. “Belum ditanyakan”, “tidak disebutkan”, “tidak tahu”, dan “tidak ada” adalah keadaan yang berbeda. Hasil observasi yang tidak terekam tidak boleh dibuat oleh LLM; jika ditambahkan perawat, sumber dan waktu tambahannya harus jelas.')
p('Gunakan dua lapis bukti: transkrip asli untuk menelusuri ucapan, dan catatan hasil tinjauan perawat untuk dokumentasi yang akan dibagikan. Dalam eksperimen, jangan menimpa keluaran mentah dengan koreksi. [I1–I4]')

page('4. Menyesuaikan dialog dengan SDKI')
p('SDKI merupakan rujukan diagnosis keperawatan, sedangkan dialog berikut adalah rancangan pengumpulan data. Cara yang dapat dipertanggungjawabkan ialah mengumpulkan keluhan secara netral, mencatat data yang tersedia dan belum tersedia, lalu meminta perawat memeriksa kecukupannya menggunakan buku SDKI yang sah dan format institusi. [R3, R7]')
h('Status sumber SDKI')
p('Katalog perpustakaan mengonfirmasi buku Tim Pokja SDKI DPP PPNI, edisi 1, tahun 2017, ISBN 978-602-18445-6-4. Katalog bukan isi buku. Teks lengkap SDKI tidak diperoleh dari folder yang ditelaah, sehingga kode, daftar indikator mayor/minor, dan ambang penetapan diagnosis tidak dikutip atau diklaim telah diverifikasi. [R7]')
table(['Bidang data untuk digali','Contoh pertanyaan rancangan','Pemeriksaan oleh perawat'],[
('Keluhan dan kenyamanan','“Apa yang paling mengganggu? Di mana? Sejak kapan?”','Cocokkan data keluhan dengan indikator relevan; jangan menetapkan label dari satu jawaban.'),
('Nyeri','“Seperti apa rasanya? Berapa skalanya? Apa yang memperberat?”','Lengkapi observasi dan penilaian klinis yang dibutuhkan. [R8]'),
('Makan/minum dan mual','“Bagaimana makan dan minumnya? Ada mual atau muntah?”','Kuantitas menurut pasien tetap laporan; pengukuran/observasi dicatat tersendiri.'),
('Aktivitas dan istirahat','“Aktivitas apa yang terganggu? Bagaimana tidurnya?”','Jangan menyamakan keluhan cepat lelah dengan diagnosis tertentu secara otomatis.'),
('Eliminasi','“Ada perubahan buang air kecil atau besar?”','Pertanyaan lanjutan dipilih menurut kebutuhan dan privasi pasien.'),
('Psikososial dan pengetahuan','“Apa yang dikhawatirkan? Apa yang sudah dipahami?”','Jangan mengubah kekhawatiran biasa menjadi diagnosis tanpa pengkajian lengkap.')],[4.1,6.5,6.4])
p('Matriks ini merupakan usulan instrumen PA, bukan pemetaan resmi SDKI. Lembar validasi pada Bagian 16 menyediakan tempat mencatat edisi, halaman, indikator yang relevan, kekurangan data, serta keputusan perawat. Hasil validasi itu menjadi dasar untuk membekukan naskah uji.')

page('5. Panduan pertanyaan: keluhan dan riwayat')
p('Gunakan bahasa sehari-hari, satu pertanyaan setiap giliran, dan beri kesempatan pasien bercerita. Pertanyaan berikut adalah bank rancangan; pilih sesuai konteks, bukan kewajiban menanyakan semuanya dalam setiap rekaman. Dasar pengkajian: [R3, R4, R8].')
table(['Topik','Contoh pertanyaan perawat','Data yang diharapkan'],[
('Pembukaan','“Saya akan menanyakan keluhan agar catatannya tepat. Apakah bersedia?”','Kesiapan berdialog. Persetujuan riset/perekaman dijelaskan terpisah.'),
('Keluhan utama','“Apa yang paling mengganggu Bapak/Ibu saat ini?”','Keluhan menurut prioritas pasien.'),
('Alasan datang / dirawat','“Apa yang membuat Ibu datang hari ini?” atau “Menurut yang Ibu pahami, mengapa Ibu dirawat?”','Alasan menurut pasien; indikasi medis rawat perlu sumber resmi.'),
('Waktu dan perjalanan','“Mulai kapan? Terus-menerus atau hilang timbul? Ada perubahan?”','Awal, durasi, pola, perubahan; jangan mengubah waktu relatif tanpa dasar.'),
('Lokasi dan sifat','“Bagian mana? Seperti apa rasanya? Menjalar ke mana?”','Lokasi, kualitas, penjalaran bila dilaporkan.'),
('Intensitas','“Kalau nol tidak nyeri dan sepuluh nyeri paling berat, sekarang berapa?”','Skala yang dipahami pasien; angka dan waktu tetap terikat sesi.'),
('Pemicu/pereda','“Apa yang membuat lebih terasa? Apa yang membantu?”','Faktor menurut pasien; bukan pembuktian sebab penyakit.'),
('Gejala lain / penyangkalan','“Selain itu, apa yang dirasakan?” Lanjutkan pertanyaan terarah sesuai kebutuhan.','Gejala tambahan, gejala yang disangkal, dan yang belum ditanyakan.'),
('Penyakit dahulu','“Pernah mengalami keluhan serupa? Ada penyakit yang pernah dinyatakan tenaga kesehatan?”','Riwayat menurut pasien; pisahkan dari diagnosis kini.'),
('Obat, alergi, rawat sebelumnya','“Obat apa yang digunakan? Ingat dosisnya? Pernah alergi atau dirawat/operasi?”','Nama/dosis bila diketahui; ketidakpastian ditulis apa adanya.')],[3.6,7.4,6])

page('5.1 Panduan pertanyaan: fungsi dan klarifikasi')
table(['Topik','Contoh pertanyaan','Kegunaan untuk dokumentasi'],[
('Makan dan minum','“Dibanding biasanya, bagaimana makan dan minumnya?”','Perubahan dari kebiasaan; angka takaran hanya jika pasien menyebutkan.'),
('Tidur','“Bagaimana tidur semalam? Apa yang mengganggu?”','Durasi/kualitas menurut pasien serta keluhan penyerta.'),
('Aktivitas','“Apa yang biasanya bisa dilakukan sendiri tetapi sekarang sulit?”','Dampak terhadap fungsi dan kebutuhan bantuan.'),
('Eliminasi','“Ada perubahan buang air kecil atau buang air besar?”','Pola dan perubahan yang dilaporkan.'),
('Riwayat keluarga','“Ada penyakit pada keluarga yang Ibu ketahui?”','Riwayat keluarga tidak dipindahkan menjadi riwayat pasien.'),
('Kekhawatiran dan dukungan','“Apa yang paling dikhawatirkan? Siapa yang membantu di rumah?”','Kebutuhan informasi dan dukungan menurut pasien.'),
('Koreksi angka','“Tadi tiga hari atau dua hari? Yang Ibu maksud mulai kapan?”','Pertahankan koreksi terakhir yang jelas; jangan menebak bila kontradiksi belum selesai.'),
('Konfirmasi ringkasan','“Saya ulang: mual sejak kemarin sore dan tidak muntah. Benar?”','Konfirmasi tidak menggandakan jumlah fakta atau mengubah pemilik keluhan.'),
('Penutup','“Ada yang belum saya catat atau ingin Ibu tanyakan?”','Kesempatan melengkapi dan mengoreksi.')],[3.8,7.4,5.8])
h('Cara menggunakan dalam uji')
p('Pisahkan naskah pengkajian lengkap untuk penjelasan alur dari dialog singkat untuk eksperimen utama. Dialog lengkap pada Bagian 6 tidak dipaksakan selesai dalam target 30–90 detik paket lama. Durasi sebenarnya harus diukur; jika dijadikan bahan utama, versi skenario dan fakta acuan perlu diperbarui sebelum pengambilan data.')
p('Jangan mengarahkan jawaban demi memenuhi indikator diagnosis. Dalam simulasi dua pemeran, pasien boleh bertanya dan perawat boleh menjawab; ini justru menguji atribusi peran. Kondisi gawat bukan kesempatan meneruskan wawancara demi rekaman. Pengambilan data PA menggunakan pemeran dewasa yang sehat dan situasi fiktif.')

page('6. Dialog A: pengkajian awal rawat inap')
p('Kasus A, fiktif. Pasien berkode SIM-A, pemeran dewasa; sesi H1 pukul 08.00. Sudah dijelaskan persetujuan perekaman dan pemrosesan layanan eksternal sebelum sesi simulasi. Tidak ada diagnosis medis atau diagnosis keperawatan yang ditetapkan dalam naskah. Teks ini adalah rancangan pemeran, bukan transkrip hasil STT.')
table(['ID','Peran','Ucapan'],[
('A01','Perawat','Selamat pagi, Bu. Saya akan menanyakan keluhan Ibu untuk melengkapi catatan. Apakah Ibu bersedia?'),
('A02','Pasien','Iya, boleh.'),
('A03','Perawat','Apa yang paling mengganggu Ibu sekarang?'),
('A04','Pasien','Perut bagian atas saya nyeri dan terasa mual.'),
('A05','Perawat','Menurut yang Ibu pahami, apa alasan Ibu dirawat?'),
('A06','Pasien','Kemarin saya datang karena nyerinya mengganggu makan. Saya diminta menginap untuk pemeriksaan lebih lanjut.'),
('A07','Perawat','Nyeri dan mualnya mulai kapan?'),
('A08','Pasien','Nyeri mulai dua hari lalu. Mualnya baru kemarin sore.'),
('A09','Perawat','Seperti apa nyerinya, dan apakah menjalar?'),
('A10','Pasien','Seperti perih di bagian atas perut, tidak menjalar.'),
('A11','Perawat','Nyeri terus-menerus atau hilang timbul? Apa yang membuatnya lebih terasa?'),
('A12','Pasien','Hilang timbul. Kalau terlambat makan terasa lebih perih.'),
('A13','Perawat','Dari nol tidak nyeri sampai sepuluh nyeri paling berat, sekarang berapa?'),
('A14','Pasien','Tujuh... maaf, enam. Sekarang enam dari sepuluh.'),
('A15','Perawat','Ada muntah?'),
('A16','Pasien','Tidak muntah, cuma mual.'),
('A17','Perawat','Apakah Ibu merasa demam?'),
('A18','Pasien','Saya tidak merasa demam.')],[1.1,2.2,13.7])
p('Fokus uji pada halaman ini: lokasi keluhan, dua waktu mulai yang berbeda, negasi, dan koreksi angka 7 → 6. “Tidak merasa demam” tidak boleh menjadi “suhu normal” karena belum ada pengukuran.')

page('6.1 Dialog A: riwayat dan konfirmasi')
table(['ID','Peran','Ucapan'],[
('A19','Perawat','Pernah mengalami keluhan serupa atau punya penyakit yang sudah diketahui?'),
('A20','Pasien','Pernah perih seperti ini sekitar setahun lalu. Saya juga pernah diberi tahu punya tekanan darah tinggi.'),
('A21','Perawat','Ada obat yang biasa diminum?'),
('A22','Pasien','Ada obat tekanan darah setiap pagi, tapi nama dan dosisnya saya tidak ingat.'),
('A23','Perawat','Pernah ada reaksi alergi obat?'),
('A24','Pasien','Saya tidak tahu. Belum pernah diberi tahu kalau punya alergi obat.'),
('A25','Perawat','Pernah operasi atau dirawat sebelumnya?'),
('A26','Pasien','Belum pernah operasi. Pernah dirawat dua tahun lalu, tapi saya tidak ingat nama penyakitnya.'),
('A27','Perawat','Bagaimana makan dan minumnya sejak keluhan ini?'),
('A28','Pasien','Makan cuma sekitar setengah porsi. Minum seperti biasa.'),
('A29','Perawat','Bagaimana tidur dan aktivitasnya?'),
('A30','Pasien','Semalam tidur sekitar empat jam karena perut tidak nyaman. Ke kamar mandi masih bisa sendiri.'),
('A31','Perawat','Ada perubahan buang air kecil atau besar?'),
('A32','Pasien','Buang air kecil seperti biasa. Buang air besar terakhir kemarin, tidak ada keluhan.'),
('A33','Perawat','Apa yang paling Ibu khawatirkan?'),
('A34','Pasien','Saya khawatir keluhannya lama sembuh. Apakah catatan ini nanti dibaca dokter?'),
('A35','Perawat','Catatan akan saya periksa dulu, lalu saya sampaikan kepada dokter sesuai alur pelayanan. Saya konfirmasi, nyeri sekarang enam dari sepuluh dan tidak muntah, benar?'),
('A36','Pasien','Benar, enam dan tidak muntah.')],[1.1,2.2,13.7])
p('A34 tetap ucapan pasien walaupun berbentuk pertanyaan. A35 tetap ucapan perawat walaupun menyebut keluhan. Obat dan alergi belum pasti; sistem tidak boleh melengkapi nama obat, dosis, atau menyatakan tidak ada alergi. Riwayat keluarga belum ditanyakan pada dialog ini.')

page('7. Contoh catatan dari dialog A')
p('Contoh berikut disusun manual untuk menjelaskan keluaran yang diharapkan. Ini bukan keluaran model yang telah diuji. Struktur mengikuti lima kolom pada prompt kode lokal; label sumber di dalam uraian merupakan anjuran pencatatan, bukan klaim ada fitur sitasi otomatis. [I3]')
table(['Kolom aplikasi','Isi contoh yang dapat dipertanggungjawabkan'],[
('ringkasan','Pasien melaporkan nyeri perih hilang timbul di perut bagian atas sejak dua hari lalu, tidak menjalar, skala saat sesi 6/10 setelah koreksi. Mual sejak kemarin sore, menyangkal muntah dan tidak merasa demam. Makan sekitar setengah porsi dan tidur semalam sekitar empat jam. Riwayat serta informasi yang belum pasti dirinci di bawah.'),
('keluhan_utama','Nyeri perut bagian atas disertai mual, menurut pasien (A04).'),
('durasi_gejala','Nyeri sejak dua hari lalu; mual sejak kemarin sore (A08). Waktu kalender tidak dikarang bila tanggal sesi belum tersedia.'),
('riwayat_kesehatan','Pasien pernah mengalami perih serupa sekitar setahun lalu dan pernah diberi tahu memiliki tekanan darah tinggi. Menggunakan obat tekanan darah setiap pagi; nama/dosis tidak diingat. Alergi obat belum diketahui. Belum pernah operasi; pernah dirawat dua tahun lalu, nama penyakit tidak diingat (A20–A26).'),
('hasil_anamnesis','Menurut pasien, datang kemarin karena nyeri mengganggu makan dan diminta menginap untuk pemeriksaan. Nyeri hilang timbul, lebih perih saat terlambat makan; tidak menjalar; skala 6/10; tidak muntah; tidak merasa demam. Makan sekitar setengah porsi, minum seperti biasa, tidur sekitar empat jam, ke kamar mandi mandiri menurut laporan, BAK biasa, BAB terakhir kemarin tanpa keluhan. Pasien khawatir keluhan lama sembuh (A06, A10–A18, A28–A34).')],[3.8,13.2])
h('Data yang masih perlu dilengkapi di luar ekstraksi')
p('Hasil pemeriksaan fisik, tanda vital terukur, hasil laboratorium, diagnosis medis yang terkonfirmasi, validasi obat/alergi, serta pengkajian lain sesuai kebutuhan belum tersedia. Tidak semua kolom pengkajian harus diisi AI. Kelengkapan dokumentasi berarti mencatat fakta yang ada dengan benar, bukan mengarang agar formulir terlihat penuh.')
p('Simpan transkrip A01–A36 berdampingan dengan draf. Perawat memeriksa isi dan dapat mengoreksinya sebelum dibagikan. Data yang ditambahkan dari sumber lain diberi penanda sumber; jangan menyatakannya berasal dari dialog A.')

page('8. Pengkajian ulang: asuhan lintas waktu')
fig('lintas-waktu.png','Gambar 3. Tiga waktu pengkajian fiktif; contoh kesinambungan, bukan bukti efektivitas perawatan.')
table(['Sesi','Contoh dialog singkat','Catatan yang sah'],[
('H2 / 08.00','Perawat: “Dibanding kemarin, bagaimana keluhannya sekarang?”\nPasien: “Masih perih, sekarang empat dari sepuluh. Mual masih ada, tidak muntah. Semalam tidur lima jam.”','Nyeri saat H2 4/10; mual masih ada; tidak muntah; tidur lima jam menurut pasien. Data H1 tidak diganti.'),
('H3 / 08.00','Perawat: “Bagaimana keluhan pagi ini?”\nPasien: “Perihnya dua dari sepuluh. Pagi ini tidak mual. Makan tadi hampir satu porsi.”','Nyeri saat H3 2/10; menyangkal mual pagi ini; makan hampir satu porsi menurut pasien. Tidak otomatis menyatakan seluruh masalah teratasi.')],[3,8,6])
h('Yang masih diperlukan untuk menyebut askep lengkap')
p('Perawat tetap perlu menilai data objektif, menetapkan diagnosis keperawatan sesuai kewenangan, merencanakan luaran/intervensi, mencatat tindakan yang benar-benar dilakukan, dan mengevaluasi respons. Penurunan skala nyeri pada contoh tidak membuktikan efek intervensi tertentu karena tindakan, pemeriksaan, dan perancu tidak dicatat. [R3, R5]')
h('Implikasi untuk PA')
p('Unit utama pengujian tetap satu sesi/rekaman. Jika sesi berurutan diteliti, gunakan ID kasus, ID sesi, dan waktu berbeda pada lembar penelitian; jangan menyebut tiga sesi sebagai tiga pasien. Pengaitan episode otomatis dan tren klinis belum dinyatakan sebagai fitur aplikasi. Contoh ini dapat dipakai untuk uji tambahan ketepatan waktu tanpa mengubah rancangan 36 rekaman utama.')

page('9. Dialog B: kunjungan rawat jalan')
p('Kasus B, fiktif, tidak berkaitan dengan kasus A. Pasien SIM-B datang ke poli; persetujuan simulasi telah diperoleh. Tujuannya memperlihatkan catatan pengkajian pada satu kunjungan, bukan membuat resume medis lengkap. [R6]')
table(['ID','Peran','Ucapan'],[
('B01','Perawat','Apa yang membuat Bapak datang hari ini?'),
('B02','Pasien','Batuk sejak tiga hari lalu, terutama malam.'),
('B03','Perawat','Batuknya berdahak atau tidak?'),
('B04','Pasien','Tidak berdahak.'),
('B05','Perawat','Ada sesak napas atau merasa demam?'),
('B06','Pasien','Tidak sesak dan tidak merasa demam.'),
('B07','Perawat','Apakah tidurnya terganggu?'),
('B08','Pasien','Iya, semalam dua kali terbangun karena batuk.'),
('B09','Perawat','Sudah minum obat? Ada riwayat alergi obat?'),
('B10','Pasien','Belum minum obat untuk batuk ini. Kalau alergi obat saya tidak tahu.'),
('B11','Perawat','Ada riwayat penyakit yang pernah dinyatakan tenaga kesehatan?'),
('B12','Pasien','Saya pernah diberi tahu punya asma waktu kecil. Setelah dewasa belum pernah diperiksa lagi untuk itu.'),
('B13','Perawat','Saya catat batuk tiga hari, tanpa dahak, tidak sesak, dan tidak merasa demam. Benar?'),
('B14','Pasien','Benar.')],[1.1,2.2,13.7])
h('Contoh ringkasan pengkajian')
p('Pasien melaporkan batuk terutama malam sejak tiga hari lalu, tanpa dahak, menyangkal sesak dan tidak merasa demam. Terbangun dua kali semalam karena batuk. Belum menggunakan obat untuk keluhan batuk ini; riwayat alergi obat belum diketahui. Pasien melaporkan pernah diberi tahu memiliki asma ketika kecil dan belum diperiksa lagi untuk hal tersebut setelah dewasa.')
p('Catatan ini tidak menyatakan asma kambuh, infeksi, suhu normal, atau terapi. Resume medis rawat jalan memerlukan informasi pelayanan lain sesuai pemeriksaan dan format institusi, termasuk diagnosis/tindakan bila relevan. Menamai ekspor “resume” tidak membuat isinya otomatis lengkap atau terautentikasi.')

page('10. Rekam medis, diagnosis, dan BPJS')
p('Dokumentasi diperlukan untuk kesinambungan pelayanan, mutu, dan pertanggungjawaban. Permenkes 24/2022 mengatur pencatatan klinis yang lengkap dan jelas serta identitas, waktu, dan autentikasi tenaga pemberi pelayanan; catatan lintas profesi disusun terintegrasi. Draf AI atau DOCX yang diekspor belum otomatis memenuhi seluruh persyaratan rekam medis elektronik. [R1, Pasal 16–17]')
table(['Istilah / pelaku','Fungsi yang perlu dibedakan'],[
('Diagnosis keperawatan / perawat','Menilai respons/kebutuhan keperawatan berdasarkan pengkajian dan standar profesi. Tidak hilang kepentingannya hanya karena pengodean klaim memakai diagnosis medis. [R3, R7]'),
('Diagnosis medis / dokter','Dalam pedoman INA-CBG, dokter bertanggung jawab menegakkan dan menuliskan diagnosis utama/sekunder serta tindakan dan resume medis. [R2, Lampiran Bab I.C]'),
('ICD-10 / koder','Klasifikasi diagnosis. Pedoman INA-CBG yang dirujuk menyebut versi 2010; koder menerjemahkan dokumentasi dokter ke kode dan mengklarifikasi ketidaksesuaian. [R2]'),
('ICD-9-CM / koder','Dalam pedoman tersebut digunakan untuk tindakan/prosedur, versi 2010. Jangan menyamakannya dengan SDKI atau kode diagnosis keperawatan. [R2]'),
('INA-CBG / pembiayaan','Pengelompokan kasus untuk pembayaran di FKRTL berdasarkan kodifikasi diagnosis dan prosedur. Bukan nama diagnosis, bukan kegiatan AI menentukan penyakit, dan tidak mewakili semua skema pembayaran JKN. [R2]'),
('Verifikator BPJS','Memeriksa kelengkapan serta kesesuaian berkas klaim menurut ketentuan. Ini berbeda dari dokter menelaah dokumentasi untuk keperluan klinis. [R2]')],[4.8,12.2])
p('Rumusan yang tepat: dokumentasi pengkajian perawat dapat mendukung informasi pelayanan, tetapi tidak menggantikan diagnosis medis, resume dokter, pengodean, atau verifikasi klaim. PA tidak menguji peningkatan pembayaran atau penurunan penolakan klaim.')
p('Catatan standar: ICD-10 merupakan klasifikasi penyakit internasional; ICD-9-CM adalah modifikasi klinis yang dipakai sesuai aturan setempat, termasuk bagian prosedur pada pedoman INA-CBG. Jangan menyebut keduanya sebagai versi paling baru yang berlaku seragam di seluruh negara. [R2, R9]')
p('Status diperiksa 25 Oktober 2026: JDIH menandai Permenkes 26/2021 berlaku. Ada pemberitaan 15 September 2026 tentang persiapan pergeseran menuju iDRG; dokumen ini tidak menyimpulkan bahwa iDRG telah berlaku menyeluruh. Aturan operasional saat penerapan perlu dicocokkan kembali. [R2, R10]')

page('11. Posisi PA dan kesesuaian sistem')
p('Judul acuan proyek: “Pengembangan Aplikasi Mobile untuk Otomatisasi Dokumentasi Percakapan Perawat-Pasien sebagai Pendukung Verifikasi Diagnosis Pasien Menggunakan Speech-to-Text dan Large Language Model.” Bentuk judul pada naskah Drive mempunyai urutan frasa yang berbeda; dokumen ini tidak mengubah judul resmi. [I1, I2]')
table(['Di dalam PA','Di luar klaim penelitian ini'],[
('Merekam percakapan perawat–pasien.','Dikte dokter, percakapan dokter, atau autentikasi biometrik suara.'),
('Menilai transkripsi dan atribusi peran.','Mendiagnosis penyakit dari suara atau menggantikan pemeriksaan.'),
('Menyusun draf dari fakta transkrip.','Menghasilkan diagnosis, obat, atau tindakan klinis otomatis.'),
('Perawat memeriksa dan menyunting draf.','Menganggap keluaran model langsung sah menjadi rekam medis.'),
('Membagikan catatan untuk telaah dokter di luar aplikasi.','Akun dokter dan status verifikasi diagnosis di dalam aplikasi.'),
('Menguji kualitas catatan dan waktu kerja.','Mengklaim askep lengkap, efektivitas terapi, atau keberhasilan klaim BPJS.')],[8.5,8.5])
h('Yang didukung kode dan dokumentasi saat ditelaah')
p('Prompt lokal memakai lima kolom: ringkasan, keluhan_utama, durasi_gejala, riwayat_kesehatan, dan hasil_anamnesis. Engine STT percakapan adalah AssemblyAI; relabel berbasis LLM merupakan tahap berbeda. Mode penelitian lokal memiliki pencatatan tahap dan pilihan konfigurasi LLM, tetapi versi APK dan kesiapan pengujian harus dibuktikan pada pilot perangkat. [I3, I4]')
p('Nama “Bot BPJS” adalah nama modul, bukan bukti integrasi klaim. Anamnesis Terpandu menggunakan pertanyaan TTS sistem sehingga tidak digabung sebagai suara perawat asli pada dataset inti. Papan Komunikasi merupakan pelengkap yang pengujiannya berbeda. [I1, I5]')
h('Makna “pendukung verifikasi diagnosis”')
p('Dokter menerima informasi yang telah ditinjau perawat, mencocokkannya dengan pemeriksaan dan data lain, lalu membuat penilaian klinis sesuai kewenangan. Tidak ada “diagnosis buatan AI” yang tinggal disetujui dokter. Eksperimen PA mengukur kualitas dokumentasi pendukung, bukan ketepatan keputusan dokter.')

page('12. Apa yang diuji pada STT?')
fig('uji-terpisah.png','Gambar 4. Pemisahan evaluasi komponen dan manfaat dokumentasi. Definisi lokal mengikuti [I2–I4]; dasar evaluasi klinis [R11–R13].')
table(['Pertanyaan','Data pembanding','Ukuran hasil'],[
('Seberapa tepat kata dikenali?','Audio asli → transkrip manual vs T0 mentah.','WER; jumlah substitusi, penghapusan, sisipan, dan kata acuan.'),
('Siapa yang mengucapkan?','Label perawat/pasien acuan vs label T0.','Ketepatan atribusi peran pada kata yang cocok; laporkan cakupan.'),
('Apakah informasi penting berubah?','Fakta acuan dari audio vs T0.','Kesalahan negasi, angka, satuan, waktu, lokasi, ketidakpastian, dan pemilik riwayat.'),
('Apakah kondisi rekaman berpengaruh?','Pasangan skenario/pemeran pada C0, C1, C2.','Selisih WER dalam poin persentase; jumlah gagal dan pasangan valid.'),
('Apakah LLM membantu dokumentasi?','Masukan T0 identik, B1 vs D1; nilai D0 tersendiri.','Kelengkapan, kesesuaian isi, konsistensi faktual, dan waktu kerja.')],[5,6,6])
p('WER bukan ukuran diagnosis atau ringkasan. Ringkasan sengaja mengubah susunan dan jumlah kata. Perbaikan ejaan oleh LLM tidak boleh disebut peningkatan akurasi STT mentah tanpa evaluasi terpisah. [I4, R11–R13]')
p('Acuan berasal dari apa yang benar-benar terdengar, bukan menyalin naskah pemeran. Dua penyusun mendengarkan secara independen, menyelesaikan perbedaan, dan menyimpan batas tuturan serta label peran. Ujaran yang tidak dapat dipastikan ditandai; jangan menebak demi membuat acuan lengkap.')

page('12.1 Kondisi rekaman dan sampel')
table(['Kode','Pelaksanaan rancangan yang sudah ada','Batas kesimpulan'],[
('C0 — tenang','Ruang latihan tenang; mikrofon HP sekitar 50 cm; suara percakapan biasa.','Acuan praktis, bukan standar universal ruangan klinis.'),
('C1 — gangguan latar','Posisi sama; satu sumber kipas atau AC dengan setelan/posisi tetap.','Tidak mewakili seluruh kebisingan IGD; hindari hembusan langsung ke mikrofon.'),
('C2 — jauh dan pelan','Sekitar 100 cm; pemeran pasien berbicara lebih pelan dengan nyaman; latar kembali tenang.','Mengubah dua faktor sekaligus; bukan bukti efek jarak saja.')],[3.8,7.2,6])
p('Rancangan inti tetap 12 skenario × 3 kondisi = 36 rekaman, tiga pasangan pemeran, ditambah enam rekaman latihan yang dipisahkan. Ini rancangan praktis yang perlu ditinjau pembimbing, bukan 36 pasien atau ukuran sampel yang telah dihitung daya statistiknya. Dialog A dan B dalam dokumen ini adalah bahan tambahan, tidak otomatis menggantikan S01–S12. [I4]')
h('Data kondisi yang dicatat')
p('Catat kode rekaman/skenario/pemeran, tanggal, perangkat, format audio, jarak mulut masing-masing pemeran ke mikrofon, durasi aktual, keadaan ruangan, sumber bising, bahasa, dan urutan kondisi. Bila kebisingan tidak diukur, tulis “tidak diukur”; jangan mengisi perkiraan sebagai angka pengukuran.')
p('dBA menyatakan tingkat suara berbobot A. LAeq merangkum energi tingkat suara selama interval tertentu. SNR membandingkan daya ucapan dan bising; SNR bukan hasil pengurangan sembarang dua bacaan dBA. Alat, kalibrasi, posisi, dan interval pengukuran perlu dicatat jika metrik akustik digunakan. [I4, R14]')
h('Tambahan per tuturan')
p('Analisis setiap giliran di dalam dialog tetap dapat dilakukan tanpa membuat eksperimen baru. Klip terisolasi untuk tempo, durasi, atau campur bahasa adalah uji komponen tambahan dengan konfigurasi tersendiri. Tidak perlu menjalankan seluruh paket 144 klip dan 32 turunan noise bila tidak dibutuhkan pertanyaan penelitian. Jangan mencampurkan data satu penutur, suara sintetis, dan dialog manusia dalam satu hasil utama. [I4]')

page('12.2 Contoh hitungan dan pemeriksaan makna')
h('Contoh WER yang mudah diperiksa')
p('Referensi fiktif: “saya tidak muntah sejak kemarin”.\nHipotesis STT fiktif: “saya muntah sejak kemarin”.\nN = 5 kata, S = 0, D = 1, I = 0. WER = (0 + 1 + 0) / 5 × 100% = 20%. Hilangnya satu kata “tidak” membalik makna. Ini ilustrasi, bukan hasil PA.')
p('Untuk kumpulan rekaman, WER micro = 100 × Σ(S + D + I) / ΣN. Normalisasi diterapkan sama pada acuan dan hipotesis: huruf, tanda baca, angka, serta kata pengisi ditentukan sebelum penilaian. Jangan menghapus negasi atau membetulkan STT diam-diam. WER dapat melebihi 100% bila sisipan sangat banyak. [I4, R15]')
h('Atribusi peran')
p('KA = 100 × kata cocok dengan peran benar / seluruh kata cocok yang dapat diberi label acuan. Ilustrasi: 18 dari 20 kata cocok berlabel benar → KA 90%. Jika referensi mempunyai 25 kata, cakupan penilaiannya 20/25 = 80%. Tampilkan kedua angka. Ini bukan diarization error rate (DER) berbasis waktu. [I2, I4]')
table(['Perubahan keluaran fiktif','Kategori','Penilaian'],[
('“Tidak muntah” → “muntah”','Negasi','Salah; arti dibalik.'),
('“Tujuh, maaf enam” → “tujuh”','Koreksi angka','Transkrip perlu mempertahankan ucapan koreksi; fakta akhir yang dimaksud adalah enam.'),
('“Tidak tahu alergi” → “tidak ada alergi”','Ketidakpastian','Salah; belum diketahui tidak sama dengan negatif.'),
('“Mual kemarin sore” → “mual dua hari”','Waktu','Salah; durasi nyeri dan mual tertukar.'),
('Pertanyaan pasien diberi label perawat','Atribusi','Salah walaupun seluruh kata benar.'),
('Draf menambahkan “suhu normal”','Klaim tanpa sumber','Kesalahan dokumentasi; tidak dibuktikan audio.')],[7,3.5,6.5])
p('Laporkan tingkat kesalahan per kategori dengan penyebut: misalnya jumlah negasi salah dibagi jumlah negasi acuan yang dapat dinilai. Nilai dampak klinis memerlukan penilai berkompeten. Tidak ada kata cocok → KA tidak dapat dihitung; gagal API tanpa hipotesis → WER N/A dan dicatat sebagai kegagalan.')

page('13. Menguji manfaat LLM secara adil')
p('Baseline utama PA bukan tulisan tangan saat wawancara. Baseline adalah perawat menyusun catatan dari STT tanpa LLM; proposed adalah perawat menyunting draf LLM dari STT yang sama. Dengan demikian, perbandingan menilai manfaat tambahan LLM. Untuk mengklaim penghematan dibanding pencatatan manual saat pelayanan, diperlukan kelompok pembanding berbeda yang belum menjadi rancangan inti. [I2, I4]')
table(['Tahap','Apa yang disimpan/dinilai'],[
('T0','Transkrip mentah dan label awal. Input/hash dibekukan dan sama untuk kedua kondisi.'),
('T1','Hasil relabel LLM jika dilakukan; analisis tambahan terpisah.'),
('B1','Catatan final yang disusun perawat dari T0 tanpa draf LLM.'),
('D0','Draf LLM awal sebelum penyuntingan; kesalahannya tetap dinilai.'),
('D1','Catatan final setelah perawat menyunting D0.')],[2.5,14.5])
table(['Ukuran','Definisi operasional PA'],[
('Kelengkapan','Fakta relevan acuan yang tercakup benar / seluruh fakta relevan acuan × 100%.'),
('Konsistensi faktual','Klaim faktual keluaran yang didukung / seluruh klaim faktual keluaran × 100%. Pisahkan kontradiksi dan tambahan tanpa sumber.'),
('Kesesuaian isi','Rubrik 0–3: 3 fakta inti terjaga tanpa tambahan; 2 kekurangan minor; 1 fakta inti hilang/makna berubah; 0 tidak dapat dipakai atau mengarang fakta inti.'),
('Waktu','Catat waktu STT, LLM, kerja perawat, dan total secara terpisah. Waktu kerja mencakup membaca dan koreksi.')],[4,13])
p('Dua penilai menilai keluaran berkode tanpa label kondisi; simpan skor independen sebelum konsensus. Satu penyusun tidak melihat rekaman identik pada kedua kondisi. Akses mendengarkan ulang audio harus setara. Rencana 72 tugas bukan 72 sampel independen; skenario, pemeran, dan penyusun menimbulkan pengelompokan. [I4]')
p('Contoh: dari empat fakta acuan, tiga tercakup benar → kelengkapan 75%. Jika draf mempunyai lima klaim, tiga didukung, satu bertentangan, satu tanpa sumber → konsistensi 60%. Angka ini buatan. Draf kosong dengan acuan berisi fakta: kelengkapan 0%, konsistensi N/A. [R12, R13; rumus operasional lokal I4]')

page('14. Pelaksanaan dan bentuk hasil')
table(['Urutan','Pekerjaan dan bukti yang disiapkan'],[
('1. Tinjau naskah','Perawat menilai kewajaran pertanyaan dan fakta; cocokkan kebutuhan pengkajian dengan SDKI serta formulir unit. Pembimbing menetapkan rancangan akhir.'),
('2. Pilot manusia','Coba dialog dua pemeran; pastikan audio, T0, label, draf, edit, dan ekspor benar-benar dapat dibuka kembali.'),
('3. Bekukan konfigurasi','Catat commit/versi APK aktual, model STT/LLM, prompt/hash, bahasa, jalur layanan, format, perangkat, aturan retry dan normalisasi.'),
('4. Rekam data utama','Urutan kondisi diseimbangkan. Pemeran menyetujui perekaman dan pemrosesan eksternal; simpan berkas audio persis yang dikirim beserta hash.'),
('5. Buat acuan','Dua penyusun mentranskripsi audio, memberi waktu/peran dan fakta acuan. Koreksi naskah tidak menggantikan bukti audio.'),
('6. Ukur STT dan catatan','Hitung T0 vs acuan; lakukan penugasan B1/D0/D1 dan penilaian buta. Simpan semua kegagalan/retry.'),
('7. Laporkan','Tabel per kondisi, pembilang/penyebut, jumlah gagal, contoh error, waktu dan keterbatasan. Hindari klaim klinis yang tidak diukur.')],[3.2,13.8])
h('Format hasil minimum — belum diisi hasil')
table(['Kondisi','Dinilai/total','S / D / I / N','WER','KA + cakupan','Gagal'],[
('C0','—','—','—','—','—'),('C1','—','—','—','—','—'),('C2','—','—','—','—','—')],[2,2.6,4.1,2,4.3,2])
p('Tanda “—” berarti belum diukur. Hasil akhir yang dicari adalah pola kesalahan kata/peran/fakta pada kondisi yang diuji serta kualitas dan waktu dokumentasi. Kesimpulan “lebih cepat” harus disertai kualitas; lebih cepat tetapi lebih banyak klaim salah bukan keberhasilan tanpa syarat.')
p('Pisahkan pengujian fungsi: izin mikrofon ditolak, jaringan terputus, LLM gagal, edit/ekspor/buka ulang, dan pembatasan akses sesi. Pengujian tersebut tidak digabung ke WER. Arsip privat tidak memuat API key; repo dan contoh publik tidak berisi data pasien nyata. [I1, I4]')

page('15. Teks yang dapat disesuaikan untuk laporan')
h('Latar belakang')
p('“Masukan awal dari seorang perawat menunjukkan bahwa pengkajian mencakup keluhan utama, alasan datang atau dirawat, riwayat penyakit, dan informasi kebutuhan pasien yang kemudian didokumentasikan. Masukan ini perlu dikonfirmasi melalui observasi atau wawancara pada unit studi kasus. Penelitian ini mengembangkan bantuan dokumentasi percakapan perawat–pasien menggunakan STT dan LLM, dengan mempertahankan transkrip serta pemeriksaan hasil oleh perawat.”')
h('Hubungan dengan SDKI')
p('“Informasi dari wawancara merupakan bagian dari data pengkajian yang dapat mendukung penalaran keperawatan. SDKI digunakan oleh perawat sebagai acuan diagnosis keperawatan, bukan sebagai perintah agar LLM menetapkan diagnosis. Instrumen percakapan ditinjau tenaga keperawatan dengan memperhatikan kebutuhan data, indikator yang relevan, dan format institusi. Penetapan diagnosis keperawatan dan penyusunan asuhan lengkap berada di luar otomasi yang dievaluasi.” [R3, R7]')
h('Batas keluaran dan peran dokter')
p('“Aplikasi menghasilkan draf dokumentasi pengkajian, bukan diagnosis atau resume medis resmi yang terisi otomatis. Perawat meninjau draf, memperbaiki kesalahan, dan membagikannya sebagai bahan telaah dokter di luar aplikasi. Penggunaan istilah pendukung verifikasi diagnosis mengacu pada penyediaan informasi yang dapat ditelusuri sumbernya; dokter tetap melakukan penilaian berdasarkan pemeriksaan dan data klinis lain.” [I1–I3]')
h('Metodologi')
p('“Evaluasi memisahkan kualitas transkripsi dari manfaat penyusunan dokumentasi. Transkrip STT mentah dibandingkan dengan acuan manual dari audio untuk menghitung WER, atribusi peran, dan kesalahan informasi penting. Selanjutnya, catatan yang disusun dari STT tanpa LLM dibandingkan dengan catatan hasil penyuntingan draf LLM pada masukan serta format yang sama. Keluaran dinilai dari kelengkapan, kesesuaian isi, konsistensi faktual, dan waktu penyelesaian. Semua contoh menggunakan simulasi, sedangkan hasil eksperimen hanya diisi setelah pengukuran.” [I2, I4]')
h('Kalimat tentang klaim')
p('“Dokumentasi keperawatan dapat menjadi informasi pendukung pelayanan. Dalam pedoman INA-CBG, diagnosis medis dan resume menjadi tanggung jawab dokter, sedangkan pengodean mengikuti aturan oleh koder. Penelitian tidak melakukan pengodean otomatis atau menilai keberhasilan klaim.” [R2]')
p('Teks di atas adalah usulan redaksi. Sesuaikan jumlah sampel, lokasi, waktu, versi aplikasi, dan status validasi dengan fakta pelaksanaan; jangan mengganti istilah “rancangan” menjadi “hasil” sebelum ada data.')

page('16. Lembar validasi perawat dan pembimbing')
p('Status awal: BELUM DIVALIDASI. Isi setelah perawat/dosen keperawatan menelaah dialog dengan buku SDKI yang digunakan institusi. Tidak ada tanda tangan atau persetujuan yang dibuat dalam dokumen ini.')
table(['Identitas telaah','Isian'],[
('Nama/kualifikasi penilai','........................................................................................'),
('Unit / institusi / tanggal','........................................................................................'),
('Versi dialog dan formulir unit','........................................................................................'),
('Buku SDKI: edisi / cetakan / tahun','........................................................................................'),
('Bagian / halaman yang diperiksa','........................................................................................')],[6,11])
table(['Aspek','Keputusan / catatan penilai'],[
('Wajar untuk pengkajian perawat–pasien?','Layak / perlu revisi / tidak layak: ........................................'),
('Pertanyaan netral dan tidak mengarahkan?','........................................................................................'),
('Data subjektif vs objektif sudah jelas?','........................................................................................'),
('Indikator SDKI relevan dan data yang belum cukup?','Tuliskan indikator/halaman yang benar-benar diperiksa; jangan menilai diagnosis hanya dari naskah: ............................'),
('Fakta acuan dan koreksi/negasi tepat?','........................................................................................'),
('Kesesuaian rawat inap/rawat jalan?','........................................................................................'),
('Durasi dan bahasa realistis?','........................................................................................'),
('Keputusan versi naskah untuk pilot','........................................................................................')],[7,10])
h('Konfirmasi lapangan untuk masukan teman perawat')
p('Catat apakah dokumentasi ditulis di kertas, diketik, atau campuran; nama formulir yang digunakan; kapan pengkajian ulang; siapa yang membaca catatan; bagaimana resume disusun; bagian yang sering perlu dikoreksi; dan apakah dokumentasi ganda benar-benar terjadi. Minta contoh format kosong atau tersamarkan melalui prosedur institusi, tanpa menyalin data pasien nyata ke repo.')
p('Bahan ini cukup untuk memulai diskusi. Kesesuaian langsung dengan halaman/indikator SDKI serta kebutuhan rumah sakit belum boleh dinyatakan final sebelum lembar ini diselesaikan.')

page('17. Referensi: keperawatan dan rekam medis')
p('Sumber daring diperiksa 25 Oktober 2026. Nomor [R] menunjuk sumber eksternal; [I] menunjuk bahan proyek. Tautan berwarna dapat diklik. Ringkasan tidak menggantikan buku atau ketentuan asli.')
refs1=[
('R1','Kementerian Kesehatan RI (2022). Permenkes 24/2022 tentang Rekam Medis. Fokus Pasal 16–17; pencatatan, identitas/waktu/autentikasi dan integrasi. Teks juga dibaca pada 01.pdf di Drive.','https://jdih.kemkes.go.id/documents/peraturan-menteri-kesehatan-nomor-24-tahun-2022'),
('R2','Kementerian Kesehatan RI (2021). Permenkes 26/2021 tentang Pedoman INA-CBG. Lampiran Bab I.C dan Bab II; peran dokter/koder/verifikator, kodifikasi dan pengelompokan. Status JDIH: berlaku saat pemeriksaan.','https://jdih.kemkes.go.id/documents/peraturan-menteri-kesehatan-nomor-26-tahun-2021'),
('R3','Kementerian Kesehatan RI (2020). KMK HK.01.07/Menkes/425/2020, Standar Profesi Perawat. Dasar profesi dan proses keperawatan; bukan salinan SDKI.','https://jdih.kemkes.go.id/documents/keputusan-menteri-kesehatan-nomor-hk0107menkes4252020'),
('R4','Open RN. Nursing Fundamentals 2e, §4.3 Assessment. Data subjektif/objektif dan pengkajian. Buku ajar terbuka, bukan regulasi Indonesia.','https://wtcs.pressbooks.pub/nursingfundamentals/chapter/4-3-assessment/'),
('R5','Open RN. Nursing Fundamentals 2e, §4.8 Evaluation. Evaluasi respons terhadap luaran serta penyesuaian rencana berdasarkan pengkajian ulang.','https://wtcs.pressbooks.pub/nursingfundamentals/chapter/4-8-evaluation/'),
('R6','Kementerian Kesehatan RI. SATUSEHAT Platform, Resume Medis – Rawat Jalan. Struktur data pelayanan dan resume; bukan bukti aplikasi PA telah terintegrasi.','https://satusehat.kemkes.go.id/platform/docs/id/interoperability/rme-rawat-jalan/'),
('R7','Tim Pokja SDKI DPP PPNI (2017). Standar Diagnosis Keperawatan Indonesia: Definisi dan Indikator Diagnostik, edisi 1. ISBN 978-602-18445-6-4. Identitas bibliografi diverifikasi melalui katalog Poltekkes Kemenkes Semarang; isi lengkap buku belum diperiksa.','https://library.poltekkes-smg.ac.id/opac/index.php?id=3279&p=show_detail'),
('R8','Open RN. Nursing Fundamentals 2e, §11.5 Applying the Nursing Process. Pengkajian nyeri dan perbedaan laporan subjektif dengan observasi.','https://wtcs.pressbooks.pub/nursingfundamentals/chapter/11-5-applying-the-nursing-process/'),
]
for rid,desc,url in refs1:p(f'[{rid}] {desc}');link('Buka sumber '+rid,url)

page('17.1 Referensi: pengodean dan evaluasi')
refs2=[
('R9','Centers for Medicare & Medicaid Services. ICD-10-PCS Reference Manual (2007), latar penggantian ICD-9-CM Volume 3 di Amerika Serikat. Hanya menjelaskan konteks klasifikasi prosedur; aturan Indonesia mengacu R2.','https://www.cms.gov/medicare/coding/icd9providerdiagnosticcodes/downloads/pcs2007refman.pdf'),
('R10','ANTARA (15 September 2026). Kemenkes siapkan pergeseran pembiayaan JKN dari INA-CBGs ke IDRG. Laporan pernyataan Kemenkes, bukan regulasi atau bukti penerapan menyeluruh.','https://www.antaranews.com/berita/5742285/kemenkes-siapkan-pergeseran-pembiayaan-jkn-dari-ina-cbgs-ke-idrg'),
('R11','Tran, B. D., dkk. (AMIA 2022; terbit 2023). Automatic speech recognition performance for digital scribes: a performance comparison between general-purpose and specialized models tuned for patient-clinician conversations. Dasar pemisahan evaluasi transkripsi/atribusi; bukan target angka PA.','https://scholarlycommons.henryford.com/research_articles/60/'),
('R12','Ben Abacha, A., dkk. (2023). An Investigation of Evaluation Methods in Automatic Medical Note Generation. Findings of ACL, 2575–2588. DOI 10.18653/v1/2023.findings-acl.161. Dasar penilaian catatan berbasis isi/fakta.','https://aclanthology.org/2023.findings-acl.161/'),
('R13','Asgari, E., dkk. (2025). A framework to assess clinical safety and hallucination rates of LLMs for medical text summarisation. npj Digital Medicine 8, 274. DOI 10.1038/s41746-025-01670-7. Dasar perhatian pada penghilangan/penambahan fakta; bukan validasi rubrik PA.','https://www.nature.com/articles/s41746-025-01670-7'),
('R14','CDC/NIOSH (2024). Sound Level Meter App. Penjelasan LAeq, pembobotan, kalibrasi, dan batas verifikasi alat/aplikasi. SNR dan rancangan kondisi mengikuti protokol lokal I4; aplikasi NIOSH bukan alat yang dinyatakan sudah dipakai pada PA.','https://www.cdc.gov/niosh/noise/about/app.html'),
('R15','NIST. Speech Recognition Scoring Toolkit (SCTK). Perangkat scoring dan alignment; sumber dasar evaluasi kata, bukan ambang kelulusan klinis.','https://github.com/usnistgov/SCTK'),
('R16','Kementerian Kesehatan RI (2025). Permenkes 13/2025 tentang Pengelolaan Sumber Daya Manusia Kesehatan. Status dan pencabutan regulasi lama diperiksa; jangan mengutip Permenkes 26/2019 sebagai landasan yang masih berlaku.','https://jdih.kemkes.go.id/documents/peraturan-menteri-kesehatan-nomor-13-tahun-2025')]
for rid,desc,url in refs2:p(f'[{rid}] {desc}');link('Buka sumber '+rid,url)

page('18. Sumber proyek dan temuan penyelarasan')
table(['ID / bahan','Yang dipakai dalam dokumen ini'],[
('I1 — AGENTS.md dan keputusan proyek','Objek perawat–pasien, AI tidak menetapkan diagnosis, transkrip tetap tersedia, privasi, dokter di luar aplikasi.'),
('I2 — PROYEK AKHIR di Drive','Naskah utama, metadata perubahan 22 Oktober 2026: baseline/proposed, 12 skenario/3 kondisi, rumus atribusi berdasarkan kata cocok, dan batas klaim.'),
('I3 — kode sumber lokal','app/lib/services/bpjs_service.dart: prompt lima kolom; assemblyai_service.dart: transkripsi/label. Pembacaan saja, kode tidak diubah. HEAD 89704d3; ada perubahan kerja lokal sehingga bukan konfigurasi eksperimen beku.'),
('I4 — protokol lokal dan DOCX 24 Oktober','PENGUJIAN-SPEECH-REALISTIS; RANCANGAN-UJI-STT-PER-KALIMAT-DAN-BOT-BPJS; PANDUAN-PENGAMBILAN-DATA-BOT-BPJS; PAKET-UJI-PA/README; dua DOCX panduan eksperimen dan rancangan STT Revisi.'),
('I5 — konsep dan progres','Dokumen macam speech di Drive; Progres 1/2; PEMETAAN-SPEECH-KE-SISTEM; SPEECH-PERAWAT-DOKTER-DAN-KESELARASAN-JUDUL; telaah 20 Oktober; PRD terkait.')],[5.1,11.9])
link('Folder bahan PA pengguna','https://drive.google.com/drive/folders/1ixe66yaAqCGxh3TUnGXnXTcFlqQuiuiw')
link('Naskah PROYEK AKHIR yang dibaca','https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit')
h('Perbedaan yang perlu diingat')
p('Arsip Bab 1–3 lama masih memuat dikte cadangan dan STT perangkat; keduanya tidak dipakai sebagai acuan alur inti sekarang. Dokumen perbandingan lama menyebut penilaian peran per segmen dan rubrik berbeda; naskah utama serta panduan terbaru memakai kata cocok dan rubrik isi 0–3. Jangan menggabungkan definisi dari versi berbeda.')
p('Progres 1/2 terutama membuktikan fungsi/tampilan. Panduan eksperimen 24 Oktober menilai arsip sintetis yang ada sebagai smoke/pilot teknis, bukan bukti WER utama atau waktu kerja perawat. Dokumen baru ini tidak mengubah status tersebut dan tidak menghasilkan angka eksperimen.')
p('Temuan baru dari permintaan ini adalah kebutuhan menjelaskan hubungan pengkajian–SDKI–askep dan kesinambungan waktu. Tidak ada fitur baru, perubahan diagnosis, skema data, pipeline, atau dokumen Drive yang dilakukan.')

page('18.1 Cakupan penelaahan dan batas bukti')
p('Folder utama, Doku Konsep, BAB 1–3, DOKUMENTASI MOBILE APP/Docx-Progres, dan DaftarPustaka diinventarisasi. Naskah utama, dokumen speech, Bab 1–3 revisi, dan Progres 1/2 dibaca pada bagian relevan. Seluruh 17 PDF DaftarPustaka berhasil diambil sebagai teks dan diidentifikasi; pasal/bagian yang dipakai diperiksa lebih lanjut. Ini bukan audit penuh seluruh halaman setiap PDF atau seluruh gambar arsip.')
table(['Berkas DaftarPustaka','Isi yang teridentifikasi / kedudukan'],[
('01 / 02 / 03','Permenkes 24/2022; Standar Profesi Perawat; Permenkes 13/2025. Dasar rekam medis/profesi dan pembaruan regulasi.'),
('04 / 05','Instrumen Survei Akreditasi RS 2024; Permenkes 26/2021 INA-CBG. Tidak mengklaim aplikasi sudah memenuhi akreditasi.'),
('06 / 07','Blackley dkk., tinjauan pengenalan suara klinis; Sasseville dkk., tinjauan AI scribe. Bukti bidang lain, bukan hasil PA.'),
('08 / 09','Hendrich dkk., time-and-motion perawat; Christof dkk., LLM dalam pelayanan primer. Tidak memindahkan angka ke lokasi studi.'),
('10 / 11','Zolensky dkk., identifikasi peran klinis; Lukac dkk., uji acak ambient AI scribe. Perbedaan tugas/bahasa/peserta tetap diperhatikan.'),
('12 / 13','Dokumentasi SATUSEHAT; Radford dkk., Whisper. Referensi Whisper bukan bukti engine aplikasi saat ini memakai Whisper.'),
('14 / 15 / 16','UU Pelindungan Data Pribadi; Wilcoxon; weighted kappa Cohen. Tidak otomatis membuat desain kecil cukup untuk klaim statistik.'),
('17','Tangkapan repositori proyek. Bukti versi historis, bukan hasil eksperimen.')],[4,13])
h('Batas yang belum selesai secara ilmiah')
p('Belum ada teks lengkap SDKI/indikator yang divalidasi, formulir resmi unit studi kasus, observasi tertulis tentang pencatatan manual, validasi dialog oleh perawat, atau hasil eksperimen utama baru. Screenshot arsip, buku panduan tata tulis, dan referensi yang tidak dipakai tidak dinilai satu per satu sebagai bukti klinis.')
p('Ilustrasi dalam dokumen dibuat khusus sebagai diagram penjelas. Seluruh dialog dan catatan contoh ditulis untuk simulasi; tidak diambil dari rekam medis pasien atau diklaim sebagai kutipan buku SDKI. Pembaruan cakupan penelitian harus dibahas dengan pembimbing sebelum menjadi klaim laporan.')

dest=OUT/'Dialog-Pengkajian-SDKI-dan-Uji-STT-PA.docx'
d.save(dest)
(OUT/'Dialog-Pengkajian-SDKI-dan-Uji-STT-PA.md').write_text('\n'.join(md),encoding='utf8')
print(dest)
print(json.dumps({'paragraphs':len(d.paragraphs),'tables':len(d.tables),'pictures':len(d.inline_shapes),'sections':len(d.sections)},ensure_ascii=False))
