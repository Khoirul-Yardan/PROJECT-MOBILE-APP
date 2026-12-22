import docx,io,base64,html,json,re
from docx.shared import Cm,Pt
from pathlib import Path
from PIL import Image
k=docx.Document('kp.docx')
r=docx.Document('ref.docx')
p=k.paragraphs
figs=[
(241,15,11.9,'Arsitektur Tingkat Tinggi Sistem NAWALA','Aplikasi Android menghubungkan perekaman, layanan transkripsi, pengolahan teks, dan penyimpanan sesi. Perawat meninjau draf sebelum membagikannya.'),
(244,16,11.9,'Alur Pemrosesan Percakapan dan Layanan Pendukung','Rekaman diproses menjadi transkrip berlabel dan draf. Transkrip asli tetap tersedia sebagai bahan pemeriksaan.'),
(253,17,11.9,'Diagram Aktivitas Pemrosesan Percakapan dan Penanganan Kegagalan','Jika transkripsi gagal, perawat dapat mengulang proses selama rekaman masih tersedia. Saat penyusunan draf gagal, perawat dapat merujuk ke transkrip.'),
(258,18,11.9,'Diagram Relasi Entitas Basis Data Supabase','Akun perawat terhubung dengan sesi, segmen transkrip, dan draf. Relasi ini menunjukkan model data logis.'),
(263,19,4.6,'Antarmuka Autentikasi Pengguna NAWALA','Perawat masuk menggunakan akun pribadi untuk mengakses sesi miliknya.'),
(266,20,4.6,'Antarmuka Beranda NAWALA','Beranda menyediakan pintasan menuju fitur pendamping dan dokumentasi.'),
(269,1,11.5,'Alur Perekaman hingga Tinjauan Sesi Pengkajian','Diagram rancangan awal Bot BPJS memperlihatkan izin mikrofon, perekaman, dan pemeriksaan catatan. Evaluasi Bab 4 memakai transkripsi dari rekaman yang telah selesai.'),
(272,21,4.6,'Antarmuka Pemilihan Alat Pendamping','Bot Hub menampilkan pilihan alat pendamping yang tersedia bagi perawat.'),
(275,23,7.6,'Antarmuka Tinjauan Draf Pengkajian Terstruktur','Contoh fiktif menunjukkan susunan informasi pengkajian yang perlu diperiksa terhadap transkrip asli.'),
(278,2,11.5,'Alur Ekspor dan Pembagian Dokumentasi','Perawat memeriksa isi sebelum menyalin teks atau mengekspor PDF maupun DOCX. Dokter menelaah hasil di luar aplikasi.'),
(281,22,4.6,'Antarmuka Riwayat Dokumentasi','Halaman dokumentasi menyediakan daftar catatan untuk dibuka kembali oleh pemilik sesi.'),
(318,26,11.9,'Perbandingan SNR dan WER Sebelum dan Sesudah Praproses','Estimasi SNR naik dari 19,615 menjadi 27,115 dB. WER turun dari 7,7459% menjadi 7,5555%.'),
(331,27,11.9,'Grafik Perbandingan Nilai Makro WER Antarmetode Koreksi Transkrip','WER rata-rata pada 20 unit audio sebesar 7,75% untuk STT awal dan 6,04% setelah koreksi LLM.')]
def sub(q,v):
 a=q.runs
 if not a:q.add_run(v);return
 a[0].text=v
 for b in a[1:]:b.text=''
changes=[]
for j,(ix,rid,width,title,desc) in enumerate(figs):
 name='Gambar '+('3.'+str(j+1) if j<11 else '4.'+str(j-10))
 src=Path('diag%d.png'%rid).read_bytes() if rid<3 else r.part.rels['rId%d'%rid].target_part.blob
 source='Diagram Alur, Doku-Image, NAWALA' if rid<3 else 'dokumentasi Proyek Akhir NAWALA'
 caption=name+' '+title
 descr='Keterangan: '+desc+' Sumber: '+source+'.'
 old=p[ix+2].text.strip()
 changes.append(dict(id=j+1,position=ix,title=caption,old=old,desc=descr,placeholder=p[ix].text,oldDesc=p[ix+1].text))
 sub(p[ix],'');p[ix].add_run().add_picture(io.BytesIO(src),width=Cm(width))
 sub(p[ix+1],descr);sub(p[ix+2],caption)
 for a in [ix,ix+1]:p[a].paragraph_format.keep_with_next=True
 q=p[122+j];sub(q,caption+'\t'+q.text.split('\t')[-1])
 im=Image.open(io.BytesIO(src));w=int(width*37.8);h=round(w*im.height/im.width)
 data=base64.b64encode(src).decode()
 image=f'<img src="data:image/{im.format.lower()};base64,{data}" width="{w}" height="{h}">'
 def line(v,z,b=400):return f'<p style="margin:2pt 0pt 4pt 0pt;line-height:1;text-align:center"><span style="font-family:Times New Roman;font-size:{z}pt;font-weight:{b}">{v}</span></p>'
 Path(f'fig{j+1}.html').write_bytes((line(image,9)+line(html.escape(descr),8.5)+line(html.escape(caption),10,700)).encode('ascii','xmlcharrefreplace'))
 Path(f'img{j+1}.html').write_text(image,encoding='ascii')
edits={32:'2. ........................................................',33:'NIP. ....................................................',50:'NIP. ....................................................',306:'Rumah Sakit Islam Surabaya Ahmad Yani menjadi konteks studi kasus. Paket uji menggunakan delapan rekaman simulasi oleh manusia dan dua belas audio sintetis. Lokasi fisik perekaman belum terverifikasi.',308:'Analisis mengacu pada paket pengujian tertanggal 2 Desember 2026.',315:'Praproses menaikkan estimasi rasio sinyal terhadap derau (SNR). WER menurun pada delapan unit, tetap pada tujuh unit, dan meningkat pada lima unit. Tabel 4.3 menyajikan perubahan rata-rata.',304:'Delapan rekaman simulasi dan dua belas audio sintetis berbahasa Indonesia digunakan dalam evaluasi. Kondisi derau sintetis D35, D50, dan D60 tidak menunjukkan hasil pengukuran tingkat bunyi di bangsal. Enam acuan masih berupa draf dan empat belas berasal dari naskah.'}
Path('slots.json').write_text(json.dumps(changes,ensure_ascii=False),encoding='utf8')
Path('edits.json').write_text(json.dumps([dict(old=p[i].text.strip(),new=t) for i,t in edits.items()],ensure_ascii=False),encoding='utf8')
for i,t in edits.items():sub(p[i],t)
k.save('../Kerja Praktik NAWALA - Format Asli.docx')
