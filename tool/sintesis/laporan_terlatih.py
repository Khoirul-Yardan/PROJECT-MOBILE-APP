"""Laporan PDF: uji metode koreksi transkrip yang SUDAH DILATIH (validasi silang per skenario).

    python -I tool/sintesis/latih_metode.py        # latih + uji (LLM butuh kunci)
    python -I tool/sintesis/analisis_latih.py      # skor -> analisis_latih.json
    python -I tool/sintesis/laporan_terlatih.py    # PDF

Semua angka dan contoh dibaca dari data. Keluaran: Dokumentasi/Uji-Metode-Koreksi-Transkrip.pdf
"""
import base64, collections, contextlib, html, io, json, os, pathlib, sys

os.environ["SUARA_DIR"] = "suara-sintetis-v3"
import jiwer
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "tool"))
with contextlib.redirect_stdout(io.StringIO()):
    import analisis_v2 as AN  # noqa: E402
    import analisis_latih as AL  # noqa: E402
import laporan_hasil_uji as L  # noqa: E402
from laporan_inti import CSS  # noqa: E402
from skor import norm  # noqa: E402

DATA = AN.DATA
S = AN.A
A = AL.A
LAT = AL.L
D = AL.D
META = json.loads((DATA / "meta.json").read_text(encoding="utf-8"))
E = html.escape
NAMA = {"regex": "Regex", "exact": "Exact", "csc": "CSC", "fuzzy": "Fuzzy", "llm": "LLM"}
KEY = {"regex": "regex_l", "exact": "exact_l", "csc": "csc_l", "fuzzy": "fuzzy_l", "llm": "llm_l"}
WARNA = {"regex": "#d64545", "exact": "#e8892b", "csc": "#8a5cc2", "fuzzy": "#2e9a5b", "llm": "#2f6fd6", "t0": "#9aa3b5"}
MET = ["regex", "exact", "csc", "fuzzy", "llm"]
LAB = {"D35": "Ruang tenang (35 dB)", "D50": "Cukup bising (50 dB)", "D60": "Bising (60 dB)", "D65": "Sangat bising (65 dB)",
       "J35": "Ruang tenang (35 dB)", "J50": "Cukup bising (50 dB)", "J60": "Bising (60 dB)"}
GRUP = [("Pasien berbicara normal", ["D35", "D50", "D60", "D65"]), ("Pasien berbicara pelan / jauh dari mikrofon", ["J35", "J50", "J60"])]


def f1(x): return f"{x:.1f}".replace(".", ",")


def f2(x): return f"{x:.2f}".replace(".", ",")


def b64(fig):
    b = io.BytesIO(); fig.savefig(b, format="png", dpi=170, bbox_inches="tight"); plt.close(fig)
    return base64.b64encode(b.getvalue()).decode()


N0 = A["N0"]; N2 = A["N2"]
W0 = N0["t0"]["wer"]
WL = {m: N0["metode"][m]["latih"]["wer"] for m in MET}
WB = {m: N0["metode"][m]["belum"]["wer"] for m in MET}


def g_kondisi():
    fig, a = plt.subplots(figsize=(8.2, 3.3))
    w = 0.16
    cols = [("t0", "Tanpa koreksi")] + [(m, NAMA[m]) for m in ("regex", "csc", "fuzzy", "llm")]
    for i, (m, lab) in enumerate(cols):
        ys = [N0["kondisi_t0"][k]["wer"] if m == "t0" else N0["metode"][m]["kondisi"][k]["latih"]["wer"] for k in LAB]
        a.bar([x + (i - 2) * w for x in range(7)], ys, w, color=WARNA[m], label=lab)
    a.set_xticks(range(7)); a.set_xticklabels(["Normal\n35 dB", "Normal\n50 dB", "Normal\n60 dB", "Normal\n65 dB", "Pelan/jauh\n35 dB", "Pelan/jauh\n50 dB", "Pelan/jauh\n60 dB"], fontsize=7.5)
    a.set_ylabel("WER (%) rata-rata", fontsize=8.5); a.grid(axis="y", alpha=.25); a.legend(fontsize=7.5, frameon=False, ncol=5)
    a.tick_params(axis="y", labelsize=8); fig.tight_layout(); return b64(fig)


# ------------------------------------------------------------------ contoh dialog berwarna (hasil metode terlatih)
def tampil(ref, hyp):
    o = jiwer.process_words(" ".join(ref), " ".join(hyp) if hyp else "x")
    w, ok = [""] * len(ref), [False] * len(ref)
    for c in o.alignments[0]:
        n = c.ref_end_idx - c.ref_start_idx
        if c.type == "equal":
            for k in range(n): w[c.ref_start_idx + k] = ref[c.ref_start_idx + k]; ok[c.ref_start_idx + k] = True
        elif c.type == "substitute":
            if n == c.hyp_end_idx - c.hyp_start_idx:
                for k in range(n): w[c.ref_start_idx + k] = hyp[c.hyp_start_idx + k]
            else:
                w[c.ref_start_idx] = " ".join(hyp[c.hyp_start_idx:c.hyp_end_idx])
                for k in range(1, n): w[c.ref_start_idx + k] = "·"
        elif c.type == "delete":
            for k in range(n): w[c.ref_start_idx + k] = "∅"
    return w, ok


