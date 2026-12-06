from pathlib import Path
import sys, json, shutil, re, zipfile
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'docs/.work-speech/lib'))
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont

OUT=ROOT/'Dokumentasi/Pengkajian-PA'
AS=OUT/'ilustrasi-profesional';AS.mkdir(exist_ok=True)
shutil.copy2(ROOT/'docs/PAKET-UJI-PA/ilustrasi/simulasi-kondisi-pelayanan-stt.png',AS/'kondisi-pengujian.png')
NAVY='#183D4C';TEAL='#287E82';INK='#344C57';PALE='#EDF5F4'
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('calibrib.ttf' if b else 'calibri.ttf'),n)
def wrap(draw,text,f,width):
    lines=[]
    for para in text.split('\n'):
        line=''
        for word in para.split():
            test=(line+' '+word).strip()
            if draw.textlength(test,font=f)>width and line:lines.append(line);line=word
            else:line=test
        lines.append(line)
    return lines
def flow(name,labels,subs,caption,vertical=False):
    im=Image.new('RGB',(1800,550),'white');dr=ImageDraw.Draw(im)
    n=len(labels);w=(1710-(n-1)*45)/n
    for i,(label,sub) in enumerate(zip(labels,subs)):
        x=45+i*(w+45);dr.rounded_rectangle((x,35,x+w,410),radius=20,fill=PALE,outline='#CADFDF',width=2)
        dr.rounded_rectangle((x+22,59,x+76,113),radius=14,fill=TEAL)
        dr.text((x+49,84),str(i+1),font=font(28,True),fill='white',anchor='mm')
        y=145
        for ln in wrap(dr,label,font(33,True),w-40):dr.text((x+20,y),ln,font=font(33,True),fill=NAVY);y+=40
        y+=20
        for ln in wrap(dr,sub,font(27),w-40):dr.text((x+20,y),ln,font=font(27),fill=INK);y+=34
        if i<n-1:
            xx=x+w+8;dr.line((xx,218,xx+26,218),fill=TEAL,width=5);dr.polygon([(xx+26,218),(xx+15,210),(xx+15,226)],fill=TEAL)
    for j,ln in enumerate(wrap(dr,caption,font(28),1690)):dr.text((45,451+j*35),ln,font=font(28),fill=INK)
    im.save(AS/name)
flow('alur-pelayanan.png',['Pasien datang','Pengkajian','Pelayanan','Evaluasi'],['Identitas dan tujuan kunjungan','Keluhan, riwayat, pemeriksaan','Asuhan dan pemeriksaan sesuai kebutuhan','Perkembangan, tindak lanjut, dan ringkasan pelayanan'], 'Catatan menyertai pelayanan sejak awal hingga akhir. Pengkajian ulang mengikuti perubahan kebutuhan pasien.')
flow('alur-sistem.png',['Percakapan','Transkripsi','Draf catatan','Pemeriksaan'],['Perawat dan pasien berdialog','Ucapan menjadi teks dengan label pembicara','Informasi disusun menurut bagian pengkajian','Perawat menyunting, kemudian membagikan catatan'], 'Dokter menelaah informasi di luar aplikasi bersama hasil pemeriksaan dan data klinis lainnya.')
flow('alur-pembuktian.png',['Situasi pelayanan','Simulasi rekaman','Penilaian hasil','Manfaat terukur'],['Percakapan dan keadaan ruang menjadi dasar rancangan','Dua pemeran, naskah fiktif, kondisi dicatat','Ketepatan transkrip, mutu catatan, dan waktu kerja','Batas kemampuan serta bagian pekerjaan yang terbantu'], 'Rancangan menghubungkan masalah dokumentasi dengan bukti pengujian, bukan hanya keberhasilan tombol aplikasi.')
flow('perkembangan-pasien.png',['Pengkajian awal','Pengkajian ulang','Pengkajian berikutnya'],['Nyeri 6 dari 10. Mual sejak kemarin sore.','Nyeri 4 dari 10. Mual masih ada.','Nyeri 2 dari 10. Pagi ini tidak mual.'], 'Contoh fiktif: setiap sesi mempunyai waktu dan catatan sendiri. Perubahan keluhan tetap dinilai oleh tenaga kesehatan.')

def comparison():
    im=Image.new('RGB',(1800,690),'white');dr=ImageDraw.Draw(im)
    for i,(title,lines,color) in enumerate([
        ('Penyusunan catatan tanpa draf otomatis',['Mendengarkan percakapan','Menuliskan informasi','Mengelompokkan dan merangkum','Memeriksa lalu menyampaikan'], '#607C85'),
        ('Penyusunan catatan dengan bantuan sistem',['Merekam percakapan yang disetujui','Memeriksa transkrip otomatis','Meninjau dan menyunting draf','Menyampaikan catatan yang telah diperiksa'],TEAL)]):
        x=35+i*890;dr.rounded_rectangle((x,20,x+845,590),radius=20,fill=PALE)
        y=50
        for ln in wrap(dr,title,font(37,True),780):dr.text((x+30,y),ln,font=font(37,True),fill=NAVY);y+=46
        y+=36
        for j,line in enumerate(lines):
            dr.ellipse((x+32,y+2,x+66,y+36),fill=color);dr.text((x+49,y+18),str(j+1),font=font(22,True),fill='white',anchor='mm')
            for k,ln in enumerate(wrap(dr,line,font(30),710)):dr.text((x+88,y+k*36),ln,font=font(30),fill=INK)
            y+=85
    dr.text((40,620),'Sasaran bantuan: mengurangi pengetikan dan penyusunan ulang; pemeriksaan profesional tetap dilakukan.',font=font(28),fill=INK)
    im.save(AS/'pekerjaan-dokumentasi.png')
comparison()

d=Document();sec=d.sections[0]
sec.page_width=Cm(21);sec.page_height=Cm(29.7)
sec.left_margin=Cm(2.1);sec.right_margin=Cm(2.1);sec.top_margin=Cm(1.8);sec.bottom_margin=Cm(1.8)
sec.header_distance=Cm(.65);sec.footer_distance=Cm(.7)
st=d.styles['Normal'];st.font.name='Calibri';st.font.size=Pt(11)
st.font.color.rgb=RGBColor.from_string('344C57');st.paragraph_format.space_after=Pt(8);st.paragraph_format.line_spacing=1.10
for name,size in [('Title',31),('Heading 1',23),('Heading 2',14),('Subtitle',12),('Caption',9)]:
    s=d.styles[name];s.font.name='Calibri';s.font.size=Pt(size);s.font.color.rgb=RGBColor.from_string('183D4C');s.paragraph_format.space_after=Pt(9)
    s.paragraph_format.keep_with_next=True if name!='Caption' else False
sec.different_first_page_header_footer=True
hd=sec.header.paragraphs[0];hd.text='DOKUMENTASI PENGKAJIAN PERAWAT–PASIEN';hd.style='Caption';hd.runs[0].font.size=Pt(8)
fp=sec.footer.paragraphs[0];fp.text='AI Hub  •  Dokumentasi pendamping Proyek Akhir';fp.runs[0].font.size=Pt(8)
fp.paragraph_format.tab_stops.add_tab_stop(Cm(16),2);fp.add_run('\t')
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');fp._p.append(fld)
first=sec.first_page_footer.paragraphs[0];first.text='Edisi penyelarasan • 25 Oktober 2026';first.runs[0].font.size=Pt(9)
d.core_properties.title='Dokumentasi Pengkajian Perawat–Pasien dan Rancangan Pengujian Proyek Akhir'
d.core_properties.subject='Alur pelayanan, kebutuhan dokumentasi, manfaat sistem, dan pembuktian melalui pengujian STT dan LLM'
d.core_properties.author='Dokumentasi Proyek Akhir AI Hub'
md=[];pages=[]
def p(t,style=None):md.append(t+'\n');return d.add_paragraph(t,style)
def h(t):md.append('## '+t+'\n');d.add_heading(t,2)
def page(t,kicker=None):
    d.add_page_break();pages.append(t);md.append('\n# '+t+'\n')
    if kicker:
        pa=p(kicker.upper());pa.paragraph_format.space_after=Pt(5)
        for r in pa.runs:r.font.size=Pt(9);r.font.bold=True;r.font.color.rgb=RGBColor.from_string('287E82')
    d.add_heading(t,1)
def source(t):
    pa=p('Sumber: '+t)
    for r in pa.runs:r.font.size=Pt(9);r.font.color.rgb=RGBColor.from_string('617982')
def note(title,t):
    tb=d.add_table(rows=1,cols=1);c=tb.cell(0,0);shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'EDF5F4');c._tc.get_or_add_tcPr().append(shade)
    pa=c.paragraphs[0];pa.paragraph_format.space_before=Pt(7);r=pa.add_run(title+'\n');r.bold=True;r.font.color.rgb=RGBColor.from_string('287E82');pa.add_run(t)
    pa.paragraph_format.space_after=Pt(8);md.append('**'+title+'**\n\n'+t+'\n');p('')
