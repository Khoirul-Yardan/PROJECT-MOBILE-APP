from pathlib import Path
import sys, shutil, json
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'docs/.work-speech/lib'))
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT = ROOT / 'Dokumentasi/Pengkajian-PA'
STEM = 'Dokumentasi-Pengkajian-dan-Pengujian-PA'
for ext in ('docx', 'md', 'pdf'):
    old = OUT / f'{STEM}.{ext}'
    backup = OUT / 'arsip-sebelum-ringkas' / old.name
    if old.exists() and not backup.exists():
        shutil.copy2(old, backup)

d = Document()
s = d.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7)
s.top_margin, s.bottom_margin = Cm(1.7), Cm(1.7)
s.left_margin, s.right_margin = Cm(2), Cm(2)
s.header_distance, s.footer_distance = Cm(.75), Cm(.8)
normal = d.styles['Normal']
normal.font.name = 'Calibri'
normal.font.size = Pt(11)
normal.font.color.rgb = RGBColor.from_string('263D48')
normal.paragraph_format.space_after = Pt(7)
normal.paragraph_format.line_spacing = 1.08
for name, size in [('Title',24), ('Heading 1',19), ('Heading 2',12)]:
    st=d.styles[name]; st.font.name='Calibri'; st.font.size=Pt(size)
    st.font.color.rgb=RGBColor.from_string('176B73')
    st.paragraph_format.space_before=Pt(9); st.paragraph_format.space_after=Pt(6)
header=s.header.paragraphs[0]
header.text='NAWALA  /  PROYEK AKHIR  /  RANCANGAN PENGUJIAN'
header.runs[0].font.size=Pt(8)
footer=s.footer.paragraphs[0]
footer.text='Ringkasan • 29 Oktober 2026                                       '
footer.runs[0].font.size=Pt(8)
fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); footer._p.append(fld)
md=[]
def p(text, style=None):
    x=d.add_paragraph(text,style); md.append(text+'\n'); return x
def h(text,level=1):
    d.add_heading(text,level); md.append('#'*level+' '+text+'\n')
def page():
    d.add_page_break(); md.append('\n---\n')
def table(head,rows,widths=None):
    t=d.add_table(rows=1,cols=len(head)); t.style='Table Grid'
    for c,txt in zip(t.rows[0].cells,head):
        c.text=txt
        shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E7F2F2');c._tc.get_or_add_tcPr().append(shade)
        for run in c.paragraphs[0].runs:run.bold=True
    for row in rows:
        for c,txt in zip(t.add_row().cells,row):c.text=txt
    for row in t.rows:
        trpr=row._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))
        for c in row.cells:
            for para in c.paragraphs:
                para.paragraph_format.space_after=Pt(5)
                para.paragraph_format.space_before=Pt(4)
                for run in para.runs:run.font.size=Pt(10)
    repeat=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(repeat)
    if widths:
        t.autofit=False
        for row in t.rows:
            for c,w in zip(row.cells,widths):c.width=Cm(w)
    md.append('| '+' | '.join(head)+' |\n| '+' | '.join(['---']*len(head))+' |\n'+ '\n'.join('| '+' | '.join(row)+' |' for row in rows)+'\n')
def picture(name,alt):
    para=d.add_paragraph();para.alignment=1
    shape=para.add_run().add_picture(str(OUT/'ilustrasi-ringkas'/name),width=Cm(11.6))
    shape._inline.docPr.set('descr',alt)
    md.append(f'![{alt}](ilustrasi-ringkas/{name})\n')
def link(label,url):
    para=d.add_paragraph()
    hyper=OxmlElement('w:hyperlink')
    hyper.set(qn('r:id'),para.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True))
    run=OxmlElement('w:r');rp=OxmlElement('w:rPr');color=OxmlElement('w:color');color.set(qn('w:val'),'176B73');rp.append(color)
    run.append(rp);text=OxmlElement('w:t');text.text=label;run.append(text);hyper.append(run);para._p.append(hyper)
    md.append(f'[{label}]({url})\n')