def pilih_contoh():
    best = None
    for key, e in LAT["entri"].items():
        if e["n"] != "N0" or e["kondisi"] not in ("D50", "D60", "J35", "J50") or "llm_l" not in e or e["llm_l"].get("status") != "success":
            continue
        ref = AL.REF[e["peserta"]]
        hyps = {"t0": norm(e["t0"]), **{m: norm(e["metode"][KEY[m]]["teks"]) for m in ("regex", "exact", "csc", "fuzzy")}, "llm": norm(e["llm_l"]["teks"])}
        V = {m: tampil(ref, h) for m, h in hyps.items()}
        for st_ in range(0, max(1, len(ref) - 70), 10):
            idx = range(st_, min(st_ + 70, len(ref)))
            fixed = {m: sum(1 for i in idx if not V["t0"][1][i] and V[m][1][i]) for m in MET}
            broke = {m: sum(1 for i in idx if V["t0"][1][i] and not V[m][1][i]) for m in MET}
            wrong0 = sum(1 for i in idx if not V["t0"][1][i])
            n_m = sum(1 for m in MET if fixed[m] > 0)
            sc = sum(fixed.values()) + 3 * n_m + (2 if sum(broke.values()) else 0) - 0.6 * max(0, wrong0 - 14)
            if n_m >= 2 and (best is None or sc > best[0]):
                best = (sc, key, e, ref, V, list(idx))
    return best


def kotak_kata(i, V):
    w0, ok0 = V["t0"][0][i], V["t0"][1][i]
    kata = E(w0) if w0 not in ("∅", "·") else "<i>(hilang)</i>"
    if not ok0:
        perbaik = [m for m in MET if V[m][1][i]]
        if perbaik:
            n = len(perbaik)
            stops = ",".join(f"{WARNA[m]} {k * 100 // n}% {(k + 1) * 100 // n}%" for k, m in enumerate(perbaik))
            return f"<span class='w' style='background:linear-gradient(to right,{stops});color:#fff;font-weight:700'>{kata}</span>"
        return f"<span class='w' style='background:#c9ced9;color:#333;text-decoration:line-through'>{kata}</span>"
    rusak = [m for m in MET if not V[m][1][i]]
    if rusak:
        return f"<span class='w' style='text-decoration:underline wavy {WARNA[rusak[0]]};text-decoration-thickness:2px'>{kata}</span>"
    return f"<span class='w'>{kata}</span>"


def isi_contoh():
    pc = pilih_contoh()
    if not pc:
        return "<p>(contoh tidak tersedia)</p>"
    _, key, e, ref, V, idx = pc
    d = D[e["peserta"]]
    kel = f"{d['peserta']['kel'].lower()} {'perempuan' if d['peserta']['jk'] == 'F' else 'laki-laki'}"
    grup = "pasien berbicara pelan/jauh" if e["kondisi"].startswith("J") else "pasien berbicara normal"
    legend = "".join(f"<span class='lg' style='background:{WARNA[m]}'>{NAMA[m]}</span>" for m in MET)
    teks = " ".join(kotak_kata(i, V) for i in idx)
    baris = []
    for i in idx:
        w0 = V["t0"][0][i]
        diubah = [m for m in MET if V[m][0][i] != w0]
        if V["t0"][1][i] and not diubah:
            continue
        cells = []
        for m in MET:
            wm = V[m][0][i]
            if wm == w0: cells.append("<td class='mut'>tetap</td>")
            elif V[m][1][i]: cells.append(f"<td style='background:{WARNA[m]};color:#fff;font-weight:700'>✓ {E(wm)}</td>")
            else: cells.append(f"<td><span class='no'>✗</span> {E(wm) if wm not in ('∅', '·') else '(hilang)'}</td>")
        asli = E(w0) if w0 not in ("∅", "·") else "(hilang)"
        baris.append(f"<tr><td><span class='{'ok' if V['t0'][1][i] else 'no'}'>{asli}</span></td><td class='ok'>{E(ref[i])}</td>{''.join(cells)}</tr>")
    n0 = sum(1 for i in idx if not V["t0"][1][i])
    ring = "".join(f"<td>{sum(1 for i in idx if not V['t0'][1][i] and V[m][1][i])} / {sum(1 for i in idx if V['t0'][1][i] and not V[m][1][i])}</td>" for m in MET)
    return f"""
<p>Satu potongan dialog topik <b>{E(d['topik'].lower())}</b> ({kel}, {LAB[e['kondisi']].lower()}, {grup}); {len(idx)} kata dari audio asli, dikoreksi oleh kelima metode <b>yang sudah dilatih</b> (pada skenario ini, metode tidak pernah dilatih dengan naskahnya). Potongan dipilih yang perbaikannya paling beragam, sehingga lebih kaya perubahan daripada rata-rata. Teks dinormalkan (huruf kecil, tanpa tanda baca, angka ditulis dengan kata). Dari {len(idx)} kata, <b>{n0} salah</b> pada transkrip tanpa koreksi.</p>
<div class="legend"><b>Cara membaca:</b> kata salah pada transkrip diberi warna metode yang berhasil memperbaikinya (bila lebih dari satu metode, warnanya terbagi): {legend}
<span class='lg' style='background:#c9ced9;color:#333;text-decoration:line-through'>abu-abu</span> = tidak ada metode yang berhasil; <span style='text-decoration:underline wavy #888'>garis bergelombang</span> = kata yang tadinya benar tetapi dirusak oleh suatu metode (warna garis = metode perusaknya).</div>
<div class="teks">{teks}</div>
<h3>Rincian kata yang berubah atau salah</h3>
<table class="kata"><thead><tr><th>Di transkrip</th><th>Seharusnya</th>{''.join(f'<th style="background:{WARNA[m]}">{NAMA[m]}</th>' for m in MET)}</tr></thead>
<tbody>{''.join(baris)}<tr class="tot"><td colspan="2"><b>Jumlah dalam potongan ini: diperbaiki / dirusak</b></td>{ring}</tr></tbody></table>
<p class="mut">✓ = hasil metode sama dengan yang seharusnya; ✗ = berubah tetapi tetap salah atau menjadi salah; "tetap" = kata tidak diubah metode.</p>"""


