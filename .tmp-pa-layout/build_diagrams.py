import sys
from pathlib import Path
sys.path.insert(0, str(Path('docs/.work-speech/lib').resolve()))
from PIL import Image, ImageDraw, ImageFont

OUT = Path('Dokumentasi/Pengkajian-PA/diagram-mastra')
OUT.mkdir(parents=True, exist_ok=True)
FONT = 'C:/Windows/Fonts/arial.ttf'
BOLD = 'C:/Windows/Fonts/arialbd.ttf'
INK = '#17324d'
def font(n, bold=False): return ImageFont.truetype(BOLD if bold else FONT, n)
def wrap(draw, text, f, width):
    lines=[]
    for para in text.split('\n'):
        line=''
        for word in para.split():
            candidate=(line+' '+word).strip()
            if draw.textlength(candidate,font=f)>width and line:
                lines.append(line); line=word
            else: line=candidate
        lines.append(line)
    return lines
def canvas(title, subtitle, height=1000):
    im=Image.new('RGB',(1600,height),'white'); d=ImageDraw.Draw(im)
    d.text((55,32),title,font=font(40,True),fill=INK)
    d.text((55,90),subtitle,font=font(25),fill='#526779')
    return im,d
def box(d,xy,title,body,tint='#edf4f8'):
    x,y,x2,y2=xy
    d.rounded_rectangle(xy,18,fill=tint,outline='#bccbd6',width=2)
    ty=y+21
    for line in wrap(d,title,font(30,True),x2-x-44):
        d.text((x+22,ty),line,font=font(30,True),fill=INK); ty+=37
    ty+=10
    for line in wrap(d,body,font(27),x2-x-44):
        d.text((x+22,ty),line,font=font(27),fill=INK); ty+=35
    assert ty <= y2+2, (title,ty,y2)
def line(d,pts,dashed=False):
    if dashed:
        for a,b in zip(pts[:-1],pts[1:]):
            dist=((b[0]-a[0])**2+(b[1]-a[1])**2)**.5
            for n in range(0,int(dist),18):
                e=min(n+10,dist)
                d.line([(a[0]+(b[0]-a[0])*n/dist,a[1]+(b[1]-a[1])*n/dist),(a[0]+(b[0]-a[0])*e/dist,a[1]+(b[1]-a[1])*e/dist)],fill='#718a9b',width=3)
    else:d.line(pts,fill='#718a9b',width=3)
def save(im,name): im.save(OUT/name)

im,d=canvas('Arsitektur dokumentasi dengan agent Mastra','Rancangan utama PA | Sambungan Mastra ke modul dokumentasi masih dikembangkan',1080)
box(d,(55,155,740,365),'Aplikasi Android AI Hub','Flutter menangani rekaman. WebView menampilkan sesi, transkrip, draf, dan hasil suntingan.')
box(d,(865,155,1545,365),'AssemblyAI · layanan STT','Menerima audio. Mengembalikan transkrip, kelompok pembicara, dan waktu segmen.')
line(d,[(740,255),(865,255)])
box(d,(55,450,740,675),'Supabase · akun dan data','Menyimpan sesi, transkrip, dan dokumentasi. Akses tetap mengikuti perawat pemilik sesi.')
line(d,[(390,365),(390,450)])
box(d,(865,450,1545,675),'Agent Mastra · pengelola AI','Menerima transkrip dan instruksi. Memanggil model LLM untuk menyusun draf pengkajian.', '#e9f3ed')
line(d,[(740,320),(800,320),(800,555),(865,555)],True)
box(d,(865,760,1545,945),'Model LLM di server agent','Penyedia, model, dan versi dicatat saat uji. Mastra mengatur pemanggilan model tersebut.')
line(d,[(1200,675),(1200,760)])
box(d,(55,760,740,945),'Pemeriksaan dan pembagian','Perawat memeriksa draf. Dokter menerima dokumen di luar aplikasi tanpa akun dokter.')
d.text((55,995),'Garis putus-putus: sambungan yang masih direncanakan. Garis biasa: hubungan komponen.',font=font(25),fill=INK)
save(im,'arsitektur.png')

im,d=canvas('Alur kerja dokumentasi','Baca tahap 1 sampai 6 | Setiap hasil otomatis diperiksa perawat',1000)
items=[('1. Perawat merekam','Isi identitas fiktif pada uji. Rekam percakapan perawat dan pasien.'),('2. STT menyalin audio','AssemblyAI menghasilkan transkrip asli dan kelompok pembicara.'),('3. Mastra menyusun draf','Agent memakai LLM untuk mengolah transkrip menjadi lima bagian catatan.'),('4. Perawat memeriksa','Cocokkan transkrip, peran, angka, negasi, dan informasi yang belum pasti.'),('5. Perawat menyimpan','Sunting draf hingga sesuai sumber. Simpan transkrip asli dan catatan akhir.'),('6. Dokter menelaah','Perawat membagikan teks, PDF, atau DOCX. Telaah dokter di luar aplikasi.')]
for i,(t,b) in enumerate(items):
    row,col=divmod(i,2); x=55+col*770; y=155+row*255
    box(d,(x,y,x+715,y+220),t,b,'#e9f3ed' if i==2 else '#edf4f8')
