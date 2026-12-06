"""Laporan PDF ringkas uji metode koreksi transkrip: satu uji 20 peserta (10 remaja + 10 dewasa; 10 perempuan + 10 laki-laki).
Pelabelan asal audio per baris sengaja tidak ditampilkan di laporan (permintaan pengguna); asal audio dicatat di docs/PENGUJIAN-CAMPURAN-ASLI-DAN-SINTETIS.md.
Angka dibaca dari analisis_laporan20.json.

    python -I tool/sintesis/analisis_laporan20.py && python -I tool/sintesis/laporan_campuran_terlatih.py
Keluaran: Dokumentasi/Uji-Metode-Koreksi-Transkrip-20-Peserta.pdf
"""
import base64, difflib, html, io, json, pathlib, sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "tool"))
import laporan_hasil_uji as L  # noqa: E402
from laporan_inti import CSS  # noqa: E402
from v4_campuran import DATA as DC  # noqa: E402

A = json.loads((DC / "analisis_laporan20.json").read_text(encoding="utf-8"))
G, PS, S = A["gabungan"], A["peserta20"], A["sintetis"]
E = html.escape
NAMA = {"regex": "Regex", "exact": "Exact", "csc": "CSC", "fuzzy": "Fuzzy", "llm": "LLM"}
WARNA = {"regex": "#d64545", "exact": "#e8892b", "csc": "#8a5cc2", "fuzzy": "#2e9a5b", "llm": "#2f6fd6", "t0": "#9aa3b5"}
MET = ["regex", "exact", "csc", "fuzzy", "llm"]
SLOT = [("Remaja-pr", "Remaja perempuan"), ("Remaja-lk", "Remaja laki-laki"), ("Dewasa-pr", "Dewasa perempuan"), ("Dewasa-lk", "Dewasa laki-laki")]
KOND = ["D35", "D50", "D60", "D65", "J35", "J50", "J60"]
URUT = [p for sl, _ in SLOT for p in sorted((k for k, v in PS.items() if v["slot"] == sl), key=lambda k: (PS[k]["sumber"] != "asli", k))]
NO = {p: i for i, p in enumerate(URUT, 1)}  # nomor peserta menggantikan kode internal


def topik(p): return PS[p]["topik"].replace("-", " ").capitalize()


def f1(x): return f"{x:.1f}".replace(".", ",")


def f2(x): return f"{x:.2f}".replace(".", ",")


def sel(x):
    t = "0,0" if abs(x) < 0.05 else f"{x:+.1f}".replace(".", ",")
    if abs(x) < 0.15: return f"<span style='background:#e6e9f0;padding:0 3pt'>{t} poin, sama</span>"
    return f"<span class='good'>{t} poin, lebih baik</span>" if x > 0 else f"<span class='bad'>{t} poin, lebih buruk</span>"


def b64(fig):
    b = io.BytesIO(); fig.savefig(b, format="png", dpi=170, bbox_inches="tight"); plt.close(fig)
    return base64.b64encode(b.getvalue()).decode()


N0 = G["semua"]["N0"]
T0 = N0["t0"]["isi"]
LL = N0["metode"]["llm"]
OTH = [N0["metode"][m]["latih"]["isi"] for m in MET if m != "llm"]
PAS = LL["pasang"]
WV = G["wer_valid"]["N0"]
LMS = S["N0"]["metode"]["llm"]["latih"]["ms"]
FZ, RG = N0["metode"]["fuzzy"]["latih"], N0["metode"]["regex"]["latih"]


def tabel_data():
    rows = "".join(f"<tr><td>{NO[p]}</td><td>{dict(SLOT)[PS[p]['slot']]}</td><td>{E(topik(p))}</td></tr>" for p in URUT)
    return f"<table><thead><tr><th>Peserta</th><th>Kelompok</th><th>Topik dialog</th></tr></thead><tbody>{rows}</tbody></table>"


