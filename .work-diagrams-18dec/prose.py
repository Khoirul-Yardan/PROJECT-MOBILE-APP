import pathlib,json,sys
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
R=pathlib.Path(__file__).parent
d=Document('.work-audit-2026-12-15/revised-18dec.docx')
revisions={
274:'Tabel 3.1 menghubungkan setiap komponen dengan aspek yang perlu diuji. Perekaman dan transkripsi dinilai dari ketepatan serta waktu, sedangkan penyimpanan dan tinjauan dinilai dari keutuhan data dan akses. Dengan demikian, keberhasilan sistem tidak hanya ditentukan oleh keluaran STT.',
286:'Gambar 3.2 memperlihatkan perubahan audio menjadi transkrip, draf, lalu catatan yang diperiksa perawat. Transkrip asli tetap menjadi acuan untuk menelusuri fakta. Urutan ini menggambarkan rancangan dokumentasi; eksperimen pada Bab 4 baru menguji praproses dan koreksi transkrip.',
295:'Gambar 3.3 menunjukkan urutan kerja dan penanganan kegagalan. STT yang gagal dapat diulang jika audio masih tersedia. Jika LLM gagal, perawat memeriksa transkrip dan menyusun catatan secara manual. Catatan dibagikan setelah pemeriksaan perawat.',
299:'Gambar 3.4 menghubungkan akun perawat, sesi, transkrip, dan dokumen. Notasi 1:N berarti satu akun dapat memiliki banyak sesi, dan satu sesi dapat memiliki banyak segmen atau dokumen. PK adalah pengenal utama; FK menghubungkan data dengan akun atau sesi asalnya.',
328:'Tabel 3.4 menelusuri hubungan masalah, solusi, dan ukuran keberhasilannya. Kesalahan transkripsi dinilai melalui WER, sedangkan mutu draf memerlukan penilaian isi. Pemetaan ini mencegah hasil satu pengujian digunakan untuk menyimpulkan keberhasilan seluruh sistem.',
346:'Tabel 4.1 menetapkan 20 unit audio sebagai dasar perbandingan: delapan rekaman manusia dan dua belas TTS. Tiga panggilan LLM merupakan pengulangan pada unit yang sama, bukan tambahan data. Kondisi derau TTS adalah simulasi; tingkat bunyi ruang dalam dB SPL tidak diukur.',
359:'Tabel 4.3 menunjukkan bahwa estimasi SNR meningkat 7,500 dB, sedangkan WER hanya turun 0,1904 poin persentase. SNR yang lebih tinggi menunjukkan perbandingan sinyal terhadap derau yang lebih baik; WER yang lebih rendah menunjukkan lebih sedikit kesalahan kata. Delapan unit membaik, tujuh tetap, dan lima memburuk, sehingga kejernihan sinyal belum menjamin ketepatan transkrip.',
365:'Pada Tabel 4.4, WER dirata-rata per unit audio. Selisih dihitung dari nilai sebelum pembulatan terhadap STT tanpa koreksi; nilai negatif berarti membaik dan positif berarti memburuk. Karena itu, selisih dapat berbeda dari pengurangan angka WER yang ditampilkan.',
369:'Tabel 4.4 menunjukkan bahwa LLM menghasilkan WER terendah, sedangkan regex, pencocokan persis, dan CSC sederhana belum memperbaiki rata-rata STT. Fuzzy memberi perbaikan kecil. Temuan ini berlaku pada data uji yang digunakan, bukan jaminan hasil untuk semua percakapan.',
373:'Tabel 4.5 memperlihatkan hasil per unit: membaik berarti WER turun, tetap berarti tidak berubah, dan memburuk berarti naik. Empat rekaman manusia membaik, satu tetap, dan tiga memburuk; seluruh TTS membaik. Oleh sebab itu, rata-rata gabungan perlu dibaca bersama jenis sumbernya.',
377:'Pada Tabel 4.6, fuzzy memerlukan rata-rata 2,91 milidetik, sedangkan LLM 2,89 detik. Fuzzy berjalan lokal; waktu LLM melibatkan layanan eksternal. Angka ini menunjukkan waktu koreksi pada arsip uji, bukan penghematan waktu kerja perawat atau perbandingan kecepatan pada perangkat yang setara.'
}
pairs=[[d.paragraphs[i].text,t] for i,t in revisions.items()]
pairs.append(['Nilai pengukuran diisi setelah pengujian dilaksanakan.','Hasil yang tersedia dibatasi pada pengujian komponen transkripsi.'])
(R/'prose.json').write_text(json.dumps(pairs,ensure_ascii=False),encoding='utf-8')