def table(headers,rows,widths):
    tb=d.add_table(rows=1,cols=len(headers));tb.autofit=False
    for col,w in zip(tb.columns,widths):col.width=Cm(w)
    for c,t in zip(tb.rows[0].cells,headers):c.text=t
    for row in rows:
        for c,t in zip(tb.add_row().cells,row):c.text=str(t)
    for i,row in enumerate(tb.rows):
        pr=row._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
        if not i:pr.append(OxmlElement('w:tblHeader'))
        for j,c in enumerate(row.cells):
            c.width=Cm(widths[j]);shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'287E82' if i==0 else ('F0F5F5' if i%2 else 'FFFFFF'));c._tc.get_or_add_tcPr().append(shade)
            for pa in c.paragraphs:
                pa.paragraph_format.space_before=Pt(4);pa.paragraph_format.space_after=Pt(5);pa.paragraph_format.line_spacing=1.05
                for r in pa.runs:
                    r.font.size=Pt(10)
                    if not i:r.bold=True;r.font.color.rgb=RGBColor(255,255,255)
    md.append('| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |')
    md.extend('| '+' | '.join(str(x).replace('\n','; ') for x in r)+' |' for r in rows);md.append('');p('')
def fig(name,caption,width=16.8):d.add_picture(str(AS/name),width=Cm(width));p(caption,'Caption');md.append(f'![{caption}](ilustrasi-profesional/{name})\n')
def say(role,text):
    pa=d.add_paragraph();pa.paragraph_format.space_after=Pt(6);pa.paragraph_format.keep_together=True
    r=pa.add_run(role+'  ');r.bold=True;r.font.color.rgb=RGBColor.from_string('287E82' if role=='Perawat' else '183D4C');pa.add_run('“'+text+'”');md.append(f'**{role}:** “{text}”\n')
def link(label,url):
    pa=d.add_paragraph();pa.paragraph_format.space_after=Pt(9);hy=OxmlElement('w:hyperlink');hy.set(qn('r:id'),pa.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True))
    run=OxmlElement('w:r');pr=OxmlElement('w:rPr');co=OxmlElement('w:color');co.set(qn('w:val'),'287E82');pr.append(co);sz=OxmlElement('w:sz');sz.set(qn('w:val'),'19');pr.append(sz);run.append(pr);tx=OxmlElement('w:t');tx.text=label;run.append(tx);hy.append(run);pa._p.append(hy);md.append(f'[{label}]({url})\n')

p('DOKUMENTASI PENDAMPING PROYEK AKHIR','Subtitle')
d.add_heading('Dokumentasi Pengkajian\nPerawat–Pasien',0)
p('Alur pelayanan rumah sakit, pemanfaatan STT dan LLM,\nserta rancangan pengujian sistem','Subtitle')
fig('pengkajian-dan-dokumentasi.png','Ilustrasi konseptual: pengkajian, penyusunan catatan, dan pemeriksaan dokumentasi dengan bantuan aplikasi.')
p('Pengembangan aplikasi mobile untuk membantu mengubah percakapan menjadi dokumentasi terstruktur yang dapat diperiksa perawat dan digunakan sebagai bahan telaah dokter.')
p('Dokumen ini memadukan pembahasan pengkajian keperawatan dan rancangan pengujian STT yang telah disusun sebelumnya. Seluruh contoh pasien dan angka kasus merupakan simulasi.')

page('Isi dokumen','Panduan pembahasan')
table(['Pembahasan','Halaman'],[
('Hubungan dengan Proyek Akhir','3'),
('Alur pelayanan, kebutuhan pencatatan, dan bantuan sistem','4–6'),
('Pengkajian, SDKI, data pasien, dan topik wawancara','7–9'),
('Dialog rawat inap, hasil catatan, dan kesinambungan asuhan','10–13'),
('Pengkajian rawat jalan','14'),
('Dokumentasi, dokter, dan rekam medis','15'),
('Rancangan dan kondisi pengujian STT','16–19'),
('Ukuran transkripsi dan contoh perhitungan hasil','20–22'),
('Penilaian manfaat LLM dan pelaksanaan penelitian','23–24'),
('Nilai penelitian dan validasi kebutuhan','25–26'),
('Referensi dan asal ilustrasi','27–29')],[14.2,2.6])
h('Alur pembahasan')
p('Dokumen dimulai dari kegiatan pengkajian di rumah sakit dan kebutuhan pencatatannya. Pembahasan kemudian menjelaskan bantuan sistem, contoh percakapan, serta bentuk catatan. Bagian pengujian menguraikan cara menilai ketepatan transkrip dan manfaat penyusunan draf.')
h('Kedudukan dokumen')
p('Materi merupakan dokumentasi konsep dan rancangan pengujian. Pelaksanaan pengkajian mengikuti kewenangan tenaga kesehatan dan prosedur institusi. Manfaat sistem disampaikan sebagai sasaran yang akan dibuktikan; contoh dialog, keadaan pasien, dan angka hitungan tidak dinyatakan sebagai hasil penelitian.')

page('Hubungan dengan Proyek Akhir','Arah penelitian')
p('Proyek Akhir ini berangkat dari kebutuhan mencatat informasi pengkajian secara tepat dan teratur. Dalam percakapan, pasien menyampaikan keluhan, waktu munculnya gejala, riwayat kesehatan, serta perubahan yang dirasakan. Informasi tersebut perlu diubah menjadi catatan yang mudah dibaca dan dapat ditelusuri kembali sumbernya.')
p('Bagian pekerjaan yang dibantu adalah perubahan dari percakapan menjadi tulisan, kemudian dari tulisan menjadi draf pengkajian. Speech-to-Text atau STT menghasilkan transkrip. Large Language Model atau LLM membantu menyusun informasi menjadi draf terstruktur. Perawat tetap memeriksa dan menyuntingnya sebelum digunakan lebih lanjut.')
fig('alur-pembuktian.png','Gambar 1. Hubungan antara kebutuhan pelayanan, rancangan sistem, dan pembuktian manfaat.')
note('Tujuan penelitian','Menilai ketepatan dokumentasi percakapan dan manfaat bantuan penyusunan draf, terutama pada kelengkapan informasi, kesesuaian dengan sumber, dan waktu penyelesaian catatan.')
p('Dokter menerima dokumentasi sebagai salah satu bahan telaah bersama hasil pemeriksaan dan informasi klinis lainnya. Penelitian tidak menghasilkan diagnosis otomatis. Objek yang direkam tetap percakapan perawat–pasien, sedangkan telaah dokter berlangsung di luar aplikasi.')
source('Naskah Proyek Akhir AI Hub dan rancangan eksperimen proyek, Oktober 2026.')

page('Alur pengkajian di rumah sakit','Konteks pelayanan')
p('Pada pelayanan rumah sakit, pencatatan berjalan bersama pengkajian, pemeriksaan, pemberian asuhan, dan evaluasi. Bentuk formulir, pembagian tugas, serta sistem informasi dapat berbeda antarunit. Gambaran berikut menunjukkan alur konseptual yang digunakan untuk menjelaskan penempatan aplikasi.')
fig('alur-pelayanan.png','Gambar 2. Gambaran umum hubungan pelayanan dan dokumentasi pasien.')
h('Pertemuan awal dengan pasien')
p('Perawat mengenali kebutuhan pasien melalui wawancara dan pengkajian sesuai kondisi pelayanan. Keluhan dan riwayat yang diceritakan pasien dilengkapi dengan observasi, hasil pengukuran, atau informasi lain yang tersedia. Wawancara tidak menggantikan pemeriksaan fisik.')
h('Pelayanan dan pencatatan perkembangan')
p('Selama perawatan, informasi dapat berubah. Pengkajian ulang membantu memahami keadaan terbaru dan respons pasien. Hasilnya dicatat agar tenaga pemberi asuhan dapat menggunakan informasi yang sesuai waktunya. Instrumen akreditasi rumah sakit menempatkan pengkajian ulang sebagai bagian dari kesinambungan asuhan, dengan pelaksanaan mengikuti kebutuhan dan ketentuan pelayanan.')
h('Penyampaian dan ringkasan pelayanan')
p('Catatan digunakan untuk komunikasi dan kelanjutan pelayanan. Ringkasan akhir suatu kunjungan atau episode perawatan mempunyai cakupan yang lebih luas daripada satu wawancara. Karena itu, keluaran aplikasi ditempatkan sebagai dokumentasi pengkajian pendukung.')
source('Kementerian Kesehatan, Instrumen Survei Akreditasi Rumah Sakit (2024), bagian pengkajian pasien; Open RN, Assessment.')

