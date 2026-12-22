import pathlib,sys,json,html,re
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
R=pathlib.Path(__file__).parent
d=Document('.work-audit-2026-12-15/consistency-before.docx')
background=[
'Dokumentasi pengkajian merekam keluhan, durasi gejala, riwayat kesehatan, dan respons pasien dari percakapan perawat-pasien. Pencatatannya harus menjaga identitas penulis, keutuhan informasi, dan kerahasiaan rekam medis [11]. Perawat bekerja sesuai kompetensinya [9], [12], sedangkan dokter menelaah informasi klinis. Telaah dalam asuhan terintegrasi [4] berbeda dari verifikasi klaim yang melibatkan dokter, koder, dan verifikator [10].',
'Pencatatan juga membutuhkan waktu. Jacques et al. menunjukkan beban pengisian dokumentasi pada perawat [8]. Tinjauan Sasseville et al. [23] dan penelitian Lukac et al. [16] memperlihatkan bahwa manfaat aplikasi penyusun catatan berbantuan AI berbeda menurut sistem dan lingkungan pelayanan. Karena itu, manfaatnya pada percakapan keperawatan berbahasa Indonesia perlu dinilai secara khusus.',
'Speech-to-Text (STT) menyediakan transkrip, tetapi kesalahan kata, angka, atau negasi dapat mengubah makna klinis [5]. Pemisahan pembicara dan identifikasi peran juga diperlukan agar pertanyaan perawat tidak dianggap sebagai keluhan pasien [27]. Large Language Model (LLM) dapat membantu koreksi berdasarkan konteks [19], [15], tetapi hasilnya tetap memerlukan pemeriksaan terhadap sumber [3].',
'Penelitian transkripsi dan ringkasan berbahasa Indonesia [14] memberi landasan pengembangan. Pada proyek ini, kebutuhan yang ditangani adalah penyusunan draf pengkajian yang dapat ditelusuri ke percakapan sumber serta penilaian manfaat tambahan LLM. Kontribusinya terletak pada penerapan alur dokumentasi perawat-pasien dan evaluasi komponen pemrosesannya, bukan pada model diagnosis otomatis.',
'NAWALA menghubungkan perekaman Android, transkripsi AssemblyAI, penyusunan draf dengan LLM, dan pemeriksaan perawat. Transkrip asli tetap tersedia sebelum dokumentasi dibagikan kepada dokter. Rumah Sakit Ahmad Yani Surabaya menjadi konteks studi kasus; data uji saat ini berupa percakapan simulasi. Pengambilan data pelayanan nyata memerlukan izin institusi, penilaian etik, dan penyesuaian alur kerja.',
'Rancangan evaluasi membandingkan STT saja dengan STT + LLM pada masukan dan format dokumentasi yang sama. WER menilai kesalahan kata, sedangkan kelengkapan, kesesuaian isi, konsistensi faktual, dan waktu penyelesaian menilai dokumentasi akhir. Hasil yang tersedia baru mencakup eksperimen koreksi transkrip. Pemisahan ini diperlukan agar penurunan WER tidak ditafsirkan sebagai bukti manfaat klinis.'
]
def prose(s):
 return '<p style="font-family:Times New Roman;font-size:12pt;font-weight:normal;font-style:normal;text-align:justify;text-indent:28.35pt;line-height:150%;margin:0">'+html.escape(s)+'</p>'