# ------------------------------------------------------------------ tabel
def tr_peserta():
    c = collections.Counter((x["peserta"]["kel"], x["peserta"]["jk"]) for x in D.values())
    nm = {("Remaja", "M"): "Remaja laki-laki", ("Remaja", "F"): "Remaja perempuan", ("Dewasa", "M"): "Dewasa laki-laki", ("Dewasa", "F"): "Dewasa perempuan"}
    return "".join(f"<tr><td class='k'>{v}</td><td>{c[k]} orang</td></tr>" for k, v in nm.items())


def tr_db():
    m = {x["kondisi"]: x for x in META}
    out = []
    for g, ks in GRUP:
        out.append(f"<tr><td class='g' colspan='4'>{g}</td></tr>")
        for k in ks:
            x = m[k]; sel = x["tutur_pasien_spl"] - x["derau_spl"]
            out.append(f"<tr><td class='k'>{LAB[k]}</td><td>{x['derau_spl']:.0f} dB</td><td>±{x['tutur_pasien_spl']:.0f} dB</td><td>{sel:+.0f} dB</td></tr>")
    return "".join(out)


def tr_stt():
    out = []
    for g, ks in GRUP:
        out.append(f"<tr><td class='g' colspan='3'>{g}</td></tr>")
        for k in ks:
            a0, a2 = S["kondisi"][k + "|N0"], S["kondisi"][k + "|N2"]
            out.append(f"<tr><td class='k'>{LAB[k]}</td><td>{f1(a0['mean'])}</td><td>{f1(a2['mean'])}</td></tr>")
    return "".join(out)


def terbaik(n):
    """Metode dengan WER sesudah dilatih terendah pada jenis audio n."""
    return min(A[n]["metode"], key=lambda m: A[n]["metode"][m]["latih"]["wer"])


def tr_hasil(n):
    N = A[n]; best = terbaik(n)
    out = [f"<tr><td class='k'>Tanpa koreksi</td><td>—</td><td>{f1(N['t0']['wer'])}</td><td>—</td><td>—</td><td>—</td><td>—</td><td>—</td></tr>"]
    for m in MET:
        v = N["metode"].get(m)
        if not v:
            continue
        l, b = v["latih"], v["belum"]
        d_ = l["wer"] - v["t0_sama"]["wer"]; bg_, _k = sel_warna(d_)
        sel = f"<span style='background:{bg_};padding:1pt 4pt;border-radius:2pt;font-weight:700'>{d_:+.1f}</span>".replace(".", ",")
        ms = "&lt; 0,1 dtk" if l["ms"] < 100 else (f"{l['ms']:.0f} md" if l["ms"] < 1000 else f1(l["ms"] / 1000) + " dtk")
        isb = m == best
        badge = " <span class='best'>TERBAIK</span>" if isb else ""
        sty = " class='bestrow'" if isb else ""
        out.append(f"<tr{sty}><td class='k'>{NAMA[m]}{badge}</td><td>{f1(b['wer'])}</td><td><b>{f1(l['wer'])}</b></td><td>{sel}</td><td>{l['fixed']}</td><td>{l['broken']}</td><td>{l['kritis_rusak']}</td><td>{ms}</td></tr>".replace("+-", "-"))
    return "".join(out)


def tr_pasang():
    out = []
    for m in MET:
        p = N0["metode"][m]["pasang"]
        out.append(f"<tr><td class='k'>{NAMA[m]}</td><td>{p.get('membaik', 0)}</td><td>{p.get('sama', 0)}</td><td>{p.get('memburuk', 0)}</td></tr>")
    return "".join(out)


def tr_kondisi():
    out = []
    for g, ks in GRUP:
        out.append(f"<tr><td class='g' colspan='6'>{g}</td></tr>")
        for k in ks:
            vals = {m: N0["metode"][m]["kondisi"][k]["latih"]["wer"] for m in MET}; bm = min(vals, key=vals.get)
            out.append(f"<tr><td class='k'>{LAB[k]}</td><td>{f1(N0['kondisi_t0'][k]['wer'])}</td>" + "".join(f"<td{' style=background:#fff4cc;font-weight:700' if m == bm else ''}>{f1(vals[m])}</td>" for m in MET) + "</tr>")
    return "".join(out)


def st_mean(xs): return sum(xs) / len(xs)


def bad(x): return f"<span class='bad'>{E(x)}</span>"