page('Kebutuhan perbaikan dokumentasi','Permasalahan yang ditangani')
p('Percakapan berlangsung secara alami, sedangkan formulir membutuhkan informasi yang tersusun. Perawat perlu menangkap isi percakapan, memilih informasi relevan, mengelompokkannya, dan memeriksa kembali hasil pencatatan. Rangkaian ini dapat memerlukan pengetikan atau penyusunan ulang kalimat, terutama ketika informasi disampaikan tidak berurutan.')
table(['Pekerjaan dokumentasi','Kesulitan yang mungkin muncul','Bantuan yang dituju'],[
('Menangkap keluhan sambil berdialog','Perhatian terbagi antara mendengarkan dan menulis.','Transkrip membantu peninjauan kembali isi percakapan.'),
('Memindahkan ucapan ke formulir','Keluhan, durasi, dan riwayat muncul bercampur dalam cerita pasien.','Draf mengelompokkan informasi menurut bagian pengkajian.'),
('Menjaga rincian penting','Negasi, koreksi angka, dan ketidakpastian mudah berubah makna jika terlewat.','Sumber percakapan tetap tersedia untuk pemeriksaan.'),
('Menyiapkan catatan yang mudah dibaca','Kalimat perlu diringkas tanpa kehilangan fakta.','LLM membantu menyusun draf yang kemudian disunting.'),
('Mencatat sesi berikutnya','Keluhan baru perlu dibedakan dari keadaan sebelumnya.','Catatan tiap sesi dipertahankan dengan konteks waktunya.')],[4.6,6.2,6])
p('Penelitian Hendrich dan rekan-rekan pada unit medikal-bedah menempatkan dokumentasi sebagai salah satu sasaran perbaikan efisiensi kerja perawat. Temuan tersebut mendukung pentingnya masalah, tetapi tidak langsung menggambarkan beban kerja pada rumah sakit yang menjadi lokasi PA.')
note('Dasar kebutuhan setempat','Masukan awal dari perawat tentang pencatatan manual perlu dilengkapi pengamatan terhadap formulir, waktu pencatatan, dan pekerjaan yang benar-benar dilakukan ulang. Dokumen ini tidak menganggap seluruh rumah sakit masih menggunakan kertas.')
source('Hendrich dkk. (2008); masukan awal pengguna; perumusan sasaran sistem dalam PA.')

page('Perubahan pekerjaan dengan bantuan sistem','Solusi yang dikembangkan')
fig('pekerjaan-dokumentasi.png','Gambar 3. Perbandingan konseptual pekerjaan dokumentasi. Ini gambaran alur, bukan hasil pengukuran waktu.')
p('Aplikasi diarahkan untuk membantu penulisan dan penyusunan draf. Setelah percakapan selesai, perawat memperoleh transkrip dan rancangan catatan, sehingga dapat memusatkan pekerjaan pada pemeriksaan informasi serta koreksi yang diperlukan.')
h('Bantuan pada kegiatan berulang')
p('Informasi seperti keluhan, durasi, dan riwayat tidak perlu dirangkai dari awal setiap kali menyusun draf. Sistem membantu menempatkan informasi yang sudah diucapkan ke bagian yang sesuai. Penilaian klinis, pengkajian ulang, dan konfirmasi kepada pasien tetap dilakukan ketika memang diperlukan.')
h('Kondisi yang menentukan manfaat')
p('Draf yang banyak salah dapat menambah waktu koreksi. Selain itu, bila rumah sakit tetap memerlukan entri pada sistem rekam medis terpisah, proses pemindahan data masih dapat terjadi. Prototipe belum menghilangkan dokumentasi ganda melalui integrasi otomatis; manfaat yang diuji terutama pada penyusunan catatan dari percakapan.')
note('Nilai yang perlu dibuktikan','Catatan lebih cepat disiapkan, informasi penting lebih lengkap, dan isi tetap sesuai sumber. Ketiga hal tersebut dinilai bersama; kecepatan saja belum cukup.')

page('Pengkajian dan standar keperawatan','Dasar dokumentasi')
p('Pengkajian merupakan bagian awal dan berulang dalam proses asuhan keperawatan. Perawat mengumpulkan serta memeriksa data sebelum melakukan penalaran, perencanaan, pelaksanaan, dan evaluasi asuhan. Percakapan memberikan sebagian data yang dibutuhkan, terutama pengalaman dan informasi yang dilaporkan pasien.')
table(['Komponen','Fungsi dalam pelayanan','Hubungan dengan aplikasi'],[
('Pengkajian','Mengumpulkan dan memeriksa informasi kebutuhan pasien.','Percakapan didokumentasikan menjadi transkrip dan draf.'),
('Diagnosis keperawatan','Penilaian profesional perawat berdasarkan data dan standar yang relevan.','Tidak ditetapkan oleh LLM.'),
('Luaran dan intervensi','Menentukan hasil yang dituju serta tindakan keperawatan.','Tidak dibuat otomatis dari percakapan.'),
('Evaluasi','Menilai perkembangan dan respons terhadap asuhan.','Percakapan pada pengkajian ulang dapat menjadi bahan catatan baru.')],[4.2,6.7,5.9])
h('Kedudukan SDKI')
p('Standar Diagnosis Keperawatan Indonesia (SDKI) memuat definisi dan indikator diagnostik untuk diagnosis keperawatan. Dalam PA ini, kesesuaiannya ditempatkan pada kecukupan bahan pengkajian yang akan ditinjau perawat. SDKI tidak diperlakukan sebagai daftar pertanyaan yang harus dibaca kata demi kata atau sebagai instruksi agar AI menetapkan diagnosis.')
p('Standar Luaran Keperawatan Indonesia berkaitan dengan luaran, sedangkan Standar Intervensi Keperawatan Indonesia berkaitan dengan intervensi. Keduanya memperjelas bahwa asuhan mempunyai cakupan lebih luas daripada dokumentasi satu percakapan.')
note('Kedudukan contoh dialog','Contoh dalam dokumen merupakan rancangan pengkajian untuk simulasi. Pemeriksaan kesesuaian indikator harus menggunakan buku SDKI yang sah bersama tenaga keperawatan. Identitas buku telah diverifikasi melalui katalog; isi lengkap indikator belum ditelaah langsung.')
source('Kementerian Kesehatan, Standar Profesi Perawat (2020); Tim Pokja SDKI DPP PPNI (2017), identitas bibliografi; Open RN, Assessment dan Evaluation.')

page('Data yang dicatat dari percakapan','Ketepatan isi')
p('Data subjektif adalah pengalaman atau informasi yang dilaporkan pasien. Data objektif berasal dari observasi atau pengukuran yang dapat diperiksa. Angka nyeri yang disebut pasien tetap merupakan laporan subjektif, meskipun berbentuk angka.')
table(['Ucapan atau keadaan','Catatan yang tepat','Hal yang harus dijaga'],[
('“Mual sejak kemarin sore.”','Pasien melaporkan mual sejak kemarin sore.','Waktu keluhan dipertahankan.'),
('“Mual, tetapi tidak muntah.”','Pasien melaporkan mual dan menyangkal muntah.','Kata penyangkalan tidak hilang.'),
('“Saya belum tahu alergi obat.”','Riwayat alergi obat belum diketahui.','Belum diketahui tidak diubah menjadi tidak ada.'),
('“Nyeri enam dari sepuluh.”','Skala nyeri 6 dari 10 menurut pasien.','Bukan hasil pengukuran alat.'),
('“Ibu saya punya diabetes.”','Riwayat diabetes pada ibu pasien menurut laporan pasien.','Riwayat keluarga tidak menjadi penyakit pasien.'),
('Hasil ukur atau observasi perawat','Dicatat bersama sumber dan waktu pemeriksaan yang sesuai.','Tidak ditambahkan AI jika tidak tersedia.')],[5.3,5.9,5.6])
h('Sumber dan waktu tetap terlihat')
p('Pertanyaan perawat tentang gejala tidak berarti pasien mengalami gejala tersebut. Pernyataan pada pengkajian kemarin juga tidak otomatis menggambarkan keadaan hari ini. Transkrip membantu menelusuri siapa yang berbicara dan informasi apa yang disampaikan.')
p('Bagian yang belum ditanyakan atau tidak disebutkan dibiarkan jelas sebagai informasi yang belum tersedia. Kualitas dokumentasi tidak dinilai dari banyaknya kolom terisi, melainkan dari ketepatan informasi yang memang ada.')
source('Open RN, Assessment dan Applying the Nursing Process: Comfort; aturan dokumentasi dalam PA.')

page('Topik wawancara pengkajian','Panduan percakapan')
p('Pertanyaan disampaikan secara bertahap dengan bahasa yang mudah dipahami. Perawat memberi kesempatan pasien menjelaskan keluhan, kemudian meminta rincian yang relevan. Topik berikut dapat disesuaikan dengan kondisi pasien dan formulir unit pelayanan.')
table(['Topik','Contoh pertanyaan'],[
('Keluhan utama','“Apa yang paling mengganggu Bapak atau Ibu saat ini?”'),
('Alasan datang atau dirawat','“Apa yang membuat Ibu datang hari ini?” atau “Menurut yang Ibu pahami, mengapa Ibu dirawat?”'),
('Awal dan perkembangan keluhan','“Mulai kapan? Terus-menerus atau hilang timbul? Ada perubahan sejak kemarin?”'),
('Lokasi dan sifat keluhan','“Bagian mana yang terasa? Seperti apa rasanya? Apakah menjalar?”'),
('Intensitas dan pemicu','“Dari nol sampai sepuluh, sekarang berapa? Apa yang membuatnya lebih terasa?”'),
('Keluhan lain','“Selain itu, apa lagi yang dirasakan?” Pertanyaan terarah mengikuti kebutuhan pengkajian.'),
('Riwayat kesehatan','“Pernah mengalami keluhan serupa? Ada penyakit yang pernah dinyatakan tenaga kesehatan?”'),
('Obat dan alergi','“Obat apa yang digunakan? Ingat dosisnya? Pernah ada reaksi alergi obat?”'),
('Makan, minum, tidur, aktivitas','“Dibanding biasanya, bagaimana makan, tidur, dan kegiatan sehari-harinya?”'),
('Eliminasi dan dukungan','“Ada perubahan buang air? Apa yang dikhawatirkan? Siapa yang membantu di rumah?”'),
('Konfirmasi dan penutup','“Saya ulang catatannya, apakah sudah benar? Ada yang belum tersampaikan?”')],[5,11.8])
p('Alasan dirawat menurut pasien tetap dicatat sebagai laporan pasien. Indikasi medis rawat dan diagnosis perlu sumber yang berwenang. Pertanyaan tentang riwayat, obat, dan alergi tidak boleh diisi berdasarkan dugaan ketika pasien tidak mengingatnya.')
source('Adaptasi rancangan pengkajian PA berdasarkan Open RN dan Standar Profesi Perawat. Naskah perlu tinjauan tenaga keperawatan.')

