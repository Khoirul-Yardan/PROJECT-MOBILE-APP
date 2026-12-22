import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pathlib,base64
R=pathlib.Path(__file__).parent
f,a=plt.subplots(figsize=(9,3.6));a.set(xlim=(0,12),ylim=(0,6));a.axis('off')
def box(x,y,w,h,title,sub,color='#eef3f8'):
 a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08',facecolor=color,edgecolor='#29465e',lw=1.4))
 a.text(x+w/2,y+h*.68,title,ha='center',va='center',fontsize=10.5,fontweight='bold')
 a.text(x+w/2,y+h*.27,sub,ha='center',va='center',fontsize=9)
def arrow(x,y,xx,yy):a.annotate('',(xx,yy),(x,y),arrowprops={'arrowstyle':'-|>','lw':1.5,'color':'#29465e'})
box(.2,3.25,3,1.7,'Akun perawat','Pemilik data sesi','#e7f1ec')
box(.2,.45,3,1.7,'Konfigurasi layanan','Penyedia dan model AI')
box(4.5,3.25,3,1.7,'Sesi percakapan','Pasien, waktu, dan status','#e7f1ec')
box(8.8,3.25,3,1.7,'Segmen transkrip','Pembicara, teks, waktu')
box(8.8,.45,3,1.7,'Dokumen draf','Ringkasan dan pengkajian')
arrow(3.3,4.1,4.4,4.1);arrow(7.6,4.1,8.7,4.1)
arrow(1.7,3.15,1.7,2.25)
a.plot([6,6,8.5],[3.15,1.3,1.3],color='#29465e',lw=1.5);arrow(8.5,1.3,8.7,1.3)
for x,y in [(3.85,4.52),(8.15,4.52)]:a.text(x,y,'memiliki',ha='center',fontsize=8)
a.text(1.85,2.7,'1 → banyak',ha='left',fontsize=9)
a.text(6.9,1.65,'1 sesi → banyak dokumen',ha='center',fontsize=9)
a.text(6,5.6,'Hubungan data inti NAWALA',ha='center',fontsize=13,fontweight='bold')
f.savefig(R/'erd-readable.png',dpi=240,bbox_inches='tight',pad_inches=.1);plt.close(f)
from PIL import Image
p=R/'erd-readable.png';w,h=Image.open(p).size
(R/'erd-readable.html').write_text('<html><body><p style="text-align:center;margin:0"><img width="520" height="'+str(round(520*h/w))+'" src="data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()+'"></p></body></html>',encoding='utf-8')
