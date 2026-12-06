from pathlib import Path
import sys,shutil,zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'docs/.work-speech/lib'))
from docx import Document
from docx.shared import Cm
from docx.oxml.ns import qn
target=ROOT/'docs/PAKET-UJI-PA/Rancangan-Pengujian-Khusus-STT-PA-Revisi.docx'
backup=ROOT/'.work-uji-pa/STT-Revisi-sebelum-ilustrasi-aktual.docx'
if not backup.exists():shutil.copy2(target,backup)
d=Document(backup)
for para in d.paragraphs:
    if para.text.startswith('Penelitian ini menguji seberapa tepat Speech-to-Text'):
        para.text='Penelitian ini menguji seberapa tepat Speech-to-Text (STT) mengubah percakapan perawat–pasien berbahasa Indonesia menjadi transkrip, melalui simulasi berdasarkan asumsi kondisi aktual pelayanan. Keadaan yang ditiru adalah ruang pengkajian tenang, gangguan latar dari kipas/AC, serta suara pasien lebih pelan dengan mikrofon lebih jauh. Hasil STT dibandingkan dengan transkrip manual dari audio yang sama.'
    if para.text.startswith('Fokus dokumen ini adalah transkrip STT'):
        para.text='Fokus dokumen ini adalah transkrip STT dan atribusi pembicara. Asumsi kondisi aktual berarti keadaan pelayanan yang masuk akal ditiru secara terkontrol, bukan klaim sudah menguji pasien atau lokasi rumah sakit tertentu. Ketepatan diagnosis dan mutu ringkasan LLM tidak dinilai; angka contoh tetap ilustrasi.'
    if para.text.startswith('Asal skenario: ASR-GLUE'):
        para.text='Asal skenario: ASR-GLUE mendasari perbandingan gangguan suara, tetapi memakai noise dan reverberasi terkontrol. Kipas/AC serta jarak 50/100 cm merupakan adaptasi praktis dari rancangan PA untuk meniru sebagian kondisi pelayanan. Pilih satu sumber gangguan per blok dan hindari hembusan langsung ke mikrofon. Dialog berasal dari naskah simulasi proyek dan perlu tinjauan perawat/dosen.'
anchor=next(p._p for p in d.paragraphs if p.text=='Skenario kondisi dan perubahan WER')
nodes=[]
def add(text,style=None):
    p=d.add_paragraph(text,style);nodes.append(p._p);return p
h=d.add_heading('Ilustrasi asumsi kondisi aktual pelayanan',1);nodes.append(h._p)
add('Gambar berikut membantu membayangkan tempat penggunaan sistem. Seluruh tokoh dan ruangan adalah ilustrasi sintetis, bukan dokumentasi pasien atau foto lokasi pengujian.')
p=d.add_paragraph();p.add_run().add_picture(str(ROOT/'docs/PAKET-UJI-PA/ilustrasi/simulasi-kondisi-pelayanan-stt.png'),width=Cm(16.6));nodes.append(p._p)
add('Ilustrasi dibuat dengan bantuan AI untuk panduan ini. Kipas dan AC menunjukkan pilihan sumber gangguan; saat eksperimen pilih salah satu. Gambar tidak berskala dan tidak menetapkan nilai desibel.', 'Caption')
add('Tenang — asumsi ruang pengkajian poli yang sedang sepi','Heading 2')
add('Perawat menanyakan keluhan, waktu mulai, dan gejala yang disangkal. Pasien berbicara dengan suara biasa; mikrofon sekitar 50 cm dari masing-masing pemeran. Yang ditiru adalah rendahnya gangguan latar, bukan anggapan semua poli selalu tenang.')
add('Gangguan latar — asumsi ruang pelayanan dengan kipas atau AC','Heading 2')
add('Dialog dan posisi tetap, tetapi kipas atau AC menyala pada pengaturan tetap. Ini meniru gangguan latar yang stabil dan mudah diulang. Kondisi ini tidak mewakili seluruh IGD, yang dapat memiliki alarm, interupsi, dan banyak pembicara.')
add('Suara pelan dan jarak — asumsi pasien berbicara pelan','Heading 2')
add('Pemeran pasien yang sadar dan mampu berdialog berbicara lebih pelan; mikrofon sekitar 100 cm, dengan latar kembali tenang. Ilustrasi tempat tidur hanya memberi konteks pelayanan. Pada pengujian, gunakan posisi tubuh dan ruangan yang konsisten; tidak perlu meniru sakit berat atau keadaan resusitasi.')
add('Yang diasumsikan: situasi pelayanan. Yang diukur: jarak, keadaan bising bila alat tersedia, dan hasil STT. Kesimpulan akhirnya dibatasi pada kondisi simulasi yang benar-benar diuji. Jika dosen meminta pengujian di rumah sakit sungguhan, itu merupakan tahap berbeda yang memerlukan konfirmasi lokasi/prosedur dan tidak digantikan oleh ilustrasi ini.')
p=d.add_paragraph();p.add_run().add_break(__import__('docx').enum.text.WD_BREAK.PAGE);nodes.append(p._p)
for node in nodes:anchor.addprevious(node)
d.core_properties.subject='Simulasi berdasarkan asumsi kondisi aktual pelayanan; empat metrik STT dan ilustrasi'
try:d.save(target)
except PermissionError:
    target=target.with_name('Rancangan-Pengujian-Khusus-STT-PA-Revisi-Ilustrasi.docx');d.save(target)
assert zipfile.ZipFile(target).testzip() is None
check=Document(target)
assert len(check.inline_shapes)==2
assert len([t for t in check.tables if t.rows[0].cells[-1].text=='Perubahan WER' and len(t.rows)==2])==1
print(target);print('Validated: 1 scenario illustration + 1 diagram; one example results row; original references preserved.')
