"""PDF ilustrasi: alur metode dan arah penelitian PA (untuk menghadap penguji).
Angka dibaca dari data-penelitian/uji20-aai-20261202/analisis.json (K-036)."""
import json, os, textwrap
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase.pdfmetrics import stringWidth

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(os.path.join(ROOT, "data-penelitian/uji20-aai-20261202/analisis.json"), encoding="utf8"))
OUT = os.path.join(ROOT, "Dokumentasi/Alur-Metode-dan-Arah-Penelitian-PA.pdf")
W, H = landscape(A4)
INK, MUT = HexColor("#1f2a37"), HexColor("#5b6675")
TEAL, TERRA, SAND, LINE = HexColor("#1f6f78"), HexColor("#c4693d"), HexColor("#f6efe6"), HexColor("#d9d2c7")
GREEN, RED, GREY = HexColor("#2e7d4f"), HexColor("#b3392f"), HexColor("#9aa3ad")

c = canvas.Canvas(OUT, pagesize=(W, H))
c.setTitle("Alur Metode dan Arah Penelitian PA - NAWALA")
pg = [0]

def wrap(t, font, size, width):
    out = []
    for para in t.split("\n"):
        out += textwrap.wrap(para, 200) and [] or []
        words, line = para.split(), ""
        for w in words:
            if stringWidth((line + " " + w).strip(), font, size) <= width: line = (line + " " + w).strip()
            else: out.append(line); line = w
        out.append(line)
    return out

def text(x, y, t, size=11, font="Helvetica", col=INK, width=None, lead=None):
    c.setFillColor(col); c.setFont(font, size); lead = lead or size * 1.32
    for ln in (wrap(t, font, size, width) if width else t.split("\n")):
        c.drawString(x, y, ln); y -= lead
    return y

def box(x, y, w, h, fill=SAND, stroke=LINE, r=8):
    c.setFillColor(fill); c.setStrokeColor(stroke); c.setLineWidth(1); c.roundRect(x, y, w, h, r, fill=1, stroke=1)

def card(x, y, w, h, title, body, tcol=TEAL, size=9.5, fill=SAND):
    box(x, y, w, h, fill)
    c.setFillColor(tcol); c.rect(x, y + h - 5, w, 5, fill=1, stroke=0)
    text(x + 10, y + h - 22, title, 11.5, "Helvetica-Bold", tcol, w - 20)
    text(x + 10, y + h - 40, body, size, "Helvetica", INK, w - 20)

def arrow(x1, y1, x2, y2, col=MUT):
    import math
    c.setStrokeColor(col); c.setFillColor(col); c.setLineWidth(1.6); c.line(x1, y1, x2, y2)
    a = math.atan2(y2 - y1, x2 - x1); s = 7
    p = c.beginPath(); p.moveTo(x2, y2)
    p.lineTo(x2 - s * math.cos(a - .45), y2 - s * math.sin(a - .45)); p.lineTo(x2 - s * math.cos(a + .45), y2 - s * math.sin(a + .45)); p.close()
    c.drawPath(p, fill=1, stroke=0)

def page(title, sub=None):
    if pg[0]: c.showPage()
    pg[0] += 1
    c.setFillColor(HexColor("#fbf8f3")); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(TEAL); c.rect(0, H - 54, W, 54, fill=1, stroke=0)
    text(30, H - 34, title, 20, "Helvetica-Bold", white)
    if sub: text(W - 30 - stringWidth(sub, "Helvetica", 10), H - 33, sub, 10, "Helvetica", HexColor("#cfe6e8"))
    text(30, 16, "NAWALA - Proyek Akhir PENS Lamongan | Bahan menghadap penguji | halaman %d" % pg[0], 8, "Helvetica", MUT)

