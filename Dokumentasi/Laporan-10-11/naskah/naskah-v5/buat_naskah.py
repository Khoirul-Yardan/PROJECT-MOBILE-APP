# -*- coding: utf-8 -*-
"""Membuat Dokumentasi/Naskah-Dialog-10-Skenario.pdf (HTML -> Chrome headless).
Total tepat 30 rekaman (10 naskah x 3 kondisi). Hijau = sudah direkam; sisanya baru. Semua fiktif."""
import html, re, subprocess, pathlib

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[2]
V4 = ROOT / "docs/PAKET-UJI-PA/naskah-v4"


def baca(path):
    out = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"(Perawat|Pasien): (.*)", ln)
        if m:
            out.append((m.group(1), m.group(2)))
    return out


def S(txt):
    return [(("Perawat" if i % 2 == 0 else "Pasien"), l) for i, l in enumerate(txt.strip().split("\n"))]


N = []
N.append(dict(no=1, topik="Batuk", kel="Dewasa", pemeran="Dewasa 1", rek="1 · 2 · 3", hijau=False,
 sdki="Fisiologis — Respirasi (Bersihan jalan napas tidak efektif)",
 dlg=S("""Selamat siang, Pak. Silakan duduk. Keluhannya apa hari ini?
Siang, Mas. Saya batuk terus, sudah tiga minggu, eh, empat minggu. Tidak sembuh-sembuh.
Batuknya berdahak atau kering?
Berdahak, Mas. Warnanya putih kekuningan. Kalau pagi dahaknya banyak, sekitar satu sendok teh setiap kali batuk.
Apakah dahaknya mudah dikeluarkan?
Susah, Mas. Kental, jadi batuknya lama baru keluar. Rasanya tidak tuntas.
Apakah ada darah dalam dahak?
Tidak ada darah, Mas. Tapi dada terasa berat kalau batuknya lama, kadang napas bunyi ngik-ngik, terutama malam hari.
Apakah Bapak merasa sesak napas atau demam?
Sesak tidak. Demam kadang-kadang, terutama malam hari. Saya belum pernah ukur suhunya.
Apakah berat badan Bapak turun akhir-akhir ini?
Kurang tahu, Mas. Celana memang terasa longgar, tapi saya belum menimbang.
Sudah minum obat apa saja?
Beli di apotek, obat batuk sama paracetamol. Minumnya tiga hari, lalu berhenti karena tidak ada perubahan.
Apakah Bapak merokok?
Merokok, Mas. Sehari sekitar sepuluh batang, eh, dua belas batang kalau lagi banyak kerjaan.
Apakah ada anggota keluarga atau rekan kerja yang batuk lama juga?
Tidak ada setahu saya, Mas. Tapi di pabrik banyak debu dan asap rokok teman-teman.
Baik, Pak. Terima kasih. Nanti saya catat dan laporkan kepada dokter.
Iya, Mas, terima kasih.""")))
N.append(dict(no=2, topik="Batuk", kel="Remaja", pemeran="Remaja 1", rek="16 · 17 · 18", hijau=True,
 sdki="Fisiologis — Respirasi (Bersihan jalan napas tidak efektif)",
 dlg=baca(V4 / "17-remaja-batuk-kipas-ac.txt"),
 dlg2=baca(V4 / "18-remaja-batuk-jauh-pelan-dialog2.txt"),
 catatan="Ketiga rekaman Remaja·Batuk sudah ada di folder audio. Rekaman 16 (tenang) dan 17 (kipas/AC) membaca Dialog 1; rekaman 18 (jauh dan pelan) membaca Dialog 2 yang jauh lebih pendek (±28 detik) sehingga perbedaan 18 terhadap 16 dan 17 bercampur dengan efek naskah. Hal ini dicatat sebagai keterbatasan, bukan disembunyikan."))