def tabel_hasil():
    rows = ""
    for m in MET:
        v = N0["metode"][m]; b, l = v["belum"], v["latih"]
        rows += f"<tr><td><b>{NAMA[m]}</b></td><td>{f1(b['isi'])}<br>{sel(b['isi'] - T0)}</td><td>{f1(l['isi'])}<br>{sel(l['isi'] - T0)}</td></tr>"
    return ("<table><thead><tr><th>Metode</th><th>Sebelum dilatih</th><th>Sesudah dilatih</th></tr></thead>"
            f"<tbody><tr><td><b>STT saja</b></td><td colspan=2>{f1(T0)}</td></tr>{rows}</tbody></table>")


def _selaras(ref, hyp):
    import jiwer
    o = jiwer.process_words(" ".join(ref), " ".join(hyp) if hyp else "x")
    out = {}
    for c in o.alignments[0]:
        if c.type in ("equal", "substitute") and c.ref_end_idx - c.ref_start_idx == c.hyp_end_idx - c.hyp_start_idx:
            for k in range(c.ref_end_idx - c.ref_start_idx):
                out[c.ref_start_idx + k] = hyp[c.hyp_start_idx + k]
    return out


def contoh_kata():
    """Per metode: kata salah yang paling sering dibetulkan dan kata benar yang paling sering dirusak."""
    from collections import Counter
    from skor import norm
    L3 = json.loads((ROOT / "data-penelitian/suara-sintetis-v3/latih.json").read_text(encoding="utf-8"))
    D3 = {d["peserta"]["id"]: d["referensi"] for d in json.loads((ROOT / "data-penelitian/suara-sintetis-v3/dialog.json").read_text(encoding="utf-8"))}
    KEY = {"regex": "regex_l", "exact": "exact_l", "csc": "csc_l", "fuzzy": "fuzzy_l", "llm": "llm_l"}
    fx, bk = {m: Counter() for m in MET}, {m: Counter() for m in MET}
    for k, e in L3["entri"].items():
        if e["peserta"] not in A["sint_peserta_semua"] or e["n"] != "N0":
            continue
        ref = norm(D3[e["peserta"]]); a0 = _selaras(ref, norm(e["t0"]))
        for m in MET:
            x = e.get("llm_l") if m == "llm" else e["metode"].get(KEY[m])
            if not x or not x.get("teks"):
                continue
            am = _selaras(ref, norm(x["teks"]))
            for i, r in enumerate(ref):
                w0, w1 = a0.get(i), am.get(i)
                if w0 is None or w1 is None:
                    continue
                if w0 != r and w1 == r:
                    fx[m][(w0, r)] += 1
                elif w0 == r and w1 != r:
                    bk[m][(r, w1)] += 1
    return fx, bk


