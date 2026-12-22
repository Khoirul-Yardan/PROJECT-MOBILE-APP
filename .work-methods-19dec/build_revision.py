import pathlib,sys,json,statistics,ast,re,html,base64,hashlib
import jiwer
sys.path.insert(0,'docs/.work-speech/lib')
sys.path.insert(0,'tool/sintesis')
from docx import Document
from skor import norm
ROOT=pathlib.Path.cwd(); R=ROOT/'.work-methods-19dec'; DX=ROOT/'data-penelitian/uji20-aai-20261202'
d=Document(ROOT/'.work-audit-2026-12-15/methods-before.docx')
a=json.loads((DX/'analisis.json').read_text(encoding='utf-8'))
h=json.loads((DX/'metode.json').read_text(encoding='utf-8'))
manifest=json.loads((DX/'manifest.json').read_text(encoding='utf-8'))
tree=ast.parse((ROOT/'tool/sintesis/uji20_aai.py').read_text(encoding='utf-8'))
selected=ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['acuan','naskah_txt']],type_ignores=[])
env={'DX':DX,'UC':ROOT/'data-penelitian/uji-campuran-20261125','V3':ROOT/'data-penelitian/suara-sintetis-v3','ROOT':ROOT,'json':json,'pathlib':pathlib,'re':re}
exec(compile(selected,'reference_reader','exec'),env)
verified=[]
for e,p in zip(manifest,a['peserta']):
 ref,_=env['acuan'](e['kode'],e['kondisi']); ref=' '.join(norm(ref))
 for m in ['regex','exact','csc','fuzzy']:
  score=100*jiwer.wer(ref,' '.join(norm(h['entri'][e['kode']]['metode'][m+'_l']['teks'])) or 'x')
  assert abs(score-p['met'][m]['wer'])<1e-8,(e['no'],m,score)
  verified.append({'no':e['no'],'method':m,'wer':score})
means={m:statistics.mean(p['met'][m]['wer'] for p in a['peserta']) for m in ['regex','exact','csc','fuzzy','llm']}
means['stt']=statistics.mean(p['stt']['wer'] for p in a['peserta'])
paired={}
for m in ['regex','exact','csc','fuzzy']:
 dif=[p['met'][m]['wer']-p['met']['llm']['wer'] for p in a['peserta']]
 paired[m]={'gap':statistics.mean(dif),'better':sum(x>1e-9 for x in dif),'same':sum(abs(x)<1e-9 for x in dif),'worse':sum(x< -1e-9 for x in dif)}