N.append(dict(no=3, topik="Nyeri perut", kel="Dewasa", pemeran="Dewasa 2", rek="4 · 5 · 6", hijau=False,
 sdki="Psikologis — Nyeri dan kenyamanan (Nyeri akut)",
 dlg=S("""Selamat pagi, Bu. Ada keluhan apa hari ini?
Pagi, Mas. Perut saya sakit sekali sejak kemarin sore, eh, sejak kemarin siang.
Nyerinya di bagian mana?
Di sekitar ulu hati, Mas. Kadang pindah ke sisi kanan bawah. Rasanya seperti ditusuk-tusuk.
Apa yang membuat nyerinya bertambah atau berkurang?
Bertambah kalau habis makan, Mas. Agak berkurang kalau badan saya bungkukkan.
Kalau diberi angka nol sampai sepuluh, nol tidak nyeri dan sepuluh paling nyeri, nyerinya di angka berapa?
Kira-kira tujuh, Mas. Tadi malam sempat delapan.
Nyerinya terus-menerus atau hilang timbul?
Hilang timbul. Sekali muncul bisa sampai setengah jam.
Apakah ada mual atau muntah?
Mual ada. Muntah satu kali tadi pagi, isinya cuma air.
Bagaimana nafsu makan Ibu?
Tidak mau makan, Mas. Terakhir makan nasi kemarin pagi. Tidur juga tidak bisa, semalam cuma dua jam.
Buang air besar terakhir kapan? Ada diare atau sembelit?
Kemarin masih normal. Hari ini belum. Diare tidak ada.
Sudah minum obat?
Baru minum obat maag satu tablet tadi malam, tapi tidak terlalu membantu. Dosisnya berapa saya kurang tahu, Mas, lupa lihat bungkusnya.
Apakah ada demam?
Belum saya ukur, tapi badan terasa hangat.
Baik, Bu. Terima kasih. Nanti saya catat dan laporkan kepada dokter.
Iya, Mas.""")))
N.append(dict(no=4, topik="Nyeri perut", kel="Remaja", pemeran="Remaja 2", rek="19 · 20 · 21", hijau=False,
 sdki="Psikologis — Nyeri dan kenyamanan (Nyeri akut)",
 dlg=S("""Selamat siang, Mbak. Ada keluhan apa hari ini?
Siang, Mas. Perut saya sakit dari tadi malam. Eh, dari kemarin sore sebenarnya.
Sakitnya di sebelah mana?
Di bawah pusar, agak ke kiri. Rasanya melilit.
Dari angka nol sampai sepuluh, kira-kira nyerinya berapa?
Enam, Mas. Kalau lagi melilit bisa tujuh.
Nyerinya terus-menerus atau hilang timbul?
Hilang timbul. Sekitar lima menit reda, terus muncul lagi.
Apa yang membuat nyerinya bertambah atau berkurang?
Bertambah kalau habis makan pedas. Agak reda kalau saya tiduran miring.
Apakah ada mual atau muntah?
Mual iya, muntah tidak. Tadi pagi sempat mau muntah tapi tidak jadi.
Terakhir makan apa dan kapan?
Mi instan pedas kemarin sore, sekitar jam lima. Setelah itu belum makan lagi.
Bagaimana buang air besarnya?
Tadi pagi sudah dua kali, agak cair. Darah tidak ada.
Apakah ada demam?
Tidak demam, Mas, tapi badan agak lemas. Tidurnya juga susah, tadi malam terbangun tiga kali.
Sudah minum obat?
Belum. Baru minum teh hangat. Kalau boleh minum obat apa saja, saya kurang tahu.
Baik, Mbak. Terima kasih. Nanti saya catat dan laporkan kepada dokter.
Iya, Mas, terima kasih.""")))
N.append(dict(no=5, topik="Obat dan rokok", kel="Dewasa", pemeran="Dewasa 1", rek="7 · 8 · 9", hijau=False,
 sdki="Perilaku — Penyuluhan dan pembelajaran (Defisit pengetahuan)",
 dlg=S("""Selamat sore, Pak. Hari ini saya ingin memastikan Bapak paham cara minum obatnya. Obat apa yang Bapak terima?
Sore, Mas. Obat darah tinggi, satu macam, tabletnya putih kecil.
Menurut Bapak, obat itu diminum berapa kali sehari?
Dua kali, Mas, pagi dan malam. Eh, bukan, satu kali saja, pagi hari. Kata dokter begitu.
Benar, satu kali sehari setiap pagi. Apakah Bapak pernah lupa minum?
Pernah, Mas. Minggu kemarin lupa dua kali. Kalau lupa, saya tidak tahu harus bagaimana, jadi saya lewatkan saja. Sebaiknya bagaimana ya, Mas?
Pertanyaan Bapak saya catat dan akan saya sampaikan kepada dokter. Obatnya diminum sebelum atau sesudah makan?
Kurang tahu, Mas. Biasanya saya minum sesudah sarapan.
Pernahkah Bapak berhenti minum obat saat merasa sehat?
Pernah, Mas, sekitar tiga hari. Kepala sudah tidak pusing, jadi saya kira sudah sembuh.
Apakah Bapak merokok?
Merokok, Mas. Sehari sekitar dua puluh, eh, lima belas batang.
Sudah berapa lama Bapak merokok?
Sejak umur tujuh belas tahun. Sekarang saya empat puluh dua, jadi sekitar dua puluh lima tahun.
Apakah Bapak ingin mengurangi atau berhenti merokok?
Belum terpikir, Mas. Saya juga tidak tahu rokok ada hubungannya dengan darah tinggi atau tidak.
Baik, Pak. Terima kasih. Nanti saya catat dan laporkan kepada dokter.
Iya, Mas.""")))
N.append(dict(no=6, topik="Obat dan rokok", kel="Remaja", pemeran="Remaja 1", rek="22 · 23 · 24", hijau=False,
 sdki="Perilaku — Penyuluhan dan pembelajaran (Defisit pengetahuan)",
 dlg=S("""Selamat siang, Mas. Saya ingin memastikan Mas paham cara minum obatnya. Obat apa yang Mas terima?
Siang. Antibiotik, Mas, sama obat pereda nyeri.
Antibiotiknya diminum berapa kali sehari?
Tiga kali, Mas. Eh, dua kali. Pokoknya pagi sama malam, saya lupa kata dokternya.
Antibiotik itu harus diminum berapa hari?
Lima hari kayaknya. Tapi saya sudah tiga hari minum dan tenggorokan sudah enak, jadi mau berhenti saja. Memangnya boleh berhenti kalau sudah enakan, Mas?
Pertanyaan Mas saya catat dan akan saya sampaikan kepada dokter. Apakah Mas pernah lupa minum?
Pernah, sekali, kemarin siang. Tidak saya ganti, langsung lanjut malamnya.
Obatnya diminum sebelum atau sesudah makan?
Kurang tahu, Mas. Kadang sebelum, kadang sesudah.
Apakah Mas merokok?
Iya, Mas. Dulu cuma satu atau dua batang sehari. Sekarang kira-kira lima, eh, enam batang.
Sejak kapan Mas merokok?
Sejak semester satu kuliah, jadi sekitar dua tahun.
Apakah Mas merasa sesak atau batuk karena rokok?
Tidak sesak, Mas. Cuma kadang tenggorokan perih. Tidak terpikir kalau ada hubungannya.
Baik, Mas. Terima kasih. Nanti saya catat dan laporkan kepada dokter.
Iya, Mas.""")))
N.append(dict(no=7, topik="Menarik diri", kel="Dewasa", pemeran="Dewasa 2", rek="10 · 11 · 12", hijau=False,
 sdki="Relasional — Interaksi sosial (Gangguan interaksi sosial)",
 dlg=S("""Selamat siang, Bu. Bagaimana kabar Ibu akhir-akhir ini?
Siang, Mas. Ya begitu, kurang baik. Saya lebih sering diam di rumah.
Sejak kapan Ibu merasa lebih sering menyendiri?
Sekitar dua bulan, eh, tiga bulan, sejak kami pindah ke perumahan yang baru.
Apa yang membuat Ibu lebih nyaman di rumah?
Saya belum kenal tetangga, Mas. Ada arisan dan pengajian, tapi saya tidak datang. Tidak nyaman kalau banyak orang, bingung mau bicara apa.
Bagaimana hubungan Ibu dengan keluarga di rumah?
Sama suami dan anak masih baik. Tapi saya jarang mengobrol, lebih banyak di kamar.
Apakah Ibu masih menghubungi teman lama?
Jarang, Mas. Dulu hampir tiap hari lewat telepon, sekarang paling seminggu sekali.
Bagaimana tidur dan makan Ibu?
Tidur susah, Mas, sekitar empat jam semalam. Makan masih, tapi tidak selera.
Apakah ada hal yang dikhawatirkan oleh Ibu?
Saya takut dianggap aneh, Mas. Susah menceritakan perasaan saya ke orang lain. Kurang tahu juga apakah ini wajar atau tidak.
Apakah Ibu sudah pernah menceritakannya kepada orang lain?
Belum, Mas. Baru ke Mas sekarang.
Baik, Bu. Terima kasih sudah bercerita. Nanti saya catat dan laporkan kepada dokter.
Iya, Mas.""")))
N.append(dict(no=8, topik="Menarik diri", kel="Remaja", pemeran="Remaja 2", rek="25 · 26 · 27", hijau=False,
 sdki="Relasional — Interaksi sosial (Gangguan interaksi sosial)",
 dlg=S("""Selamat siang, Mbak. Bagaimana kabar Mbak belakangan ini?
Siang, Mas. Biasa saja sih, cuma jadi malas ketemu orang.
Sejak kapan Mbak lebih sering menyendiri?
Sekitar sebulan, eh, hampir dua bulan, sejak pindah ke kos yang baru.
Apa yang berbeda di kos yang baru?
Saya belum kenal siapa-siapa. Anak kos lain sering kumpul di ruang tengah, tapi saya tidak ikut. Langsung masuk kamar.
Bagaimana dengan teman kuliah?
Dulu pulang bareng, sekarang tidak lagi. Ajakan makan siang juga sering saya tolak karena tidak nyaman di tempat ramai. Seminggu paling cuma sekali ikut.
Apakah Mbak merasa sulit mengobrol dengan orang lain?
Iya, Mas. Bingung mau mulai dari mana. Takut salah ngomong.
Bagaimana tidur Mbak?
Tidurnya malam banget, jam dua pagi, bangunnya jam sepuluh. Kenapa begitu, saya kurang tahu.
Apakah Mbak masih berkomunikasi dengan keluarga?
Masih, lewat telepon tiap hari Minggu. Tapi saya tidak cerita soal ini.
Baik, Mbak. Terima kasih sudah bercerita. Nanti saya catat dan laporkan kepada dokter.
Iya, Mas.""")))
N.append(dict(no=9, topik="Jatuh atau cedera", kel="Dewasa", pemeran="Dewasa 1", rek="13 · 14 · 15", hijau=False,
 sdki="Lingkungan — Keamanan dan proteksi (Risiko cedera, risiko jatuh)",
 dlg=S("""Selamat pagi, Pak. Ada keluhan apa hari ini?
Pagi, Mas. Saya jatuh kemarin di kamar mandi. Eh, bukan, di teras belakang rumah.
Bagaimana kejadiannya?
Lantainya licin habis hujan. Waktu mau menjemur pakaian, kaki saya terpeleset dan jatuh ke samping. Sekitar jam enam pagi.
Bagian tubuh mana yang terbentur?
Pinggul sebelah kanan sama siku kanan. Siku lecet dan berdarah sedikit.
Apakah terasa nyeri? Dari nol sampai sepuluh, berapa?
Pinggul lima, Mas. Kalau dipakai jalan jadi enam.
Apakah kepala Bapak sempat terbentur?
Kepala tidak, Mas. Pingsan juga tidak.
Apakah Bapak memakai kacamata atau alat bantu jalan?
Tidak pakai alat bantu jalan, Mas. Kacamata juga tidak, tapi mata agak kabur kalau malam.
Apakah Bapak merasa pusing?
Sebelum jatuh tidak pusing. Tapi sekarang agak pusing kalau berdiri cepat. Kurang tahu, apa karena jatuh atau memang tekanan darah saya.
Apakah luka di siku sudah dibersihkan?
Sudah dicuci pakai air dan diberi obat merah. Belum ke mana-mana lagi.
Apakah sebelumnya Bapak pernah jatuh?
Pernah sekali, tahun lalu. Tidak parah.
Baik, Pak. Terima kasih. Nanti saya catat dan laporkan kepada dokter.
Iya, Mas.""")))
N.append(dict(no=10, topik="Jatuh atau cedera", kel="Remaja", pemeran="Remaja 1", rek="28 · 29 · 30", hijau=False,
 sdki="Lingkungan — Keamanan dan proteksi (Risiko cedera, risiko jatuh)",
 dlg=S("""Selamat siang, Mas. Ada keluhan apa hari ini?
Siang, Mas. Saya jatuh dari motor kemarin sore.
Bagaimana kejadiannya?
Pas belok di tikungan dekat kampus, jalannya berpasir dan tidak ada lampu jalan, terus ban selip. Kecepatannya sekitar tiga puluh, eh, dua puluh kilometer per jam. Pelan sih.
Apakah Mas memakai helm?
Pakai, Mas. Helmnya tidak lepas.
Bagian tubuh mana yang luka?
Lutut kiri sama telapak tangan kiri, lecet. Lututnya agak bengkak.
Dari nol sampai sepuluh, nyerinya berapa?
Lutut enam. Telapak tangan tiga.
Apakah kepala Mas terbentur atau sempat pingsan?
Kepala tidak terbentur, pingsan juga tidak.
Apakah ada pusing, mual, atau muntah?
Pusing sedikit tadi malam, sekarang sudah tidak. Mual tidak ada.
Apakah Mas bisa berjalan?
Bisa, tapi agak pincang. Tulangnya kenapa-kenapa atau tidak, saya kurang tahu, belum rontgen.
Apakah lukanya sudah dibersihkan?
Sudah dicuci pakai air bersih sama teman kos, terus ditutup plester.
Apakah Mas pernah jatuh sebelumnya?
Belum pernah, Mas. Ini yang pertama.
Baik, Mas. Terima kasih. Nanti saya catat dan laporkan kepada dokter.
Iya, Mas, terima kasih.""")))