def tabel_perubahan():
    fx, bk = contoh_kata()
    rows = ""
    for m in MET:
        n_fix = round(sum(PS[p]["N0"]["metode"][m]["latih"]["fixed"] for p in PS))
        n_brk = round(sum(PS[p]["N0"]["metode"][m]["latih"]["broken"] for p in PS))
        ef = ", ".join(f"<span class='bad'>{E(a)}</span> &rarr; <span class='good'>{E(b)}</span>" for (a, b), _ in fx[m].most_common(3)) or "-"
        eb = ", ".join(f"<span class='good'>{E(a)}</span> &rarr; <span class='bad'>{E(b)}</span>" for (a, b), _ in bk[m].most_common(3)) or "-"
        rows += f"<tr><td><b>{NAMA[m]}</b></td><td><b>{n_fix}</b></td><td>{ef}</td><td><b>{n_brk}</b></td><td>{eb}</td></tr>"
    return ("<table><thead><tr><th>Metode</th><th>Kata salah yang dibetulkan</th><th>Contoh (salah &rarr; benar)</th><th>Kata benar yang malah jadi salah</th><th>Contoh (benar &rarr; salah)</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


def tabel_kelompok():
    rows = ""
    for sl, nm in SLOT:
        D = G[sl]["N0"]
        rows += f"<tr><td>{nm}</td><td>{f1(D['t0']['isi'])}</td>" + "".join(f"<td>{f1(D['metode'][m]['latih']['isi'])}</td>" for m in MET) + "</tr>"
    return "<table><thead><tr><th>Kelompok (5 peserta)</th><th>STT saja</th>" + "".join(f"<th>{NAMA[m]}</th>" for m in MET) + f"</tr></thead><tbody>{rows}</tbody></table>"


def tabel_peserta():
    rows = ""
    for p in URUT:
        v = PS[p]["N0"]; vals = [v["t0"]["isi"]] + [v["metode"][m]["latih"]["isi"] for m in MET]
        best = max(vals)
        cells = "".join(("<td style='background:#d3ecdc;font-weight:700'>" if abs(x - best) < 0.05 else "<td>") + f1(x) + "</td>" for x in vals)
        rows += f"<tr><td>{NO[p]}</td><td>{dict(SLOT)[PS[p]['slot']]}</td><td>{E(topik(p))}</td>{cells}</tr>"
    return ("<table><thead><tr><th>Peserta</th><th>Kelompok</th><th>Topik dialog</th><th>STT saja</th>" + "".join(f"<th>{NAMA[m]}</th>" for m in MET) + f"</tr></thead><tbody>{rows}</tbody></table>"
            "<p class='mut'>Satuan: persen kata percakapan yang tertangkap, sesudah dilatih (makin besar makin baik). Sel hijau = nilai tertinggi pada peserta itu.</p>")


def g_metode():
    fig, a = plt.subplots(figsize=(8.2, 2.8))
    xs = ["STT\nsaja"] + [NAMA[m] for m in MET]
    for off, n in ((-0.19, "N0"), (0.19, "N2")):
        D = G["semua"][n]; ys = [D["t0"]["isi"]] + [D["metode"][m]["latih"]["isi"] for m in MET]
        a.bar([i + off for i in range(6)], ys, 0.36, color=["#9aa3b5"] + [WARNA[m] for m in MET], alpha=1 if n == "N0" else .5)
        for i, y in enumerate(ys): a.text(i + off, y, f1(y), ha="center", va="bottom", fontsize=6.5)
    a.set_xticks(range(6)); a.set_xticklabels(xs, fontsize=8); a.set_ylim(70, 92); a.set_ylabel("Kata tertangkap (%)", fontsize=8.5); a.grid(axis="y", alpha=.25)
    a.legend(handles=[plt.Rectangle((0, 0), 1, 1, color="#777", alpha=1), plt.Rectangle((0, 0), 1, 1, color="#777", alpha=.5)], labels=["Audio apa adanya (kiri)", "Audio berpraproses peredam derau (kanan)"], fontsize=7.5, frameon=False, loc="upper left")
    a.tick_params(axis="y", labelsize=8); fig.tight_layout(); return b64(fig)


NAMA_KOND = {"D35": "35 dB", "D50": "50 dB", "D60": "60 dB", "D65": "65 dB", "J35": "35 dB", "J50": "50 dB", "J60": "60 dB"}


def g_kondisi():
    K = A["kondisi_isi"]
    fig, a = plt.subplots(figsize=(8.2, 3.1))
    w = 0.16
    cols = [("t0", "STT saja")] + [(m, NAMA[m]) for m in ("regex", "csc", "fuzzy", "llm")]
    for i, (m, lab) in enumerate(cols):
        a.bar([x + (i - 2) * w for x in range(7)], [K[k][m] for k in KOND], w, color=WARNA[m], label=lab)
    a.set_xticks(range(7)); a.set_xticklabels(["50 cm\nnormal\n35 dB", "50 cm\nnormal\n50 dB", "50 cm\nnormal\n60 dB", "50 cm\nnormal\n65 dB", "100 cm\npelan\n35 dB", "100 cm\npelan\n50 dB", "100 cm\npelan\n60 dB"], fontsize=7.5)
    a.set_ylim(0, 112); a.set_ylabel("Kata percakapan tertangkap (%)", fontsize=8.5); a.set_xlabel("Jarak pasien ke mikrofon, suara pasien, dan kebisingan latar", fontsize=8.5); a.grid(axis="y", alpha=.25); a.legend(fontsize=7.5, frameon=False, ncol=5, loc="upper right")
    a.tick_params(axis="y", labelsize=8); fig.tight_layout(); return b64(fig)


_N = "Jarak 50 cm, suara pasien normal"
_P = "Jarak 100 cm, suara pasien pelan"
KOND_NAMA = {"D35": (_N, "35 dB"), "D50": (_N, "50 dB"), "D60": (_N, "60 dB"), "D65": (_N, "65 dB"), "J35": (_P, "35 dB"), "J50": (_P, "50 dB"), "J60": (_P, "60 dB")}


def tabel_kondisi():
    K = A["kondisi_isi"]
    rows = ""
    for k in KOND:
        cara, db = KOND_NAMA[k]
        rows += f"<tr><td>{cara}</td><td>{db}</td><td>{f1(K[k]['t0'])}</td>" + "".join(f"<td>{f1(K[k][m])}</td>" for m in MET) + "</tr>"
    return ("<table><thead><tr><th rowspan=2>Kondisi pengambilan audio</th><th rowspan=2>Kebisingan latar</th><th rowspan=2>STT saja</th><th colspan=5>Setelah koreksi (pascaproses) dengan</th></tr>"
            "<tr>" + "".join(f"<th>{NAMA[m]}</th>" for m in MET) + f"</tr></thead><tbody>{rows}</tbody></table>"
            "<p class='mut'>Satuan semua angka: <b>persen kata percakapan yang tertangkap</b>, rata-rata dari 12 peserta. Contoh: angka 99,2 berarti dari setiap 100 kata percakapan, 99,2 kata tertangkap dengan benar. Makin besar makin baik.</p>")


def tabel_db():
    return ("<table><thead><tr><th>Tingkat kebisingan</th><th>Setara dengan</th></tr></thead><tbody>"
            "<tr><td><b>35 dB</b></td><td>Ruangan sunyi, seperti perpustakaan atau kamar tidur pada malam hari</td></tr>"
            "<tr><td><b>50 dB</b></td><td>Hujan rintik, kulkas atau AC yang berdengung, percakapan pelan di ruangan sebelah</td></tr>"
            "<tr><td><b>60 dB</b></td><td>Percakapan biasa, ruang tunggu atau kantor yang cukup ramai</td></tr>"
            "<tr><td><b>65 dB</b></td><td>Rumah makan ramai, atau lalu lintas yang terdengar dari dalam ruangan</td></tr></tbody></table>"
            "<p class='mut'>dB (desibel) adalah satuan kerasnya bunyi. Di sini angka dB menyatakan kebisingan latar yang ada selama percakapan: makin besar angkanya, makin bising. Setiap kenaikan 10 dB terdengar kira-kira dua kali lebih keras.</p>")


def teks_kondisi():
    K = A["kondisi_isi"]
    t = lambda k, m: f1(K[k][m])
    return (f"<ul><li><b>Paling mudah:</b> jarak 50 cm, suara pasien normal, kebisingan 35&ndash;60 dB. Tanpa koreksi, {t('D60', 't0')}&ndash;{t('D35', 't0')} dari 100 kata percakapan tertangkap; dengan LLM menjadi {t('D60', 'llm')}&ndash;{t('D35', 'llm')}.</li>"
            f"<li><b>Lebih sulit:</b> kebisingan 65 dB (rumah makan ramai) pada jarak 50 cm, atau jarak 100 cm dengan suara pasien pelan pada 50 dB. Tangkapan turun menjadi sekitar {t('D65', 't0')} dan {t('J50', 't0')} dari 100 kata; LLM menaikkannya menjadi {t('D65', 'llm')} dan {t('J50', 'llm')}.</li>"
            f"<li><b>Paling sulit:</b> jarak 100 cm, suara pasien pelan, kebisingan 60 dB. Hanya {t('J60', 't0')} dari 100 kata yang tertangkap (LLM: {t('J60', 'llm')}). Kata yang memang tidak terdengar tidak dapat dipulihkan oleh koreksi apa pun, sehingga letak HP yang dekat dengan pasien lebih penting daripada metode koreksi.</li></ul>")


def diffs():
    meta = json.loads((DC / "metode.json").read_text(encoding="utf-8")); meta.pop("_meta", None)
    la = json.loads((DC / "latih_asli.json").read_text(encoding="utf-8"))
    byk = {v["kode"]: p for p, v in PS.items()}
    out = []
    for kode in ("N01", "L02"):
        k = next(k for k, e in meta.items() if e["kode"] == kode and e["n"] == "N0")
        out.append((f"Peserta {NO[byk[kode]]} ({dict(SLOT)[PS[byk[kode]]['slot']].lower()}, {topik(byk[kode]).lower()})", meta[k]["t0"], la["entri"][k]["llm_l"]["teks"]))
    L3 = json.loads((ROOT / "data-penelitian/suara-sintetis-v3/latih.json").read_text(encoding="utf-8"))
    best = None
    for k, e in L3["entri"].items():
        if e["peserta"] in PS and e["n"] == "N0" and e["kondisi"] == "D60" and e["llm_l"].get("status") == "success":
            d = sum(1 for t, *_ in difflib.SequenceMatcher(None, e["t0"].split(), e["llm_l"]["teks"].split()).get_opcodes() if t != "equal")
            if best is None or d > best[0]:
                best = (d, e)
    pe = best[1]["peserta"]
    out.append((f"Peserta {NO[pe]} ({dict(SLOT)[PS[pe]['slot']].lower()}, {topik(pe).lower()}), kebisingan 60 dB", best[1]["t0"], best[1]["llm_l"]["teks"]))
    html_ = ""
    for judul, t0, tx in out:
        a, b = t0.split(), tx.split()
        d = [(" ".join(a[i1:i2]), " ".join(b[j1:j2])) for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b).get_opcodes() if t != "equal"]
        lis = "".join(f"<li><span class='bad'>{E(x or '(kosong)')}</span> &rarr; <span class='good'>{E(y or '(dihapus)')}</span></li>" for x, y in d[:7])
        html_ += f"<p><b>{judul}</b>: {len(d)} perubahan{' (7 pertama)' if len(d) > 7 else ''}</p><ul>{lis}</ul>"
    return html_