d.text((55,945),'Mastra pada tahap 3 adalah rancangan integrasi; bukan klaim fitur dokumentasi sudah selesai.',font=font(25),fill=INK)
save(im,'alur-kerja.png')

im,d=canvas('Peran pengguna dan layanan','Perawat mengoperasikan aplikasi; dokter menelaah hasil di luar aplikasi',850)
box(d,(55,165,490,650),'Perawat','Membuat sesi\nMerekam percakapan\nMemeriksa transkrip\nMenyunting draf\nMenyimpan dan membagikan')
box(d,(580,165,1030,405),'Layanan pemrosesan','AssemblyAI menyalin audio. Agent Mastra dirancang mengelola penyusunan draf dengan LLM.','#e9f3ed')
box(d,(580,455,1030,650),'Penyimpanan','Akun, sesi, transkrip, dan dokumen dibatasi pada pemilik sesi.')
box(d,(1120,165,1545,650),'Dokter','Menerima dokumen yang telah diperiksa.\nMenelaah informasi untuk verifikasi diagnosis di luar aplikasi.\nTidak merekam suara di sistem.')
line(d,[(490,280),(580,280)]);line(d,[(490,550),(580,550)]);line(d,[(1030,550),(1120,550)],True)
d.text((55,730),'Pembagian kepada dokter dilakukan oleh perawat melalui berkas atau salinan teks.',font=font(27),fill=INK)
save(im,'peran.png')

im,d=canvas('Perpindahan dan penyimpanan data','Baca urutan dari atas ke bawah | Data sumber tetap dapat ditelusuri',1020)
rows=[('Perekaman','Perawat memasukkan identitas sesi dan merekam percakapan.','Audio lokal dan metadata sesi'),('Transkripsi','AssemblyAI memproses audio menjadi teks berlabel pembicara.','Transkrip asli dan label awal'),('Penyusunan draf','Agent Mastra dirancang mengirim transkrip ke LLM dan menerima draf.','Draf awal untuk diperiksa'),('Pemeriksaan','Perawat memperbaiki isi, menyimpan, dan mengekspor catatan.','Catatan akhir untuk telaah dokter')]
for i,(a,b,c) in enumerate(rows):
    y=155+i*200
    box(d,(55,y,1055,y+170),str(i+1)+'. '+a,b,'#e9f3ed' if i==2 else '#edf4f8')
    box(d,(1130,y,1545,y+170),'Data yang dipertahankan',c)
    line(d,[(1055,y+85),(1130,y+85)])
d.text((55,970),'Audio dan versi keluaran penelitian disalin ke arsip terkontrol, terpisah dari data operasional.',font=font(25),fill=INK)
save(im,'aliran-data.png')

im,d=canvas('Pemrosesan dan penanganan kegagalan','Baca tahap 1 sampai 4 | Tindakan bergantung pada sumber yang masih tersedia',1010)
rows=[('1. Selesai merekam','Kirim audio untuk transkripsi.','Jika pengiriman gagal','Coba ulang selama audio masih tersedia. Catat kegagalan.'),('2. Terima transkrip','Pertahankan teks asli dan label pembicara.','Jika peran tertukar','Perawat memeriksa dan mengoreksi peran berdasarkan konteks sesi.'),('3. Minta draf ke Mastra','Agent dan LLM menyusun catatan dari transkrip.','Jika agent atau model gagal','Gunakan transkrip untuk menyusun catatan manual. Catat waktu dan penyebab.'),('4. Periksa dan simpan','Perawat menyunting lalu membagikan hasil.','Jika penyimpanan gagal','Periksa data yang tersisa. Jangan menganggap catatan telah tersimpan.')]
for i,(a,b,c,e) in enumerate(rows):
    y=150+i*195
    box(d,(55,y,770,y+170),a,b,'#e9f3ed' if i==2 else '#edf4f8')
    box(d,(825,y,1545,y+170),c,e,'#fff4e7')
d.text((55,955),'Jalur Mastra merupakan rancangan integrasi. Keberhasilan pemulihan tetap harus diuji.',font=font(25),fill=INK)
save(im,'pemrosesan.png')
print('\n'.join(str(p.resolve()) for p in OUT.glob('*.png')))