page('Contoh percakapan rawat inap','Pengkajian awal')
p('Ilustrasi berikut menggunakan pasien dewasa fiktif yang dapat berdialog. Persetujuan perekaman dan pemrosesan untuk simulasi dijelaskan sebelum pengambilan data. Naskah dibagi menjadi keluhan, riwayat, dan kebutuhan sehari-hari agar mudah dipahami.')
h('Keluhan dan perjalanan gejala')
for role,text in [
('Perawat','Selamat pagi, Bu. Apa yang paling mengganggu Ibu sekarang?'),
('Pasien','Perut bagian atas saya nyeri dan terasa mual.'),
('Perawat','Menurut yang Ibu pahami, apa alasan Ibu dirawat?'),
('Pasien','Kemarin saya datang karena nyerinya mengganggu makan. Saya diminta menginap untuk pemeriksaan lebih lanjut.'),
('Perawat','Nyeri dan mualnya mulai kapan?'),
('Pasien','Nyeri mulai dua hari lalu. Mualnya baru kemarin sore.'),
('Perawat','Seperti apa nyerinya? Apakah menjalar?'),
('Pasien','Seperti perih di bagian atas perut, tidak menjalar.'),
('Perawat','Nyeri terus-menerus atau hilang timbul? Apa yang membuatnya lebih terasa?'),
('Pasien','Hilang timbul. Kalau terlambat makan terasa lebih perih.'),
('Perawat','Dari nol tidak nyeri sampai sepuluh nyeri paling berat, sekarang berapa?'),
('Pasien','Tujuh… maaf, enam. Sekarang enam dari sepuluh.'),
('Perawat','Ada muntah atau merasa demam?'),
('Pasien','Tidak muntah. Saya juga tidak merasa demam.')]:say(role,text)
note('Informasi yang perlu dipertahankan','Nyeri dan mual mempunyai waktu mulai berbeda. Angka nyeri dikoreksi menjadi enam. Pasien menyangkal muntah dan tidak merasa demam; belum ada hasil pengukuran suhu.')

page('Riwayat dan kebutuhan sehari-hari','Lanjutan percakapan rawat inap')
for role,text in [
('Perawat','Pernah mengalami keluhan serupa atau punya penyakit yang sudah diketahui?'),
('Pasien','Pernah perih seperti ini sekitar setahun lalu. Saya juga pernah diberi tahu punya tekanan darah tinggi.'),
('Perawat','Ada obat yang biasa diminum?'),
('Pasien','Ada obat tekanan darah setiap pagi, tetapi nama dan dosisnya saya tidak ingat.'),
('Perawat','Pernah ada reaksi alergi obat?'),
('Pasien','Saya tidak tahu. Belum pernah diberi tahu kalau punya alergi obat.'),
('Perawat','Pernah operasi atau dirawat sebelumnya?'),
('Pasien','Belum pernah operasi. Pernah dirawat dua tahun lalu, tetapi saya tidak ingat nama penyakitnya.'),
('Perawat','Bagaimana makan, minum, dan tidur Ibu?'),
('Pasien','Makan sekitar setengah porsi. Minum seperti biasa. Semalam tidur sekitar empat jam karena perut tidak nyaman.'),
('Perawat','Bagaimana aktivitas dan buang airnya?'),
('Pasien','Ke kamar mandi masih bisa sendiri. Buang air kecil seperti biasa. Buang air besar terakhir kemarin, tidak ada keluhan.'),
('Perawat','Apa yang paling Ibu khawatirkan?'),
('Pasien','Saya khawatir keluhannya lama sembuh. Apakah catatan ini nanti dibaca dokter?'),
('Perawat','Catatan akan saya periksa dahulu, lalu saya sampaikan sesuai alur pelayanan. Saya konfirmasi, nyeri sekarang enam dari sepuluh dan tidak muntah, benar?'),
('Pasien','Benar, enam dan tidak muntah.')]:say(role,text)
p('Pertanyaan pada akhir ucapan pasien tetap milik pasien. Pengulangan keluhan oleh perawat tetap milik perawat. Kedua bentuk ini penting dalam pemeriksaan label pembicara.')

page('Hasil dokumentasi pengkajian','Dari percakapan menjadi catatan')
p('Contoh berikut disusun untuk menunjukkan hasil yang diharapkan dari percakapan sebelumnya. Susunannya mengikuti lima bagian dokumentasi pada aplikasi dengan nama yang mudah dibaca. Ini contoh penulisan, bukan hasil model yang telah dinilai.')
h('Ringkasan')
p('Pasien melaporkan nyeri perih hilang timbul di perut bagian atas sejak dua hari lalu, tidak menjalar, dengan skala saat pengkajian enam dari sepuluh setelah koreksi. Mual sejak kemarin sore, menyangkal muntah, dan tidak merasa demam. Makan sekitar setengah porsi dan tidur semalam sekitar empat jam.')
h('Keluhan utama')
p('Nyeri perut bagian atas disertai mual, menurut pasien.')
h('Durasi gejala')
p('Nyeri sejak dua hari lalu; mual sejak kemarin sore. Keterangan waktu relatif dipertahankan sesuai konteks sesi.')
h('Riwayat kesehatan')
p('Pasien pernah mengalami perih serupa sekitar setahun lalu dan pernah diberi tahu mempunyai tekanan darah tinggi. Menggunakan obat tekanan darah setiap pagi, tetapi nama serta dosis tidak diingat. Riwayat alergi obat belum diketahui. Belum pernah operasi; pernah dirawat dua tahun lalu dengan nama penyakit yang tidak diingat.')
h('Hasil pengkajian percakapan')
p('Menurut pasien, kedatangan kemarin disebabkan nyeri yang mengganggu makan dan pasien diminta menginap untuk pemeriksaan. Nyeri lebih terasa ketika terlambat makan. Minum dan buang air kecil seperti biasa, buang air besar terakhir kemarin tanpa keluhan. Pasien melaporkan masih dapat ke kamar mandi sendiri dan khawatir keluhan lama sembuh.')
note('Pemeriksaan sebelum digunakan','Perawat mencocokkan isi dengan transkrip, terutama angka, waktu, negasi, dan riwayat yang belum pasti. Hasil pemeriksaan fisik, tanda vital, diagnosis, atau obat yang tidak tersedia tidak dilengkapi oleh AI.')

page('Kesinambungan asuhan keperawatan','Pengkajian lebih dari satu sesi')
p('Kebutuhan dokumentasi tidak berhenti setelah wawancara pertama. Keluhan dapat berkurang, bertambah, atau berubah. Karena itu, setiap pengkajian ulang perlu mempunyai konteks waktu yang jelas dan tidak menimpa informasi sebelumnya.')
fig('perkembangan-pasien.png','Gambar 4. Contoh perubahan laporan pasien pada tiga sesi. Semua angka bersifat fiktif.')
h('Pencatatan perkembangan')
say('Perawat','Dibanding pengkajian sebelumnya, bagaimana keluhannya sekarang?')
say('Pasien','Masih perih, sekarang empat dari sepuluh. Mual masih ada, tetapi tidak muntah. Semalam tidur lima jam.')
p('Catatan sesi tersebut memuat nyeri empat dari sepuluh, mual masih ada, penyangkalan muntah, dan tidur lima jam menurut pasien. Catatan awal tetap dipertahankan sebagai keadaan pada waktu sebelumnya.')
h('Hubungan dengan asuhan lengkap')
p('Asuhan mengikuti kebutuhan dan episode pelayanan; dapat berlangsung dalam kunjungan singkat maupun beberapa hari. Untuk menilai keberhasilan asuhan diperlukan data tindakan, luaran, pemeriksaan, serta evaluasi profesional. Penurunan keluhan dalam contoh tidak cukup untuk menyatakan pasien sembuh atau siap pulang.')
p('Satuan utama pengujian PA adalah sesi percakapan. Beberapa sesi dari kasus yang sama tidak dihitung sebagai beberapa pasien independen. Pengaitan lintas sesi pada contoh merupakan penjelasan dokumentasi; bukan klaim fitur pemantauan klinis otomatis.')
source('Open RN, Evaluation; Kementerian Kesehatan, Instrumen Survei Akreditasi Rumah Sakit (2024).')

