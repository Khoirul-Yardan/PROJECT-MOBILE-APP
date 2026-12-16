import sys,pathlib,json,html,base64,re
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from docx.oxml.ns import qn
R=pathlib.Path(__file__).parent
d=Document('Audit-PA-2026-12-15/NAWALA-D3-Revisi-Audit.docx')
d.paragraphs[371].text='Angka pada bab ini berasal dari arsip eksperimen uji20-aai-20261202 [31], yang diperiksa pada 15 Desember 2026. Tanggal pada nama arsip dibedakan dari tanggal perekaman dan pemanggilan model. PDF laporan 2 Desember [32] merupakan versi historis yang tidak digabungkan ke hasil ini.'
d.paragraphs[402].text='5. Naskah memakai arsip lokal yang dapat dihitung ulang sebagai sumber analisis; PDF 2 Desember dipisahkan sebagai versi historis. Validasi acuan masih diperlukan. Kualitas dokumentasi akhir, atribusi pembicara, penghematan waktu kerja perawat, integrasi menyeluruh, dan manfaat klinis belum dibuktikan oleh eksperimen koreksi transkrip ini.'
d.paragraphs[444].text='Lampiran memuat identitas 20 unit audio dan status acuannya, format catatan evaluasi, serta contoh keluaran dokumentasi fiktif.'
d.tables[14].cell(1,1).text='Kode unit audio pada manifest, misalnya N01 atau P02; bukan identitas pasien.'
d.tables[14].cell(3,1).text='Kondisi simulasi D35/D50/D60 pada TTS; SNR audio dicatat terpisah. Kebisingan ruangan rekaman manusia tidak diukur langsung.'
d.paragraphs[448].text+=' Lokasi sumber: data-penelitian/uji20-aai-20261202/. SHA-256 manifest.json: 96154f467b6c8c3e2ff38cb72721695d2d54b05993f6d7578d1fd057bfd295ae. SHA-256 analisis.json: fcd5da7e4d8ad8ae61a143fdade426f71f92f4906a7dd6f66f0b7c477376b404. Hash mengidentifikasi salinan yang dihitung ulang, bukan pengesahan validitas acuan.'
def para(p):
 parts=[]
 for run in p.runs:
  text=html.escape(run.text).replace('\n','<br>')
  if run.bold:text='<b>'+text+'</b>'
  if run.italic:text='<i>'+text+'</i>'
  parts.append(text)
  for bl in run._r.xpath('.//a:blip'):
   part=d.part.related_parts[bl.get(qn('r:embed'))]
   parts.append('<img width="530" src="data:'+part.content_type+';base64,'+base64.b64encode(part.blob).decode()+'">')
 txt=''.join(parts)
 if p.style.name=='Heading 1':txt=txt.replace('<br>',' ')
 style='font-family:Times New Roman;font-size:12pt;line-height:150%;margin:0 0 6pt 0;'
 tag='p'
 if p.style.name.startswith('Heading'):
  n=p.style.name.split()[-1];tag='h'+n;style+='font-weight:bold;'
  if n=='1':style+='page-break-before:always;text-align:center;'
 elif p.text.startswith(('Gambar ','Tabel ')):style+='text-align:center;'
 else:style+='text-align:justify;'
 return '<'+tag+' style="'+style+'">'+txt+'</'+tag+'>'
parts=[];start=False
def chart(rows):
 out=['<table style="border-collapse:collapse;width:100%;font-size:11pt"><tr><td>Kondisi</td><td>WER (%) — panjang batang sebanding dengan nilai</td><td>Nilai</td></tr>']
 for label,val in rows:
  bar='▰'*round(val*3)
  out.append('<tr><td style="padding:5px">'+label+'</td><td style="font-family:Courier New;font-size:9pt;color:#17365d">'+bar+'</td><td style="padding:5px">'+str(val).replace('.',',')+'</td></tr>')
 out.append('</table>');return ''.join(out)
from docx.text.paragraph import Paragraph
from docx.table import Table
for el in d.element.body:
 if el==d.paragraphs[362]._p:start=True
 if not start:continue
 if el==d.paragraphs[387]._p:
  parts.append(chart([('STT tanpa praproses',7.7459),('STT dengan praproses',7.5555)]))
 elif el==d.paragraphs[389]._p:
  parts.append(chart([('Manusia — STT',12.43),('Manusia — LLM',11.76),('TTS — STT',4.62),('TTS — LLM',2.23),('Gabungan — STT',7.75),('Gabungan — LLM',6.04)]))
 elif el.tag==qn('w:p'):parts.append(para(Paragraph(el,d)))
 elif el.tag==qn('w:tbl'):
  t=Table(el,d);rows=[]
  for ri,row in enumerate(t.rows):
   cells=[]
   for c in row.cells:
    cells.append('<td style="border:1px solid black;padding:5px;font-family:Times New Roman;font-size:11pt;">'+''.join(para(p) for p in c.paragraphs)+'</td>')
   rows.append('<tr>'+''.join(cells)+'</tr>')
  parts.append('<table style="border-collapse:collapse;width:100%">'+''.join(rows)+'</table>')
out='<html><body>'+''.join(parts)+'</body></html>'
(R/'tail.html').write_text(out,encoding='utf-8')
test='<html><body><p>NAWALA_UJI_FORMAT_1512</p><table border="1"><tr><td>Jenis sumber</td><td>WER STT</td></tr><tr><td>Manusia</td><td>12,43%</td></tr></table>'
test+=para(d.paragraphs[387])+'</body></html>'
(R/'format-test.html').write_text(test,encoding='utf-8')
print('HTML chars',len(out),'tables',out.count('<table'),'images',out.count('<img'))