def good(x): return f"<span class='good'>{E(x)}</span>"


def chip(a, b):
    """Sorotan: merah = bentuk di transkrip, hijau = penggantinya (tanpa tanda panah)."""
    return f"{bad(a)} {good(b)}"


def chip_aturan(a, b):
    aw, ak = a.startswith("<"), a.endswith(">")
    a, b = a.strip("<>"), b.strip("<>")
    tag = " <small>(awal kata)</small>" if aw else " <small>(akhir kata)</small>" if ak else ""
    return chip(a, b) + tag


def contoh_model():
    M_ = A["model"]
    uniq = lambda xs, n: list(dict.fromkeys(xs))[:n]
    exa = uniq([(w, r) for t in M_.values() for w, r in t["exact_contoh"]], 4)
    reg = uniq([(a, b) for t in M_.values() for a, b, _ in t["regex_contoh"]], 4)
    k_ex = st_mean([t["exact_kamus"] for t in M_.values()]); k_rg = st_mean([t["regex_aturan"] for t in M_.values()])
    k_fz = st_mean([t["fuzzy"]["kata_tambahan"] for t in M_.values()])
    th = sorted({t["fuzzy"]["threshold"] for t in M_.values()})
    cs = sorted({(t["csc"]["lam"], t["csc"]["min_len"]) for t in M_.values()})
    nl = st_mean([t.get("llm_contoh", 0) for t in M_.values()])
    return f"""<table><thead><tr><th>Metode</th><th>Hasil pembelajaran (rata-rata per lipatan)</th><th>Contoh</th></tr></thead><tbody>
<tr><td class='k'>Regex</td><td>{k_rg:.0f} aturan penggantian potongan huruf</td><td>{'; '.join(chip_aturan(a, b) for a, b in reg)}</td></tr>
<tr><td class='k'>Exact</td><td>{k_ex:.0f} pasangan kata salah dan benar</td><td>{'; '.join(chip(w, r) for w, r in exa)}</td></tr>
<tr><td class='k'>CSC</td><td>Model kata dan dua parameter</td><td>Hanya kata berpanjang {', '.join(str(b) for _, b in cs)} huruf atau lebih yang boleh diganti (sikap hati-hati).</td></tr>
<tr><td class='k'>Fuzzy</td><td>±{k_fz:.0f} istilah tambahan dan ambang kemiripan</td><td>Ambang kemiripan terpilih: {' dan '.join(f2(t) for t in th)}.</td></tr>
<tr><td class='k'>LLM</td><td>{nl:.0f} contoh pola salah dengar pada instruksi</td><td>Bobot model tidak diubah.</td></tr>
</tbody></table>
<p class="mut">Sorotan: {bad('merah')} = bentuk pada transkrip, {good('hijau')} = penggantinya.</p>"""


def sel_warna(sel):
    """Sel berwarna: merah = lebih buruk dari tanpa koreksi, hijau = lebih baik, abu = sama (selisih < 0,15 poin)."""
    if sel > 0.15: bg, ket = "#f6d5d3", "lebih buruk"
    elif sel < -0.15: bg, ket = "#d3ecdc", "lebih baik"
    else: bg, ket = "#e6e9f0", "sama"
    return bg, ket


def tr_percobaan1():
    p1 = A["percobaan1"]
    alasan = {"regex": "Aturan satu skenario mengubah kata benar pada skenario lain.",
              "exact": "Pasangan khas satu skenario dipakai pada skenario lain.",
              "csc": "Rentang parameter sempit, belum dapat memilih sikap yang sangat hati-hati.",
              "fuzzy": "Daftar istilah terlalu luas, kata biasa ikut tertarik ke istilah medis."}
    w0 = {"N0": A["N0"]["t0"]["wer"], "N2": A["N2"]["t0"]["wer"]}
    abu = "background:#e6e9f0"
    out = [f"<tr><td class='k'>Tanpa koreksi (acuan)</td><td style='{abu}'>{f2(w0['N0'])}</td><td style='{abu}'>{f2(w0['N0'])}</td><td style='{abu}'>{f2(w0['N2'])}</td><td style='{abu}'>{f2(w0['N2'])}</td><td class='mut'>Titik acuan penilaian warna.</td></tr>"]
    for m in ("regex", "exact", "csc", "fuzzy"):
        cells = []
        for n in ("N0", "N2"):
            for v in (p1[n][m], A[n]["metode"][m]["latih"]["wer"]):
                bg, ket = sel_warna(v - w0[n])
                cells.append(f"<td style='background:{bg}'><b>{f2(v)}</b><br><small>{v - w0[n]:+.2f}: {ket}</small></td>".replace(".", ",").replace("+-", "-"))
        out.append(f"<tr><td class='k'>{NAMA[m]}</td>{''.join(cells)}<td>{alasan[m]}</td></tr>")
    return "".join(out)


IMG = g_kondisi()
CONTOH = isi_contoh()
lm = N0["metode"]["llm"]
rel = (W0 - WL["llm"]) / W0 * 100
semua_aturan = [WL[m] for m in ("regex", "exact", "csc", "fuzzy")]
HDR = "<thead><tr><th>Metode</th><th>WER sebelum dilatih (%)</th><th>WER sesudah dilatih (%)</th><th>Selisih terhadap tanpa koreksi (poin)</th><th>Kata jadi benar</th><th>Kata jadi salah</th><th>Kata penting rusak</th><th>Waktu per transkrip</th></tr></thead>"