page('Pengkajian pada pelayanan rawat jalan','Konteks kunjungan poli')
p('Pada rawat jalan, pengkajian menyesuaikan tujuan kunjungan dan kebutuhan pasien. Catatan keperawatan tetap dapat dibuat, sedangkan resume medis merangkum informasi pelayanan yang lebih luas. Keduanya tidak berubah menjadi dokumen yang sama hanya karena dibuat pada hari yang sama.')
h('Contoh percakapan singkat')
for role,text in [
('Perawat','Apa yang membuat Bapak datang hari ini?'),
('Pasien','Batuk sejak tiga hari lalu, terutama malam.'),
('Perawat','Batuknya berdahak? Ada sesak atau merasa demam?'),
('Pasien','Tidak berdahak, tidak sesak, dan tidak merasa demam.'),
('Perawat','Bagaimana tidurnya? Sudah menggunakan obat untuk keluhan ini?'),
('Pasien','Semalam dua kali terbangun karena batuk. Belum minum obat untuk batuk ini.'),
('Perawat','Ada riwayat penyakit atau alergi obat yang diketahui?'),
('Pasien','Pernah diberi tahu punya asma waktu kecil. Setelah dewasa belum diperiksa lagi untuk itu. Kalau alergi obat saya tidak tahu.')]:say(role,text)
h('Contoh catatan')
p('Pasien melaporkan batuk terutama malam sejak tiga hari lalu, tanpa dahak, menyangkal sesak, dan tidak merasa demam. Terbangun dua kali semalam karena batuk. Belum menggunakan obat untuk batuk ini. Riwayat alergi obat belum diketahui. Pasien melaporkan pernah diberi tahu mempunyai asma ketika kecil dan belum diperiksa lagi untuk hal tersebut setelah dewasa.')
p('Catatan tidak menyimpulkan asma kambuh atau suhu normal. Diagnosis, hasil pemeriksaan, dan tindakan dalam resume medis berasal dari pelayanan serta pencatatan yang berwenang.')
source('Kementerian Kesehatan, SATUSEHAT: Resume Medis – Rawat Jalan. Dialog disusun khusus untuk simulasi PA.')

page('Dokumentasi, dokter, dan rekam medis','Kedudukan hasil aplikasi')
p('Dokumentasi yang lengkap, jelas, dan dapat ditelusuri mendukung komunikasi pelayanan serta pertanggungjawaban. Permenkes tentang Rekam Medis mengatur pencatatan klinis, identitas dan waktu pemberi pelayanan, serta autentikasi dan integrasi informasi. Berkas hasil ekspor aplikasi belum otomatis memenuhi seluruh ketentuan tersebut.')
table(['Bagian pelayanan','Penanggung jawab atau fungsi','Posisi dalam PA'],[
('Pengkajian dan diagnosis keperawatan','Perawat melakukan penilaian sesuai kompetensi dan standar.','Aplikasi membantu dokumentasi percakapan.'),
('Penilaian dan diagnosis medis','Dokter menggunakan pemeriksaan dan data klinis yang memadai.','Dokter menelaah dokumentasi di luar aplikasi.'),
('Resume medis','Merangkum informasi pelayanan sesuai ketentuan.','Draf pengkajian menjadi bahan pendukung, bukan pengganti resume.'),
('Pengodean klaim','Koder mengodekan dokumentasi diagnosis dan prosedur sesuai aturan.','Pengodean otomatis tidak menjadi tujuan penelitian.')],[4.7,6.6,5.5])
h('Hubungan dengan pembiayaan BPJS')
p('Dalam pedoman INA-CBG, dokter bertanggung jawab menegakkan dan menuliskan diagnosis medis serta membuat resume; koder menerjemahkan dokumentasi tersebut menjadi kode. Pedoman itu menggunakan ICD-10 untuk diagnosis dan ICD-9-CM untuk tindakan atau prosedur. Diagnosis keperawatan tetap mempunyai fungsi dalam asuhan, tetapi tidak disamakan dengan dasar kodifikasi diagnosis medis untuk pengelompokan klaim.')
p('INA-CBG adalah mekanisme pengelompokan kasus untuk pembiayaan di fasilitas rujukan, bukan nama diagnosis. PA tidak menilai pembayaran, kelayakan klaim, atau ketepatan kode. Nama modul Bot BPJS tidak berarti aplikasi telah terintegrasi dengan sistem klaim.')
source('Permenkes 24/2022, Pasal 16–17; Permenkes 26/2021, Lampiran Bab I dan II. Status operasional pembiayaan perlu diperiksa kembali saat penerapan; persiapan transisi iDRG tidak dijadikan klaim implementasi dalam PA.')

page('Rancangan pengujian dalam PA','Pembuktian kualitas dan manfaat')
p('Pengujian dibagi menjadi dua bagian yang saling berhubungan. Bagian pertama memeriksa mutu transkrip dari percakapan. Bagian kedua memeriksa manfaat LLM ketika membantu penyusunan dokumentasi. Pemisahan ini diperlukan karena catatan yang rapi belum tentu berasal dari transkrip yang benar.')
table(['Pengujian transkripsi','Pengujian dokumentasi'],[
('Membandingkan hasil STT mentah dengan transkrip manual dari audio yang sama.','Membandingkan penyusunan catatan dari STT tanpa LLM dengan penyuntingan draf berbantuan LLM.'),
('Menilai kesalahan kata, pembicara, serta informasi penting.','Menilai kelengkapan, kesesuaian isi, konsistensi faktual, dan waktu penyelesaian.'),
('Membandingkan kondisi tenang, gangguan latar, serta suara lebih jauh dan pelan.','Menggunakan transkrip masukan dan format catatan akhir yang sama.'),
('Menjelaskan batas kemampuan pengenalan ucapan.','Menjelaskan bagian pekerjaan penyusunan catatan yang terbantu.')],[8.4,8.4])
h('Materi STT yang disatukan')
p('Bagian pengujian transkripsi menggabungkan materi dari dokumen Rancangan Pengujian Khusus STT PA Revisi: empat ukuran hasil, ilustrasi kondisi pelayanan, jarak mikrofon, pengukuran kebisingan, dan contoh perhitungan. Materi disusun kembali agar terhubung dengan masalah dokumentasi yang menjadi latar penelitian.')
note('Batas pembanding','Pembanding utama menggunakan catatan yang disusun dari transkrip STT, bukan pencatatan tulisan tangan saat wawancara. Dengan desain ini, penelitian menilai manfaat tambahan LLM. Klaim penghematan dibanding seluruh proses manual di rumah sakit memerlukan pengujian lapangan tersendiri.')
source('Naskah Proyek Akhir; Rancangan Pengujian Khusus STT PA Revisi; Panduan Eksperimen STT dan LLM untuk PA, Oktober 2026.')

page('Situasi pelayanan dan kondisi simulasi','Konteks pengujian STT')
fig('kondisi-pengujian.png','Gambar 5. Ilustrasi kondisi dari dokumen pengujian STT. Tokoh dan ruangan sintetis; bukan foto lokasi atau pasien penelitian.')
table(['Situasi yang menjadi gambaran','Kondisi yang direkam','Batas penafsiran'],[
('Ruang pengkajian sedang sepi','Ruang latihan tenang, suara percakapan biasa, mikrofon sekitar 50 cm dari kedua pemeran.','Menggambarkan gangguan latar rendah; bukan anggapan semua poli tenang.'),
('Pelayanan dengan suara kipas atau AC','Posisi dan cara berbicara tetap; satu sumber gangguan stabil dinyalakan.','Kipas atau AC dipilih salah satu. Kondisi ini tidak mewakili semua suara di IGD.'),
('Pasien berbicara lebih pelan','Latar kembali tenang, jarak sekitar 100 cm, pemeran pasien berbicara lebih pelan dengan nyaman.','Jarak dan volume berubah bersama; hasil tidak memisahkan pengaruh keduanya.')],[4.8,6.5,5.5])
p('Pengujian dilakukan sebagai simulasi oleh pemeran dewasa, bukan pada keadaan darurat nyata. Posisi tubuh, perangkat, ruangan, dan pengaturan layanan dijaga konsisten. Gambar tempat tidur hanya memberi konteks pelayanan, bukan instruksi mengubah posisi tubuh di antara kondisi.')
p('Pengujian menjawab bagaimana sistem bekerja pada kondisi yang benar-benar direkam. Hasilnya tidak otomatis berlaku bagi seluruh rumah sakit atau membuktikan kinerja pada pasien yang sedang mengalami kondisi gawat.')
source('Dokumen STT PA Revisi; Feng dkk., ASR-GLUE. Pemilihan kipas/AC dan jarak 50/100 cm merupakan adaptasi praktis proyek.')

