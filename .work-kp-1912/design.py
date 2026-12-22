from docx import Document
from docx.shared import Cm,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path
from bs4 import BeautifulSoup
import base64,re
d=Document('laporan.docx')
ps=d.paragraphs
ps[9]._p.getparent().remove(ps[9]._p)
designs=[(3,'Komunikasi WebView dengan Flutter','Ketika perawat memilih fitur perekaman, halaman web mengirim pesan melalui bridge.js. Flutter menerima permintaan dan membuka fitur perangkat. Panah balik menunjukkan bagaimana antarmuka menerima perubahan status. Nama pesan pada diagram mengikuti versi awal aplikasi.'),(2,'Ekspor catatan setelah tinjauan perawat','Perawat memeriksa draf sebelum memilih salin teks, PDF, atau DOCX. Untuk berkas, aplikasi menyiapkan salinan sementara dan membuka pilihan berbagi Android. Status pengiriman tidak menyatakan bahwa dokter telah memverifikasi isi catatan.'),(4,'Penyajian antarmuka dan pengujian perangkat','Jalur kiri menunjukkan pembangunan kontainer web dan penyajian berkas oleh Nginx. Jalur kanan memperlihatkan pemasangan aplikasi Android. Keduanya bertemu saat WebView memuat alamat layanan web. Diagram ini mendokumentasikan skenario pengujian lokal.')]
def ins(target,t,sz=11,b=False,center=False,br=False):
 p=target.insert_paragraph_before()
 p.alignment=1 if center else 3
 p.paragraph_format.page_break_before=br
 p.paragraph_format.line_spacing=1.15
 r=p.add_run(t);r.font.name='Times New Roman';r.font.size=Pt(sz);r.bold=b
 return p
def hp(t,sz=11,b=False,a='justify'):
 return f'<p style="margin:4pt 0pt;text-align:{a};line-height:1.15"><span style="font-family:Times New Roman;font-size:{sz}pt;font-weight:{700 if b else 400}">{t}</span></p>'
def load(n):return Path(f'part{n}.html').read_text(encoding='utf8')
def save(n,t):Path(f'part{n}.html').write_text(t,encoding='utf8')
save(1,re.sub(r'<img [^>]+>','',load(1)))
title='3.3 Integrasi Aplikasi dan Infrastruktur'
ins(ps[119],title);save(7,load(7)+hp(title,10,False,'left'))
s=''
for j,(n,label,txt) in enumerate(designs):
 cap=f'Gambar 3.{12+j} {label}'
 ins(ps[133],cap)
 s+=hp(cap,10,False,'left')
 header=title if j==0 else ['','Ekspor dokumentasi','Pengujian pada perangkat Android'][j]
 ins(ps[244],header,12,True,False,True)
 ins(ps[244],txt)
 path=f'diag{n}.png'
 ins(ps[244],'',center=True).add_run().add_picture(path,width=Cm(13.9))
 ins(ps[244],cap,10,True,True)
 source='Sumber gambar diadaptasi dari Diagram Alur, dokumentasi awal NAWALA [32].'
 ins(ps[244],source,9,False,True)
 data=base64.b64encode(Path(path).read_bytes()).decode()
 from PIL import Image
 im=Image.open(path)
 content=hp(header,12,True,'left')+hp(txt)+f'<p style="text-align:center;margin:4pt 0pt"><img width="456" height="{round(456*im.height/im.width)}" src="data:image/png;base64,{data}"></p>'+hp(cap,10,True,'center')+hp(source,9,False,'center')
 Path(f'design{j}.html').write_text(content,encoding='utf8')
save(8,load(8).replace('Gambar 4.1','Gambar 4.1'))
v=load(8);at=v.rfind('<p ',0,v.index('Gambar 4.1'));save(8,v[:at]+s+v[at:])
v=load(7);mark=v.rfind('<p ',0,v.index('BAB 4'));save(7,v[:mark]+hp(title,10,False,'left')+v[mark:v.rfind('<p ')])
source='[32] Tim NAWALA. Diagram Alur, Doku-Image. Native Bridge, Ekspor dan Bagikan Dokumentasi, serta Deployment dan Uji Perangkat. https://drive.google.com/drive/folders/1PFRGe14D1J74BV0BVH-Jwm90qVcKx8Bm'
ins(ps[320],source,10);save(17,load(17)+hp(source,9.5,False,'left'))
for i in range(67,149):
 if '\t' in ps[i].text:ps[i].text=ps[i].text.split('\t')[0]
for i in [7,8,9]:
 print(i,BeautifulSoup(load(i),'html.parser').get_text(' ')[:900])
d.save('../Laporan Kerja Praktik NAWALA - Desain Sistem.docx')
for i in range(20):
 v=load(i)
 if i in [11,13,18]:v+='<p style="margin:0pt"><span style="font-size:3pt">&#8203;</span></p>'
 save(i,v)