e = html.escape

KOND = [("Tenang", "Ruangan tenang, tanpa suara lain. Suara normal. Mikrofon ±50 cm."),
        ("Kipas/AC", "Satu kipas atau AC menyala; posisi pembicara dan mikrofon sama seperti tenang."),
        ("Jauh dan pelan", "Ruangan tenang. Pasien bicara pelan dan kurang tegas, mikrofon ±100 cm. Perawat tetap normal.")]

KR = "".join('<tr><td>%s</td><td>%s</td></tr>' % k for k in KOND)

EX = {
1: dict(diag="Bersihan jalan napas tidak efektif (D.0001)", items=[
    ("Batuk dan sputum berlebih", "dahak banyak, ±1 sendok teh tiap batuk"), ("Batuk tidak efektif", "dahak kental, sulit keluar"),
    ("Mengi / bunyi napas", "napas bunyi ngik-ngik malam hari"), ("Dispnea (disangkal)", "sesak tidak"),
    ("Faktor: merokok aktif, paparan asap", "10–12 batang sehari; asap rokok di pabrik")]),
2: dict(diag="Bersihan jalan napas tidak efektif (D.0001)", items=[
    ("Batuk dan sputum", "Dialog 1: batuk kering, tanpa dahak; Dialog 2: dahak kuning"), ("Dispnea", "Dialog 1: tidak sesak; Dialog 2: sesak bila naik tangga"),
    ("Faktor: paparan asap / vape", "Dialog 1: teman sekamar merokok; Dialog 2: vape")]),
3: dict(diag="Nyeri akut (D.0077)", items=[
    ("Lokasi", "ulu hati, pindah ke kanan bawah"), ("Kualitas", "seperti ditusuk-tusuk"), ("Skala nyeri", "7, semalam 8"),
    ("Pemicu dan pereda", "bertambah setelah makan, berkurang bila membungkuk"), ("Waktu / pola", "sejak kemarin siang; hilang timbul, ±30 menit"),
    ("Nafsu makan dan tidur", "tidak mau makan; tidur 2 jam")]),
4: dict(diag="Nyeri akut (D.0077)", items=[
    ("Lokasi", "bawah pusar, agak ke kiri"), ("Kualitas", "melilit"), ("Skala nyeri", "6, bisa 7"),
    ("Pemicu dan pereda", "bertambah setelah makan pedas, reda bila tiduran miring"), ("Waktu / pola", "sejak kemarin sore; hilang timbul, ±5 menit"),
    ("Nafsu makan dan tidur", "belum makan; terbangun 3 kali")]),
5: dict(diag="Defisit pengetahuan (D.0111)", items=[
    ("Pasien menanyakan masalah yang dihadapi", "\"Sebaiknya bagaimana ya, Mas?\""), ("Perilaku tidak sesuai anjuran", "lewatkan dosis; berhenti 3 hari"),
    ("Persepsi keliru", "merasa sembuh karena tidak pusing"), ("Pengetahuan cara minum", "frekuensi, sebelum/sesudah makan"),
    ("Kebiasaan merokok", "15–20 batang sehari, ±25 tahun")]),
6: dict(diag="Defisit pengetahuan (D.0111)", items=[
    ("Pasien menanyakan masalah yang dihadapi", "\"Memangnya boleh berhenti kalau sudah enakan?\""), ("Perilaku tidak sesuai anjuran", "mau berhenti antibiotik, lewatkan dosis"),
    ("Persepsi keliru", "merasa sudah sembuh"), ("Pengetahuan cara minum", "frekuensi, lama, sebelum/sesudah makan"),
    ("Kebiasaan merokok", "5–6 batang sehari, ±2 tahun")]),
7: dict(diag="Gangguan interaksi sosial (D.0118)", items=[
    ("Tidak nyaman di situasi sosial", "tidak nyaman kalau banyak orang"), ("Sulit mengomunikasikan perasaan", "susah menceritakan perasaan"),
    ("Kurang berminat pada orang lain", "tidak datang arisan/pengajian; jarang menghubungi teman"), ("Durasi", "2–3 bulan"), ("Tidur dan makan", "tidur 4 jam; tidak selera")]),
8: dict(diag="Gangguan interaksi sosial (D.0118)", items=[
    ("Tidak nyaman di situasi sosial", "tidak nyaman di tempat ramai"), ("Sulit mengomunikasikan perasaan", "bingung mulai bicara; tidak cerita ke keluarga"),
    ("Kurang berminat pada orang lain", "menolak ajakan makan siang; langsung ke kamar"), ("Durasi", "1–2 bulan"), ("Tidur", "tidur jam 2 pagi")]),
9: dict(diag="Risiko jatuh (D.0143)", items=[
    ("Lingkungan tidak aman", "teras licin habis hujan"), ("Riwayat jatuh", "pernah sekali tahun lalu"), ("Alat bantu / penglihatan", "tanpa alat bantu; mata kabur malam hari"),
    ("Pusing / tekanan darah", "pusing saat berdiri cepat"), ("Cedera dan nyeri", "pinggul 5–6, siku lecet")]),
10: dict(diag="Risiko jatuh (D.0143)", items=[
    ("Lingkungan tidak aman", "jalan berpasir, tanpa lampu jalan"), ("Riwayat jatuh", "belum pernah"), ("Pusing", "pusing sedikit tadi malam"),
    ("Kesadaran / benturan kepala", "tidak terbentur, tidak pingsan"), ("Cedera dan nyeri", "lutut 6, telapak tangan 3")]),
}


