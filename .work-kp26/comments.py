import sys
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
from pathlib import Path
directory=Path("Proposal-NAWALA-Revisi")
doc=Document(directory/"Proposal-NAWALA.docx")
notes=[
("1.2 PERMASALAHAN","Pertanyaan utama penelitian ada pada perbandingan kesalahan transkripsi. Empat pertanyaan lain menjelaskan kebutuhan aplikasi, mulai dari perekaman hingga pemeriksaan catatan oleh perawat."),
("2.2.6 Metrik Evaluasi","Cara membaca WER: jika acuan berisi 100 kata dan ada dua penggantian serta satu kata yang hilang, WER sebesar 3%. Nilai yang lebih rendah berarti lebih sedikit kesalahan kata. Perawat tetap perlu memeriksa angka dan kata seperti “tidak” karena satu kesalahan dapat mengubah makna."),
("Gambar 3.2 Desain sistem","Ikuti alurnya dari rekaman sampai catatan yang dibagikan. Perawat membandingkan draf dengan transkrip asli, memperbaiki informasi yang keliru, lalu memilih apa yang dibagikan. Dokter meninjau catatan di luar NAWALA."),
("Gambar 3.4 Relasi","Mulai dari akun perawat di kiri atas. Ikuti panah ke bawah untuk melihat sesi dan hasilnya. Misalnya, satu percakapan dapat menghasilkan beberapa potongan transkrip. Kolom session_id menghubungkan setiap potongan dan draf ke sesi yang sama. Panah ke kanan dari akun menunjukkan pengaturan layanan milik perawat."),
("3.2.5 Tampilan Prototipe","Gambar 3.5 sampai 3.7 memperlihatkan cara masuk dan memilih alat. Gambar 3.8 dan 3.9 memperlihatkan cara menemukan catatan dan membaca contoh laporan. Nama serta isi laporan merupakan simulasi. Dua gambar berikutnya memperlihatkan halaman informasi dan panel admin."),
("Tabel 3.3 Struktur","Contoh pemeriksaan draf: jika perawat bertanya tentang alergi tetapi pasien belum menjawab, kolom tersebut perlu ditandai “belum diketahui”. Menulis “tidak ada alergi” akan menambah fakta yang tidak terdapat dalam percakapan."),
("3.2.8 Rancangan Pengujian","Delapan rekaman manusia dan dua belas audio sintetis menghasilkan 20 unit audio. Tiga pengulangan LLM pada setiap unit dipakai untuk menghitung rata-rata. Jumlah unit yang dibandingkan tetap 20, dan jumlah ini tidak menunjukkan jumlah pasien."),
("3.2.10 Validitas","Saat menyampaikan hasil, bedakan ketepatan transkripsi dari kelengkapan draf dan manfaat klinis. WER mengukur kesalahan kata. Penurunan WER saja belum membuktikan bahwa catatan sudah lengkap atau waktu kerja perawat berkurang.")
]
for key,note in notes:
 ps=[p for p in doc.paragraphs if p.text.startswith(key)]
 assert len(ps)==1,key
 doc.add_comment(ps[0].runs,text=note,author="Catatan penjelas NAWALA",initials="NW")
dest=directory/'Proposal-NAWALA-Komentar.docx'
doc.save(dest)
print(len(Document(dest).comments),dest.stat().st_size)