page('Pengaturan dan pencatatan kondisi','Pelaksanaan rekaman')
p('Satu pasangan pemeran memainkan dialog yang sama pada ketiga kondisi. Urutan kondisi diseimbangkan agar hasil tidak semata-mata dipengaruhi latihan. Catat keadaan sebenarnya setiap kali merekam, termasuk gangguan yang tidak direncanakan.')
table(['Yang disiapkan','Pelaksanaan'],[
('Pemeran dan bahan','Dua orang dewasa sebagai perawat dan pasien; dialog fiktif yang telah ditinjau.'),
('Perangkat','HP dan pengaturan audio yang sama. Simpan berkas asli yang benar-benar dikirim untuk transkripsi.'),
('Jarak','Ukur dari mulut masing-masing pemeran ke mikrofon, bukan hanya jarak antarpemeran.'),
('Gangguan latar','Pilih kipas atau AC; posisi dan pengaturan tetap. Hindari angin langsung ke mikrofon.'),
('Durasi dan bahasa','Catat durasi sebenarnya dan bahasa/logat alami. Jangan menambah fakta untuk mengejar durasi.'),
('Konfigurasi sistem','Gunakan versi aplikasi dan pengaturan STT yang sama; perubahan dicatat sebagai kondisi berbeda.'),
('Pengulangan dan kegagalan','Catat rekaman yang gagal atau diulang beserta alasannya; jangan memilih hanya hasil terbaik.')],[4.7,12.1])
h('Jumlah rekaman yang direncanakan')
p('Rancangan inti menggunakan 12 skenario percakapan pada tiga kondisi, sehingga tersedia 36 rekaman. Tiga pasangan pemeran digunakan secara bergantian. Enam rekaman latihan dipisahkan dari data utama. Jumlah ini adalah rancangan praktis yang perlu ditinjau pembimbing, bukan jumlah pasien independen.')
p('Percakapan lengkap dalam dokumen ini digunakan untuk menjelaskan alur pengkajian. Penggantian bahan pada 12 skenario utama dilakukan sebelum pengambilan data dan harus diikuti penyesuaian daftar fakta acuan. Durasi dialog lengkap tidak dipaksakan mengikuti durasi skenario pendek.')
source('Paket pengujian PA dan dokumen STT Revisi, Oktober 2026.')

page('Kebisingan dan istilah pengukuran','Membaca kondisi audio')
table(['Istilah','Penjelasan','Penggunaan'],[
('Desibel','Satuan logaritmik untuk menyatakan perbandingan tingkat atau daya; jenis pengukurannya perlu jelas.','Jangan menulis angka desibel tanpa alat dan acuan pengukuran.'),
('dBA','Tingkat suara dengan pembobotan frekuensi yang mendekati kepekaan pendengaran manusia.','Digunakan untuk mencatat tingkat kebisingan di sekitar mikrofon.'),
('LAeq','Nilai yang mewakili energi tingkat suara berbobot A selama interval tertentu.','Misalnya mencatat kondisi latar selama 30 detik sebelum dialog.'),
('SNR','Perbandingan daya ucapan yang ingin dikenali dengan daya bising.','SNR lebih tinggi berarti ucapan lebih dominan terhadap bising.'),
('Suara pengganggu','Suara di luar percakapan target, seperti kipas, AC, atau aktivitas sekitar.','Sumber, posisi, dan pengaturannya dicatat.'),
('Pantulan suara','Suara bertahan karena memantul pada permukaan ruangan.','Gunakan ruang yang sama dan catat jika terasa bergema.')],[3.1,7.1,6.6])
h('Pengukuran yang dapat dilakukan')
p('Bila alat tersedia, gunakan pengukur tingkat suara terkalibrasi di dekat mikrofon. Catat alat, posisi, dan interval pengukuran. Interval 30 detik merupakan usulan operasional proyek, bukan standar universal rumah sakit. Aplikasi HP yang belum diverifikasi diberi keterangan sebagai estimasi. Tanpa alat, tulis bahwa kebisingan tidak diukur.')
h('Kedudukan SNR')
p('SNR tidak wajib dihitung pada pengujian awal ini. Perhitungannya memerlukan metode yang dapat memisahkan daya ucapan dan bising, misalnya pencampuran dua berkas secara terkontrol. SNR tidak diperoleh dengan mengurangi dua bacaan dBA sembarang.')
p('Tidak ada satu angka kebisingan yang menjamin transkripsi benar. Kondisi yang dicatat digunakan untuk menjelaskan hasil; ketepatan sistem tetap dinilai melalui perbandingan dengan acuan.')
source('CDC/NIOSH, Sound Level Meter App; rancangan pengukuran pada dokumen STT PA Revisi.')

page('Ketepatan kata dan pembicara','Ukuran hasil transkripsi')
h('Tingkat kesalahan kata')
p('Word Error Rate, disingkat WER, menunjukkan banyaknya kata yang salah, hilang, atau ditambahkan dibanding transkrip acuan. Acuan dibuat dengan mendengarkan audio yang benar-benar direkam, bukan menyalin naskah simulasi.')
note('Rumus WER','Jumlah kata salah, hilang, dan tambahan ÷ jumlah kata acuan × 100%. Nilai lebih rendah berarti lebih sedikit kesalahan kata.')
table(['Acuan dari audio','Contoh hasil STT','Hasil perhitungan'],[
('“Saya tidak demam.”','“Saya demam.”','Satu kata hilang dari tiga kata: 1 ÷ 3 × 100% = 33,33%.')],[5,5,6.8])
p('Huruf besar, tanda baca, penulisan angka, dan kata pengisi mengikuti aturan yang sama pada kedua teks. Kata yang mengubah makna tidak boleh dibuang. Untuk seluruh rekaman, jumlahkan semua kesalahan dan semua kata acuan sebelum menghitung persentase gabungan. WER dapat melebihi 100% bila terdapat banyak kata tambahan.')
h('Ketepatan atribusi pembicara')
p('Pemisahan pembicara mengelompokkan ucapan menurut suara. Atribusi peran menentukan kelompok itu sebagai perawat atau pasien berdasarkan konteks. Penilaian PA menghitung kata yang cocok dengan acuan dan mempunyai peran yang benar, dibanding seluruh kata cocok yang dapat diberi label acuan.')
p('Ilustrasi: 18 dari 20 kata cocok mempunyai peran benar, sehingga ketepatan peran 90%. Jika acuan berisi 25 kata, cakupan penilaian adalah 80%. Kedua angka dilaporkan agar nilai peran yang tinggi tidak menutupi kata yang gagal dikenali.')
p('Jika tidak ada kata yang dapat dinilai, hasil ditulis tidak dapat dihitung. Ukuran peran ini bukan ukuran kesalahan pemisahan pembicara berbasis durasi audio. Hasil sebelum dan setelah koreksi disimpan terpisah.')
source('Tran dkk. (2023); NIST SCTK; definisi atribusi pada naskah PA. Semua angka di halaman ini merupakan ilustrasi.')

page('Informasi penting dan perubahan hasil','Pemeriksaan makna')
p('Kesalahan satu kata dapat memberi dampak makna yang besar. Karena itu, penilaian tidak berhenti pada WER. Empat kelompok informasi dari rancangan STT diperiksa secara terpisah menggunakan audio dan acuan manusia.')
table(['Informasi','Contoh fiktif','Kesalahan yang diperiksa'],[
('Penyangkalan','“Saya tidak muntah.”','Kata tidak hilang atau berubah sehingga keluhan menjadi positif.'),
('Angka, satuan, dan koreksi','“Tujuh, maksud saya empat dari sepuluh.”','Angka atau frasa koreksi hilang; transkrip mentah seharusnya mempertahankan ucapan koreksi.'),
('Waktu','“Batuk sejak dua hari lalu.”','Dua hari berubah menjadi dua minggu atau keterangannya hilang.'),
('Ketidakpastian','“Saya belum tahu alergi obat.”','Belum tahu diubah menjadi jawaban pasti.')],[4,6,6.8])
p('Tingkat kesalahan tiap kategori dihitung dari jumlah informasi salah atau hilang dibagi jumlah informasi acuan pada kategori tersebut. Jika dari sepuluh penyangkalan terdapat dua yang berubah dan satu hilang, tingkat kesalahannya 30%. Informasi tambahan tanpa sumber dicatat tersendiri. Satu informasi tidak dihitung berulang dalam kategori yang sama; persentase antarkategori tidak dijumlahkan.')
h('Perubahan WER antarkondisi')
p('Bandingkan rekaman dengan skenario dan pemeran yang sama. Perubahan WER adalah WER kondisi uji dikurangi WER kondisi tenang. Jika hasil tenang 10% dan hasil dengan kipas 15%, perubahannya bertambah lima poin persentase. Ini berbeda dari kenaikan lima persen secara relatif.')
p('Kondisi jauh dan pelan merupakan perubahan gabungan. Kesimpulan yang sah menyebut hasil pada kondisi gabungan tersebut, bukan pengaruh jarak saja. Laporkan pasangan rekaman yang tidak lengkap dan percobaan yang gagal.')
source('Ellis dkk., WER is Unaware; Feng dkk., ASR-GLUE; operasionalisasi pada dokumen STT PA Revisi. Contoh angka bukan hasil pengukuran.')