def kata(d):
    return sum(len(t.split()) for _, t in d)


def emph(t):
    t = e(t)
    return re.sub(r"(eh, [^.?!]*|Eh, [^.?!]*)", lambda m: "<b>" + m.group(0) + "</b>", t)


def tb(d, tebal):
    r = []
    for who, t in d:
        c = "p" if who == "Perawat" else "q"
        r.append('<tr class="%s"><td class="w">%s</td><td>%s</td></tr>' % (c, who, emph(t) if tebal else e(t)))
    return '<table class="d">' + "".join(r) + "</table>"


rows = ""
for n in N:
    cls = ' class="g"' if n["hijau"] else ""
    ww = str(kata(n["dlg"]))
    rows += '<tr%s><td>%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        cls, n["no"], n["topik"], n["kel"], n["pemeran"], n["rek"], ww, "Rekaman 16, 17, 18 sudah direkam" if n["hijau"] else "Baru")

pages = ['''<section>
<h1>Naskah Dialog Perawat–Pasien untuk Uji Word Error STT</h1>
<p class="sub">Proyek Akhir: Pengembangan Aplikasi Mobile untuk Otomatisasi Dokumentasi Percakapan Perawat-Pasien · Khoirul Yardan Mauluddin Zhorif · PENS PSDKU Lamongan · 10 November 2026 · Melengkapi rancangan Revisi v4</p>
<div class="box"><b>Legenda.</b> <span class="chip g">Hijau</span> = naskah yang sudah direkam (rekaman 16, 17, 18 di folder audio, isi tidak diubah). <span class="chip">Putih</span> = naskah baru, belum direkam. Semua tokoh dan data fiktif.</div>
<h2>Daftar 10 skenario = tepat 30 rekaman</h2>
<p>5 topik SDKI × 2 kelompok pasien. Tiap skenario dimainkan satu pemeran yang sama pada tiga kondisi (tenang, kipas/AC, jauh dan pelan), sehingga 10 naskah menghasilkan 30 rekaman.</p>
<table class="s"><tr><th>No.</th><th>Topik</th><th>Kelompok</th><th>Pemeran pasien</th><th>Rekaman</th><th>Jumlah kata</th><th>Status</th></tr>''' + rows + '''<tr><td colspan="7"><b>Total: 10 naskah × 3 kondisi = 30 rekaman</b> (nomor 1–30; 10 tenang, 10 kipas/AC, 10 jauh dan pelan; 15 dewasa, 15 remaja)</td></tr></table>
<h2>Tiga kondisi rekaman</h2>
<p>Tiap skenario direkam pada tiga kondisi dengan urutan nomor rekaman: pertama tenang, kedua kipas/AC, ketiga jauh dan pelan. Naskah yang dibaca sama persis pada ketiganya.</p>
<table class="s"><tr><th>Kondisi</th><th>Cara membuat</th></tr>''' + KR + '''</table>
<h2>Dasar SDKI</h2>
<p>Isi tiap naskah disusun mengikuti data pengkajian yang lazim menjadi dasar diagnosis SDKI (PPNI) pada kategori terkait: D.0001, D.0077, D.0111, D.0118, D.0143. Tabel "Data pengkajian SDKI" di tiap halaman menunjukkan data apa yang digali dan di mana muncul. SDKI hanya dipakai untuk memilih isi percakapan; aplikasi dan LLM tidak menetapkan diagnosis. Daftar tanda/gejala disusun dari sumber sekunder dan ingatan; <b>cocokkan dengan buku SDKI resmi PPNI</b> sebelum perekaman.</p>
<h2>Isi wajib yang dipenuhi tiap naskah baru</h2>
<ul><li>Angka (skala nyeri, jumlah hari, jumlah batang rokok).</li><li>Penyangkalan ("tidak", "belum").</li><li>Ketidakpastian ("kurang tahu").</li><li>Satu koreksi diri ("empat minggu, eh, ..."), dicetak <b>tebal</b> di naskah.</li></ul>
<h2>Petunjuk pemeran</h2>
<ul><li>Perawat memakai ragam baku; pasien berbicara seperti percakapan sehari-hari. Tidak perlu menghafal kata per kata, tetapi semua angka, penyangkalan, ketidakpastian, dan koreksi diri harus tetap terucap.</li><li>Sapaan (Bapak, Ibu, Mas, Mbak) dapat disesuaikan dengan pemeran; usahakan sama pada ketiga kondisi.</li><li>Naskah adalah panduan rekaman, <b>bukan</b> transkrip acuan. Acuan WER dibuat dari audio oleh dua orang.</li><li>Hanya percakapan perawat–pasien; tidak ada ucapan dokter dan tidak ada diagnosis yang ditetapkan.</li><li>Durasi target ±2 menit. Naskah baru berisi ±160–200 kata (sekitar 1,3–1,5 menit bila dibaca lancar); dengan jeda wajar antar giliran mendekati 2 menit. Durasi aktual dicatat.</li><li>Dianjurkan ditinjau perawat atau dosen keperawatan sebelum perekaman.</li></ul>
</section>''']