(R/'verified-methods.json').write_text(json.dumps({'verified_scores':verified,'means':means,'paired':paired,'source_hashes':{n:hashlib.sha256((DX/n).read_bytes()).hexdigest() for n in ['manifest.json','metode.json','analisis.json']}},ensure_ascii=False,indent=2),encoding='utf-8')
revisions={
128:'Kesalahan kata pada transkrip percakapan perawat-pasien dapat mengubah informasi yang digunakan dalam dokumentasi pengkajian. Penelitian ini mengembangkan NAWALA dan berfokus pada perbandingan Word Error Rate (WER) hasil koreksi Large Language Model (LLM) dengan regex, exact matching, contextual spelling correction (CSC) sederhana, dan fuzzy matching. Semua metode menggunakan transkrip Speech-to-Text (STT), acuan, serta normalisasi yang sama; STT tanpa koreksi menjadi titik acuan. Pengujian memakai 20 unit audio, terdiri atas delapan rekaman manusia dan dua belas audio sintetis text-to-speech (TTS). Tiga keluaran LLM per unit dirata-rata sebagai pengulangan teknis. WER dihitung per unit, kemudian dirata-rata dengan bobot yang sama. Rata-rata WER LLM sebesar 6,04%, lebih rendah daripada fuzzy 7,67%, regex 7,78%, CSC sederhana 7,78%, dan exact matching 8,05%; WER STT tanpa koreksi sebesar 7,75%. Selisih WER antara setiap metode pembanding dan LLM berkisar 1,63–2,01 poin persentase. Dibandingkan STT tanpa koreksi, empat rekaman manusia membaik, satu tetap, dan tiga memburuk setelah koreksi LLM; seluruh audio TTS membaik. Praproses meningkatkan estimasi SNR, tetapi WER hanya turun menjadi 7,56%. Kondisi derau TTS merupakan simulasi, bukan pengukuran dB SPL ruang pelayanan. Hasil mendukung potensi LLM untuk koreksi transkrip pada data uji ini, dengan perbaikan yang tidak merata. Enam transkrip acuan masih berupa draf sehingga temuan bersifat eksploratif. NAWALA tetap menyimpan transkrip asli dan menyediakan pemeriksaan perawat sebelum dokumentasi dibagikan kepada dokter. Penelitian tidak menilai ketepatan diagnosis atau manfaat klinis.',
129:'Kata kunci: koreksi transkrip, WER, LLM, metode pembanding, dokumentasi keperawatan.',
131:'Word errors in nurse-patient transcripts can alter information used in nursing assessment records. This study develops NAWALA and focuses on comparing the word error rate (WER) of large language model (LLM) correction with regular expressions, exact matching, simplified contextual spelling correction (CSC), and fuzzy matching. All methods use the same speech-to-text (STT) transcripts, reference texts, and normalization; uncorrected STT serves as the reference condition. The dataset comprises 20 audio units: eight human recordings and twelve synthetic text-to-speech (TTS) samples. Three LLM outputs per unit are averaged as technical repetitions. WER is calculated for each unit and averaged with equal weights. Mean WER is 6.04% for the LLM, compared with 7.67% for fuzzy matching, 7.78% for regular expressions, 7.78% for simplified CSC, and 8.05% for exact matching; uncorrected STT yields 7.75%. Each comparator exceeds the LLM by 1.63–2.01 percentage points. Relative to uncorrected STT, four human recordings improve after LLM correction, one is unchanged, and three deteriorate; all TTS samples improve. Preprocessing increases estimated signal-to-noise ratio but reduces WER only to 7.56%. TTS noise conditions are simulated rather than measured room sound pressure levels. The findings support the potential of LLM correction on this dataset, with uneven improvements. Six reference transcripts remain drafts, so the results are exploratory. NAWALA retains original transcripts and allows nurse review before records are shared with physicians. Diagnostic accuracy and clinical benefit are outside the evaluation scope.',
132:'Keywords: transcript correction, WER, LLM, comparative methods, nursing documentation.',
164:'Penelitian transkripsi dan ringkasan berbahasa Indonesia [14] memberi landasan pengembangan NAWALA. Fokus penelitian ini adalah menentukan bagaimana WER hasil koreksi LLM dibandingkan dengan metode koreksi lain pada transkrip percakapan perawat-pasien. Aplikasi menyediakan konteks penerapan, dengan transkrip asli dan draf tetap dapat diperiksa perawat.',
166:'Evaluasi membandingkan LLM dengan regex, exact matching, CSC sederhana, dan fuzzy matching pada transkrip STT yang sama. STT tanpa koreksi menjadi titik acuan untuk melihat perubahan kesalahan kata. WER merupakan ukuran utama; praproses, jenis sumber audio, dan waktu koreksi membantu menjelaskan hasil. Penurunan WER tidak langsung membuktikan manfaat klinis.',
174:'5. Bagaimana WER hasil koreksi LLM dibandingkan dengan regex, exact matching, CSC sederhana, dan fuzzy matching pada transkrip STT yang sama?',
185:'Penelitian bertujuan mengembangkan NAWALA sebagai konteks penerapan dokumentasi dan membandingkan WER koreksi LLM dengan empat metode koreksi lain. Ketepatan kata menjadi fokus evaluasi; WER tidak mewakili seluruh perubahan makna atau mutu dokumentasi [5].',
189:'3. Mengembangkan penyusunan draf pengkajian yang dapat ditelusuri ke transkrip asli dan diperiksa oleh perawat.',
191:'5. Membandingkan WER LLM dengan regex, exact matching, CSC sederhana, dan fuzzy matching pada masukan serta acuan yang sama.',
198:'5. Menyediakan dasar pemilihan metode koreksi transkrip berdasarkan perbandingan WER dan waktu pemrosesan.',
211:'3. Penyusunan draf harus menjaga fakta, negasi, dan ketidakpastian. Penelitian menguji koreksi transkrip sebagai komponen yang dapat dibandingkan antar-metode [19].',
213:'5. WER LLM perlu dibandingkan dengan seluruh metode koreksi pada transkrip dan acuan yang sama. Waktu pemrosesan dicatat sebagai informasi pendukung, bukan ukuran penghematan waktu kerja perawat.',
216:'Teori penunjang meliputi dokumentasi pengkajian, SDKI, ICD-10, STT, identifikasi peran pembicara, LLM, metode koreksi, dan pengukuran WER.',
229:'Lima metode koreksi menerima transkrip STT yang sama. Regex menggunakan aturan pola; exact matching memakai pasangan salah-benar; CSC sederhana menggabungkan ejaan dan konteks sebagai pendekatan terbatas, bukan reproduksi penuh model pada [25]; fuzzy matching memakai kemiripan terhadap daftar istilah. Hasil LLM dibandingkan dengan keempat metode tersebut.',
235:'WER makro adalah rata-rata WER seluruh unit audio dengan bobot yang sama. Ukuran ini menjaga agar rekaman panjang tidak otomatis mendominasi hasil gabungan.',
236:'WERmakro,m = (Σ WERi,m) / n  (2.2)',
237:'WERi,m adalah WER metode m pada unit i dan n adalah jumlah unit audio. Pada pengujian ini n = 20; analisis menurut sumber memakai n = 8 untuk rekaman manusia dan n = 12 untuk TTS.',
238:'Perbandingan utama menghitung selisih WER setiap metode pembanding terhadap LLM pada unit yang sama. Rata-rata selisih dinyatakan dalam poin persentase, bukan persen penurunan relatif.',
239:'ΔWERm = (Σ (WERi,m − WERi,LLM)) / n  (2.3)',
240:'Nilai positif berarti WER LLM lebih rendah daripada metode pembanding; nilai negatif berarti lebih tinggi. Selisih terhadap STT tanpa koreksi dilaporkan terpisah sebagai perubahan dari titik acuan.',
241:'Waktu koreksi dihitung sejak masukan dikirim hingga keluaran diterima. Waktu komputasi lokal dan layanan LLM dijelaskan terpisah karena lingkungan pemrosesannya berbeda.',
243:'LLM dijalankan tiga kali pada setiap unit. WER ketiga keluaran dirata-rata sebelum dibandingkan dengan metode lain, sehingga pengulangan tidak menambah jumlah unit audio.',
244:'WERi,LLM = (WERi,1 + WERi,2 + WERi,3) / 3  (2.5)',
245:'WERi,1 hingga WERi,3 adalah skor tiga keluaran LLM pada unit i. Penilaian memakai acuan dan normalisasi yang sama pada setiap pengulangan.',
246:'Selain rata-rata, dihitung jumlah unit dengan WER LLM lebih rendah, sama, atau lebih tinggi daripada setiap metode pembanding. Proporsi membaik dihitung sebagai berikut.',
247:'Pmembaik = (Nmembaik / n) × 100%  (2.6)',
248:'Nmembaik adalah jumlah unit dengan WER LLM lebih rendah daripada pembanding yang disebutkan. Hasil yang sama dan memburuk tetap dilaporkan agar rata-rata tidak menutupi variasi antarunit.',
249:'Kesalahan negasi dan angka perlu diperiksa karena WER tidak mewakili seluruh risiko perubahan makna [5]. Pemeriksaan tersebut menjadi batas interpretasi; klaim utama penelitian tetap berupa perbandingan WER.',
251:'LLM dibandingkan secara berpasangan dengan regex, exact matching, CSC sederhana, dan fuzzy matching. Hasil dilaporkan sebagai rata-rata, selisih WER, dan jumlah unit membaik, sama, atau memburuk. Temuan bersifat deskriptif dan eksploratif; peringkat rata-rata tidak dinyatakan sebagai keunggulan statistik tanpa pengujian yang sesuai.',
270:'5. Evaluasi utama membandingkan WER LLM dengan regex, exact matching, CSC sederhana, dan fuzzy matching. Semua metode memakai transkrip serta acuan yang sama; STT tanpa koreksi menjadi titik acuan.',
272:'Tabel 3.1 merangkum fungsi aplikasi dan aspek pemeriksaannya. Eksperimen penelitian berfokus pada WER antar-metode koreksi, sedangkan fungsi penyimpanan, penyuntingan, dan pembagian catatan menjadi konteks penerapan hasil.',
283:'Gambar 3.2 menunjukkan alur aplikasi dari audio menjadi transkrip, draf, dan catatan yang diperiksa perawat. Transkrip asli tetap tersedia untuk penelusuran. Eksperimen Bab 4 mengambil keluaran STT sebagai masukan bersama bagi lima metode koreksi dan membandingkan WER hasilnya.',
320:'Pengujian utama membandingkan koreksi LLM dengan regex, exact matching, CSC sederhana, dan fuzzy matching. Setiap metode menerima transkrip STT yang sama dan dinilai terhadap acuan yang sama. STT tanpa koreksi digunakan sebagai titik acuan.',
324:'WER menjadi ukuran utama; praproses, estimasi SNR, jenis sumber, dan waktu koreksi menjadi analisis pendukung. Dokumen rancangan memakai SDKI untuk memilih variasi topik, seperti batuk, nyeri, kebiasaan merokok, interaksi sosial, dan jatuh. Topik tersebut adalah skenario pengkajian, bukan diagnosis aplikasi; cakupan data mengikuti Lampiran A.',
326:'Variabel bebas adalah metode koreksi dan variabel hasil utama adalah WER. Transkrip masukan, acuan, serta normalisasi disamakan. WER LLM dirata-rata dari tiga keluaran per unit, lalu dibandingkan berpasangan dengan setiap metode lain. Analisis praproses dipisahkan agar perubahan audio tidak tercampur dengan pengaruh metode koreksi.',
327:'Tabel 3.4 menghubungkan kebutuhan aplikasi dengan fokus evaluasi. Perbandingan WER antar-metode menjawab pertanyaan utama penelitian. Fungsi penyusunan draf dan pemeriksaan perawat menjelaskan penerapan hasil, tanpa dijadikan klaim manfaat klinis.',
337:'Bab ini membandingkan WER LLM dengan regex, exact matching, CSC sederhana, dan fuzzy matching pada 20 unit audio. STT tanpa koreksi menjadi titik acuan. Analisis praproses dan jenis sumber digunakan untuk menjelaskan hasil; identitas serta status acuan tercantum pada Lampiran A.',
361:'Tabel 4.4 dan Gambar 4.2 menyajikan WER seluruh metode pada 20 unit audio. LLM menghasilkan rata-rata terendah, yaitu 6,04%. Tabel 4.5 membandingkan LLM dengan setiap metode koreksi secara berpasangan, bukan hanya terhadap STT tanpa koreksi.',
362:'WER pada Tabel 4.4 adalah rata-rata per unit. Kolom perubahan dari STT dihitung sebelum pembulatan; nilai negatif berarti WER turun. Adapun Tabel 4.5 memakai selisih pembanding dikurangi LLM, sehingga nilai positif menunjukkan WER LLM lebih rendah.',
366:'LLM menghasilkan WER 6,04%, diikuti fuzzy 7,67%, CSC sederhana 7,78%, regex 7,78%, dan exact matching 8,05%. Nilai regex dan CSC tampak sama setelah pembulatan. Selisih terhadap LLM berkisar 1,63–2,01 poin persentase; hasil ini menggambarkan data uji, bukan jaminan keunggulan pada seluruh percakapan.',
368:'Tabel 4.5 Perbandingan LLM dengan setiap metode koreksi',
370:'Pada Tabel 4.5, LLM menghasilkan WER lebih rendah pada 16 unit dibandingkan regex, 18 dibandingkan exact matching, 16 dibandingkan CSC sederhana, dan 17 dibandingkan fuzzy. LLM tetap dapat memperburuk sebagian unit. Jumlah tersebut dihitung dari 20 pasangan audio yang sama, bukan dari 60 panggilan LLM.',
374:'Tabel 4.6 menunjukkan waktu koreksi seluruh metode. Metode lokal memerlukan rata-rata 0,07–2,91 ms, sedangkan LLM sekitar 2.891,03 ms atau 2,89 detik. Waktu LLM mencakup layanan eksternal; angka ini bukan perbandingan kecepatan pada lingkungan komputasi yang setara dan bukan waktu kerja perawat.',
380:'Gambar 4.2 Perbandingan WER antar-metode koreksi',
384:'Gambar 4.2 menempatkan LLM bersama keempat metode pembanding; STT tanpa koreksi ditampilkan sebagai titik acuan. Rata-rata WER LLM paling rendah, tetapi variasi antarunit tetap perlu diperhatikan. Terhadap STT tanpa koreksi, WER rekaman manusia turun 0,67 poin dan TTS 2,39 poin; tiga rekaman manusia justru memburuk. Komposisi 12 TTS dan 8 rekaman manusia membatasi generalisasi hasil gabungan.',
386:'Enam transkrip acuan masih berupa draf sehingga hasil perbandingan WER bersifat eksploratif. Prioritas berikutnya adalah memvalidasi acuan terhadap audio dan mengulang perbandingan pada data independen. Peringkat rata-rata serta jumlah pasangan membaik belum membuktikan keunggulan statistik, mutu dokumentasi akhir, atau manfaat klinis.',
389:'1. NAWALA menyediakan alur dokumentasi percakapan perawat-pasien dengan transkrip asli dan pemeriksaan perawat. Evaluasi penelitian berfokus pada WER lima metode koreksi dengan masukan serta acuan yang sama.',
390:'2. LLM menghasilkan rata-rata WER 6,04%, lebih rendah daripada fuzzy 7,67%, regex 7,78%, CSC sederhana 7,78%, dan exact matching 8,05%. STT tanpa koreksi memiliki WER 7,75%.',
391:'3. Dibandingkan keempat metode koreksi, WER LLM lebih rendah pada 16–18 dari 20 unit. Hasil gabungan tidak menjamin perbaikan pada setiap rekaman; tiga rekaman manusia memburuk terhadap STT tanpa koreksi.',
392:'4. Praproses meningkatkan estimasi SNR, tetapi WER hanya turun dari 7,75% menjadi 7,56%. Pengaruh derau belum dapat dipisahkan dari skenario dan jenis sumber.',
393:'5. Hasil bersifat eksploratif karena enam acuan belum divalidasi. Kesimpulan terbatas pada WER data uji dan tidak menyatakan keunggulan statistik atau manfaat klinis.',
396:'2. Ulangi perbandingan LLM dengan seluruh metode pada data independen dan laporkan ketidakpastian serta pengujian berpasangan yang sesuai.',
397:'3. Periksa kesalahan negasi, angka, dan istilah penting bersama WER agar perbaikan jumlah kata tidak menutupi perubahan makna.',
}
pairs=[[d.paragraphs[i].text,s] for i,s in revisions.items()]
pairs += [
 ['5. Manfaat belum terukur','5. Metode koreksi perlu dibandingkan'],
 ['Bandingkan STT saja dan STT + LLM pada tugas dokumentasi yang sama.','Bandingkan LLM dengan regex, exact matching, CSC sederhana, dan fuzzy pada transkrip yang sama.'],
 ['Mutu draf dan waktu kerja perawat. Koreksi transkrip menjadi uji pendukung.','WER, selisih berpasangan, dan waktu koreksi sebagai pendukung.'],
 ['Catat derau dan kejernihan suara per peserta.','Catat estimasi SNR dan jenis sumber audio.'],
 ['Nilai kualitas draf dan beban koreksi.','Batasi klaim manfaat dokumentasi; uji WER secara khusus.'],
 ['Uji tugas perawat dengan masukan setara.','Bedakan evaluasi dokumentasi dari koreksi transkrip.'],
 ['WER menurut jenis sumber audio','Perbandingan WER antar-metode koreksi'],
 ['Perubahan hasil LLM menurut jenis sumber','Perbandingan LLM dengan setiap metode koreksi'],
]
assert len({o for o,n in pairs})==len(pairs)
(R/'replacements.json').write_text(json.dumps(pairs,ensure_ascii=False,indent=2),encoding='utf-8')
fmt=lambda x:f'{x:.2f}'.replace('.',',')
labels={'stt':'STT tanpa koreksi','regex':'Regex','exact':'Exact matching','csc':'CSC sederhana','fuzzy':'Fuzzy matching','llm':'LLM'}
def table(name,rows,widths):
 s='<html><body><table style="border-collapse:collapse;width:520px">'
 for j,row in enumerate(rows):
  s+='<tr>'
  for i,value in enumerate(row):
   s+=f'<td style="width:{widths[i]}px;border:1px solid #777;padding:4px;vertical-align:top;background:{"#e9edf1" if j==0 else "white"}"><p style="font-family:Times New Roman;font-size:11pt;line-height:115%;text-align:left;margin:0;font-weight:{"bold" if j==0 else "normal"}">'+html.escape(str(value))+'</p></td>'
  s+='</tr>'
 s+='</table></body></html>'
 (R/name).write_text(s,encoding='utf-8')