# ---------- 1 cover
page("Alur Metode dan Arah Penelitian", "Bahan menghadap penguji")
text(40, H - 100, "Pengembangan Aplikasi Mobile untuk Otomatisasi Dokumentasi Percakapan Perawat-Pasien", 15, "Helvetica-Bold", INK, W - 80)
text(40, H - 138, "sebagai Pendukung Verifikasi Diagnosis Pasien Menggunakan Speech-to-Text dan Large Language Model", 12, "Helvetica", MUT, W - 80)
box(40, H - 290, W - 80, 120, HexColor("#e3f0f1"), TEAL)
text(60, H - 198, "Inti penelitian dalam satu kalimat", 11, "Helvetica-Bold", TEAL)
text(60, H - 222, "Aplikasi merekam percakapan perawat-pasien berbahasa Indonesia dan menyusunnya menjadi catatan. Karena speech-to-text sering salah dengar, yang diuji adalah: metode koreksi mana yang paling baik memperbaiki transkrip tanpa merusak kata yang sudah benar.", 13, "Helvetica-Bold", INK, W - 120, 17)
for i, (t, b) in enumerate([("Apa yang dibandingkan", "Lima metode koreksi transkrip: Regex, Exact, CSC, Fuzzy, LLM"), ("Bahan uji", "20 peserta berbeda, satu dialog masing-masing, dB dicatat"), ("Yang bukan tugas AI", "Diagnosis. AI hanya mengekstrak, meringkas, menyusun")]):
    card(40 + i * ((W - 100) / 3 + 10), 70, (W - 100) / 3, 120, t, b, TERRA if i == 2 else TEAL, 11)
text(40, 52, "Isi: 1 Alur masalah-pertanyaan | 2 Apa dibandingkan | 3 Kenapa dipilih | 4 Hasil | 5 Yang baru & celah | 6 Arah & tanya-jawab | 7 Bukti daftar pustaka", 9, "Helvetica", MUT, W - 80)

# ---------- 2 alur
page("1. Dari masalah sampai pertanyaan penelitian", "alur berpikir")
steps = [("MASALAH", "Perawat menghabiskan 35,3% waktu praktik untuk dokumentasi (Hendrich dkk., 2008).", TEAL),
         ("PELUANG", "Percakapan dengan pasien sudah memuat informasinya. Rekam, jadikan teks, susun catatan; perawat tinggal memeriksa.", TEAL),
         ("HAMBATAN", "STT salah dengar (mis. 'haid' jadi 'hide'). Satu negasi atau angka salah bisa membalik makna (Ellis dkk., 2026).", TERRA),
         ("CELAH", "Penelitian umumnya dokter-pasien berbahasa Inggris (Tran dkk., 2022). Perawat-pasien Indonesia masih sangat sedikit.", TERRA),
         ("PERTANYAAN", "Dari lima cara memperbaiki transkrip, mana yang paling banyak membetulkan dan paling sedikit merusak?", GREEN)]
bw, gap = (W - 80 - 4 * 22) / 5, 22
for i, (t, b, col) in enumerate(steps):
    x = 40 + i * (bw + gap)
    card(x, H - 330, bw, 230, t, b, col, 10.5)
    if i < 4: arrow(x + bw + 3, H - 215, x + bw + gap - 3, H - 215)
box(40, 60, W - 80, 90, HexColor("#fdf1ea"), TERRA)
text(55, 128, "Pesan untuk penguji", 11, "Helvetica-Bold", TERRA)
text(55, 110, "Teknologi STT dan LLM bukan hal baru. Yang diuji di sini adalah tugas, bahasa, dan penggunanya: percakapan perawat-pasien berbahasa Indonesia, dengan perbandingan yang adil antar metode koreksi.", 11, "Helvetica", INK, W - 110, 15)

# ---------- 3 pipeline dan metode
page("2. Apa yang dibandingkan", "sesama metode koreksi")
nodes = ["Rekam audio\n(percakapan\nperawat-pasien)", "Praproses\n(filter 80 Hz,\nkurangi derau)", "STT AssemblyAI\n(2 pembicara)", "Metode koreksi\n(5 diuji)", "Ukur kesalahan\nkata (%)"]
nw = 130; ng = (W - 80 - 5 * nw) / 4
for i, t in enumerate(nodes):
    x = 40 + i * (nw + ng); y = H - 150
    box(x, y, nw, 70, HexColor("#e3f0f1") if i != 3 else HexColor("#fdf1ea"), TEAL if i != 3 else TERRA)
    for j, ln in enumerate(t.split("\n")): text(x + nw / 2 - stringWidth(ln, "Helvetica-Bold", 9.5) / 2, y + 50 - j * 13, ln, 9.5, "Helvetica-Bold", INK)
    if i < 4: arrow(x + nw + 2, y + 35, x + nw + ng - 2, y + 35)
