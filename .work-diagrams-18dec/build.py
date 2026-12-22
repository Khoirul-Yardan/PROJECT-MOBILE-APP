import pathlib,sys,json,base64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
R=pathlib.Path(__file__).parent
d=Document('.work-audit-2026-12-15/revised-18dec.docx')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
def canvas(h=4):
 f,a=plt.subplots(figsize=(9,h));a.set(xlim=(0,10),ylim=(0,10));a.axis('off');return f,a
def box(a,x,y,w,h,s,kind=0):
 colors=['#edf3f9','#e8f4ef','#fff3de']
 a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.08',facecolor=colors[kind],edgecolor='#354f66',lw=1.3))
 a.text(x+w/2,y+h/2,s,ha='center',va='center',fontsize=10)
def arrow(a,x,y,xx,yy,label=''):
 a.annotate('',(xx,yy),(x,y),arrowprops={'arrowstyle':'-|>','color':'#354f66','lw':1.4})
 if label:a.text((x+xx)/2,(y+yy)/2,label,ha='center',va='center',fontsize=8,bbox={'facecolor':'white','edgecolor':'none','pad':2})
def save(f,n):
 f.savefig(R/f'diagram-{n}.png',dpi=230,bbox_inches='tight',pad_inches=.12);plt.close(f)
f,a=canvas(3.8)
box(a,.2,6.7,2.1,2.2,'Perawat\nRekam dan periksa',1)
box(a,3.3,6.7,3.2,2.2,'NAWALA / Android\nFlutter: mikrofon\nWebView: antarmuka')
box(a,7.5,6.7,2.2,2.2,'Layanan STT\nAudio menjadi teks')
box(a,7.5,2.5,2.2,2.2,'Layanan LLM\nTeks menjadi draf')
box(a,3.3,2.5,3.2,2.2,'Supabase\nAkun, sesi, transkrip, draf\nAkses sesuai pemilik',1)
box(a,.2,2.5,2.1,2.2,'Dokter\nTelaah di luar aplikasi',1)
arrow(a,2.4,7.8,3.2,7.8);arrow(a,6.6,7.8,7.4,7.8,'audio / teks')
arrow(a,6.5,6.6,8.5,4.8,'teks / draf');arrow(a,4.9,6.6,4.9,4.8,'simpan / baca')
arrow(a,1.25,6.6,1.25,4.8,'catatan diperiksa')
a.text(5,.7,'Mastra merupakan rencana pengelolaan LLM; bukan hasil uji integrasi.',ha='center',fontsize=9)
save(f,1)
f,a=canvas(2.8)
texts=['1. Audio\nPerawat–pasien','2. Transkrip\nTeks dan pembicara','3. Draf LLM\nInformasi terstruktur','4. Catatan\nDiperiksa perawat']
for i,s in enumerate(texts):
 box(a,.2+i*2.5,4.3,2.1,3,s,1 if i==3 else 0)
 if i<3:arrow(a,2.4+i*2.5,5.8,2.6+i*2.5,5.8)
a.text(5,2.3,'Transkrip asli tetap menjadi acuan pemeriksaan setiap draf.',ha='center',fontsize=11)
a.text(5,.8,'LLM menyusun informasi; diagnosis dan kode ICD-10 berada di luar alur ini.',ha='center',fontsize=9)
save(f,2)
f,a=canvas(5.2)
items=['Mulai sesi dan rekam percakapan','STT: hasilkan transkrip dan label pembicara','LLM: susun draf dari transkrip','Perawat: periksa dan sunting','Simpan dan bagikan untuk telaah dokter']
for i,s in enumerate(items):
 y=8.4-i*1.8;box(a,.5,y,6.1,1.1,s,1 if i>=3 else 0)
 if i<4:arrow(a,3.5,y,3.5,y-.7)
box(a,7.2,5.3,2.4,2,'STT gagal:\nulang jika audio\nmasih tersedia',2)
box(a,7.2,2.8,2.4,2,'LLM gagal:\nperiksa transkrip;\nsusun manual',2)
arrow(a,6.7,7.1,7.3,7.1);arrow(a,6.7,5.35,7.3,4.7)
a.text(5,.35,'Alur rancangan: kegagalan ditampilkan dan sumber yang tersedia tetap dapat diperiksa.',ha='center',fontsize=8.5)
save(f,3)
f,a=canvas(4.5)
box(a,.4,7.1,3.7,2,'Akun perawat\nauth.users · id (PK)',1)
box(a,6,7.1,3.6,2,'Konfigurasi layanan\napi_credentials · user_id (FK)')
box(a,2.8,3.9,4.4,2,'Sesi percakapan\nbpjs_sessions\nid (PK), perawat_id (FK)',1)
box(a,.3,.5,4.2,2,'Segmen transkrip\nbpjs_transcripts\nsession_id (FK), pembicara, teks')
box(a,5.5,.5,4.2,2,'Dokumen draf\nbpjs_documents\nsession_id (FK), isi dokumentasi')
arrow(a,4.2,8.1,5.9,8.1,'1 : N');arrow(a,2.3,7,4.1,6,'1 : N')
arrow(a,4,3.8,2.4,2.6,'1 : N');arrow(a,6,3.8,7.5,2.6,'1 : N')
save(f,4)
for i,shape in enumerate(list(d.inline_shapes)[:4]):
 from PIL import Image
 path=R/f'diagram-{i+1}.png';w,h=Image.open(path).size
 width=round(shape.width/914400*96);height=round(width*h/w)
 (R/f'diagram-{i+1}.html').write_text('<html><body><p style="text-align:center;margin:0"><img width="'+str(width)+'" height="'+str(height)+'" src="data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()+'"></p></body></html>',encoding='utf-8')