page('Contoh pembacaan hasil pengujian','Ilustrasi perhitungan')
p('Contoh ini mempertahankan perhitungan pada dokumen STT yang digabungkan. Seluruh angka bersifat hipotetis dan hanya menunjukkan cara membaca hasil, bukan hasil eksperimen manusia atau pengukuran ruangan.')
table(['Ukuran','Contoh hasil','Asal perhitungan'],[
('Kondisi rekaman','Kipas menyala; jarak 50 cm','Pengaturan simulasi yang dicatat.'),
('Kebisingan latar','55 dBA; LAeq 30 detik','Angka ilustrasi, bukan pengukuran lokasi.'),
('Kesalahan kata','WER 15%','10 kata salah + 4 hilang + 1 tambahan, dibagi 100 kata acuan.'),
('Kata cocok','86 kata','100 kata acuan dikurangi 10 salah dan 4 hilang.'),
('Peran benar','93,02%','80 kata berperan benar dibagi 86 kata cocok yang dapat dinilai.'),
('Cakupan penilaian peran','86%','86 kata yang dinilai dibagi 100 kata acuan.'),
('Kesalahan penyangkalan','20%','Satu penyangkalan salah atau hilang dari lima penyangkalan acuan.'),
('Perubahan WER','Bertambah 7 poin persentase','WER dengan kipas 15% dikurangi WER tenang 8%.')],[4.3,4.7,7.8])
h('Contoh kesimpulan yang sesuai')
p('“Pada pasangan rekaman ini, kondisi kipas menghasilkan WER tujuh poin persentase lebih tinggi daripada kondisi tenang. Peran pembicara tepat pada 80 dari 86 kata yang dapat dinilai, tetapi masih terdapat satu kesalahan penyangkalan dari lima informasi acuan.”')
h('Makna bagi penggunaan sistem')
p('Hasil tersebut menunjukkan bagian yang perlu diperiksa perawat: ketepatan kata, label pembicara, dan penyangkalan. Satu contoh tidak membuktikan kipas selalu menurunkan akurasi. Kesimpulan penelitian dibuat setelah seluruh rekaman dianalisis, termasuk jumlah kegagalan dan cakupan data yang dapat dinilai.')
source('Contoh hitungan pada Rancangan Pengujian Khusus STT PA Revisi; tidak ada angka hasil baru yang dibuat.')

page('Penilaian manfaat penyusunan draf','Pengujian LLM')
p('Kedua kelompok menerima transkrip STT yang sama dan menghasilkan format catatan akhir yang sama. Kelompok tanpa LLM menyusun catatan dari transkrip. Kelompok dengan LLM memeriksa serta menyunting draf yang disediakan. Dengan demikian, perbedaan hasil dapat dibahas sebagai manfaat bantuan penyusunan draf.')
table(['Ukuran','Yang diperiksa','Hubungan dengan manfaat'],[
('Kelengkapan','Berapa banyak fakta relevan dari acuan yang tercakup dengan benar.','Menilai apakah informasi penting tetap masuk ke catatan.'),
('Kesesuaian isi','Apakah isi mempertahankan pokok informasi, penyangkalan, waktu, dan sumbernya.','Menilai apakah catatan dapat dipakai setelah tinjauan.'),
('Konsistensi faktual','Berapa banyak pernyataan keluaran yang didukung sumber.','Menilai tambahan tanpa dasar atau perubahan makna.'),
('Waktu penyelesaian','Waktu membaca, menyusun atau mengoreksi, sampai catatan siap.','Menilai pengurangan atau penambahan beban penyusunan catatan.')],[4,6.7,6.1])
h('Draf awal dan catatan akhir')
p('Draf sebelum diedit dinilai tersendiri agar kesalahan model tidak tertutup oleh koreksi perawat. Catatan akhir kemudian dibandingkan dengan catatan tanpa LLM. Waktu proses mesin dipisahkan dari waktu kerja manusia, termasuk waktu memeriksa kesalahan.')
h('Keadilan penilaian')
p('Gunakan penugasan berimbang, format yang sama, dan akses mendengarkan ulang audio yang setara. Hindari satu orang mengerjakan rekaman identik pada kedua kelompok. Dua penilai dapat memeriksa keluaran tanpa diberi tahu kelompoknya, lalu menyelesaikan perbedaan penilaian.')
note('Pembacaan hasil','Catatan lebih cepat tetapi lebih banyak salah menunjukkan pertukaran kualitas dan waktu. Manfaat tidak disimpulkan hanya dari panjang ringkasan, tampilan yang rapi, atau keberhasilan proses otomatis.')
source('Ben Abacha dkk. (2023); Asgari dkk. (2025); Panduan Eksperimen STT dan LLM PA.')

page('Pelaksanaan dan bukti penelitian','Tahapan kerja')
table(['Tahap','Kegiatan','Bukti yang disimpan'],[
('Peninjauan','Perawat memeriksa dialog, kebutuhan data, dan kecocokan dengan pengkajian; pembimbing meninjau rancangan.','Naskah final, daftar fakta, dan catatan validasi.'),
('Latihan','Mencoba dialog serta memastikan rekaman, transkrip, draf, penyuntingan, dan ekspor berjalan.','Catatan kendala latihan yang dipisahkan dari data utama.'),
('Pengambilan data','Merekam sesuai urutan kondisi yang ditetapkan, dengan persetujuan pemeran.','Audio asli, waktu, perangkat, jarak, bahasa, dan kondisi ruang.'),
('Penyusunan acuan','Dua penyusun mendengarkan audio dan menyepakati transkrip, peran, serta fakta.','Acuan manual dan catatan penyelesaian perbedaan.'),
('Penilaian','Menghitung kesalahan STT dan menilai dokumentasi serta waktu kerja.','Hasil mentah, draf awal, catatan akhir, dan lembar penilaian.'),
('Pelaporan','Merangkum hasil menurut kondisi dan menjelaskan kesalahan serta keterbatasannya.','Tabel hasil, contoh kesalahan, dan kesimpulan sesuai data.')],[3.3,7.2,6.3])
h('Pengelolaan bahan')
p('Simpan audio dan hasil tiap tahap secara terpisah agar perubahan dapat ditelusuri. Gunakan identitas simulasi; jangan memasukkan data pasien nyata atau kunci layanan ke dalam bahan publik. Perubahan model, pengaturan, dan versi aplikasi dicatat sebelum data utama dikumpulkan.')
h('Pengujian fungsi pendukung')
p('Periksa juga kondisi izin mikrofon ditolak, jaringan terputus, proses LLM gagal, penyuntingan, ekspor, dan pembukaan kembali catatan. Hasilnya dilaporkan sebagai pengujian fungsi, bukan dicampurkan ke angka akurasi transkripsi.')
source('Protokol pengambilan data dan batas privasi proyek. Penelitian dengan pasien atau lokasi rumah sakit nyata memerlukan prosedur institusi yang sesuai.')

page('Nilai dan kebermanfaatan penelitian','Hasil yang dituju')
p('Nilai PA terletak pada bantuan yang dapat ditunjukkan melalui bukti: bagian pekerjaan dokumentasi yang lebih mudah diselesaikan, mutu informasi yang dipertahankan, dan kondisi penggunaan yang masih membutuhkan perhatian.')
table(['Pihak atau kebutuhan','Manfaat yang diharapkan','Bukti yang digunakan'],[
('Perawat','Penyusunan catatan lebih terbantu tanpa kehilangan kendali untuk memeriksa dan memperbaiki.','Waktu penyelesaian, jumlah/kualitas koreksi, dan hasil catatan akhir.'),
('Dokter dan kelanjutan pelayanan','Informasi pengkajian lebih terstruktur dan sumbernya dapat diperiksa.','Kelengkapan serta kesesuaian dokumentasi; manfaat klinis langsung belum diuji.'),
('Pengembangan sistem','Mengetahui kondisi rekaman dan jenis ucapan yang rawan keliru.','Kesalahan kata, pembicara, dan informasi penting pada tiap kondisi.'),
('Kontribusi akademik','Bukti penerapan STT dan LLM untuk dokumentasi percakapan perawat–pasien berbahasa Indonesia.','Perbandingan terkontrol, acuan manusia, hasil tiap tahap, dan batas kesimpulan.')],[4.1,6.6,6.1])
h('Bentuk kesimpulan yang diharapkan')
p('Penelitian dapat menjelaskan seberapa tepat transkripsi pada kondisi simulasi, informasi apa yang paling sering berubah, dan apakah draf LLM membantu penyelesaian catatan dengan mutu yang tetap terjaga. Jika hasil belum lebih baik, jenis kesalahannya tetap menjadi temuan untuk perbaikan.')
p('Pengurangan beban administrasi seluruh rumah sakit, peningkatan keselamatan pasien, ketepatan diagnosis, dan keberhasilan klaim memerlukan penelitian lanjutan. Keempat hal tersebut tidak dinyatakan sebagai hasil hanya karena fitur aplikasi tersedia.')
note('Arah akhir PA','Membantu dokumentasi pengkajian melalui transkrip yang dapat ditelusuri dan draf yang dapat diperiksa, kemudian membuktikan kualitas serta manfaatnya melalui pengujian yang sesuai.')