ms = [("Regex", "Mengganti pola salah ketik berdasarkan aturan."), ("Exact", "Mengganti kata yang persis ada di daftar salah-benar."), ("CSC", "Memilih kata terdekat yang masuk akal menurut konteks."), ("Fuzzy", "Mengganti kata mirip istilah medis, berdasarkan kemiripan huruf."), ("LLM (Gemini)", "Model bahasa yang hanya boleh membetulkan salah dengar, tanpa menambah isi.")]
cw = (W - 80 - 4 * 10) / 5
for i, (t, b) in enumerate(ms):
    card(40 + i * (cw + 10), H - 300, cw, 125, t, b, TERRA if i == 4 else TEAL, 9.5)
box(40, 80, W - 80, 95, SAND)
text(55, 155, "Titik acuan: STT saja", 11.5, "Helvetica-Bold", TEAL)
text(55, 137, "STT mentah dibandingkan dengan STT yang sudah dikoreksi ibarat benang dengan kain jadi: yang satu belum diolah. Maka yang diadu adalah sesama metode koreksi pada transkrip STT yang sama. STT saja hanya dipakai sebagai garis dasar, bukan pesaing.", 10.5, "Helvetica", INK, W - 110, 14)

# ---------- 4 kenapa
page("3. Kenapa dipilih begini", "jawaban atas 'mengapa'")
why = [("Kenapa 5 metode, bukan Fuzzy dan LLM saja?", "Kalau hanya dua, orang akan bertanya 'kenapa Fuzzy?'. Dengan lima metode, datanya yang menjawab: cara klasik hampir tidak menolong, jadi Fuzzy wajar menjadi wakilnya.", TEAL),
       ("Kenapa 20 orang, bukan 1 orang 3 skenario?", "Suara satu orang saling berkaitan, hasilnya hanya mewakili satu suara (Liu & Peng, 2019). Pembicara data latih dan data uji juga harus terpisah.", TEAL),
       ("Kenapa metode 'dibekukan'?", "Daftar kata, ambang, dan contoh LLM ditetapkan dari 60 transkrip data lama, lalu tidak diubah setelah hasil 20 orang terlihat. Seperti ujian: soal tidak boleh dilihat saat belajar.", TERRA),
       ("Kenapa dB dicatat?", "Ruang rawat itu bising. 35 dB seperti ruang sunyi, 50 dB ruang ber-AC, 60 dB lingkungan ramai. Hasil dilihat per tingkat kebisingan.", TERRA)]