(R/'background-cohesive.html').write_text('<html><body>'+''.join(map(prose,background))+'</body></html>',encoding='utf-8')
M={
173:'Rumusan masalah menghubungkan kebutuhan aplikasi dengan rancangan evaluasi berikut.',
175:'2. Bagaimana menghasilkan transkrip dengan label perawat dan pasien yang dapat diperiksa?',
176:'3. Bagaimana menyusun draf pengkajian dari transkrip tanpa menambah atau mengubah fakta sumber?',
177:'4. Bagaimana menyediakan penyuntingan dan pembagian dokumentasi dengan akses data terbatas?',
178:'5. Bagaimana perbedaan mutu dokumentasi dan waktu penyelesaian pada alur STT saja dan STT + LLM?',
189:'Penelitian bertujuan mengembangkan draf dokumentasi yang dapat ditelusuri ke transkrip asli serta menilai manfaat tambahan LLM. Ketepatan kata dan mutu dokumentasi dinilai terpisah karena WER tidak mewakili seluruh perubahan makna [5].',
190:'Tujuan khusus mengikuti urutan rumusan masalah.',
193:'3. Mengembangkan penyusunan draf pengkajian yang mempertahankan fakta sumber, dengan koreksi transkrip sebagai komponen pendukung.',
195:'5. Membandingkan mutu dokumentasi dan waktu penyelesaian pada alur STT saja dan STT + LLM.',
203:'5. Menyediakan dasar penilaian manfaat tambahan LLM terhadap mutu dan waktu penyelesaian dokumentasi.',
206:'Pembahasan disusun dalam lima bab berikut.',
219:'3. Penyusunan draf harus menjaga fakta, negasi, dan ketidakpastian. Koreksi transkrip merupakan tahap pendukung yang dibandingkan dengan metode sederhana [19].',
224:'Teori penunjang meliputi dokumentasi pengkajian, ICD-10, STT, identifikasi peran pembicara, LLM, metode koreksi, dan metrik evaluasi.',
231:'STT mengubah audio menjadi teks. Pada NAWALA, berkas rekaman dikirim ke AssemblyAI setelah perekaman selesai [1].',
236:'Pelabelan ulang berbasis LLM menggunakan teks, sehingga evaluasinya dibedakan dari pemisahan pembicara berbasis audio. Label awal, hasil pelabelan ulang, dan koreksi perawat perlu diarsipkan sebagai versi terpisah.',
242:'LLM menggunakan konteks untuk mengoreksi transkrip [19], [15]. Hasil diperiksa agar tidak mengubah fakta, negasi, atau angka. Tiga panggilan per unit menjadi pengulangan teknis. Penilaian dengan model lain hanya melengkapi pemeriksaan manusia [26].',
252:'Cdidukung adalah jumlah klaim yang didukung sumber; Ckeluaran adalah seluruh klaim faktual unik dalam draf. Jika tidak ada klaim, KF tidak dihitung. Jumlah klaim tanpa dukungan atau bertentangan tetap dilaporkan agar persentase tidak menutupi kesalahan penting.',
253:'Waktu STT, LLM, dan kerja perawat dicatat terpisah. Waktu kerja dimulai saat transkrip atau draf dibuka hingga dokumentasi siap. Durasi audio dan jumlah kegagalan juga dicatat; tahap yang bersamaan tidak dijumlahkan dua kali.',
255:'Ketepatan atribusi menilai label perawat atau pasien pada kata STT yang cocok dengan acuan setelah penyelarasan. Setiap tahap pelabelan dinilai terpisah. Ukuran ini tidak sama dengan kesalahan pemisahan pembicara berbasis durasi audio.',
257:'Wbenar adalah kata cocok dengan label peran benar; Wsejajar adalah seluruh kata cocok yang dapat diberi label acuan. Substitusi dan sisipan dinilai melalui WER. Jumlah serta proporsi kata yang dapat dinilai dilaporkan; jika tidak ada, KA tidak dihitung. Bagian yang tidak dapat dinilai dicatat alasannya.',
286:'5. Rancangan evaluasi membandingkan STT saja dengan STT + LLM. Eksperimen koreksi transkrip menilai komponen awal; evaluasi dokumentasi akhir menilai kelengkapan, kesesuaian isi, konsistensi faktual, dan waktu penyelesaian.',
338:'Evaluasi dirancang dalam dua tahap: pengujian komponen transkripsi dan penilaian dokumentasi akhir. Bab 4 melaporkan hasil tahap pertama.',
341:'Arsip pengujian mencatat STT universal-2 dan LLM gemini-3.1-flash-lite. Identitas model mengikuti catatan pemanggilan, dengan dokumentasi layanan sebagai rujukan [7]. Tiga panggilan LLM per unit merupakan pengulangan teknis; hasilnya dirata-rata, bukan dihitung sebagai tambahan unit audio.',
342:'Tahap pertama menilai WER, perubahan per unit, estimasi SNR, dan waktu koreksi. Tahap kedua membandingkan draf dokumentasi dengan masukan serta format akhir yang sama; hasilnya belum tersedia.',
344:'Pada eksperimen koreksi, variabel bebas adalah metode koreksi; variabel hasil adalah WER, perubahan kata penting, dan waktu proses. Audio, transkrip masukan, acuan, serta aturan penilaian dibuat sama. Evaluasi dokumentasi akhir menggunakan metrik pada Subbab 2.2.6.',
353:'Versi model, instruksi, parameter, dan waktu pemanggilan perlu dicatat untuk keterulangan. Pelabelan ulang berbasis teks dievaluasi terpisah dari transkrip dan label awal STT.',
354:'Hasil yang dilaporkan terbatas pada koreksi transkrip. Ketepatan diagnosis, kode ICD-10, kelayakan klaim, dan manfaat klinis tidak dievaluasi. Penerapan pada pelayanan nyata memerlukan evaluasi dan tata kelola institusi.',
357:'Bab ini melaporkan eksperimen koreksi transkrip pada 20 unit audio. Hasil rekaman manusia dan TTS disajikan terpisah agar pengaruh komposisi data terlihat. Identitas unit serta status acuan tercantum pada Lampiran A.',
380:'Praproses meningkatkan estimasi SNR rata-rata sebesar 7,500 dB, tetapi WER hanya turun 0,1904 poin persentase (Tabel 4.3). Delapan unit membaik, tujuh tetap, dan lima memburuk. Dengan demikian, peningkatan kualitas sinyal belum diikuti perbaikan transkripsi yang konsisten.',
385:'Koreksi LLM menurunkan rata-rata WER gabungan dari 7,75% menjadi 6,04% (Tabel 4.4). Perubahan menurut jenis sumber disajikan pada Tabel 4.5 dan Gambar 4.2.',
386:'Rata-rata dihitung per unit audio. Nilai ini dibedakan dari agregasi berbobot jumlah kata dan digunakan secara konsisten dalam perbandingan.',
390:'LLM menghasilkan WER rata-rata terendah di antara metode yang diuji. Hasil menurut jenis sumber perlu dibaca terpisah karena komposisi data memengaruhi rata-rata gabungan.',
408:'Penurunan WER pada rekaman manusia sebesar 0,67 poin persentase, lebih kecil daripada TTS sebesar 2,39 poin persentase. Tiga rekaman manusia justru memburuk. Rata-rata gabungan juga lebih banyak mewakili TTS karena terdapat 12 unit TTS dan 8 rekaman manusia. Hasil ini mendukung pemeriksaan keluaran per unit, bukan penerimaan koreksi secara otomatis.',
409:'Praproses memperbaiki estimasi SNR, tetapi perubahan WER relatif kecil dan tidak seragam. Pengaruh derau belum dapat dipisahkan dari perbedaan skenario, suara, dan jenis sumber. Oleh sebab itu, hasil tidak digunakan untuk menetapkan ambang kebisingan ruangan atau menyamakan SNR berkas dengan dB SPL.',
410:'Enam transkrip acuan masih berupa draf sehingga hasil bersifat eksploratif. Eksperimen ini menilai koreksi transkrip, bukan seluruh dokumentasi akhir. Untuk menjawab manfaat tambahan LLM pada dokumentasi, evaluasi berikutnya perlu mengukur kelengkapan, kesesuaian isi, konsistensi faktual, serta waktu penyelesaian oleh perawat pada tugas yang setara.',
415:'1. Rancangan NAWALA menghubungkan perekaman, transkripsi, penyusunan draf, dan pemeriksaan perawat. Hasil empiris yang tersedia baru menilai komponen koreksi transkrip.',
416:'2. Koreksi LLM menurunkan rata-rata WER gabungan dari 7,75% menjadi 6,04%. Perbaikan lebih besar pada TTS; tiga dari delapan rekaman manusia memburuk.',
417:'3. Praproses menurunkan WER gabungan dari 7,75% menjadi 7,56%. Peningkatan estimasi SNR belum menjamin peningkatan ketepatan transkrip.',
418:'4. Hasil bersifat eksploratif karena enam transkrip acuan belum divalidasi. Pemeriksaan sumber dan keluaran tetap diperlukan sebelum penilaian akhir.',
419:'5. Mutu dokumentasi akhir dan penghematan waktu kerja perawat belum dapat disimpulkan dari WER serta waktu koreksi. Keduanya memerlukan evaluasi dokumentasi yang dirancang pada Bab 3.'
}
pairs=[[d.paragraphs[i].text,s] for i,s in M.items()]
pairs += [['konsistensi fakta','konsistensi faktual']]
(R/'consistency-replacements.json').write_text(json.dumps(pairs,ensure_ascii=False),encoding='utf-8')
(R/'consistency-map.json').write_text(json.dumps(M,ensure_ascii=False,indent=2),encoding='utf-8')
print('BACKGROUND',sum(len(d.paragraphs[i].text.split()) for i in range(157,171)),'->',sum(len(s.split()) for s in background),'words; replacements',len(pairs))
