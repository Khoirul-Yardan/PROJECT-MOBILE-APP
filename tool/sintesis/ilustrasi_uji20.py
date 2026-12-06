"""Gambar ilustrasi untuk laporan uji 20 peserta: alur aplikasi, dulu lawan sekarang, dan arti "dibekukan"."""
import base64, io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch, FancyBboxPatch, Rectangle


def b64(fig):
    b = io.BytesIO(); fig.savefig(b, format="png", dpi=170, bbox_inches="tight"); plt.close(fig)
    return base64.b64encode(b.getvalue()).decode()


def kotak(a, x, y, w, h, teks, fc="#eef2fb", ec="#26417a", fs=7.6, bold=False, tc="#17223b"):
    a.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=ec, lw=1.1))
    a.text(x + w / 2, y + h / 2, teks, ha="center", va="center", fontsize=fs, color=tc, fontweight="bold" if bold else "normal", linespacing=1.3)


def panah(a, x1, y1, x2, y2, c="#26417a", ls="-", rad=0.0):
    a.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=11, lw=1.3, color=c, linestyle=ls, connectionstyle=f"arc3,rad={rad}"))


def orang(a, x, y, c="#26417a", r=0.16):
    a.add_patch(Circle((x, y + 0.42), r, fc=c, ec=c))
    a.add_patch(FancyBboxPatch((x - 0.2, y), 0.4, 0.3, boxstyle="round,pad=0,rounding_size=0.12", fc=c, ec=c))


def gembok(a, x, y, c="#b3261e"):
    a.add_patch(Arc((x, y + 0.26), 0.3, 0.38, theta1=0, theta2=180, lw=2.2, color=c))
    a.add_patch(Rectangle((x - 0.24, y - 0.05), 0.48, 0.32, fc=c, ec=c))
    a.add_patch(Circle((x, y + 0.1), 0.045, fc="white", ec="white"))


def g_alur():
    fig, a = plt.subplots(figsize=(8.2, 1.9)); a.set_xlim(0, 8.7); a.set_ylim(0, 2.1); a.axis("off")
    ks = [("1. Rekam\npercakapan\n(audio)", "#fdf1e0"), ("2. STT: ubah\njadi teks dan\npisahkan pembicara", "#eef2fb"), ("3. Koreksi salah\ndengar\n(Fuzzy atau LLM)", "#e3f1e8"),
          ("4. Draf catatan\n5 bagian", "#eef2fb"), ("5. Perawat periksa\ndan sunting", "#fdf1e0"), ("6. Dokter telaah\n(di luar aplikasi)", "#f3e8f6")]
    w, g = 1.3, 0.18
    for i, (t, fc) in enumerate(ks):
        x = i * (w + g)
        kotak(a, x, 0.65, w, 1.2, t, fc=fc, fs=6.9)
        if i < len(ks) - 1:
            panah(a, x + w + 0.01, 1.25, x + w + g - 0.01, 1.25)
    a.text(4.35, 0.28, "Transkrip asli selalu disimpan dan terlihat berdampingan dengan hasil koreksi. Sistem tidak membuat diagnosis.", ha="center", fontsize=7.4, color="#5b6477")
    return b64(fig)