cw = (W - 80 - 10) / 2
for i, (t, b, col) in enumerate(why):
    card(40 + (i % 2) * (cw + 10), H - 190 - (i // 2) * 150, cw, 135, t, b, col, 10.5)
y0 = 150
for i, (t, col) in enumerate([("60 transkrip data lama", TEAL), ("Latih lima metode", TEAL), ("DIBEKUKAN", TERRA), ("Uji 20 peserta baru", GREEN)]):
    x = 60 + i * 195
    box(x, y0 - 50, 160, 42, white, col); text(x + 80 - stringWidth(t, "Helvetica-Bold", 10.5) / 2, y0 - 34, t, 10.5, "Helvetica-Bold", col)
    if i < 3: arrow(x + 163, y0 - 29, x + 192, y0 - 29)
text(60, 70, "Skenario tiap peserta dikeluarkan dari data latih, sehingga tidak ada kebocoran naskah maupun suara.", 10, "Helvetica", MUT, W - 120)

# ---------- 5 hasil
S = A["ringkas"]["semua"]; M = S["met"]
vals = [("STT saja", S["stt"]["rata"], GREY), ("Regex", M["regex"]["rata"], TEAL), ("Exact", M["exact"]["rata"], TEAL), ("CSC", M["csc"]["rata"], TEAL), ("Fuzzy", M["fuzzy"]["rata"], TEAL), ("LLM", M["llm"]["rata"], TERRA)]
page("4. Hasil pada 20 peserta", "kesalahan kata, makin kecil makin baik")
gx, gy, gh, gw = 70, 120, 300, 470
c.setStrokeColor(LINE); c.setLineWidth(.6)
for k in range(0, 11, 2):
    yy = gy + gh * k / 10; c.line(gx, yy, gx + gw, yy); text(gx - 28, yy - 3, "%d%%" % k, 8, "Helvetica", MUT)
bwid = gw / len(vals)
for i, (n, v, col) in enumerate(vals):
    x = gx + i * bwid + 12; h = gh * v / 10
    c.setFillColor(col); c.rect(x, gy, bwid - 24, h, fill=1, stroke=0)
    text(x + (bwid - 24) / 2 - 10, gy + h + 5, "%.1f" % v, 10, "Helvetica-Bold", INK)
    text(x + (bwid - 24) / 2 - stringWidth(n, "Helvetica", 9) / 2, gy - 14, n, 9, "Helvetica", INK)
L = M["llm"]; pf = {p["m"]: p for p in S["pasangan"]}
rx = 590; rw = W - rx - 30
card(rx, H - 185, rw, 125, "LLM vs empat metode lain", "LLM lebih baik dari Regex, Exact, CSC, dan Fuzzy (selisih 1,6 sampai 2,0 poin; p Holm %.3f sampai %.3f)." % (min(p["p_holm"] for p in pf.values()), max(p["p_holm"] for p in pf.values())), GREEN, 9.5)
card(rx, H - 335, rw, 140, "Perlu jujur", "LLM vs STT saja belum nyata setelah koreksi Holm (p = %.3f). %d peserta membaik, %d sama, %d memburuk. Fuzzy praktis sama dengan STT saja." % (L["p_holm"], L["membaik"], L["sama"], L["memburuk"]), TERRA, 9.5)
R, SY = A["ringkas"]["rekaman"], A["ringkas"]["sintetis"]
card(rx, H - 495, rw, 150, "Asli vs sintetis", "Rekaman manusia (%d): STT %.1f%% -> LLM %.1f%%.\nAudio sintetis (%d): STT %.1f%% -> LLM %.1f%%.\nPerbaikan LLM jauh lebih kecil pada suara manusia." % (R["n"], R["stt"]["rata"], R["met"]["llm"]["rata"], SY["n"], SY["stt"]["rata"], SY["met"]["llm"]["rata"]), TEAL, 9.5)
text(70, 88, "Praproses audio menaikkan kejernihan (SNR %.1f -> %.1f dB) tetapi tidak menurunkan kesalahan kata (%.1f%% -> %.1f%%)." % (A["praproses"]["snr0"], A["praproses"]["snr2"], A["praproses"]["wer0"], A["praproses"]["wer2"]), 10, "Helvetica", INK, 480)
text(70, 60, "Kata penting: STT sudah benar %d dari %d negasi dan angka. LLM merusak kata tidak nol, jadi hasil perlu diperiksa perawat." % (S["stt"]["kritis_benar"], S["stt"]["kritis_n"]), 10, "Helvetica", MUT, 480)

# ---------- 6 baru dan celah
page("5. Apa yang baru, celahnya, dan batasnya", "jujur lebih dipercaya")
cols = [("CELAH", TERRA, "Penelitian STT medis umumnya dokter-pasien berbahasa Inggris (Tran dkk., 2022). Bahasa Indonesia sangat sedikit. WER saja tidak menggambarkan risiko klinis (Ellis dkk., 2026). Perbandingan metode koreksi pada percakapan perawat-pasien Indonesia belum ditemukan."),
        ("YANG BARU", TEAL, "1. Aplikasi dokumentasi dari audio untuk perawat berbahasa Indonesia, tanpa diagnosis AI, transkrip asli tetap terlihat.\n2. Perbandingan sesama metode koreksi pada transkrip yang sama, banyak pembicara.\n3. Temuan metode yang unggul pada STT modern.\nBukan klaim 'pertama menggabungkan STT dan LLM'."),
        ("BATAS (akui lebih dulu)", RED, "12 dari 20 audio sintetis, 8 rekaman manusia. Hasil awal, bukan pelayanan nyata.\nAcuan sebagian rekaman berimprovisasi masih draf.\nSatu model LLM, data fiktif.\nLabel pembicara dan RAG belum diukur.\nBelum diuji di rumah sakit (perlu izin dan etik).")]
cw = (W - 80 - 20) / 3
for i, (t, col, b) in enumerate(cols):
    card(40 + i * (cw + 10), 100, cw, H - 190, t, b, col, 10.5)

# ---------- 7 arah dan tanya jawab
page("6. Arah penelitian dan tanya-jawab penguji", "usulan, menunggu persetujuan pembimbing")
for i, (t, col, b) in enumerate([("JALUR UTAMA", GREEN, "LLM dibandingkan dengan semua metode (Regex, Exact, CSC, Fuzzy) pada 20 peserta. STT saja = titik acuan."), ("PEMBAHASAN MENDALAM", TEAL, "Fuzzy vs LLM: Fuzzy cepat dan jalan tanpa internet, LLM butuh jaringan (sekitar 2,9 detik per transkrip) tetapi jauh lebih efektif."), ("PENDUKUNG", GREY, "Ketahanan terhadap kebisingan dan kata klinis penting (negasi, angka).")]):
    card(40 + i * ((W - 100) / 3 + 10), H - 190, (W - 100) / 3, 125, t, b, col, 10)
qa = [("'Kenapa tidak LLM saja tanpa banding?'", "Belum diketahui apakah cara sederhana cukup. Datanya: tidak cukup."),
      ("'LLM bisa menambah isi, bukankah berbahaya?'", "Prompt membatasi hanya membetulkan kata. Yang dihitung: kata dibetulkan vs dirusak. LLM tidak tanpa cacat, jadi perawat tetap memeriksa."),
      ("'Kenapa bukan hanya WER?'", "WER lemah mewakili risiko klinis. Negasi dan angka dihitung terpisah."),
      ("'Apakah ini diagnosis?'", "Tidak. AI hanya mengekstrak dan menyusun. Dokter menelaah di luar aplikasi; transkrip asli tetap tampil.")]
y = H - 225
for q, a in qa:
    box(40, y - 52, W - 80, 56, white); text(52, y - 14, q, 10.5, "Helvetica-Bold", TERRA, W - 110); text(52, y - 32, a, 10, "Helvetica", INK, W - 110, 13); y -= 64

# ---------- 8 daftar pustaka
page("7. Bukti daftar pustaka dapat dibaca", "folder Dokumentasi/DAFTAR PUSTAKA")
D = os.path.join(ROOT, "Dokumentasi/DAFTAR PUSTAKA")
files = sorted(f for f in os.listdir(D) if f.lower().endswith(".pdf"))
text(40, H - 80, "Setiap rujukan yang bisa diunduh gratis disimpan sebagai PDF bernomor sesuai naskah. Yang berbentuk halaman web disimpan sebagai cetakan PDF halaman.", 10, "Helvetica", MUT, W - 80)
colx = [40, 40 + (W - 80) / 2 + 5]; per = 13
for i, f in enumerate(files):
    cx, ry = colx[i // per], H - 105 - (i % per) * 33
    kind = "halaman web" if "-web" in f else "PDF"
    sz = os.path.getsize(os.path.join(D, f)) / 1e6
    box(cx, ry - 26, (W - 90) / 2, 28, white)
    text(cx + 8, ry - 14, f[:-4][:58], 9, "Helvetica-Bold", INK)
    text(cx + 8, ry - 23, "%s | %.1f MB" % (kind, sz), 7.5, "Helvetica", MUT)
c.save(); print(OUT, len(files))
