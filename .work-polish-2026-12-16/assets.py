import pathlib,sys,json,html,base64,re
from PIL import Image
from editorial import d,M,kept,refmap,cite,R,OLD
def p(s,caption=False):
 return '<p style="font-family:Times New Roman;font-size:'+('11' if caption else '12')+'pt;font-style:normal;font-weight:'+('bold' if caption else 'normal')+';line-height:'+('100' if caption else '150')+'%;text-align:'+('center' if caption else 'justify')+';margin:0 0 6pt 0">'+html.escape(s)+'</p>'
def img(path,maxh,maxw):
 wi,he=Image.open(path).size;scale=min(maxh/he,maxw/wi);w,h=round(wi*scale),round(he*scale)
 return f'<img width="{w}" height="{h}" src="data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()+'">'
ui=[(pathlib.Path('.work-document-review/app-login.png'),'Gambar 3.5 Halaman masuk'),(OLD/'ui-source-05.png','Gambar 3.6 Beranda'),(OLD/'ui-source-06.png','Gambar 3.7 Bot Hub'),(OLD/'ui-source-07.png','Gambar 3.8 Dokumentasi'),(OLD/'ui-source-08.png','Gambar 3.9 Contoh laporan')]
table='<table style="border-collapse:collapse;width:520px"><tr>'
for i,(path,cap) in enumerate(ui):
 if i==3:table+='</tr><tr>'
 span=2 if i<3 else 3;width=172 if i<3 else 258
 table+=f'<td colspan="{span}" style="width:{width}px;border:1px solid #b8b8b8;padding:6px;vertical-align:top;text-align:center"><p style="text-align:center;margin:0">'+img(path,245,width-14)+'</p>'+p(cap,True)+'</td>'
table+='</tr></table>'
(R/'ui-gallery.html').write_text('<html><body>'+p(M[360])+table+'</body></html>',encoding='utf-8')
refs={int(re.match(r'^\[(\d+)\]',q.text)[1]):q.text for q in d.paragraphs if re.match(r'^\[\d+\]',q.text)}
reference_text=[]
for n in kept:
 s=cite(refs[n]);s=s.replace(' Versi pertama terbit 25 September 2024.','')
 reference_text.append(s)
rh='<html><body>'+''.join('<p style="font-family:Times New Roman;font-size:12pt;font-style:normal;font-weight:normal;line-height:150%;text-align:left;margin:0 0 6pt 22pt;text-indent:-22pt">'+html.escape(s)+'</p>' for s in reference_text)+'</body></html>'
(R/'references-27.html').write_text(rh,encoding='utf-8')
(R/'reference-text.json').write_text(json.dumps(reference_text,ensure_ascii=False),encoding='utf-8')
(R/'citation-pass1.json').write_text(json.dumps([[f'[{i}]',f'NAWALAREF{i:02}END'] for i in range(1,34)]),encoding='utf-8')
(R/'citation-pass2.json').write_text(json.dumps([[f'NAWALAREF{i:02}END',f'[{refmap[i]}]' if i in refmap else ''] for i in range(1,34)]),encoding='utf-8')
def make_table(rows,caption,name,widths):
 s='<html><body><table style="border-collapse:collapse;width:520px">'
 for ri,row in enumerate(rows):
  s+='<tr>'
  for i,t in enumerate(row):
   s+=f'<td style="width:{round(widths[i]*520)}px;border:1px solid #777;padding:2px;vertical-align:top'+(';background:#eee' if ri==0 else '')+'"><p style="font-family:Times New Roman;font-size:12pt;font-style:normal;font-weight:'+('bold' if ri==0 else 'normal')+';line-height:150%;text-align:left;margin:0">'+html.escape(t)+'</p></td>'
  s+='</tr>'
 s+='</table>'+p(caption,True)+'</body></html>'
 (R/name).write_text(s,encoding='utf-8')
make_table([
 ['Komponen','Rancangan fungsi','Aspek pengujian'],
 ['Perekaman','Audio Android dan STT setelah rekaman.','Ketepatan transkrip dan waktu.'],
 ['Penyimpanan','Sesi, transkrip, dan draf pada Supabase.','Keutuhan serta akses data.'],
 ['Peran pembicara','Label perawat dan pasien yang dapat diperiksa.','Ketepatan atribusi.'],
 ['Draf pengkajian','Pengelolaan LLM melalui Mastra sebagai rencana integrasi.','Fakta dan struktur draf.'],
 ['Tinjauan','Penyuntingan dan pembagian catatan oleh perawat.','Isi ekspor dan waktu kerja.'],
 ['Pemulihan','Proses ulang dari sumber yang masih tersedia.','Kegagalan dan kehilangan data.'],
],'Tabel 3.1 Komponen rancangan dan pengujian','table-3-1.html',[.23,.43,.34])
make_table([
 ['Parameter','Keterangan'],['Data','Paket pengujian 2 Desember 2026.'],['Jumlah unit','8 rekaman manusia dan 12 TTS.'],['Acuan','6 draf dan 14 naskah; perlu validasi audio.'],['Model STT','universal-2 (AssemblyAI).'],['Model LLM','gemini-3.1-flash-lite.'],['Pengulangan','Tiga panggilan LLM per unit.'],
],'Tabel 4.1 Parameter eksperimen','table-4-1.html',[.29,.71])
make_table([
 ['Komponen','Keterangan'],['Aplikasi','Android berbasis Flutter dan WebView.'],['Layanan','AssemblyAI untuk STT dan Gemini untuk LLM.'],['Perangkat rekam','Identitas mikrofon dan perangkat belum lengkap pada catatan uji.'],['Praproses','Pengurangan derau; versi dan urutan proses perlu dicatat.'],['Jaringan','Kondisi jaringan perlu dicatat untuk perbandingan waktu.'],
],'Tabel 4.2 Perangkat dan layanan pengujian','table-4-2.html',[.3,.7])
print('Prepared UI gallery, 27 references, and three concise tables.')