def kondisi_tabel(n):
    rr = n["rek"].split(" · ")
    rows = ""
    for i, (nm, cara) in enumerate(KOND):
        sudah = n["hijau"]
        status = "Belum direkam"
        if sudah and rr[i] == "16": status = "Sudah direkam (Dialog 1) · 16-remaja-batuk-tenang"
        if sudah and rr[i] == "17": status = "Sudah direkam (Dialog 1) · 17-remaja-batuk-kipas-ac (label kondisi dari pengguna: noise lingkungan/angin)"
        if sudah and rr[i] == "18": status = "Sudah direkam (Dialog 2, bukan Dialog 1) · 18-remaja-batuk-jauh-pelan-dialog2"
        cl = ' class="g"' if sudah else ""
        rows += '<tr%s><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (cl, rr[i], nm, cara, status)
    return '<h3>Kondisi rekaman</h3><table class="s"><tr><th>Rekaman</th><th>Kondisi</th><th>Cara membuat</th><th>Status</th></tr>' + rows + "</table>"


def sdki_tabel(n):
    x = EX[n["no"]]
    rows = "".join('<tr><td>%s</td><td>%s</td></tr>' % (e(a), e(b)) for a, b in x["items"])
    return '<h3>Data pengkajian SDKI yang digali: %s</h3><table class="s"><tr><th>Data</th><th>Muncul di naskah</th></tr>%s</table>' % (e(x["diag"]), rows)