page('Validasi kebutuhan dan contoh pengkajian','Persiapan penerapan')
p('Sebelum naskah digunakan untuk pengambilan data utama, perawat atau dosen keperawatan menilai kewajaran percakapan dan kecukupan informasi. Kesesuaian dengan SDKI diperiksa menggunakan edisi yang digunakan institusi, tanpa mengubah aplikasi menjadi penetap diagnosis.')
table(['Aspek yang ditinjau','Catatan peninjau'],[
('Kewajaran dialog dan bahasa pasien','........................................................................................'),
('Kelengkapan topik pengkajian yang diperlukan','........................................................................................'),
('Pemisahan laporan pasien dan hasil pemeriksaan','........................................................................................'),
('Ketepatan negasi, angka, waktu, dan ketidakpastian','........................................................................................'),
('Edisi dan bagian SDKI yang diperiksa','........................................................................................'),
('Data yang masih perlu dilengkapi','........................................................................................'),
('Nama, kualifikasi, dan tanggal tinjauan','........................................................................................'),
('Keputusan serta perbaikan naskah','........................................................................................')],[8,8.8])
h('Kebutuhan yang dikonfirmasi di unit pelayanan')
p('Dokumentasikan jenis formulir yang dipakai, apakah pencatatan menggunakan kertas atau elektronik, kapan informasi ditulis ulang, siapa yang menerima hasilnya, dan bagian pekerjaan yang paling sering memerlukan koreksi. Gunakan contoh format kosong atau tersamarkan sesuai prosedur institusi.')
p('Dengan konfirmasi tersebut, masalah penelitian dapat dirumuskan secara spesifik. Alasan pengembangan tidak berhenti pada pernyataan bahwa pencatatan masih manual, tetapi menunjukkan pekerjaan yang berulang, bantuan yang dibutuhkan, serta cara menilai perubahan setelah sistem digunakan.')

page('Referensi','Landasan pelayanan dan dokumentasi')
p('Tautan berikut dapat dibuka langsung. Rujukan menjelaskan dasar konsep dan metode; angka pada contoh kasus maupun perhitungan tetap merupakan ilustrasi. Sumber diperiksa dalam penyusunan dokumen pada 25 Oktober 2026.')
refs1=[
('Kementerian Kesehatan Republik Indonesia. (2022). Peraturan Menteri Kesehatan Nomor 24 Tahun 2022 tentang Rekam Medis.','https://jdih.kemkes.go.id/documents/peraturan-menteri-kesehatan-nomor-24-tahun-2022','Landasan pencatatan klinis, identitas, waktu, autentikasi, dan integrasi catatan.'),
('Kementerian Kesehatan Republik Indonesia. (2021). Peraturan Menteri Kesehatan Nomor 26 Tahun 2021 tentang Pedoman INA-CBG.','https://jdih.kemkes.go.id/documents/peraturan-menteri-kesehatan-nomor-26-tahun-2021','Pemisahan peran dokter, koder, dan verifikator serta konteks pengodean pembiayaan.'),
('Direktorat Jenderal Pelayanan Kesehatan. (2024). Instrumen Survei Akreditasi Rumah Sakit, Keputusan Nomor HK.02.02/D/47104/2024.','https://keslan.kemkes.go.id/unduhan/fileunduhan_1737603973_377193.pdf','Dasar pembahasan pengkajian dan pengkajian ulang. Bukan klaim aplikasi telah memenuhi akreditasi.'),
('Kementerian Kesehatan Republik Indonesia. (2020). Standar Profesi Perawat.','https://jdih.kemkes.go.id/documents/keputusan-menteri-kesehatan-nomor-hk0107menkes4252020','Konteks kompetensi dan proses keperawatan.'),
('Tim Pokja SDKI DPP PPNI. (2017). Standar Diagnosis Keperawatan Indonesia: Definisi dan Indikator Diagnostik, edisi pertama.','https://library.poltekkes-smg.ac.id/opac/index.php?id=3279&p=show_detail','Katalog mengonfirmasi identitas buku. Isi lengkap indikator belum diperiksa; validasi memerlukan buku asli.'),
('Kementerian Kesehatan Republik Indonesia. SATUSEHAT Platform: Resume Medis – Rawat Jalan.','https://satusehat.kemkes.go.id/platform/docs/id/interoperability/rme-rawat-jalan/','Memperjelas cakupan data pelayanan rawat jalan dan resume.'),
]
for title,url,desc in refs1:p(title);link('Buka sumber',url);pa=p(desc);pa.paragraph_format.space_after=Pt(12);[setattr(r.font,'size',Pt(9)) for r in pa.runs]

page('Referensi','Keperawatan dan evaluasi sistem')
refs2=[
('Hendrich, A., Chow, M. P., Skierczynski, B. A., & Lu, Z. (2008). A 36-Hospital Time and Motion Study: How Do Medical-Surgical Nurses Spend Their Time? The Permanente Journal, 12(3), 25–34.','https://pmc.ncbi.nlm.nih.gov/articles/PMC3037121/','Dasar pentingnya dokumentasi sebagai sasaran perbaikan proses. Tidak dipakai untuk mengasumsikan waktu kerja lokal.'),
('Open RN. Nursing Fundamentals 2e: Assessment; Evaluation; Applying the Nursing Process—Comfort.','https://wtcs.pressbooks.pub/nursingfundamentals/chapter/4-3-assessment/','Dasar pembedaan data subjektif dan objektif, evaluasi keperawatan, serta pengkajian kenyamanan. Bagian terkait dapat diakses melalui daftar isi buku.'),
('Tran, B. D., dkk. (2023). Automatic speech recognition performance for digital scribes: a performance comparison between general-purpose and specialized models tuned for patient-clinician conversations. AMIA Annual Symposium Proceedings 2022.','https://scholarlycommons.henryford.com/research_articles/60/','Evaluasi transkripsi serta atribusi pembicara dalam percakapan klinis; hasilnya bukan target angka PA.'),
('Ben Abacha, A., dkk. (2023). An Investigation of Evaluation Methods in Automatic Medical Note Generation. Findings of ACL, 2575–2588.','https://aclanthology.org/2023.findings-acl.161/','Penilaian catatan melalui fakta, penghilangan, dan tambahan informasi.'),
('Asgari, E., dkk. (2025). A framework to assess clinical safety and hallucination rates of LLMs for medical text summarisation. npj Digital Medicine, 8, 274.','https://www.nature.com/articles/s41746-025-01670-7','Dasar perhatian terhadap kesalahan ringkasan. Rubrik lokal PA tetap memerlukan peninjauan.'),
]
for title,url,desc in refs2:p(title);link('Buka sumber',url);pa=p(desc);pa.paragraph_format.space_after=Pt(11);[setattr(r.font,'size',Pt(9)) for r in pa.runs]

page('Referensi dan bahan penyusunan','Pengujian STT dan asal ilustrasi')
refs3=[
('Feng, L., dkk. ASR-GLUE: A New Multi-task Benchmark for ASR-Robust Natural Language Understanding (versi naskah 2022).','https://arxiv.org/html/2108.13048v2'),
('Ellis, Z., dkk. WER is Unaware: Assessing How ASR Errors Distort Clinical Understanding in Patient Facing Dialogue (versi Januari 2026).','https://arxiv.org/abs/2511.16544v3'),
('CDC/NIOSH. (2024). Sound Level Meter App.','https://www.cdc.gov/niosh/noise/about/app.html'),
('National Institute of Standards and Technology. Speech Recognition Scoring Toolkit.','https://github.com/usnistgov/SCTK')]
for title,url in refs3:p(title);link('Buka sumber',url)
h('Bahan proyek yang disatukan')
p('Rancangan Pengujian Khusus STT PA Revisi, 24 Oktober 2026; Panduan Eksperimen STT dan LLM PA; panduan pengambilan data; dokumentasi pengkajian sebelumnya; serta naskah Proyek Akhir dan dokumen konsep/progres dari folder Drive yang diberikan pengguna.')
link('Naskah Proyek Akhir','https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit')
h('Asal ilustrasi')
p('Ilustrasi pembuka dibuat dengan bantuan AI untuk dokumen ini. Ilustrasi kondisi pengujian diambil dari dokumen STT yang digabungkan. Diagram alur dibuat khusus untuk menjelaskan isi. Seluruhnya merupakan gambar konseptual, bukan dokumentasi lapangan, foto pasien, atau bukti hasil penelitian.')
p('Dokumen ini merupakan penyelarasan konsep dan rancangan pengujian. Kesesuaian indikator SDKI, kebutuhan unit pelayanan, serta hasil eksperimen utama diselesaikan melalui validasi dan pelaksanaan penelitian.')

dest=OUT/'Dokumentasi-Pengkajian-dan-Pengujian-PA.docx'
d.save(dest)
(OUT/'Dokumentasi-Pengkajian-dan-Pengujian-PA.md').write_text('\n'.join(md),encoding='utf8')
(ROOT/'.work-pengkajian-pa/revisi/pages-intended.json').write_text(json.dumps(['Sampul']+pages,ensure_ascii=False,indent=2),encoding='utf8')
print(dest);print(json.dumps({'intended_pages':1+len(pages),'tables':len(d.tables),'images':len(d.inline_shapes),'paragraphs':len(d.paragraphs)},ensure_ascii=False))