table('table44.html',[['Metode','WER (%)','Perubahan dari STT (poin)']]+[[labels[m],fmt(means[m]),fmt(means[m]-means['stt'])] for m in ['stt','regex','exact','csc','fuzzy','llm']],[200,100,220])
table('table45.html',[['Pembanding LLM','Selisih WER (poin)','LLM lebih rendah / sama / lebih tinggi']]+[[labels[m],fmt(paired[m]['gap']),f"{paired[m]['better']} / {paired[m]['same']} / {paired[m]['worse']}"] for m in paired],[170,130,220])
table('table46.html',[['Metode','Waktu (ms)','Lingkungan pemrosesan']]+[[labels[m],fmt(statistics.mean(p['met'][m]['ms'] for p in a['peserta'])),'Layanan eksternal' if m=='llm' else 'Komputasi lokal'] for m in ['regex','exact','csc','fuzzy','llm']],[180,120,220])
rows=[['No.','Audio dan acuan','STT','Regex','Exact','CSC','Fuzzy','LLM']]
for p in a['peserta']:
 source='Rekaman' if p['jenis']=='rekaman' else 'Sintetis'
 status='draf' if p['status_acuan']=='DRAF' else 'naskah'
 rows.append([str(p['no']),source+', '+status,fmt(p['stt']['wer'])]+[fmt(p['met'][m]['wer']) for m in ['regex','exact','csc','fuzzy','llm']])