assert sum(len(n["rek"].split(" · ")) for n in N) == 30 and len(N) == 10
for n in N:
    g = n["hijau"]
    chip = '<span class="chip g">SUDAH DIREKAM (3)</span>' if g else ""
    head = '<div class="hd%s"><div class="no">%d</div><div><h2>%s · %s</h2><div class="meta">Pemeran pasien: %s · Rekaman: %s · SDKI: %s</div></div>%s</div>' % (
        " g" if g else "", n["no"], n["kel"], n["topik"], n["pemeran"], n["rek"], n["sdki"], chip)
    if g:
        body = ('<h3>Dialog 1 — rekaman 16 dan 17 · %d kata</h3>' % kata(n["dlg"]) + tb(n["dlg"], False) +
                '<h3>Dialog 2 — rekaman 18 · %d kata</h3>' % kata(n["dlg2"]) + tb(n["dlg2"], False) +
                '<div class="note">%s</div>' % e(n["catatan"]))
    else:
        body = '<p class="wc">%d kata</p>' % kata(n["dlg"]) + tb(n["dlg"], True)
    body += '<div class="pg2"><div class="cont">Skenario %d · %s · %s (lanjutan)</div>' % (n['no'], n['kel'], n['topik']) + sdki_tabel(n) + kondisi_tabel(n) + '</div>'
    pages.append('<section class="%s">%s%s</section>' % ("gs" if g else "", head, body))

