import pathlib,sys,json
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from queue import put
R=pathlib.Path('.work-polish-2026-12-16')
d=Document('.work-audit-2026-12-15/resume-17dec.docx')
theory='ICD-10 merupakan klasifikasi penyakit dan masalah kesehatan. Dalam pedoman INA-CBG, diagnosis dikodekan dengan ICD-10 versi 2010. Dokter menetapkan dan mencatat diagnosis; koder menerjemahkannya menjadi kode berdasarkan rekam medis serta meminta klarifikasi bila diperlukan [10, lampiran Bab I bagian C]. NAWALA menyiapkan catatan pengkajian untuk ditelaah dokter. Aplikasi tidak menyimpulkan kode ICD-10 dari keluhan pasien dan tidak melakukan verifikasi klaim [13].'
design='Draf memuat ringkasan, keluhan utama, durasi gejala, riwayat kesehatan, dan hasil anamnesis (Tabel 3.3). Diagnosis serta kode ICD-10 ditangani pada alur klinis dan pengodean di luar NAWALA, bukan dihasilkan LLM. Contoh laporan pada Gambar 3.9 hanya menunjukkan draf pengkajian.'
pairs=[
 [d.paragraphs[247].text,'2.2.1 Dokumentasi Pengkajian, ICD-10, dan Batas Klaim'],
 [d.paragraphs[251].text,theory],
 [d.paragraphs[350].text,design],
 [d.paragraphs[374].text,'Pengujian menilai transkrip dan draf pengkajian. Ketepatan diagnosis, kode ICD-10, kelayakan klaim, dan manfaat klinis berada di luar evaluasi. Penerapan pada pelayanan nyata memerlukan evaluasi dan tata kelola institusi.'],
 ['keluhan_utama','Keluhan utama'],['durasi_gejala','Durasi gejala'],['riwayat_kesehatan','Riwayat kesehatan'],['hasil_anamnesis','Hasil anamnesis'],
 ['Catat kebutuhan konfirmasi; bukan kolom JSON baru.','Informasi yang belum jelas perlu dikonfirmasi.'],
 ['Tabel 3.3 Skema dokumentasi terstruktur','Tabel 3.3 Struktur draf pengkajian']
]
(R/'icd-replacements.json').write_text(json.dumps(pairs,ensure_ascii=False),encoding='utf-8')
put(673,'find',text='ABSTRAK')
put(674,'replace',file='../.work-polish-2026-12-16/icd-replacements.json')
put(675,'find',text=theory,exact=True)
put(676,'comment',text='Dasar ICD-10: pustaka [10], Permenkes No. 26 Tahun 2021, lampiran Bab I bagian C, hlm. 8–9. Sumber sudah ada dalam daftar pustaka. Diagnosis ditetapkan dokter, pengodean dilakukan koder; NAWALA menyiapkan draf pengkajian dan tidak menghasilkan diagnosis atau kode otomatis.')
put(677,'export',name='icd-layout')
put(678,'export_pdf',name='icd-layout')