table('tableA1.html',rows,[28,132,60,60,60,60,60,60])
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
font_manager.fontManager.addfont('C:/Windows/Fonts/times.ttf')
plt.rcParams.update({'font.family':'Times New Roman','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.axisbelow':True})
order=['stt','regex','exact','csc','fuzzy','llm']
f,ax=plt.subplots(figsize=(6.3,3.25),layout='constrained')
bars=ax.barh(range(6),[means[m] for m in order],height=.62,color=['#8b929a']+['#24466B']*4+['#20857B'])
ax.set_yticks(range(6),['STT tanpa koreksi (acuan)']+[labels[m] for m in order[1:]])
ax.invert_yaxis();ax.set_xlim(0,9.6);ax.set_xticks([0,2,4,6,8]);ax.grid(axis='x',color='#e5e5e5');ax.tick_params(length=0)
ax.set_xlabel('Rata-rata WER pada 20 unit audio (%) — lebih rendah lebih baik',fontsize=10)
for bar,m in zip(bars,order):ax.text(means[m]+.14,bar.get_y()+bar.get_height()/2,fmt(means[m])+'%',va='center',fontsize=11)
f.savefig(R/'chart42.png',dpi=240,facecolor='white');plt.close(f)
from PIL import Image
w,hh=Image.open(R/'chart42.png').size
s='<html><body><p style="text-align:center;margin:0"><img width="520" height="'+str(round(520*hh/w))+'" src="data:image/png;base64,'+base64.b64encode((R/'chart42.png').read_bytes()).decode()+'"></p></body></html>'
(R/'chart42.html').write_text(s,encoding='utf-8')
print('Verified 80 comparator WER values; replacements',len(pairs),'abstract words',len(revisions[128].split()),len(revisions[131].split()))
