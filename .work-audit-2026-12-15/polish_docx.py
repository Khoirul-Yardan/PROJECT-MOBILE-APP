import sys,pathlib,re,copy,json
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
O=pathlib.Path('Audit-PA-2026-12-15');d=Document(O/'NAWALA-D3-Revisi-Audit.docx')
for p in d.paragraphs:
 t=p.text
 if t.startswith('Dokumentasi percakapan perawat-pasien memerlukan'):
  t=t.replace('aplikasi Android berbasis Flutter dan WebView','aplikasi Android').replace('Pengaturan metode menggunakan data pengembangan dengan pengecualian skenario uji menurut kode eksperimen.','Skenario uji dikecualikan dari pengembangan menurut kode.').replace('Perawat memeriksa dan menyunting draf terhadap transkrip asli sebelum membagikannya kepada dokter.','Perawat memeriksa draf terhadap transkrip asli sebelum membagikannya kepada dokter.').replace('Sistem tidak menetapkan diagnosis, menyarankan obat, atau merekam ucapan dokter; telaah dokter dilakukan di luar aplikasi.','AI tidak menetapkan diagnosis atau obat; dokter menelaah di luar aplikasi.').replace('Hasil bersifat eksploratif sampai identitas versi data, acuan manual, dan independensi sampel dipastikan.','Hasil bersifat eksploratif sampai versi data dan acuan dipastikan.')
  p.text=t
 if t.startswith('Documenting nurse-patient conversations requires'):
  t=t.replace('The system does not establish diagnoses, recommend medication, or record physician speech; physician review takes place outside the application.','Physicians review nurse-approved drafts outside the application; AI does not establish diagnoses.').replace('Their version relationship remains unverified, so their results are not pooled.','Their results are not pooled.').replace('According to the experiment code, method settings use development data with test scenarios excluded.','Test scenarios are excluded from method development according to the code.').replace('These findings remain exploratory until dataset versions, manual references, and sample independence are established.','These findings remain exploratory.')
  p.text=t
  for r in p.runs:r.italic=True
 if t.startswith('LAMPIRAN A. DAFTAR PESERTA'):p.text='LAMPIRAN A. IDENTITAS UNIT PENGUJIAN'
 if t.startswith('Kata Kunci:'):p.text='Kata kunci: dokumentasi keperawatan; STT; LLM; diarization; Android.'
 if t.startswith('Keywords:'):p.text='Keywords: nursing documentation; STT; LLM; diarization; Android.'
 if re.match(r'^(Gambar|Tabel) [\dAB]+\.\d+ [a-z]',p.text):
  p.style='Normal';p.paragraph_format.line_spacing=1.5
  for run in p.runs:run.font.size=Pt(12)
 if t.startswith('BAB 1\n'):p.paragraph_format.page_break_before=False
 # Foreign terms are styled without rewriting drawings, fields, or table numbering.
 if p.style.name=='Normal' and not re.match(r'^\[\d+\]',p.text):
  terms=re.compile(r'\b(speech-to-text|large language model|speaker diarization|word error rate|exact matching|fuzzy|bootstrap|sound level meter|macro-average|row level security|ground truth|prompt|cache|cloud|relabel|flowsheet)\b',re.I)
  for run in list(p.runs):
   if run._r.xpath('.//w:drawing | .//w:pict | .//w:fldChar | .//w:instrText'):continue
   parts=terms.split(run.text)
   if len(parts)==1:continue
   cursor=run._r
   for i,txt in enumerate(parts):
    if not txt:continue
    nr=copy.deepcopy(run._r)
    for child in list(nr):
     if child.tag!=qn('w:rPr'):nr.remove(child)
    from docx.oxml import OxmlElement
    el=OxmlElement('w:t');el.set(qn('xml:space'),'preserve');el.text=txt;nr.append(el)
    if i%2:
     pr=nr.find(qn('w:rPr'))
     if pr is None:pr=OxmlElement('w:rPr');nr.insert(0,pr)
     it=OxmlElement('w:i');pr.append(it)
    cursor.addnext(nr);cursor=nr
   run._r.getparent().remove(run._r)
d.save(O/'NAWALA-D3-Revisi-Audit.docx')
counts=[len(p.text.split()) for p in d.paragraphs if p.text.startswith(('Dokumentasi percakapan perawat-pasien memerlukan','Documenting nurse-patient conversations requires'))]
print('abstract words',counts)