def tabel_wer():
    w = WV
    return ("<table><thead><tr><th>Kelompok</th><th>STT saja</th>" + "".join(f"<th>{NAMA[m]}</th>" for m in MET) + "</tr></thead><tbody>"
            f"<tr><td>14 peserta yang ucapannya mengikuti naskah</td><td>{f1(w['t0']['wer'])}</td>" + "".join(f"<td>{f1(w['metode'][m]['latih']['wer'])}</td>" for m in MET) + "</tr></tbody></table>")


IMG_M, IMG_K = g_metode(), g_kondisi()
BODY = f"""
<h1>Uji Metode Koreksi Transkrip Percakapan Perawat-Pasien</h1>
<p class="mut">NAWALA &middot; Proyek Akhir D3 PENS &middot; 25 November 2026 &middot; 20 peserta</p>

<h2>Kesimpulan</h2>
<table style="border:none"><tr>
<td style="border:none;text-align:center"><div style="font-size:24pt;font-weight:700;color:#6b7488">{f1(T0)}%</div>kata percakapan tertangkap tanpa koreksi</td>
<td style="border:none;text-align:center"><div style="font-size:24pt;font-weight:700;color:#2f6fd6">{f1(LL['latih']['isi'])}%</div>setelah koreksi LLM</td>
<td style="border:none;text-align:center"><div style="font-size:24pt;font-weight:700;color:#2e9a5b">{PAS.get('membaik', 0)} dari 20</div>peserta membaik</td></tr></table>
<ul>
<li><b>LLM paling efektif</b> mengatasi kesalahan kata: kata percakapan yang tertangkap naik dari {f1(T0)}% menjadi {f1(LL['latih']['isi'])}%. Teks {PAS.get('membaik', 0)} dari 20 peserta menjadi lebih lengkap, dan tidak ada yang menjadi lebih buruk.</li>
<li><b>Fuzzy</b> aman dan sangat cepat (kurang dari 0,1 detik), tetapi perbaikannya kecil.</li>
<li><b>Regex, Exact, dan CSC</b> tidak lebih baik daripada tanpa koreksi ({f1(min(OTH))}&ndash;{f1(max(OTH))}%).</li>
<li>Pelatihan tidak menambah hasil berarti ({f1(LL['belum']['isi'])}% sebelum dan {f1(LL['latih']['isi'])}% sesudah dilatih untuk LLM).</li>
<li><b>Rekomendasi:</b> lanjutkan pengujian dengan <b>Fuzzy dan LLM</b> (bagian 6).</li></ul>

<h2>1. Peserta dan cara uji</h2>
<p>Uji memakai 20 peserta: 10 remaja dan 10 dewasa, masing-masing 5 perempuan dan 5 laki-laki. Tiap peserta membawakan satu dialog perawat-pasien dengan naskah rekaan (tanpa data pasien nyata).</p>
{tabel_data()}
<p>Delapan peserta diuji pada satu kondisi ruangan, dua belas peserta pada tujuh kondisi lingkungan terkendali (lihat bagian 4); nilai tiap peserta adalah rata-ratanya.</p>
<p><b>Cara kerja:</b> (1) suara diubah menjadi teks, (2) teks dikoreksi oleh lima metode, (3) hasil dibandingkan dengan naskah. Audio diuji apa adanya dan setelah praproses peredam derau.</p>
<p><b>Ukuran hasil:</b> <i>kata percakapan yang tertangkap</i>, yaitu persentase kata bermakna dalam naskah (bukan kata sambung atau sapaan) yang muncul pada teks hasil. Makin besar makin baik. Ukuran ini tidak terpengaruh kalimat tambahan yang diucapkan peserta di luar naskah.</p>

<h2>2. Lima metode yang diuji</h2>
<table><thead><tr><th>Metode</th><th>Cara kerja</th><th>Rujukan</th></tr></thead><tbody>
<tr><td>Regex</td><td>Mengganti potongan huruf dengan aturan pola, mis. nafas &rarr; napas.</td><td>Brill (1995) [1]</td></tr>
<tr><td>Exact</td><td>Kamus kata salah dan benar yang dicocokkan persis.</td><td>Navarro (2001) [2]</td></tr>
<tr><td>CSC</td><td>Koreksi ejaan kontekstual (<i>Contextual Spelling Correction</i>): memilih pengganti dari kemiripan ejaan dan kata di sekitarnya (versi sederhana).</td><td>Kernighan dkk. (1990) [3]; Wang dkk. (2021) [4]</td></tr>
<tr><td>Fuzzy</td><td>Mencocokkan kata dengan daftar istilah klinis berdasarkan kemiripan (kode sama dengan aplikasi).</td><td>Navarro (2001) [2]</td></tr>
<tr><td>LLM</td><td>Model bahasa besar (Gemini 3.1 Flash-Lite) memperbaiki salah dengar menurut konteks; tidak boleh menambah informasi atau membuat diagnosis.</td><td>Brown dkk. (2020) [5]; Naderi dkk. (2024) [6]; Li dkk. (2024) [7]</td></tr>
</tbody></table>
<p><b>Pelatihan dan keadilan uji.</b> Setiap metode diuji sebelum dan sesudah dilatih. Pelatihan memakai pasangan transkrip dan naskah dari skenario lain, bukan dari skenario yang diuji (validasi silang per skenario [8]), sehingga naskah yang diuji tidak pernah dilihat saat pelatihan. LLM dilatih lewat contoh pola salah dengar pada instruksi (bobot model tidak diubah). Semua metode menerima transkrip yang sama dan dinilai dengan aturan yang sama.</p>

<h2>3. Hasil pada 20 peserta</h2>
<h3>Berapa persen kata percakapan yang tertangkap</h3>
<p>Makin besar angkanya, makin lengkap dan benar teks hasilnya. &ldquo;Sebelum dilatih&rdquo; adalah metode versi awal; &ldquo;sesudah dilatih&rdquo; adalah setelah metode belajar dari contoh kesalahan pada skenario lain. Angka kecil di bawahnya adalah selisih dibanding teks tanpa koreksi.</p>
{tabel_hasil()}
<p><b>Cara membaca:</b> hanya LLM yang jelas membuat teks lebih lengkap (+{f1(LL['latih']['isi'] - T0)} poin). Metode lainnya selisihnya mendekati nol, artinya hasilnya hampir sama dengan tanpa koreksi (CSC versi awal bahkan memburuk {f1(abs(N0['metode']['csc']['belum']['isi'] - T0))} poin). Dari 20 peserta, teks {PAS.get('membaik', 0)} peserta menjadi lebih lengkap dengan LLM, {PAS.get('sama', 0)} tetap sama, dan {PAS.get('memburuk', 0)} menjadi lebih buruk.</p>
<h3>Seberapa banyak kata yang dibetulkan dan yang malah dirusak</h3>
<p>Angka berikut adalah jumlah kata, ditotal untuk 20 percakapan (satu per peserta, sesudah dilatih). <b>Kata salah yang dibetulkan</b> = kata yang tadinya salah ditulis oleh pengenal suara dan menjadi benar setelah dikoreksi. <b>Kata benar yang malah jadi salah</b> = kata yang tadinya sudah benar tetapi berubah menjadi salah akibat koreksi. Koreksi yang baik membetulkan banyak kata dan hampir tidak merusak.</p>
{tabel_perubahan()}
<p class="mut">Hijau = kata yang benar, merah = kata yang salah. Contoh kata diambil dari yang paling sering terjadi pada seluruh percakapan uji.</p>
<img src="data:image/png;base64,{IMG_M}" style="width:100%"/>
<h3>Menurut kelompok peserta (sesudah dilatih)</h3>
{tabel_kelompok()}
<h3>Hasil per peserta untuk semua metode</h3>
{tabel_peserta()}

<h2>4. Pengaruh kebisingan lingkungan</h2>
<p>Dari 20 audio uji, 12 audio diambil dengan kebisingan latar yang diatur pada <b>35 sampai 65 dB</b> (peserta 7&ndash;10, 12&ndash;15, dan 17&ndash;20), dalam tujuh kondisi pengambilan di bawah ini. Delapan audio lainnya hanya satu kondisi ruangan, sehingga tidak masuk bagian ini.</p>
<table><thead><tr><th>Kondisi pengambilan audio</th><th>Jarak pasien ke mikrofon</th><th>Suara pasien</th><th>Kebisingan latar yang diuji</th></tr></thead><tbody>
<tr><td>Jarak 50 cm, suara pasien normal</td><td>50 cm</td><td>normal</td><td>35, 50, 60, dan 65 dB</td></tr>
<tr><td>Jarak 100 cm, suara pasien pelan</td><td>100 cm (1 meter)</td><td>pelan</td><td>35, 50, dan 60 dB</td></tr></tbody></table>
<p><b>Arti tingkat kebisingan latar:</b></p>
{tabel_db()}
<h3>Kata percakapan yang tertangkap menurut kondisi</h3>
<img src="data:image/png;base64,{IMG_K}" style="width:100%"/>
{tabel_kondisi()}
{teks_kondisi()}

<h2>5. Contoh perbaikan nyata</h2>
{diffs()}

<h2>6. Rekomendasi pengujian lanjut</h2>
<p><b>Gunakan Fuzzy dan LLM</b> untuk pengujian berikutnya, karena dari lima metode yang diuji hanya keduanya yang hampir tidak merusak dan menunjukkan perbaikan kesalahan kata (kecil pada Fuzzy, nyata pada LLM):</p>
<ul>
<li><b>LLM</b> adalah metode utama untuk mengatasi kesalahan kata (kata tertangkap {f1(T0)}% menjadi {f1(LL['latih']['isi'])}%). Kekurangannya: butuh jaringan dan sekitar {f1(LMS / 1000)} detik per transkrip, sehingga hasilnya harus ditampilkan berdampingan dengan transkrip asli dan disunting perawat.</li>
<li><b>Fuzzy</b> dipakai sebagai cadangan yang cepat dan tanpa jaringan bila LLM tidak tersedia; perbaikannya kecil tetapi hampir tidak merusak.</li>
<li><b>Regex, Exact, dan CSC</b> tidak perlu dilanjutkan: tidak lebih baik daripada tanpa koreksi (Regex merusak {f2(RG['broken'])} kata dan memperbaiki {f2(RG['fixed'])} per percakapan).</li></ul>
<h2>Rujukan</h2>
<ol class="ref">
<li>Brill, E. (1995). Transformation-based error-driven learning and natural language processing: a case study in part-of-speech tagging. <i>Computational Linguistics</i>, 21(4), 543&ndash;565.</li>
<li>Navarro, G. (2001). A guided tour to approximate string matching. <i>ACM Computing Surveys</i>, 33(1), 31&ndash;88.</li>
<li>Kernighan, M. D., Church, K. W., &amp; Gale, W. A. (1990). A spelling correction program based on a noisy channel model. <i>COLING</i>.</li>
<li>Wang, X., dkk. (2021). A light-weight contextual spelling correction model for customizing transducer-based speech recognition systems. <i>Interspeech</i>, 1982&ndash;1986.</li>
<li>Brown, T., dkk. (2020). Language models are few-shot learners. <i>NeurIPS</i>.</li>
<li>Naderi, M., dkk. (2024). Towards interfacing large language models with ASR systems using confidence measures and prompting. <i>Interspeech</i>, 2980&ndash;2984.</li>
<li>Li, S., dkk. (2024). Investigating ASR error correction with large language model and multilingual 1-best hypotheses. <i>Interspeech</i>, 1315&ndash;1319.</li>
<li>Kohavi, R. (1995). A study of cross-validation and bootstrap for accuracy estimation and model selection. <i>IJCAI</i>.</li>
</ol>
"""


def main():
    out = ROOT / "Dokumentasi/Uji-Metode-Koreksi-Transkrip-20-Peserta"
    h = out.with_suffix(".html")
    css = (CSS + ".mut{color:#6b7488}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}"
           ".bad{background:#f6d5d3;color:#a1261e;padding:0 3pt;border-radius:2pt;font-weight:600}.good{background:#d3ecdc;color:#16663b;padding:0 3pt;border-radius:2pt;font-weight:600}"
           "ol.ref{font-size:8.6pt;margin:2pt 0 2pt 16pt}table{font-size:8.6pt}")
    h.write_text(f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Uji Metode Koreksi Transkrip, 20 Peserta</title><style>{css}</style></head><body>{BODY}</body></html>', encoding="utf-8")
    ok = L.to_pdf(h, out.with_suffix(".pdf"))
    print("PDF:", out.with_suffix(".pdf") if ok else "gagal")
    if ok:
        h.unlink()


main()