BODY = f"""
<h1>Uji Metode Koreksi Transkrip Percakapan Perawat-Pasien</h1>
<div class="sub">NAWALA · Proyek Akhir D3 PENS · Hasil pengujian metode yang telah dilatih</div>

<h2>Kesimpulan</h2>
<div class="cards">
 <div class="card"><b>{f1(W0)}%</b><span>kesalahan kata (WER) transkrip tanpa koreksi</span></div>
 <div class="card"><b>{f1(WL['llm'])}%</b><span>setelah dikoreksi LLM (turun {f1(rel)}% secara relatif)</span></div>
 <div class="card"><b>{f1(min(semua_aturan))}–{f1(max(semua_aturan))}%</b><span>empat metode lain setelah dilatih (hampir sama dengan tanpa koreksi)</span></div>
</div>
<ul>
<li><b>LLM adalah metode yang paling sesuai.</b> Kesalahan turun dari {f1(W0)}% menjadi {f1(WL['llm'])}%, dan {lm['pasang'].get('membaik', 0)} dari 140 percakapan membaik. Pelatihan hanya menambah perbaikan kecil ({f1(WB['llm'])}% menjadi {f1(WL['llm'])}%), masih dalam rentang perbedaan antar-ulangan LLM sehingga belum dapat dinyatakan pasti.</li>
<li><b>Regex, Exact, CSC, dan Fuzzy tidak membaik setelah dilatih.</b> Aturan yang dipelajari terlalu khas pada skenario latih sehingga kurang berlaku pada skenario baru.</li>
<li><b>Fuzzy</b> menjadi cadangan yang cepat (kurang dari 0,1 detik) bila LLM tidak tersedia. <b>CSC</b> tidak lagi memperburuk setelah dilatih, tetapi hampir tidak mengubah apa pun.</li>
<li><b>Catatan keamanan:</b> LLM memerlukan sekitar {f1(lm['latih']['ms'] / 1000)} detik per transkrip dan mengubah {lm['latih']['broken']} kata yang semula benar ({lm['latih']['kritis_rusak']} di antaranya kata penting: angka dan kata penyangkal). Pada audio berpraproses, LLM mengubah {A['N2']['metode']['llm']['latih']['broken']} kata yang semula benar ({A['N2']['metode']['llm']['latih']['kritis_rusak']} kata penting). Hasil LLM harus selalu ditampilkan berdampingan dengan transkrip asli dan disunting perawat.</li>
</ul>

<h2>1. Data dan cara uji</h2>
<p>Data berupa <b>20 dialog simulasi perawat-pasien</b> dengan naskah rekaan (tanpa data pasien nyata) yang dibawakan 20 peserta simulasi: 5 remaja laki-laki, 5 remaja perempuan, 5 dewasa laki-laki, dan 5 dewasa perempuan. Tiap dialog diuji pada 7 kondisi lingkungan, sehingga terdapat 140 percakapan uji, masing-masing pada audio asli dan audio berpraproses peredam derau.</p>
<p>Suara diubah menjadi teks (STT), dikoreksi oleh tiap metode, lalu dinilai terhadap naskah yang diucapkan. Ukuran utama adalah <b>WER</b>, yaitu persentase kata yang salah (makin kecil makin baik). <b>Kata penting</b> adalah angka dan kata penyangkal (tidak, belum, bukan, tanpa, kurang) karena mengubah makna klinis.</p>

<h2>2. Metode dan pelatihannya</h2>
<h3>Pengertian CSC</h3>
<p><b>CSC (Contextual Spelling Correction)</b> berarti koreksi ejaan kontekstual. Menurut KBBI, <i>konteks</i> adalah bagian suatu uraian atau kalimat yang dapat mendukung atau menambah kejelasan makna, sehingga <i>kontekstual</i> berarti berkaitan dengan konteks. Pada CSC, kata yang diduga salah diganti dengan memperhatikan kata sebelum dan sesudahnya, bukan hanya kemiripan huruf.</p>
<h3>Lima metode, rujukan, dan cara pelatihan</h3>
<table><thead><tr><th>Metode</th><th>Cara kerja</th><th>Cara pelatihan</th><th>Rujukan</th></tr></thead><tbody>
<tr><td class='k'>Regex</td><td>Mengganti potongan huruf dengan aturan pola, misalnya {chip('nafas', 'napas')}.</td><td>Aturan dipelajari dari pasangan transkrip dan naskah; dipakai bila memperbaiki minimal 2 kata latih, didukung minimal 2 skenario, dan tidak mengubah kata benar.</td><td>Brill (1995) [1]</td></tr>
<tr><td class='k'>Exact</td><td>Kamus kata salah dan benar yang dicocokkan persis.</td><td>Pasangan muncul minimal 2 kali di minimal 2 skenario, dan minimal 80% kemunculan kata tersebut memang salah.</td><td>Navarro (2001) [2]</td></tr>
<tr><td class='k'>CSC</td><td>Memilih pengganti dari kemiripan ejaan dan kata di sekitarnya (versi sederhana, bukan jaringan saraf).</td><td>Model kata dilatih dari kalimat skenario latih dan bank kalimat; dua parameter dipilih pada dua skenario latih yang disisihkan.</td><td>Kernighan dkk. (1990) [3]; Wang dkk. (2021) [4]</td></tr>
<tr><td class='k'>Fuzzy</td><td>Mencocokkan kata dengan daftar istilah klinis berdasarkan kemiripan dan aturan posisi kalimat (kode sama dengan aplikasi).</td><td>Daftar istilah ditambah kata yang terbukti sering salah dengar di minimal 2 skenario latih; ambang kemiripan dipilih pada data latih.</td><td>Navarro (2001) [2]</td></tr>
<tr><td class='k'>LLM</td><td>Model bahasa besar (Gemini 3.1 Flash-Lite) memperbaiki salah dengar menurut konteks kalimat; tidak boleh menambah informasi atau membuat diagnosis.</td><td>Contoh pola salah dengar dari data latih ditambahkan pada instruksi (few-shot). Bobot model tidak diubah.</td><td>Brown dkk. (2020) [5]; Naderi dkk. (2024) [6]; Li dkk. (2024) [7]</td></tr>
</tbody></table>
<h3>Alasan pengujian dibuat setara</h3>
<p>Penelitian ini menjawab satu pertanyaan: <b>cara koreksi mana yang paling layak</b> untuk memperbaiki hasil STT percakapan perawat-pasien berbahasa Indonesia. Pada rujukan yang dipakai, tiap kelompok metode umumnya diteliti sendiri-sendiri: koreksi STT dengan LLM [6][7], koreksi ejaan kontekstual [4], dan pencocokan string [2]. Penelitian ini menguji kelimanya dengan syarat yang sama:</p>
<ul>
<li><b>Masukan sama:</b> semua metode menerima transkrip yang persis sama.</li>
<li><b>Penilaian sama:</b> naskah acuan, normalisasi teks, dan rumus WER yang sama.</li>
<li><b>Data uji belum pernah dilihat:</b> validasi silang per skenario [8]. Sepuluh skenario dibagi 5 lipatan; tiap lipatan melatih metode dengan 8 skenario dan mengujinya pada 2 skenario sisanya, sehingga tiap percakapan menjadi data uji tepat satu kali.</li>
</ul>
<p>Dengan demikian perbedaan WER hanya berasal dari cara mengoreksi, dan pemilihan metode untuk aplikasi didasarkan pada data.</p>
<h3>Hasil pembelajaran tiap metode</h3>
{contoh_model()}
<h3>Percobaan pertama dan rancangan akhir (WER %, audio asli dan berpraproses)</h3>
<p>Percobaan pelatihan pertama belum memiliki batas generalisasi (aturan boleh berasal dari satu skenario dan boleh mengubah kata benar). Batas tersebut ditambahkan <b>setelah</b> hasil pertama terlihat buruk, kemudian pelatihan diulang dari awal tanpa penyetelan lagi. Warna menunjukkan posisi terhadap WER tanpa koreksi: <span class='bad'>merah</span> = lebih buruk, <span class='good'>hijau</span> = lebih baik, <span style='background:#e6e9f0;padding:0 4pt'>abu-abu</span> = sama (selisih kurang dari 0,15 poin).</p>
<table><thead><tr><th rowspan="2">Metode</th><th colspan="2">Audio asli</th><th colspan="2">Audio berpraproses</th><th rowspan="2">Penyebab hasil buruk pada percobaan pertama</th></tr><tr><th>Percobaan pertama</th><th>Rancangan akhir</th><th>Percobaan pertama</th><th>Rancangan akhir</th></tr></thead><tbody>{tr_percobaan1()}</tbody></table>
<p>Seluruh metode memburuk pada percobaan pertama, baik pada audio asli maupun berpraproses. Batas generalisasi mengurangi kerusakan, tetapi pada rancangan akhir hanya Fuzzy yang sedikit lebih baik daripada tanpa koreksi. Data latih sebanyak ini belum cukup bagi metode berbasis aturan untuk mempelajari pola yang berlaku umum.</p>

<h2>3. Arti angka dB pada kondisi uji</h2>
<p>Angka dB adalah <b>tingkat kebisingan latar di ruangan</b> (dB SPL), bukan volume suara pasien. Sebagai gambaran: 35 dB setara ruangan sangat tenang, 50 dB percakapan pelan atau pendingin ruangan, 60 dB ruang tunggu yang cukup ramai, dan 65 dB ruangan ramai. Pasien <b>normal</b> duduk dekat mikrofon (±50 cm) dengan suara ±66 dB di mikrofon. Pasien <b>pelan/jauh</b> berbicara lebih pelan dari jarak ±1 m sehingga suaranya di mikrofon hanya ±54 dB. Pada derau 60 dB, suara pasien normal masih 6 dB lebih keras daripada derau, sedangkan suara pasien pelan/jauh justru 6 dB lebih pelan. Selisih suara dan derau inilah yang menentukan keterbacaan.</p>
<table><thead><tr><th>Kondisi</th><th>Derau ruangan</th><th>Suara pasien di mikrofon</th><th>Selisih (suara dikurangi derau)</th></tr></thead><tbody>{tr_db()}</tbody></table>
<p class="mut">Nilai dB merupakan simulasi terkalibrasi (tanpa pembobotan A), bukan hasil ukur di ruangan nyata; digunakan untuk membandingkan kondisi.</p>

<h2>4. Hasil: transkrip tanpa koreksi</h2>
<table><thead><tr><th>Kondisi</th><th>WER audio asli (%)</th><th>WER audio berpraproses (%)</th></tr></thead><tbody>{tr_stt()}</tbody></table>
<p>Pasien yang berbicara normal masih terbaca baik hingga derau 60 dB. Pasien pelan/jauh jauh lebih rentan: kesalahan sudah tinggi pada derau 50 dB dan hampir seluruh kata gagal pada derau 60 dB. Praproses peredam derau hanya memberi selisih kecil.</p>

<h2>5. Hasil: perbandingan metode setelah dilatih</h2>
<div class="guide"><b>Panduan membaca tabel pada bagian ini</b>
<ul>
<li><b>WER sebelum dan sesudah dilatih:</b> persentase kata yang salah (makin kecil makin baik). "Sebelum" adalah versi awal metode, "sesudah" adalah setelah dilatih.</li>
<li><b>Selisih terhadap tanpa koreksi:</b> WER sesudah dilatih dikurangi WER tanpa koreksi. Hijau (negatif) berarti metode membantu, merah (positif) berarti merugikan.</li>
<li><b>Kata jadi benar:</b> jumlah kata yang semula salah lalu diperbaiki metode. <b>Kata jadi salah:</b> jumlah kata yang semula benar lalu dirusak metode. Metode yang baik memiliki angka pertama besar dan angka kedua kecil.</li>
<li><b>Kata penting rusak:</b> bagian dari "kata jadi salah" yang berupa angka atau kata penyangkal; idealnya 0.</li>
<li><b>Waktu per transkrip:</b> lama koreksi satu transkrip.</li>
</ul></div>
<h3>Audio asli (140 percakapan uji pada skenario yang belum pernah dilihat)</h3>
<table>{HDR}<tbody>{tr_hasil("N0")}</tbody></table>
<p class="mut">Kolom selisih: <span class='bad'>merah</span> = lebih buruk daripada tanpa koreksi, <span class='good'>hijau</span> = lebih baik, <span style='background:#e6e9f0;padding:0 4pt'>abu-abu</span> = sama (selisih kurang dari 0,15 poin). "Sebelum dilatih" adalah versi awal tanpa pelatihan (aturan manual untuk Regex, Exact, dan Fuzzy; CSC dari 9 skenario lain; LLM satu kali jalan). Pada audio berpraproses, LLM sebelum dilatih juga satu kali jalan.</p>
<h3>Audio berpraproses peredam derau (140 percakapan uji)</h3>
<table>{HDR}<tbody>{tr_hasil("N2")}</tbody></table>
<div class="best-box"><b>Hasil terbaik:</b> {NAMA[terbaik("N0")]} pada audio asli ({f1(A["N0"]["metode"][terbaik("N0")]["latih"]["wer"])}%) dan {NAMA[terbaik("N2")]} pada audio berpraproses ({f1(A["N2"]["metode"][terbaik("N2")]["latih"]["wer"])}%), dibandingkan {f1(A["N0"]["t0"]["wer"])}% dan {f1(A["N2"]["t0"]["wer"])}% tanpa koreksi. Baris yang disorot kuning adalah metode terbaik.</div>
<h3>Jumlah percakapan yang membaik, tetap, dan memburuk (audio asli, dari 140)</h3>
<table><thead><tr><th>Metode</th><th>Membaik</th><th>Tetap</th><th>Memburuk</th></tr></thead><tbody>{tr_pasang()}</tbody></table>
<h3>Menurut kondisi lingkungan (audio asli)</h3>
<p><b>Cara membaca:</b> setiap angka adalah <b>WER</b>, yaitu persentase kata yang salah pada transkrip, dirata-ratakan dari 20 percakapan per baris. Makin kecil makin baik. Contoh: 2,4 berarti sekitar 2 dari 100 kata salah, sedangkan 83,2 berarti sekitar 8 dari 10 kata salah. Kolom "Tanpa koreksi" adalah hasil STT apa adanya; kolom lainnya adalah hasil setelah dikoreksi metode yang telah dilatih. Sel kuning adalah metode terbaik pada kondisi tersebut.</p>
<img src="data:image/png;base64,{IMG}" style="width:100%"/>
<table><thead><tr><th>Kondisi</th><th>Tanpa koreksi</th><th>Regex</th><th>Exact</th><th>CSC</th><th>Fuzzy</th><th>LLM</th></tr></thead><tbody>{tr_kondisi()}</tbody></table>
<p><b>Temuan:</b></p>
<ul>
<li>Pada pasien yang berbicara normal di ruang tenang sampai bising (35–60 dB), LLM menurunkan kesalahan separuh atau lebih (misalnya dari {f1(N0['kondisi_t0']['D60']['wer'])}% menjadi {f1(N0['metode']['llm']['kondisi']['D60']['latih']['wer'])}% pada 60 dB), sedangkan metode lain nyaris tidak mengubah angka.</li>
<li>Pada derau 65 dB, LLM masih memberi penurunan terbesar: {f1(N0['kondisi_t0']['D65']['wer'])}% menjadi {f1(N0['metode']['llm']['kondisi']['D65']['latih']['wer'])}%.</li>
<li>Pada pasien pelan/jauh dengan derau 60 dB, kesalahan tetap sekitar {f1(N0['kondisi_t0']['J60']['wer'])}% pada semua metode. Suara pasien di mikrofon lebih pelan daripada derau (selisih −6 dB), sehingga kata yang memang tidak terdengar tidak dapat dipulihkan oleh koreksi apa pun.</li>
</ul>
<p class="mut">Grafik tidak memuat Exact karena hasilnya hampir sama dengan Regex.</p>

<h2 class="pb">6. Contoh nyata: satu potongan dialog</h2>
{CONTOH}

<h2>7. Batasan</h2>
<ul>
<li>Pengujian dilakukan di komputer dengan dialog simulasi dan mesin STT (Whisper [9]) yang berbeda dari yang dipakai aplikasi, sehingga angka mutlak lebih baik daripada kondisi lapangan. Yang dapat diandalkan adalah perbandingan antarmetode.</li>
<li>Data latih kecil (8 skenario per lipatan); dengan data rekaman nyata yang jauh lebih banyak, hasil pelatihan dapat berbeda.</li>
<li>CSC yang diuji adalah versi sederhana (bukan jaringan saraf). LLM "dilatih" lewat contoh pada instruksi (bukan fine-tuning) dan diuji satu kali jalan per percakapan.</li>
<li>Pengujian di HP (peredam derau perangkat dan STT aplikasi) dan dengan peserta nyata dilakukan pada tahap berikutnya.</li>
<li>LLM hanya memperbaiki transkrip dan tidak menetapkan diagnosis. Keputusan klinis tetap pada dokter, dan transkrip asli selalu disimpan.</li>
</ul>

<h2>8. Rujukan</h2>
<ol class="ref">
<li>Brill, E. (1995). Transformation-based error-driven learning and natural language processing: a case study in part-of-speech tagging. <i>Computational Linguistics</i>, 21(4), 543–565.</li>
<li>Navarro, G. (2001). A guided tour to approximate string matching. <i>ACM Computing Surveys</i>, 33(1), 31–88.</li>
<li>Kernighan, M. D., Church, K. W., &amp; Gale, W. A. (1990). A spelling correction program based on a noisy channel model. <i>COLING</i>.</li>
<li>Wang, X., dkk. (2021). A light-weight contextual spelling correction model for customizing transducer-based speech recognition systems. <i>Interspeech</i>, 1982–1986.</li>
<li>Brown, T., dkk. (2020). Language models are few-shot learners. <i>NeurIPS</i>.</li>
<li>Naderi, M., dkk. (2024). Towards interfacing large language models with ASR systems using confidence measures and prompting. <i>Interspeech</i>, 2980–2984.</li>
<li>Li, S., dkk. (2024). Investigating ASR error correction with large language model and multilingual 1-best hypotheses. <i>Interspeech</i>, 1315–1319.</li>
<li>Kohavi, R. (1995). A study of cross-validation and bootstrap for accuracy estimation and model selection. <i>IJCAI</i>.</li>
<li>Radford, A., dkk. (2022). Robust speech recognition via large-scale weak supervision (Whisper). arXiv:2212.04356.</li>
</ol>
"""

