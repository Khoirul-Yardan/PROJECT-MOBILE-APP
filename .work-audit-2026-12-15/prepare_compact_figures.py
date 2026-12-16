import pathlib,json,base64,html,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
R=pathlib.Path(__file__).parent
font_manager.fontManager.addfont('C:/Windows/Fonts/times.ttf')
plt.rcParams.update({'font.family':'Times New Roman','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.axisbelow':True,'savefig.dpi':240})
groups=json.loads(pathlib.Path('Audit-PA-2026-12-15/Verifikasi-data-lokal.json').read_text(encoding='utf-8'))['groups']
def number(v):return f'{v:.2f}'.replace('.',',')
fig,ax=plt.subplots(figsize=(5.35,2.25),layout='constrained')
vals=[7.745900910722574,7.5555]
bars=ax.barh(['STT tanpa praproses','STT dengan praproses'],vals,height=.5,color=['#24466B','#268B87'])
ax.invert_yaxis();ax.set_xlim(0,9.5);ax.set_xlabel('Rata-rata WER (%)');ax.set_xticks([0,2,4,6,8]);ax.grid(axis='x',color='#dddddd',lw=.6);ax.tick_params(axis='y',length=0,pad=7)
for bar,v in zip(bars,vals):ax.text(v+.15,bar.get_y()+bar.get_height()/2,number(v)+'%',va='center',fontsize=11)
fig.savefig(R/'grafik-praproses-16des.png',facecolor='white');plt.close(fig)
fig,ax=plt.subplots(figsize=(5.35,2.8),layout='constrained')
names=['Manusia\n(n = 8)','TTS\n(n = 12)','Gabungan\n(n = 20)']; keys=['rekaman','sintetis','semua'];x=range(3);w=.32
a=[groups[k]['stt'] for k in keys];b=[groups[k]['llm'] for k in keys]
ba=ax.bar([v-w/2 for v in x],a,width=w,color='#24466B',label='STT tanpa koreksi')
bb=ax.bar([v+w/2 for v in x],b,width=w,color='#268B87',label='STT + koreksi LLM')
ax.set_xticks(list(x),names);ax.set_ylim(0,15);ax.set_yticks([0,3,6,9,12,15]);ax.set_ylabel('Rata-rata WER (%)');ax.grid(axis='y',color='#dddddd',lw=.6);ax.tick_params(length=0);ax.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,1.2),ncol=2,fontsize=10)
for bars,values in [(ba,a),(bb,b)]:
 for bar,v in zip(bars,values):ax.text(bar.get_x()+bar.get_width()/2,v+.2,number(v),ha='center',va='bottom',fontsize=10)
fig.savefig(R/'grafik-sumber-16des.png',facecolor='white');plt.close(fig)
def img(path,width,height=None):
 path=pathlib.Path(path);h='' if height is None else f' height="{height}"'
 return f'<img width="{width}"{h} src="data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()+'">'
def p(t,bold=False):return '<p style="font-family:Times New Roman;font-size:11pt;line-height:100%;text-align:center;margin:3pt 0">'+('<b>' if bold else '')+html.escape(t)+('</b>' if bold else '')+'</p>'
for name,cap in [('grafik-praproses-16des','Gambar 4.1 WER sebelum dan sesudah praproses'),('grafik-sumber-16des','Gambar 4.2 WER menurut jenis sumber audio')]:
 (R/(name+'.html')).write_text('<html><body><p style="text-align:center">'+img(R/(name+'.png'),506)+'</p>'+p(cap,True)+'</body></html>',encoding='utf-8')
ui=[('.work-document-review/app-login.png','Gambar 3.5 Login'),(R/'ui-source-05.png','Gambar 3.6 Beranda'),(R/'ui-source-06.png','Gambar 3.7 Bot Hub'),(R/'ui-source-07.png','Gambar 3.8 Dokumentasi'),(R/'ui-source-08.png','Gambar 3.9 Contoh laporan')]
from PIL import Image
cells=[]
for path,cap in ui:
 wi,he=Image.open(path).size;target_h=288;target_w=round(wi/he*target_h)
 if target_w>156:target_w=156;target_h=round(he/wi*target_w)
 cells.append('<td style="width:170px;border:1px solid #bcbcbc;padding:4px;vertical-align:top;text-align:center">'+p('')+img(path,target_w,target_h)+p(cap,True)+'</td>')
cells.append('<td style="width:170px;border:1px solid #bcbcbc;padding:8px;vertical-align:middle">'+p('Alur penggunaan',True)+p('Masuk → Beranda → Bot Hub → Dokumentasi → Tinjauan laporan')+p('Transkrip dan draf diperiksa perawat sebelum dibagikan. Contoh laporan memakai data fiktif.')+'</td>')
grid='<table style="border-collapse:collapse;width:520px"><tr>'+''.join(cells[:3])+'</tr><tr>'+''.join(cells[3:])+'</tr></table>'
intro='<p style="font-family:Times New Roman;font-size:12pt;line-height:150%;text-align:justify">Gambar 3.5–3.9 merangkum alur antarmuka dari login hingga tinjauan dokumentasi. Cuplikan ini menunjukkan tampilan prototipe, bukan bukti keberhasilan perekaman atau pemrosesan klinis.</p>'
(R/'ui-grid-16des.html').write_text('<html><body>'+intro+grid+p('Sumber: dokumentasi antarmuka NAWALA, 13 Desember 2026; contoh laporan fiktif.')+'</body></html>',encoding='utf-8')
supp='<table style="border-collapse:collapse;width:520px"><tr>'
for i,cap in [(9,'Gambar 3.10 Landing page'),(10,'Gambar 3.11 Panel admin')]:
 supp+='<td style="width:260px;border:1px solid #bcbcbc;padding:4px;vertical-align:top;text-align:center">'+img(R/f'ui-source-{i:02}.png',244)+p(cap,True)+'</td>'
supp+='</tr></table>'
(R/'ui-support-16des.html').write_text('<html><body><p style="font-family:Times New Roman;font-size:12pt;line-height:150%;text-align:justify">Gambar 3.10–3.11 memperlihatkan tampilan pendukung. Landing page menyediakan informasi aplikasi, sedangkan panel admin mengatur pemberitahuan dan pemeliharaan layanan.</p>'+supp+'</body></html>',encoding='utf-8')
print('Prepared: two PNG charts; main UI grid; supporting UI grid.')