def g_dulu_sekarang():
    fig, (a, c) = plt.subplots(1, 2, figsize=(8.2, 3.0), gridspec_kw={"width_ratios": [1, 2.1]})
    a.set_xlim(0, 3); a.set_ylim(0, 3.2); a.axis("off"); a.text(1.5, 3.0, "DULU", ha="center", fontsize=10, fontweight="bold", color="#b3261e")
    orang(a, 0.7, 1.0, c="#b3261e", r=0.2)
    for i, y in enumerate((2.3, 1.55, 0.8)):
        kotak(a, 1.5, y, 1.35, 0.5, f"Skenario {i + 1}", fc="#fbe9e7", ec="#b3261e", fs=7.8)
        panah(a, 1.05, 1.35, 1.5, y + 0.25, c="#b3261e")
    a.text(1.5, 0.3, "1 orang = 1 suara\n(tiga ucapan saling terkait)", ha="center", fontsize=7.6, color="#7a1b15")
    c.set_xlim(0, 10); c.set_ylim(0, 3.2); c.axis("off"); c.text(5, 3.0, "SEKARANG: 20 orang berbeda, satu skenario masing-masing", ha="center", fontsize=9.5, fontweight="bold", color="#16663b")
    grup = [("Remaja\nperempuan", "#2f6fd6"), ("Remaja\nlaki-laki", "#2e9a5b"), ("Dewasa\nperempuan", "#e8892b"), ("Dewasa\nlaki-laki", "#8a5cc2")]
    for gi, (nm, col) in enumerate(grup):
        x0 = 0.3 + gi * 2.45
        c.text(x0 + 1.0, 2.35, nm, ha="center", va="center", fontsize=7.8, color=col, fontweight="bold")
        for k in range(5):
            orang(c, x0 + 0.18 + (k % 3) * 0.62, 1.4 - (k // 3) * 0.8, c=col, r=0.14)
        c.text(x0 + 1.0, 0.3, "5 orang", ha="center", fontsize=7.6, color="#445")
    c.text(5, 0.0, "Tiap orang dicatat tingkat kebisingannya (dB) dan word error-nya", ha="center", fontsize=7.6, color="#16663b")
    fig.tight_layout(); return b64(fig)


def g_beku():
    fig, a = plt.subplots(figsize=(8.2, 3.5)); a.set_xlim(0, 10); a.set_ylim(0, 4.2); a.axis("off")
    a.text(0.0, 3.95, "Cara yang adil (dipakai sekarang)", fontsize=9, fontweight="bold", color="#16663b")
    kotak(a, 0.0, 2.45, 1.9, 0.95, "Data lama\n(untuk belajar)", fc="#e3f1e8", ec="#2e9a5b")
    panah(a, 1.95, 2.92, 2.55, 2.92, c="#2e9a5b")
    kotak(a, 2.6, 2.45, 1.9, 0.95, "Metode dilatih\n(Fuzzy, LLM, dll.)", fc="#e3f1e8", ec="#2e9a5b")
    panah(a, 4.55, 2.92, 5.15, 2.92, c="#2e9a5b")
    kotak(a, 5.2, 2.45, 2.0, 0.95, "DIBEKUKAN\n(dikunci, tidak diubah)", fc="#fff3cd", ec="#b3261e", bold=True, tc="#7a1b15", fs=7.2)
    gembok(a, 7.55, 2.7)
    panah(a, 7.85, 2.92, 8.0, 2.92, c="#2e9a5b")
    kotak(a, 8.05, 2.45, 1.95, 0.95, "Diuji pada 20\norang baru", fc="#e3f1e8", ec="#2e9a5b")
    a.text(9.02, 2.2, "belum pernah dipakai belajar", ha="center", fontsize=6.6, color="#16663b")
    a.text(0.0, 1.55, "Cara yang bias (uji lama)", fontsize=9, fontweight="bold", color="#b3261e")
    kotak(a, 0.0, 0.35, 1.9, 0.95, "Data uji\n(orang yang sama)", fc="#fbe9e7", ec="#b3261e")
    panah(a, 1.95, 0.82, 2.55, 0.82, c="#b3261e")
    kotak(a, 2.6, 0.35, 2.6, 0.95, "Metode disetel sambil\nmelihat hasil uji", fc="#fbe9e7", ec="#b3261e")
    panah(a, 5.25, 0.82, 5.85, 0.82, c="#b3261e")
    kotak(a, 5.9, 0.35, 2.6, 0.95, "Skor tampak bagus,\ntetapi terlalu optimistis", fc="#fbe9e7", ec="#b3261e")
    panah(a, 3.9, 0.3, 1.2, 0.3, c="#b3261e", ls="--", rad=-0.35)
    fig.tight_layout(); return b64(fig)


def g_bandingkan(lama, baru, nama):
    """Perubahan word error terhadap STT saja (%) pada dua pengujian; negatif = lebih baik."""
    fig, a = plt.subplots(figsize=(8.0, 3.0))
    n = len(nama); x = list(range(n))
    a.bar([i - 0.2 for i in x], lama, 0.38, color="#9aa3b5", label="Uji sebelumnya (20 peserta, STT lokal)")
    a.bar([i + 0.2 for i in x], baru, 0.38, color="#2f6fd6", label="Uji ini (20 peserta berbeda, AssemblyAI)")
    for i in x:
        a.text(i - 0.2, lama[i] + (0.8 if lama[i] >= 0 else -2.6), f"{lama[i]:+.0f}%".replace("+0%", "0%").replace("-0%", "0%"), ha="center", fontsize=7.5)
        a.text(i + 0.2, baru[i] + (0.8 if baru[i] >= 0 else -2.6), f"{baru[i]:+.0f}%".replace("+0%", "0%").replace("-0%", "0%"), ha="center", fontsize=7.5)
    a.axhline(0, color="#444", lw=1)
    a.set_xticks(x); a.set_xticklabels(nama, fontsize=9)
    a.set_ylabel("Perubahan word error\nterhadap STT saja (%)", fontsize=8.5)
    a.set_ylim(-30, 14); a.grid(axis="y", alpha=.25)
    a.legend(fontsize=7.8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
    a.set_title("Negatif = word error turun (lebih baik); positif = naik (lebih buruk)", fontsize=8.5, color="#445")
    fig.tight_layout(); return b64(fig)


def g_keputusan():
    fig, a = plt.subplots(figsize=(8.2, 4.1)); a.set_xlim(0, 10); a.set_ylim(0, 5.2); a.axis("off")
    kotak(a, 2.9, 4.35, 4.2, 0.75, "Langkah 1: semua 5 metode diuji\npada 20 orang berbeda (sudah dilakukan)", fc="#e3f1e8", ec="#2e9a5b", bold=True, fs=8)
    kotak(a, 3.4, 3.2, 3.2, 0.7, "Langkah 2: baca hasilnya,\nlalu tentukan jalur", fc="#fff3cd", ec="#b08900", bold=True, fs=8)
    panah(a, 5.0, 4.33, 5.0, 3.93)
    jal = [(0.0, "Jalur 1", "Satu metode jelas lebih baik,\nyang lain tidak membantu", "Uji yang terbaik saja\n(lawan STT saja)", "#e3f1e8", "#2e9a5b", "Hasil kita: LLM\n9,5% menjadi 7,7%"),
           (3.4, "Jalur 2", "Beberapa metode hasilnya\nmirip dan tidak jelas", "Uji semua metode lagi\ndengan peserta lebih banyak", "#eef2fb", "#26417a", "Hasil kita: Regex, CSC, Fuzzy\nsama saja; Exact lebih buruk"),
           (6.8, "Jalur 3", "Metode yang berbeda sifat\nbisa saling melengkapi", "Uji gabungan atau cadangan\n(mis. Fuzzy lalu LLM)", "#f3e8f6", "#8a5cc2", "Belum diuji;\nsifat metodenya berbeda")]
    for x, nm, kond, aksi, fc, ec, hasil in jal:
        panah(a, 5.0, 3.2, x + 1.6, 2.55, c=ec)
        kotak(a, x, 1.55, 3.2, 0.95, f"{nm}\n{kond}", fc="white", ec=ec, fs=7.4, bold=False)
        panah(a, x + 1.6, 1.55, x + 1.6, 1.05, c=ec)
        kotak(a, x, 0.35, 3.2, 0.7, aksi, fc=fc, ec=ec, fs=7.6, bold=True)
        a.text(x + 1.6, 0.05, hasil, ha="center", va="top", fontsize=6.9, color="#445")
    fig.tight_layout(); return b64(fig)


def g_jalur():
    fig, a = plt.subplots(figsize=(8.2, 4.3)); a.set_xlim(0, 10); a.set_ylim(-0.3, 5.4); a.axis("off")
    def baris(y, judul, kotakan, warna):
        a.text(0.0, y + 0.95, judul, fontsize=8.8, fontweight="bold", color=warna)
        x = 0.0
        for i, (t, fc) in enumerate(kotakan):
            w = 1.95
            kotak(a, x, y, w, 0.75, t, fc=fc, ec=warna, fs=7.0)
            if i < len(kotakan) - 1:
                panah(a, x + w + 0.02, y + 0.375, x + w + 0.3, y + 0.375, c=warna)
            x += w + 0.32
    baris(4.05, "Jalur 1: LLM saja", [("Audio", "#fdf1e0"), ("STT\n(AssemblyAI)", "#eef2fb"), ("LLM membetulkan\nsalah dengar", "#e3f1e8"), ("Draf catatan,\nperawat periksa", "#fdf1e0")], "#2e9a5b")
    baris(2.55, "Jalur 2: Fuzzy lalu LLM (gabungan)", [("STT\n(AssemblyAI)", "#eef2fb"), ("Fuzzy menandai kata\nmirip istilah medis", "#f3e8f6"), ("LLM memutuskan\nkoreksi pada tanda itu", "#e3f1e8"), ("Draf catatan,\nperawat periksa", "#fdf1e0")], "#8a5cc2")
    a.text(0.0, 2.05 - 0.0, "", fontsize=1)
    a.text(0.0, 1.3, "Jalur 3: LLM utama, Fuzzy sebagai cadangan tanpa jaringan", fontsize=8.8, fontweight="bold", color="#26417a")
    kotak(a, 0.0, 0.2, 1.7, 0.75, "STT\n(AssemblyAI)", fc="#eef2fb", ec="#26417a", fs=7.0)
    panah(a, 1.72, 0.58, 2.3, 0.58, c="#26417a")
    kotak(a, 2.35, 0.2, 1.7, 0.75, "Ada jaringan?", fc="#fff3cd", ec="#b08900", fs=7.4, bold=True)
    panah(a, 4.07, 0.78, 4.65, 0.95, c="#26417a"); a.text(4.3, 1.08, "ya", fontsize=7, color="#26417a")
    kotak(a, 4.7, 0.62, 2.0, 0.55, "LLM membetulkan", fc="#e3f1e8", ec="#2e9a5b", fs=7.0)
    panah(a, 4.07, 0.38, 4.65, 0.22, c="#26417a"); a.text(4.3, 0.0, "tidak", fontsize=7, color="#26417a")
    kotak(a, 4.7, 0.0, 2.0, 0.55, "Fuzzy membetulkan", fc="#f3e8f6", ec="#8a5cc2", fs=7.0)
    panah(a, 6.75, 0.9, 7.3, 0.58, c="#26417a"); panah(a, 6.75, 0.27, 7.3, 0.5, c="#26417a")
    kotak(a, 7.35, 0.2, 2.0, 0.75, "Draf catatan,\nperawat periksa", fc="#fdf1e0", ec="#26417a", fs=7.0)
    fig.tight_layout(); return b64(fig)


def g_pasangan(pas):
    """LLM dibanding tiap metode koreksi lain: selisih word error (poin) dan rentang 95%; kiri dari nol = LLM lebih baik."""
    fig, a = plt.subplots(figsize=(8.0, 2.6))
    nama = {"regex": "Regex", "exact": "Exact", "csc": "CSC", "fuzzy": "Fuzzy"}
    for i, x in enumerate(pas):
        y = len(pas) - 1 - i
        a.plot([x["s_lo"], x["s_hi"]], [y, y], color="#2f6fd6", lw=3, solid_capstyle="round")
        a.plot([x["selisih"]], [y], "o", color="#17223b", ms=6)
        a.text(x["s_hi"] + 0.12, y, f"p (Holm) = {x['p_holm']:.3f}".replace(".", ","), va="center", fontsize=7.8, color="#445")
    a.axvline(0, color="#444", lw=1)
    a.set_yticks(range(len(pas))); a.set_yticklabels([f"LLM dibanding {nama[x['m']]}" for x in reversed(pas)], fontsize=9)
    a.set_xlabel("Selisih word error LLM dikurangi metode lain (poin); titik = rata-rata, garis = rentang 95%", fontsize=8)
    lo = min(x["s_lo"] for x in pas) - 0.3
    a.set_xlim(lo, 3.4); a.grid(axis="x", alpha=.25)
    a.text(lo + 0.05, len(pas) - 0.45, "LLM lebih baik", fontsize=8, color="#16663b", fontweight="bold")
    a.text(0.1, len(pas) - 0.45, "metode lain lebih baik", fontsize=8, color="#a1261e", fontweight="bold")
    a.set_ylim(-0.6, len(pas) - 0.1)
    fig.tight_layout(); return b64(fig)


def g_keputusan2(h1, h2, h3):
    fig, a = plt.subplots(figsize=(8.2, 4.2)); a.set_xlim(0, 10); a.set_ylim(0, 5.3); a.axis("off")
    kotak(a, 2.4, 4.4, 5.2, 0.75, "Langkah 1: kelima metode koreksi diuji pada\ntranskrip yang sama, 20 orang (sudah dilakukan)", fc="#e3f1e8", ec="#2e9a5b", bold=True, fs=7.8)
    kotak(a, 2.4, 3.2, 5.2, 0.75, "Langkah 2: bandingkan metode satu sama lain\n(STT tanpa koreksi hanya titik acuan)", fc="#fff3cd", ec="#b08900", bold=True, fs=7.8)
    panah(a, 5.0, 4.38, 5.0, 3.98)
    jal = [(0.0, "Jalur 1", "Dua pendekatan berbeda sifat\nuji berhadapan", "LLM lawan Fuzzy", "#e3f1e8", "#2e9a5b", h1),
           (3.4, "Jalur 2", "Satu metode perlu dibuktikan\nlebih baik dari semua yang lain", "LLM lawan semua metode lain", "#eef2fb", "#26417a", h2),
           (6.8, "Jalur 3", "Metode berbeda sifat\nbisa saling melengkapi", "Gabungan atau cadangan\n(Fuzzy lalu LLM)", "#f3e8f6", "#8a5cc2", h3)]
    for x, nm, kond, aksi, fc, ec, hasil in jal:
        panah(a, 5.0, 3.2, x + 1.6, 2.55, c=ec)
        kotak(a, x, 1.55, 3.2, 0.95, f"{nm}\n{kond}", fc="white", ec=ec, fs=7.4)
        panah(a, x + 1.6, 1.55, x + 1.6, 1.05, c=ec)
        kotak(a, x, 0.35, 3.2, 0.7, aksi, fc=fc, ec=ec, fs=7.6, bold=True)
        a.text(x + 1.6, 0.05, hasil, ha="center", va="top", fontsize=6.9, color="#445")
    fig.tight_layout(); return b64(fig)


def g_jalur2():
    fig, a = plt.subplots(figsize=(8.2, 3.3)); a.set_xlim(0, 10); a.set_ylim(0.6, 6.0); a.axis("off")

    def stt(y):
        kotak(a, 0.0, y, 1.5, 0.75, "STT\n(transkrip yang sama)", fc="#eef2fb", ec="#26417a", fs=6.8)
    a.text(0.0, 5.65, "Jalur 1: Fuzzy dan LLM", fontsize=8.8, fontweight="bold", color="#2e9a5b")
    stt(4.5)
    kotak(a, 3.0, 4.95, 2.0, 0.55, "Fuzzy", fc="#f3e8f6", ec="#8a5cc2", fs=7.6, bold=True)
    kotak(a, 3.0, 4.2, 2.0, 0.55, "LLM", fc="#e3f1e8", ec="#2e9a5b", fs=7.6, bold=True)
    panah(a, 1.52, 4.95, 2.95, 5.2, c="#26417a")
    panah(a, 1.52, 4.75, 2.95, 4.48, c="#26417a")
    kotak(a, 6.2, 4.4, 3.8, 0.95, "Dibandingkan satu sama lain:\nword error, kata dirusak,\nwaktu, kebutuhan jaringan", fc="#fff3cd", ec="#b08900", fs=7.0)
    panah(a, 5.05, 5.2, 6.15, 4.95, c="#26417a")
    panah(a, 5.05, 4.48, 6.15, 4.75, c="#26417a")
    a.text(0.0, 3.55, "Jalur 2: LLM dengan semua metode", fontsize=8.8, fontweight="bold", color="#26417a")
    stt(2.2)
    kotak(a, 2.7, 2.05, 3.4, 1.05, "", fc="white", ec="#26417a")
    for i, (t, c) in enumerate((("Regex", "#d64545"), ("Exact", "#e8892b"), ("CSC", "#8a5cc2"), ("Fuzzy", "#2e9a5b"), ("LLM", "#2f6fd6"))):
        kotak(a, 2.78 + i * 0.66, 2.27, 0.62, 0.6, t, fc="white", ec=c, fs=5.6, bold=True, tc=c)
    panah(a, 1.52, 2.57, 2.68, 2.57, c="#26417a")
    kotak(a, 6.8, 2.15, 3.2, 0.95, "LLM dibandingkan berpasangan\ndengan tiap metode lain\n(uji statistik)", fc="#fff3cd", ec="#b08900", fs=7.0)
    panah(a, 6.12, 2.57, 6.78, 2.62, c="#26417a")
    fig.tight_layout(); return b64(fig)


def g_arah(j1):
    """Peta arah: hasil uji 20 orang menyempit menjadi dua jalur lalu bertemu pada kesimpulan untuk aplikasi."""
    fig, a = plt.subplots(figsize=(8.2, 4.6)); a.set_xlim(0, 10); a.set_ylim(0, 6.2); a.axis("off")
    kotak(a, 1.0, 5.15, 8.0, 0.95, "HASIL UJI 20 ORANG (sudah dilakukan)\n" + j1, fc="#e3f1e8", ec="#2e9a5b", bold=True, fs=7.4)
    panah(a, 3.0, 5.12, 2.3, 4.5, c="#2e9a5b")
    panah(a, 7.0, 5.12, 7.7, 4.5, c="#26417a")
    kotak(a, 0.0, 3.35, 4.6, 1.1, "JALUR 1: Fuzzy dan LLM\nSeberapa jauh LLM lebih akurat dari Fuzzy,\ndan apa harganya (waktu, jaringan)?", fc="#e3f1e8", ec="#2e9a5b", fs=7.2)
    kotak(a, 5.4, 3.35, 4.6, 1.1, "JALUR 2: LLM dengan semua metode\nApakah LLM lebih baik dari semua\nmetode lain, konsisten pada banyak orang?", fc="#eef2fb", ec="#26417a", fs=7.2)
    panah(a, 2.3, 3.33, 2.3, 2.75, c="#2e9a5b")
    panah(a, 7.7, 3.33, 7.7, 2.75, c="#26417a")
    kotak(a, 0.0, 1.75, 4.6, 0.95, "Diharapkan: LLM lebih akurat,\nFuzzy lebih cepat dan tanpa jaringan", fc="white", ec="#2e9a5b", fs=7.2)
    kotak(a, 5.4, 1.75, 4.6, 0.95, "Diharapkan: LLM tetap lebih baik dari\nsemua metode, rentang makin sempit", fc="white", ec="#26417a", fs=7.2)
    panah(a, 2.3, 1.73, 4.2, 1.05, c="#2e9a5b")
    panah(a, 7.7, 1.73, 5.8, 1.05, c="#26417a")
    kotak(a, 2.2, 0.1, 5.6, 0.95, "KESIMPULAN PENELITIAN\nMetode koreksi yang dipakai aplikasi, beserta buktinya", fc="#fff3cd", ec="#b08900", bold=True, fs=7.6)
    fig.tight_layout(); return b64(fig)


def g_tradeoff(data):
    """data: {nama: (waktu_ms, word_error)}; akurasi lawan kecepatan."""
    fig, a = plt.subplots(figsize=(7.4, 3.0))
    warna = {"Regex": "#d64545", "Exact": "#e8892b", "CSC": "#8a5cc2", "Fuzzy": "#2e9a5b", "LLM": "#2f6fd6"}
    for nm, (t, w) in data.items():
        a.scatter([max(t, 0.05)], [w], s=70, color=warna[nm], zorder=3)
        a.annotate(nm, (max(t, 0.05), w), textcoords="offset points", xytext=((-34, -14) if nm == "CSC" else (7, 5)), fontsize=8.5, color=warna[nm], fontweight="bold")
    a.set_xscale("log")
    a.set_xlabel("Waktu per transkrip (milidetik, skala logaritma): makin ke kiri makin cepat", fontsize=8)
    a.set_ylabel("Word error (%)\nmakin bawah makin akurat", fontsize=8)
    a.grid(alpha=.25)
    a.set_xlim(0.04, 3e4)
    fig.tight_layout(); return b64(fig)


def g_skala_snr(titik):
    """titik: [(no, snr, kelompok_idx)] -> skala kejernihan suara dengan padanan ruangan."""
    fig, a = plt.subplots(figsize=(8.2, 2.9))
    zona = [(10, 13.5, "#f6d5d3", "Lingkungan ramai,\nwarung kopi (60 dB)"), (13.5, 17, "#fbe6d0", "Antara ramai dan\nruangan ber-AC"), (17, 20, "#fdf1c9", "Ruangan tertutup\nber-AC (50 dB)"),
            (20, 30, "#e3f1e8", "Antara ruangan ber-AC\ndan ruangan sunyi"), (30, 35, "#cfe9f5", "Ruangan tertutup\nsunyi (35 dB)")]
    for x0, x1, c, t in zona:
        a.axvspan(x0, x1, color=c, alpha=0.9)
        a.text((x0 + x1) / 2, 3.55, t, ha="center", va="center", fontsize=7.2, color="#17223b")
    warna = ["#2f6fd6", "#2e9a5b", "#e8892b", "#8a5cc2"]
    ur = sorted(titik, key=lambda t: t[1]); tinggi = {}
    for no, snr, g in ur:
        lv = 0
        while any(abs(snr - s2) < 0.9 and l2 == lv for s2, l2 in tinggi.values()):
            lv += 1
        tinggi[no] = (snr, lv)
        y = 2.5 - lv * 0.62
        a.scatter([snr], [y], s=230, color=warna[g], zorder=3, edgecolor="white", linewidth=1)
        a.text(snr, y, str(no), ha="center", va="center", fontsize=7.4, color="white", fontweight="bold", zorder=4)
    a.set_xlim(10, 35); a.set_ylim(0.1, 4.1)
    a.set_yticks([]); a.set_xlabel("Kejernihan suara (SNR, dB): makin ke kanan makin jernih", fontsize=8.5)
    for sp in ("top", "right", "left"):
        a.spines[sp].set_visible(False)
    from matplotlib.lines import Line2D
    a.legend(handles=[Line2D([0], [0], marker="o", color="w", markerfacecolor=c, markersize=8, label=n) for c, n in zip(warna, ("Remaja perempuan", "Remaja laki-laki", "Dewasa perempuan", "Dewasa laki-laki"))],
             fontsize=7, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=4)
    fig.tight_layout(); return b64(fig)


def g_peta_jalur():
    fig, a = plt.subplots(figsize=(8.2, 5.1)); a.set_xlim(0, 10); a.set_ylim(0, 6.5); a.axis("off")
    kotak(a, 1.0, 5.55, 8.0, 0.85, "BAHAN: 20 orang berbeda, transkrip STT yang sama\n5 metode koreksi: Regex, Exact, CSC, Fuzzy, LLM (STT tanpa koreksi = titik acuan)", fc="#eef2fb", ec="#26417a", bold=True, fs=7.4)
    kol = [("JALUR 1", "Fuzzy dan LLM", "Seberapa jauh LLM lebih akurat\ndari Fuzzy, dan apa harganya?", "Diuji: 2 metode\nketepatan, kata dirusak,\nwaktu, jaringan", "INTI", "#2e9a5b", "#e3f1e8"),
           ("JALUR 2", "LLM dengan\nsemua metode", "Apakah LLM lebih baik dari\nsemua metode lain?", "Diuji: 5 metode\nberpasangan, uji statistik", "INTI", "#26417a", "#eef2fb"),
           ("JALUR 3", "Tahan terhadap\nkebisingan (dB)", "Metode mana yang tetap baik\nsaat derau naik?", "Diuji: 5 metode\nper tingkat kejernihan", "PENDUKUNG", "#e8892b", "#fdf1e0"),
           ("JALUR 4", "Kata klinis\npenting", "Metode mana yang paling menjaga\nnegasi, angka, istilah medis?", "Diuji: 5 metode\npada kata penting", "PENDUKUNG", "#8a5cc2", "#f3e8f6")]
    for i, (j, nm, q, uji, chip, ec, fc) in enumerate(kol):
        x = i * 2.5 + 0.0
        panah(a, 5.0, 5.52, x + 1.1, 4.95, c=ec)
        kotak(a, x, 4.0, 2.2, 0.95, f"{j}\n{nm}", fc=fc, ec=ec, bold=True, fs=7.2)
        kotak(a, x, 2.75, 2.2, 1.0, q, fc="white", ec=ec, fs=6.4)
        kotak(a, x, 1.5, 2.2, 1.0, uji, fc="white", ec=ec, fs=6.4)
        kotak(a, x + 0.35, 0.75, 1.5, 0.5, chip, fc=ec, ec=ec, fs=6.8, bold=True, tc="white")
    kotak(a, 0.3, 0.0, 9.4, 0.5, "Usulan: Jalur 2 sebagai pengujian utama, Jalur 1 sebagai sorotan, Jalur 3 atau 4 sebagai analisis tambahan", fc="#fff3cd", ec="#b08900", bold=True, fs=7.2)
    fig.tight_layout(); return b64(fig)


def g_panel_jalur():
    fig, axs = plt.subplots(2, 2, figsize=(8.2, 5.2))
    def dasar(a, judul, warna):
        a.set_xlim(0, 10); a.set_ylim(0, 5); a.axis("off"); a.text(0.0, 4.65, judul, fontsize=8.4, fontweight="bold", color=warna)
        kotak(a, 0.0, 1.8, 1.5, 1.0, "STT\n(sama)", fc="#eef2fb", ec="#26417a", fs=6.8)
    cm = {"Regex": "#d64545", "Exact": "#e8892b", "CSC": "#8a5cc2", "Fuzzy": "#2e9a5b", "LLM": "#2f6fd6"}
    a = axs[0][0]; dasar(a, "Jalur 1: Fuzzy dan LLM", "#2e9a5b")
    kotak(a, 2.5, 3.0, 2.0, 0.8, "Fuzzy", fc="white", ec=cm["Fuzzy"], fs=7, bold=True, tc=cm["Fuzzy"]); kotak(a, 2.5, 1.2, 2.0, 0.8, "LLM", fc="white", ec=cm["LLM"], fs=7, bold=True, tc=cm["LLM"])
    panah(a, 1.52, 2.5, 2.45, 3.3, c="#26417a"); panah(a, 1.52, 2.1, 2.45, 1.6, c="#26417a")
    kotak(a, 5.6, 1.5, 4.4, 1.9, "Dibandingkan:\nketepatan, kata dirusak,\nwaktu, jaringan,\nkualitas catatan", fc="#fff3cd", ec="#b08900", fs=6.8)
    panah(a, 4.55, 3.3, 5.55, 2.8, c="#26417a"); panah(a, 4.55, 1.6, 5.55, 2.1, c="#26417a")
    a = axs[0][1]; dasar(a, "Jalur 2: LLM dengan semua metode", "#26417a")
    for i, nm in enumerate(("Regex", "Exact", "CSC", "Fuzzy", "LLM")):
        kotak(a, 2.2 + i * 1.25, 2.0, 1.15, 0.8, nm, fc="white", ec=cm[nm], fs=5.8, bold=True, tc=cm[nm])
    panah(a, 1.52, 2.4, 2.15, 2.4, c="#26417a")
    kotak(a, 2.2, 0.3, 6.1, 0.9, "LLM lawan tiap metode lain (4 pasangan)\n+ uji statistik", fc="#fff3cd", ec="#b08900", fs=6.8)
    panah(a, 7.4, 2.0, 5.5, 1.25, c="#26417a")
    a = axs[1][0]; dasar(a, "Jalur 3: tahan terhadap kebisingan (dB)", "#e8892b")
    kotak(a, 2.2, 1.9, 1.7, 0.8, "5 metode", fc="white", ec="#26417a", fs=6.8); panah(a, 1.52, 2.3, 2.15, 2.3, c="#26417a")
    for i, (t, c) in enumerate((("Sunyi", "#cfe9f5"), ("Ber-AC", "#fdf1c9"), ("Ramai", "#f6d5d3"))):
        kotak(a, 4.6 + i * 1.8, 2.7, 1.65, 0.8, t, fc=c, ec="#445", fs=6.6); 
    panah(a, 3.95, 2.45, 4.55, 3.0, c="#26417a")
    kotak(a, 4.6, 0.5, 5.3, 1.1, "Metode mana yang tetap baik\ndi tiap tingkat kejernihan?", fc="#fff3cd", ec="#b08900", fs=6.8)
    panah(a, 7.2, 2.65, 7.2, 1.65, c="#26417a")
    a = axs[1][1]; dasar(a, "Jalur 4: kata klinis penting", "#8a5cc2")
    kotak(a, 2.2, 1.9, 1.7, 0.8, "5 metode", fc="white", ec="#26417a", fs=6.8); panah(a, 1.52, 2.3, 2.15, 2.3, c="#26417a")
    for i, t in enumerate(("Negasi", "Angka", "Istilah medis")):
        kotak(a, 4.6 + i * 1.8, 2.7, 1.65, 0.8, t, fc="#f3e8f6", ec="#8a5cc2", fs=6.6)
    panah(a, 3.95, 2.45, 4.55, 3.0, c="#26417a")
    kotak(a, 4.6, 0.5, 5.3, 1.1, "Berapa yang tetap benar,\nberapa yang dirusak?", fc="#fff3cd", ec="#b08900", fs=6.8)
    panah(a, 7.2, 2.65, 7.2, 1.65, c="#26417a")
    fig.tight_layout(); return b64(fig)


def g_hasil_ringkas(pr, stt, rata, lo, hi, pas, kritis_n):
    """Ringkasan hasil dalam gambar: praproses -> STT -> metode koreksi -> LLM lawan tiap metode.
    rata/lo/hi: dict nama -> nilai (termasuk 'Tanpa koreksi'); pas: daftar dict LLM lawan metode lain."""
    fig = plt.figure(figsize=(8.2, 5.9))
    gs = fig.add_gridspec(2, 6, height_ratios=[0.85, 1.6], hspace=0.38, wspace=1.7)
    kartu = [("1. Praproses peredam derau", f"Kejernihan suara\n{pr['snr0']:.1f} menjadi {pr['snr2']:.1f} dB\nWord error {pr['wer0']:.1f}% menjadi {pr['wer2']:.1f}%\n(tidak berubah berarti)", "#fdf1e0", "#b08900"),
             ("2. STT AssemblyAI, 20 orang", f"Word error tanpa koreksi\n{stt:.1f}%\n2 pembicara terdeteksi\npada 20 dari 20 audio", "#eef2fb", "#26417a"),
             ("3. Kata penting", f"{kritis_n} kata penting\n(negasi dan angka)\n0 dirusak oleh\nmetode koreksi apa pun", "#e3f1e8", "#2e9a5b")]
    for i, (h, t, fc, ec) in enumerate(kartu):
        a = fig.add_subplot(gs[0, i * 2:(i + 1) * 2]); a.set_xlim(0, 1); a.set_ylim(0, 1); a.axis("off")
        kotak(a, 0.0, 0.0, 1.0, 1.0, "", fc=fc, ec=ec)
        a.text(0.5, 0.86, h, ha="center", va="center", fontsize=7.2, fontweight="bold", color=ec)
        a.text(0.5, 0.42, t, ha="center", va="center", fontsize=7.4, color="#17223b", linespacing=1.35)
    a = fig.add_subplot(gs[1, 0:3])
    nm = list(rata.keys()); col = {"Tanpa koreksi": "#9aa3b5", "Regex": "#d64545", "Exact": "#e8892b", "CSC": "#8a5cc2", "Fuzzy": "#2e9a5b", "LLM": "#2f6fd6"}
    a.bar(range(len(nm)), [rata[k] for k in nm], color=[col[k] for k in nm], yerr=[[rata[k] - lo[k] for k in nm], [hi[k] - rata[k] for k in nm]], capsize=2.5, ecolor="#444")
    for i, k in enumerate(nm):
        a.text(i, hi[k] + 0.3, f"{rata[k]:.1f}", ha="center", fontsize=7.4, fontweight="bold")
    a.set_xticks(range(len(nm))); a.set_xticklabels(["Tanpa\nkoreksi"] + nm[1:], fontsize=7.6)
    a.set_ylabel("Word error rata-rata (%)", fontsize=8); a.grid(axis="y", alpha=.25)
    a.set_title("4. Lima metode koreksi pada 20 orang", fontsize=8.6, fontweight="bold", color="#26417a", loc="left")
    b = fig.add_subplot(gs[1, 3:6])
    namap = {"regex": "Regex", "exact": "Exact", "csc": "CSC", "fuzzy": "Fuzzy"}
    for i, x in enumerate(pas):
        y = len(pas) - 1 - i
        b.plot([x["s_lo"], x["s_hi"]], [y, y], color="#2f6fd6", lw=3, solid_capstyle="round"); b.plot([x["selisih"]], [y], "o", color="#17223b", ms=5)
    b.axvline(0, color="#444", lw=1)
    b.set_yticks(range(len(pas))); b.set_yticklabels([f"LLM lawan {namap[x['m']]}" for x in reversed(pas)], fontsize=7.2)
    b.set_xlabel("Selisih word error LLM dikurangi metode lain (poin)\nkiri dari nol = LLM lebih baik", fontsize=7.6)
    b.set_xlim(-3.9, 1.0); b.set_ylim(-0.5, len(pas) - 0.5); b.grid(axis="x", alpha=.25)
    b.set_title("5. LLM berhadapan dengan tiap metode", fontsize=8.6, fontweight="bold", color="#26417a", loc="left")
    return b64(fig)


def _bungkus(t, lebar):
    import textwrap
    return textwrap.fill(t, lebar)


def g_kartu_jalur(kolom, tinggi=None):
    """kolom: [dict(judul, warna, fc, baris=[(label, teks)])] -> kartu jalur berdampingan; tinggi gambar mengikuti isi."""
    n = len(kolom)
    lebar = 10 / n - 0.25
    lb = 54 if n == 2 else 30
    LH, LAB, PAD = 0.27, 0.45, 0.2
    tot = []
    for k in kolom:
        h = 0.9 + 0.12
        for lab, t in k["baris"]:
            h += LAB + LH * len(_bungkus(t, lb).split("\n")) + PAD + 0.1
        tot.append(h)
    H = max(tot) + 0.1
    fig, a = plt.subplots(figsize=(8.2, H * 0.52))
    a.set_xlim(0, 10); a.set_ylim(0, H); a.axis("off")
    for ci, k in enumerate(kolom):
        x0 = ci * (10 / n) + 0.1
        y = H - 0.05
        kotak(a, x0, y - 0.9, lebar, 0.9, k["judul"], fc=k["fc"], ec=k["warna"], bold=True, fs=8.4)
        y -= 1.02
        for lab, t in k["baris"]:
            w = _bungkus(t, lb)
            h = LAB + LH * len(w.split("\n")) + PAD
            a.add_patch(FancyBboxPatch((x0, y - h), lebar, h, boxstyle="round,pad=0.01,rounding_size=0.08", fc="white", ec=k["warna"], lw=1))
            a.text(x0 + 0.12, y - 0.07, lab, ha="left", va="top", fontsize=7.2, fontweight="bold", color=k["warna"])
            a.text(x0 + 0.12, y - LAB, w, ha="left", va="top", fontsize=7.0, color="#17223b", linespacing=1.25)
            y -= h + 0.1
    fig.tight_layout(pad=0.2)
    return b64(fig)


def _k(x):
    return f"{x:.1f}".replace(".", ",")


def g_audio_praproses(snr0, snr2, wer0, wer2, bar_nama, bar_rata, bar_lo, bar_hi, wer_asli, wer_pra, membaik, memburuk):
    """Audio asli -> STT -> lima metode; audio setelah praproses -> STT. Untuk 20 orang."""
    fig = plt.figure(figsize=(8.2, 6.3))
    gs = fig.add_gridspec(2, 2, height_ratios=[0.85, 1.35], hspace=0.22, wspace=0.28)
    t = fig.add_subplot(gs[0, :])
    t.set_xlim(0, 10); t.set_ylim(0, 4.4); t.axis("off")
    # jalur A
    t.text(0.0, 4.2, "A. Audio asli (apa adanya)", fontsize=8.6, fontweight="bold", color="#26417a", va="center")
    kotak(t, 0.0, 2.75, 2.7, 1.1, "20 orang\nSNR rata-rata %s dB" % _k(snr0), fc="#eef2fb", ec="#26417a", fs=7.4)
    panah(t, 2.75, 3.3, 3.3, 3.3)
    kotak(t, 3.35, 2.75, 2.7, 1.1, "STT AssemblyAI\nword error %s%%" % _k(wer0), fc="#eef2fb", ec="#26417a", fs=7.4)
    panah(t, 6.1, 3.3, 6.65, 3.3)
    kotak(t, 6.7, 2.75, 3.3, 1.1, "5 metode koreksi\nLLM paling baik: %s%%" % _k(bar_rata[-1]), fc="#e3f1e8", ec="#2e9a5b", fs=7.4, bold=True)
    # jalur B
    t.text(0.0, 2.35, "B. Setelah praproses peredam derau", fontsize=8.6, fontweight="bold", color="#b08900", va="center")
    kotak(t, 0.0, 0.9, 2.7, 1.1, "20 orang\nSNR rata-rata %s dB (+%s)" % (_k(snr2), _k(snr2 - snr0)), fc="#fdf1e0", ec="#b08900", fs=7.4)
    panah(t, 2.75, 1.45, 3.3, 1.45, c="#b08900")
    kotak(t, 3.35, 0.9, 2.7, 1.1, "STT AssemblyAI\nword error %s%%" % _k(wer2), fc="#fdf1e0", ec="#b08900", fs=7.4)
    panah(t, 6.1, 1.45, 6.65, 1.45, c="#b08900")
    kotak(t, 6.7, 0.9, 3.3, 1.1, "Tidak berubah berarti\n%d peserta membaik, %d memburuk" % (membaik, memburuk), fc="#fff3cd", ec="#b08900", fs=7.4)
    t.text(5.0, 0.3, "Metode koreksi hanya diuji pada audio asli, karena praproses tidak mengubah word error STT.", ha="center", fontsize=7.2, color="#5b6477")
    # bawah kiri: batang
    a = fig.add_subplot(gs[1, 0])
    col = {"Tanpa koreksi": "#9aa3b5", "Regex": "#d64545", "Exact": "#e8892b", "CSC": "#8a5cc2", "Fuzzy": "#2e9a5b", "LLM": "#2f6fd6"}
    a.bar(range(len(bar_nama)), bar_rata, color=[col[k] for k in bar_nama], yerr=[[r - l for r, l in zip(bar_rata, bar_lo)], [h - r for h, r in zip(bar_hi, bar_rata)]], capsize=2.5, ecolor="#444")
    for i, (r, h) in enumerate(zip(bar_rata, bar_hi)):
        a.text(i, h + 0.3, _k(r), ha="center", fontsize=7.4, fontweight="bold")
    a.set_xticks(range(len(bar_nama))); a.set_xticklabels(["Tanpa\nkoreksi"] + bar_nama[1:], fontsize=7.4)
    a.set_ylabel("Word error rata-rata (%)", fontsize=8); a.grid(axis="y", alpha=.25); a.set_ylim(0, 15.6)
    a.set_title("Audio asli: lima metode koreksi", fontsize=8.6, fontweight="bold", color="#26417a", loc="left")
    # bawah kanan: slope plot
    b = fig.add_subplot(gs[1, 1])
    for x0, x1 in zip(wer_asli, wer_pra):
        c = "#2e9a5b" if x1 < x0 - 0.05 else ("#d64545" if x1 > x0 + 0.05 else "#b0b6c4")
        b.plot([0, 1], [x0, x1], color=c, lw=1.1, alpha=0.8, marker="o", ms=2.5)
    b.plot([0, 1], [sum(wer_asli) / len(wer_asli), sum(wer_pra) / len(wer_pra)], color="#17223b", lw=3, marker="o", ms=6, label="rata-rata")
    b.set_xticks([0, 1]); b.set_xticklabels(["Audio asli", "Setelah praproses"], fontsize=8)
    b.set_xlim(-0.2, 1.2); b.set_ylabel("Word error STT (%)", fontsize=8); b.grid(axis="y", alpha=.25)
    b.set_title("Tiap peserta (20 garis)", fontsize=8.6, fontweight="bold", color="#26417a", loc="left")
    b.text(1.18, b.get_ylim()[1] * 0.97, "hijau = turun\nmerah = naik\nabu-abu = sama", fontsize=6.8, ha="right", va="top", color="#445")
    return b64(fig)