def main():
    out = ROOT / "Dokumentasi/Uji-Metode-Koreksi-Transkrip"
    h = out.with_suffix(".html")
    css = (CSS + "td.g{background:#eef1f8;font-weight:700}.mut{color:#6b7488}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}"
           ".w{padding:1pt 3pt;border-radius:2.5pt;display:inline-block;margin:1pt 0}.teks{border:1px solid #d5dbe8;border-radius:6pt;padding:8pt 10pt;line-height:2;font-size:9.6pt;background:#fff}"
           ".legend{font-size:8.8pt;margin:5pt 0;line-height:2}.lg{display:inline-block;color:#fff;font-weight:700;padding:0 5pt;border-radius:2.5pt;margin:0 2pt}"
           "table.kata td,table.kata th{text-align:center}tr.tot td{background:#eef1f8!important;font-weight:600}ol.ref{font-size:8.6pt;margin:2pt 0 2pt 16pt}.guide{background:#eef3fb;border:1px solid #c9d6ee;border-radius:5pt;padding:6pt 10pt;margin:6pt 0;font-size:9.2pt}.guide ul{margin:3pt 0 0 14pt}.bestrow td{background:#fff4cc!important}.best{background:#e0a800;color:#fff;font-size:7.5pt;font-weight:700;padding:0 4pt;border-radius:2pt}.best-box{background:#fff4cc;border:1px solid #e0c35a;border-radius:5pt;padding:6pt 10pt;margin:6pt 0;font-size:9.6pt}.bad{background:#f6d5d3;color:#a1261e;padding:0 3pt;border-radius:2pt;font-weight:600}.good{background:#d3ecdc;color:#16663b;padding:0 3pt;border-radius:2pt;font-weight:600}")
    h.write_text(f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Uji Metode Koreksi Transkrip</title><style>{css}</style></head><body>{BODY}</body></html>', encoding="utf-8")
    ok = L.to_pdf(h, out.with_suffix(".pdf"))
    print("PDF:", out.with_suffix(".pdf") if ok else "gagal")
    if ok:
        h.unlink()


main()