h('Pengkajian & pengujian PA')
p('Inti rancangan: apa yang diuji, sumbernya, dan arah hasilnya.')
h('1. Tujuan yang sesuai judul PA',2)
p('Menilai ketepatan STT dalam menyalin percakapan perawat–pasien, lalu menilai apakah LLM membantu menyusun dokumentasi yang lengkap dan sesuai percakapan sebagai bahan pendukung verifikasi diagnosis oleh dokter.')
p('Judul PA: Pengembangan Aplikasi Mobile untuk Otomatisasi Dokumentasi Percakapan Perawat-Pasien sebagai Pendukung Verifikasi Diagnosis Pasien Menggunakan Speech-to-Text dan Large Language Model.')
h('2. Apa yang diambil dari pengujian STT?',2)
table(['Aspek','Yang diperiksa'],[
('Kata bahasa Indonesia','Kata yang salah, hilang, atau bertambah dibanding audio acuan. Bahasa utama: Indonesia percakapan sehari-hari.'),
('Angka dan waktu','Skala nyeri, jumlah kejadian, dan waktu mulai keluhan; termasuk ucapan yang dikoreksi sendiri.'),
('Penyangkalan dan ketidakpastian','“Tidak muntah”, “belum minum obat”, dan “tidak tahu alergi” harus tetap berbeda maknanya.'),
('Peran pembicara','Ucapan perawat dan pasien tidak tertukar. Peran ditetapkan dari konteks sesi, bukan biometrik suara.'),
('Kondisi perekaman','Perubahan hasil pada kondisi tenang, gangguan latar, serta suara pelan dengan jarak lebih jauh.')],[4.1,12.9])
p('Logat alami dicatat. Rancangan ini tidak menguji perbandingan bahasa Indonesia versus Jawa atau membuktikan logat tertentu lebih sulit; itu memerlukan kelompok uji tersendiri.')
h('3. Alur hasil',2)
p('Audio → transkrip asli + label pembicara → draf terstruktur LLM → pemeriksaan/edit perawat → dokumen dibagikan untuk ditelaah dokter di luar aplikasi.')
p('LLM hanya mengekstraksi dan merangkum. Transkrip asli tetap disimpan dan terlihat. Diagnosis serta saran obat tidak dihasilkan AI. Dokumen ini berisi rancangan, bukan hasil eksperimen.')

page();h('Contoh A · Nyeri perut')
p('Cuplikan dialog fiktif untuk menjelaskan pengujian angka, waktu, negasi, dan ketidakpastian. Baca panel dari atas ke bawah.')
picture('dialog-a-nyeri.png','Tiga giliran tanya-jawab perawat dan pasien: lokasi/waktu nyeri, koreksi skala tujuh menjadi enam, tidak muntah dan alergi belum diketahui.')
h('Yang harus tetap benar',2)
p('Nyeri perut atas: dua hari; mual: kemarin sore; skala terakhir: 6/10; tidak muntah; riwayat alergi belum diketahui. STT tetap menyalin “tujuh… maaf, enam”; ringkasan memakai nilai terakhir, enam.')
p('Asal: dipadatkan dari dialog fiktif pada dokumen sebelumnya. Prinsip wawancara dan data subjektif mengacu Open RN [1]; kalimat, kasus, dan angka disusun untuk PA, bukan kutipan buku atau data pasien. Ilustrasi dibuat dengan AI.')

page();h('Contoh B · Batuk')
p('Cuplikan dialog fiktif untuk menjelaskan pengujian durasi, penyangkalan, dan dampak keluhan. Pemeran hanya perawat dan pasien.')
picture('dialog-b-batuk.png','Tiga giliran tanya-jawab perawat dan pasien tentang batuk tiga hari terutama malam, tanpa dahak/sesak/rasa demam, dua kali terbangun dan belum minum obat batuk.')
h('Yang harus tetap benar',2)
p('Batuk: tiga hari, terutama malam; tidak berdahak, tidak sesak, tidak merasa demam; dua kali terbangun; belum minum obat batuk. “Tidak merasa demam” adalah laporan pasien, bukan hasil ukur suhu normal.')
p('Asal: dipadatkan dari dialog rawat jalan fiktif pada dokumen sebelumnya; prinsip pengumpulan keluhan dan data subjektif mengacu Open RN [1]. Dialog A/B perlu ditinjau perawat/dosen keperawatan sebelum menjadi bahan uji utama. Ilustrasi dibuat dengan AI.')

