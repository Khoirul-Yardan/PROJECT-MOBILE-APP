import pathlib,sys,json,base64,html
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
R=pathlib.Path(__file__).parent
d=Document('.work-audit-2026-12-15/revised-18dec.docx')
def image_html(blob,w,h):
 return '<html><body><p style="text-align:center;margin:0"><img width="'+str(w)+'" height="'+str(h)+'" src="data:image/png;base64,'+base64.b64encode(blob).decode()+'"></p></body></html>'
for i,shape in enumerate(list(d.inline_shapes)[:4]):
 rid=shape._inline.graphic.graphicData.pic.blipFill.blip.embed
 (R/f'restore-{i+1}.html').write_text(image_html(d.part.related_parts[rid].blob,round(shape.width/914400*96),round(shape.height/914400*96)),encoding='utf-8')
font_manager.fontManager.addfont('C:/Windows/Fonts/times.ttf')
plt.rcParams.update({'font.family':'Times New Roman','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.axisbelow':True})
blue='#24466B';green='#20857B'
f,axs=plt.subplots(1,2,figsize=(6.3,2.65),layout='constrained')
for ax,values,title,xlabel,limit,delta in [(axs[0],[19.615,27.115],'Kejernihan sinyal','Estimasi SNR (dB) · lebih tinggi lebih baik',34,'Naik 7,500 dB'),(axs[1],[7.7459,7.5555],'Kesalahan transkripsi','WER (%) · lebih rendah lebih baik',10,'Turun 0,1904 poin persentase')]:
 bars=ax.barh([1,0],values,color=[blue,green],height=.48)
 ax.set_yticks([1,0],['Audio asli','Praproses']);ax.set_xlim(0,limit);ax.set_title(title,fontsize=12,fontweight='bold',pad=16)
 ax.set_xlabel(xlabel,fontsize=9);ax.grid(axis='x',color='#e5e5e5');ax.tick_params(length=0)
 for b,v in zip(bars,values):ax.text(v+.3,b.get_y()+b.get_height()/2,f'{v:.3f}'.replace('.',','),va='center',fontsize=10)
 ax.text(.5,1.01,delta,transform=ax.transAxes,ha='center',fontsize=9,color=green)
f.savefig(R/'chart41.png',dpi=240,facecolor='white');plt.close(f)
g=json.loads(pathlib.Path('Audit-PA-2026-12-15/Verifikasi-data-lokal.json').read_text(encoding='utf-8'))['groups']
f,ax=plt.subplots(figsize=(6.3,3.25),layout='constrained')
for i,k in enumerate(['rekaman','sintetis','semua']):
 y=2-i
 for offset,field,color,label in [(.17,'stt',blue,'STT tanpa koreksi'),(-.17,'llm',green,'STT + koreksi LLM')]:
  v=g[k][field];ax.barh(y+offset,v,height=.29,color=color,label=label if i==0 else None)
  ax.text(v+.17,y+offset,f'{v:.2f}%'.replace('.',','),va='center',fontsize=11)
ax.set_yticks([2,1,0],['Rekaman manusia\n8 unit audio','Audio TTS\n12 unit audio','Gabungan\n20 unit audio'])
ax.set_xlim(0,15);ax.set_xticks([0,3,6,9,12,15]);ax.set_xlabel('Rata-rata WER (%) — lebih rendah lebih baik')
ax.grid(axis='x',color='#e5e5e5');ax.tick_params(length=0);ax.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,1.16),ncol=2,fontsize=10)
f.savefig(R/'chart42.png',dpi=240,facecolor='white');plt.close(f)
from PIL import Image
for n in ['41','42']:
 p=R/f'chart{n}.png';w,h=Image.open(p).size
 (R/f'chart{n}.html').write_text(image_html(p.read_bytes(),520,round(520*h/w)),encoding='utf-8')
rows=[['Permasalahan','Solusi dan tujuan','Pengujian'],
['1. Pemrosesan terganggu','Proses ulang dari sumber yang tersedia agar pekerjaan dapat dilanjutkan.','Pemulihan proses dan kehilangan data.'],
['2. Kata atau peran pembicara salah','STT disertai pemeriksaan atribusi agar transkrip dapat ditelusuri.','WER dan ketepatan peran pembicara.'],
['3. Transkrip belum terstruktur','LLM menyusun draf lima kolom untuk membantu pencatatan.','Kelengkapan, kesesuaian isi, dan konsistensi faktual.'],
['4. Draf perlu diperiksa','Perawat menyunting dan mengekspor catatan; akses dibatasi kepada pemilik.','Fungsi penyuntingan, isi ekspor, dan pembatasan akses.'],
['5. Manfaat belum terukur','Bandingkan STT saja dan STT + LLM pada tugas dokumentasi yang sama.','Mutu draf dan waktu kerja perawat. Koreksi transkrip menjadi uji pendukung.']]
s='<html><body><table style="border-collapse:collapse;width:520px">'
for j,row in enumerate(rows):
 s+='<tr>'
 for i,t in enumerate(row):
  s+=f'<td style="width:{[125,220,175][i]}px;border:1px solid #777;padding:5px;vertical-align:top;background:{"#e9edf1" if j==0 else "white"}"><p style="font-family:Times New Roman;font-size:12pt;line-height:150%;text-align:left;margin:0;font-weight:{"bold" if j==0 else "normal"}">'+html.escape(t)+'</p></td>'
 s+='</tr>'
s+='</table></body></html>'
(R/'table34.html').write_text(s,encoding='utf-8')
