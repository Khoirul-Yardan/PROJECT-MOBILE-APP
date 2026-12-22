import pathlib,sys,json,html,base64
sys.path.insert(0,'docs/.work-speech/lib');sys.path.insert(0,'.work-polish-2026-12-16')
from docx import Document
from queue import put
R=pathlib.Path(__file__).parent;d=Document('.work-audit-2026-12-15/scope-final.docx')
def p(s):return '<p style="font-family:Times New Roman;font-size:12pt;font-style:normal;font-weight:normal;line-height:150%;text-align:justify;margin:0 0 6pt 0;text-indent:0">'+html.escape(s)+'</p>'
blocks=[(216,3,[d.paragraphs[216].text+' '+d.paragraphs[217].text,'Standar Diagnosis Keperawatan Indonesia (SDKI) menjadi acuan diagnosis keperawatan yang disebut dalam Standar Profesi Perawat [9, Bab II]. Dalam penelitian ini, SDKI memberi konteks pengkajian; NAWALA tidak menetapkan diagnosis keperawatan. Draf diperiksa perawat dan disiapkan untuk telaah dokter, sedangkan verifikasi klaim berada di luar cakupan.']),
 (221,2,[' '.join(d.paragraphs[i].text for i in [221,222])]),
 (225,2,[' '.join(d.paragraphs[i].text for i in [225,226])]),
 (228,2,[' '.join(d.paragraphs[i].text for i in [228,229])]),
 (282,2,[' '.join(d.paragraphs[i].text for i in [282,283])])]
# Short introductions use a flush left first line, avoiding repeated tiny indented blocks.
for i in [173,186,192,200,205,214,264,267,280,307,310,322,326,335,340,349,351,353,441,449,453]:
 q=d.paragraphs[i]
 if q.text.strip() and q.style.name=='normal' and not q._p.xpath('.//w:br|.//w:commentRangeStart'):
  blocks.append((i,1,[q.text]))
n=2073;put(n,'export',name='before-readability');n+=1
for i,count,paras in blocks:
 file=f'prose-block-{i}.html';(R/file).write_text('<html><body>'+''.join(p(s) for s in paras)+'</body></html>',encoding='utf-8')
 put(n,'find',text=d.paragraphs[i].text,exact=True);put(n+1,'keys',keys=['ArrowLeft','Home']+['Control+Shift+ArrowDown']*count);put(n+2,'clipboard',file='../.work-diagrams-18dec/'+file)
 put(n+3,'find',text=paras[-1],exact=True);put(n+4,'keys',keys=['ArrowRight','Control+ArrowDown','Control+Shift+ArrowDown']);put(n+5,'delete_blank_selection');n+=6
changes={300:'Gambar 3.4 memperlihatkan hubungan data: satu akun perawat dapat memiliki banyak sesi, sedangkan setiap sesi menghubungkan segmen transkrip dan dokumen draf. Konfigurasi layanan terhubung ke akun pemiliknya. Pengenal akun dan sesi menjaga agar setiap catatan tetap dapat ditelusuri ke sumbernya.',
349:'Lampiran A menyajikan setiap unit dengan nomor urut, jenis audio, status acuan, dan hasil WER. Nomor tersebut mengikuti urutan arsip sehingga hasil tetap dapat ditelusuri tanpa menampilkan kode teknis.',
443:'Tabel A.1 memakai nomor urut sesuai arsip. Rekaman manusia berasal dari ucapan yang direkam; suara sintetis dibuat dengan text-to-speech. Acuan berupa draf belum divalidasi, sedangkan naskah bacaan tetap perlu dicocokkan dengan audio. WER yang lebih rendah menunjukkan lebih sedikit kesalahan kata.',
447:'Urutan 20 unit pada tabel sama dengan arsip pengujian 2 Desember 2026, yang memuat audio, acuan, transkrip STT, hasil koreksi, dan analisis. Nama berkas asli dipertahankan pada arsip agar hasil dapat ditelusuri; tabel menggunakan keterangan yang mudah dibaca.'}
(R/'readability-text.json').write_text(json.dumps([[d.paragraphs[i].text,t] for i,t in changes.items()],ensure_ascii=False),encoding='utf-8')
put(n,'find',text='Gambar',exact=False);put(n+1,'replace',file='../.work-diagrams-18dec/readability-text.json');n+=2
# Remove manual breaks inside chapters; retain chapter boundaries for now.
for i in [304,314,329,443]:
 put(n,'find',text=changes.get(i,d.paragraphs[i].text),exact=False);put(n+1,'keys',keys=['ArrowRight','Shift+ArrowRight','Backspace']);n+=2
for anchor in [d.paragraphs[297].text,d.paragraphs[379].text]:
 put(n,'find',text=anchor,exact=True);put(n+1,'keys',keys=['ArrowRight','Control+ArrowDown','Control+Shift+ArrowDown']);put(n+2,'delete_blank_selection');n+=3
put(n,'find',text='Halaman ini sengaja dikosongkan',exact=True);put(n+1,'keys',keys=['ArrowLeft','Home','Control+ArrowUp','Home']+['Control+Shift+ArrowDown']*3);put(n+2,'copy_selection',name='blank-note-remove-selection');n+=3
print('NEXT',n)
rows=[['No.','Jenis audio','Acuan','WER STT (%)','WER LLM (%)']]
for row in d.tables[16].rows[1:]:
 c=[x.text for x in row.cells];rows.append([c[0].split('/')[0],'Rekaman manusia' if c[1]=='rekaman' else 'Suara sintetis','Draf belum divalidasi' if c[2]=='DRAF' else 'Naskah bacaan',c[3],c[4]])
s='<html><body><table style="border-collapse:collapse;width:520px">'
for j,row in enumerate(rows):
 s+='<tr>'
 for i,t in enumerate(row):
  s+=f'<td style="width:{[30,140,150,100,100][i]}px;border:1px solid #777;padding:3px;vertical-align:top;background:{"#e9edf1" if j==0 else "white"}"><p style="font-family:Times New Roman;font-size:11pt;line-height:110%;text-align:{"center" if i==0 or i>2 else "left"};margin:0;font-weight:{"bold" if j==0 else "normal"}">'+html.escape(t)+'</p></td>'
 s+='</tr>'
(R/'appendix-readable.html').write_text(s+'</table></body></html>',encoding='utf-8')