page();h('Cara menguji STT')
h('4. Bahan dan kondisi',2)
p('Rencana awal tetap 12 skenario × 3 kondisi = 36 rekaman, dengan 3 pasangan pemeran dewasa. Setiap skenario dimainkan pasangan yang sama pada ketiga kondisi. Enam rekaman latihan dipisahkan. Jumlah ini rancangan praktis dari dokumen sebelumnya, bukan ketentuan jurnal atau 36 pasien independen.')
table(['Kondisi','Pengaturan simulasi'],[
('K1 · Tenang','Suara biasa; mikrofon sekitar 50 cm dari masing-masing pemeran.'),
('K2 · Gangguan latar','Dialog, jarak, dan volume bicara seperti K1; tambah satu sumber tetap, misalnya kipas. Hindari angin langsung ke mikrofon.'),
('K3 · Pelan dan jauh','Latar tenang; pasien bersuara lebih pelan; mikrofon sekitar 100 cm. Ini kondisi gabungan, bukan pemisahan pengaruh jarak dan volume.')],[4.1,12.9])
p('Urutan K1/K2/K3 diseimbangkan antar skenario. Gunakan HP, model STT, bahasa/pengaturan, dan versi aplikasi yang sama. Catat durasi audio, logat, jarak, gangguan nyata, versi model, waktu proses, serta kegagalan. Dua cuplikan bergambar bukan seluruh bank 12 skenario.')
h('5. Acuan dan ukuran penilaian',2)
p('Dua penyusun mendengarkan audio yang benar-benar direkam, lalu menyepakati transkrip manual, label pembicara, dan daftar fakta. Acuan bukan sekadar naskah yang seharusnya dibaca. Simpan keluaran STT sebelum koreksi LLM/perawat.')
table(['Ukuran','Cara menghitung / melaporkan'],[
('WER · kesalahan kata [2,3]','(S + D + I) / N × 100%. S = kata diganti; D = hilang; I = tambahan; N = jumlah kata acuan. Semakin rendah semakin baik.'),
('Ketepatan peran [2]','Kata cocok dengan peran benar / kata cocok yang dapat dinilai × 100%. Laporkan juga cakupan kata yang dinilai terhadap N; ini ukuran lokal, bukan DER.'),
('Informasi penting','Hitung fakta benar / fakta acuan per kategori: angka/waktu, negasi, dan ketidakpastian. Sajikan jumlah benar/total dan contoh kesalahan; jangan hanya WER.'),
('Waktu dan kegagalan','Detik dari kirim audio hingga transkrip diterima; laporkan durasi audio dan proses gagal/total percobaan.')],[4.1,12.9])
p('Untuk WER, tetapkan normalisasi yang sama: huruf kecil, tanda baca diabaikan, angka diseragamkan (mis. 6 → enam). Negasi dan koreksi diri tetap dihitung. Bandingkan WER tiap skenario antarkondisi; ringkas median/rentang serta WER gabungan. Dasar variasi gangguan: [4]; pengaturan 50/100 cm adalah adaptasi lokal.')

page();h('Hasilnya digunakan untuk apa?')
h('6. STT menjadi dasar evaluasi dokumentasi',2)
p('Satu audio menghasilkan satu transkrip STT yang dipakai pada kedua jalur. Dengan masukan yang sama, penilaian dapat menunjukkan manfaat bantuan LLM tanpa mencampurkannya dengan perbedaan kualitas rekaman.')
table(['Baseline · STT saja','Proposed · STT + LLM'],[
('Perawat membaca transkrip STT, lalu menyusun catatan tanpa bantuan LLM.','LLM menyusun draf dari transkrip STT yang sama, lalu perawat memeriksa dan menyuntingnya.'),
('Simpan catatan akhir dan waktu kerja manusia.','Simpan draf awal, catatan akhir, waktu proses LLM, dan waktu kerja manusia.')],[8.5,8.5])
h('7. Ukuran hasil dokumentasi [5]',2)
table(['Ukuran','Cara menilai'],[
('Kelengkapan','Fakta relevan acuan yang tercakup benar / seluruh fakta relevan acuan × 100%.'),
('Kesesuaian isi','Periksa tiap fakta: isi, negasi, angka, waktu, dan pembicara sesuai atau tidak. Laporkan proporsi fakta keluaran yang sesuai dan jenis kesalahannya.'),
('Konsistensi faktual','Pernyataan keluaran yang didukung acuan audio/manual / seluruh pernyataan keluaran × 100%. Tandai tambahan tanpa dasar; untuk draf LLM telusuri juga dukungan dari transkrip masukan.'),
('Waktu','Pisahkan waktu mesin dan waktu menyusun/mengoreksi sampai catatan siap. Kualitas tetap dinilai, meskipun proses lebih cepat.')],[4.1,12.9])
p('Gunakan format catatan dan akses dengar ulang yang sama; seimbangkan penugasan agar orang yang sama tidak mengerjakan audio identik pada kedua jalur. Dua penilai menilai fakta dengan rubrik yang disepakati. Jika pembagi nol, tulis “tidak dapat dinilai”, bukan 100%.')
h('8. Bukti yang masuk laporan PA',2)
p('Bab Metode: naskah tervalidasi, kondisi rekaman, acuan manual, versi sistem, dan rumus. Bab Hasil: tabel K1/K2/K3, contoh kata/fakta yang berubah, serta perbandingan kualitas dan waktu baseline–proposed. Lampiran: audio beridentitas simulasi, transkrip asli, daftar fakta, draf awal, catatan akhir, dan lembar penilaian.')
p('Kesimpulan menjawab: seberapa tepat transkripsi pada kondisi uji; informasi apa yang rawan berubah; dan apakah LLM membantu dokumentasi dengan mutu yang terjaga. Hasil dipakai untuk memperbaiki perekaman dan pemeriksaan catatan, lalu mendukung telaah dokter di luar aplikasi. Ketepatan diagnosis tidak diuji dalam rancangan ini.')