css = """
@page{size:A4;margin:16mm 15mm}
body{font-family:'Segoe UI',Arial,sans-serif;font-size:10.5pt;color:#1a1a1a;line-height:1.4}
section{page-break-after:always}section:last-child{page-break-after:auto}
h1{font-size:18pt;margin:0 0 4px;color:#14365d}h2{font-size:13pt;margin:14px 0 6px;color:#14365d}h3{font-size:11pt;margin:14px 0 4px;color:#1b5e20}
.sub{font-size:9pt;color:#555;margin:0 0 10px}
.box{background:#f1f5fa;border:1px solid #c9d6e6;border-radius:6px;padding:8px 10px;margin:8px 0}
.chip{display:inline-block;border:1px solid #bbb;border-radius:10px;padding:0 8px;font-size:9pt;background:#fff}
.chip.g{background:#c8e6c9;border-color:#2e7d32;color:#1b5e20;font-weight:600}
table{border-collapse:collapse;width:100%}
.s th,.s td{border:1px solid #c4ccd6;padding:4px 6px;font-size:9.5pt;text-align:left}.s th{background:#14365d;color:#fff}
.s tr.g td{background:#c8e6c9}.s tr.a td{background:#fff3c4}.chip.a{background:#fff3c4;border-color:#c9a400}
.hd{display:flex;align-items:center;gap:12px;border-bottom:2px solid #14365d;padding-bottom:6px;margin-bottom:8px}
.hd.g{border-color:#2e7d32}.hd h2{margin:0}.no{font-size:22pt;font-weight:700;color:#fff;background:#14365d;border-radius:6px;min-width:42px;text-align:center}
.hd.g .no{background:#2e7d32}.meta{font-size:9pt;color:#555}.hd .chip{margin-left:auto}
.wc{font-size:9pt;color:#666;margin:0 0 4px}
.d td{padding:5px 8px;vertical-align:top;border-bottom:1px solid #e6e9ee}.d .w{width:62px;font-weight:700;white-space:nowrap}
.d tr.p td{background:#eef3fa}.d tr.p .w{color:#14365d}.d tr.q .w{color:#7a3b00}
.gs .d tr.p td,.gs .d tr.q td{background:#e3f4e4}.gs .d tr.p .w,.gs .d tr.q .w{color:#1b5e20}.gs .d td{border-color:#b7dcb9}
.note{margin-top:10px;background:#fff8e1;border:1px solid #e0c36a;border-radius:6px;padding:7px 10px;font-size:9.5pt}
tr{page-break-inside:avoid}.pg2{page-break-before:always}.cont{font-size:9pt;color:#666;border-bottom:1px solid #ccc;margin-bottom:6px}
"""
doc = '<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Naskah Dialog 10 Skenario</title><style>%s</style></head><body>%s</body></html>' % (css, "".join(pages))
h = HERE / "Naskah-Dialog-10-Skenario.html"
h.write_text(doc, encoding="utf-8")
pdf = ROOT / "Dokumentasi" / "Naskah-Dialog-10-Skenario.pdf"
chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + str(pdf), h.as_uri()], check=True)
print(pdf)
for n in N:
    print(n["no"], n["topik"], n["kel"], kata(n["dlg"]))