page();h('Sumber dan batas penggunaan')
p('Sumber berikut mendasari konsep dialog dan cara menilai. Skenario, jarak, jumlah rekaman, serta rubrik lokal adalah adaptasi untuk PA dan perlu ditinjau sebelum pengambilan data utama.')
h('[1] Dasar penyusunan dialog',2)
p('Open RN. Nursing Fundamentals 2e, §4.3 Assessment. Dipakai untuk wawancara pengkajian dan pembedaan laporan pasien (subjektif) dengan hasil pemeriksaan (objektif). Sumber ini tidak menyediakan dialog A/B secara verbatim.')
link('Baca Open RN · Assessment','https://wtcs.pressbooks.pub/nursingfundamentals/chapter/4-3-assessment/')
h('[2] Evaluasi transkripsi dan pembicara',2)
p('Tran, B. D., dkk. (2023). Automatic speech recognition performance for digital scribes. AMIA Annual Symposium Proceedings 2022, 1072–1080. Dasar penggunaan WER dan perhatian pada atribusi pembicara dalam percakapan klinis. Hasil penelitian tersebut bukan target angka kelulusan PA.')
link('Baca penelitian Tran dkk.','https://scholarlycommons.henryford.com/research_articles/60/')
h('[3] Perhitungan kesalahan kata',2)
p('NIST. Speech Recognition Scoring Toolkit (SCTK). Rujukan alat pencocokan dan penilaian transkrip otomatis terhadap transkrip acuan. Aturan normalisasi tetap ditetapkan dan dilaporkan untuk data PA.')
link('Buka NIST · SCTK','https://github.com/usnistgov/SCTK')
h('[4] Variasi gangguan dan pembicara',2)
p('Feng, L., dkk. (2021; revisi 2022). ASR-GLUE: A New Multi-task Benchmark for ASR-Robust Natural Language Understanding. Dasar mengamati dampak kebisingan dan variasi pembicara pada sistem berbasis ASR. Bukan protokol klinis dan tidak menentukan jarak 50/100 cm atau 36 rekaman.')
link('Baca ASR-GLUE','https://arxiv.org/abs/2108.13048')
h('[5] Evaluasi isi catatan LLM',2)
p('Ben Abacha, A., dkk. (2023). An Investigation of Evaluation Methods in Automatic Medical Note Generation. Findings of ACL, 2575–2588. Dasar membandingkan fakta keluaran dengan acuan serta memeriksa penghilangan dan tambahan informasi. Adaptasinya di PA tetap hanya percakapan perawat–pasien.')
link('Baca penelitian Ben Abacha dkk.','https://aclanthology.org/2023.findings-acl.161/')
h('Status naskah',2)
p('Ringkasan dokumen PA sebelumnya; sumber daring diperiksa 29 Oktober 2026. Belum ada hasil ukur baru. Dialog tidak diklaim sebagai instrumen SDKI tervalidasi. Sebelum uji utama, minta tinjauan pembimbing serta perawat/dosen keperawatan atas naskah, daftar fakta, rubrik, dan jumlah rekaman. Semua pemeran dan data menggunakan simulasi dengan persetujuan.')

d.core_properties.title='Pengkajian dan Pengujian PA — Ringkasan'
d.core_properties.subject='Evaluasi STT dan dokumentasi STT + LLM pada percakapan perawat–pasien'
d.save(OUT/f'{STEM}.docx')
(OUT/f'{STEM}.md').write_text('\n'.join(md),encoding='utf-8')
print(json.dumps({'docx':str(OUT/f'{STEM}.docx'),'tables':len(d.tables),'images':len(d.inline_shapes),'explicit_pages':6},ensure_ascii=False))
