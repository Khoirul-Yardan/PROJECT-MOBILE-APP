"""Laporan PDF: DUA pengujian pada 20 peserta, dipisah jelas.
  A. Praproses peredam derau (noise canceling): kebisingan dB, audio apa adanya vs berpraproses, tanpa metode koreksi.
  B. Koreksi word error: STT saja vs Regex, Exact, CSC, Fuzzy, LLM (LLM = rata-rata 3 jalan), sebelum dan sesudah dilatih.
Angka dibaca dari analisis_dua_pengujian.json.

    python -I tool/sintesis/analisis_dua_pengujian.py && python -I tool/sintesis/laporan_dua_pengujian.py
Keluaran: Dokumentasi/Laporan-Pengujian-Praproses-dan-Koreksi-20-Peserta.pdf
"""
import base64, difflib, html, io, json, pathlib, sys
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "tool"))
import laporan_hasil_uji as L  # noqa: E402
from laporan_inti import CSS  # noqa: E402
from skor import norm  # noqa: E402
from v4_campuran import DATA as DC  # noqa: E402

AN = json.loads((DC / "analisis_dua_pengujian.json").read_text(encoding="utf-8"))
PS, B, A = AN["peserta"], AN["B"], AN["A"]
URUT = AN["urut"]
E = html.escape
NAMA = {"regex": "Regex", "exact": "Exact", "csc": "CSC", "fuzzy": "Fuzzy", "llm": "LLM"}
WARNA = {"regex": "#d64545", "exact": "#e8892b", "csc": "#8a5cc2", "fuzzy": "#2e9a5b", "llm": "#2f6fd6", "t0": "#9aa3b5"}
MET = ["regex", "exact", "csc", "fuzzy", "llm"]
SLOT = {"Remaja-pr": "Remaja perempuan", "Remaja-lk": "Remaja laki-laki", "Dewasa-pr": "Dewasa perempuan", "Dewasa-lk": "Dewasa laki-laki"}
KOND = ["D35", "D50", "D60", "D65", "J35", "J50", "J60"]
KN = {"D": "Jarak 50 cm, suara pasien normal", "J": "Jarak 100 cm, suara pasien pelan"}


def f1(x): return f"{x:.1f}".replace(".", ",")


def sel(x, kecil_baik=True):
    """Selisih (poin). Untuk word error: negatif = lebih baik."""
    t = "0,0" if abs(x) < 0.05 else f"{x:+.1f}".replace(".", ",")
    if abs(x) < 0.15: return f"<span style='background:#e6e9f0;padding:0 3pt'>{t} poin, sama</span>"
    baik = x < 0 if kecil_baik else x > 0
    return f"<span class='good'>{t} poin, lebih baik</span>" if baik else f"<span class='bad'>{t} poin, lebih buruk</span>"


def b64(fig):
    b = io.BytesIO(); fig.savefig(b, format="png", dpi=170, bbox_inches="tight"); plt.close(fig)
    return base64.b64encode(b.getvalue()).decode()


def topik(p): return PS[p]["topik"].replace("-", " ").capitalize()


NO = {p: PS[p]["no"] for p in URUT}
STT = B["stt"]
LLB, LLL = B["metode"]["llm"]["belum"], B["metode"]["llm"]["latih"]
RB, RL = B["metode"]["llm"]["runs_belum"], B["metode"]["llm"]["runs_latih"]
AG, AR_ = A["gab12"], A["ruangan"]
SNR_NAIK = AG["snr2"] - AG["snr0"]
SNR20_0 = (12 * AG["snr0"] + 8 * AR_["snr0"]) / 20          # rata-rata kejernihan 20 peserta (12 diuji 7 kondisi dirata-rata, 8 ruangan biasa)
SNR20_2 = (12 * AG["snr2"] + 8 * AR_["snr2"]) / 20
ERR20_0 = (12 * AG["n0"] + 8 * AR_["n0"]) / 20
ERR20_2 = (12 * AG["n2"] + 8 * AR_["n2"]) / 20
LEGENDA = ("<p class='mut'>Warna dibandingkan STT saja: <span class='good'>hijau</span> = word error turun (membaik), <span class='bad'>merah</span> = word error naik (memburuk), "
           "<span style='background:#e6e9f0;padding:0 3pt'>abu-abu</span> = sama.</p>")


def warna_sel(x, base):
    d = x - base
    bg = "#e6e9f0" if abs(d) < 0.15 else ("#d3ecdc" if d < 0 else "#f6d5d3")
    return f"<td style='background:{bg}'>{f1(x)}</td>"



# ============================ PENGUJIAN A ============================
def tabel_db():
    return ("<table><thead><tr><th>Kebisingan latar</th><th>Setara dengan</th></tr></thead><tbody>"
            "<tr><td><b>35 dB</b></td><td>Ruangan sunyi, seperti perpustakaan atau kamar tidur pada malam hari</td></tr>"
            "<tr><td><b>50 dB</b></td><td>Hujan rintik, kulkas atau AC yang berdengung, percakapan pelan di ruangan sebelah</td></tr>"
            "<tr><td><b>60 dB</b></td><td>Percakapan biasa, ruang tunggu atau kantor yang cukup ramai</td></tr>"
            "<tr><td><b>65 dB</b></td><td>Rumah makan ramai, atau lalu lintas yang terdengar dari dalam ruangan</td></tr></tbody></table>"
            "<p class='mut'>dB (desibel) adalah satuan kerasnya bunyi. Makin besar angkanya, makin bising; setiap kenaikan 10 dB terdengar kira-kira dua kali lebih keras.</p>")


def tabel_kebisingan():
    """Kebisingan latar per tingkat dB; kenaikan kejernihan suara (SNR) = kebisingan berkurang terhadap suara percakapan. Satuan jumlah = peserta."""
    K = A["kondisi"]
    ANALOG = {35: "Ruangan sunyi, seperti perpustakaan atau kamar tidur pada malam hari",
              50: "Hujan rintik, kulkas atau AC yang berdengung, percakapan pelan di ruangan sebelah",
              60: "Percakapan biasa, ruang tunggu atau kantor yang cukup ramai",
              65: "Rumah makan ramai, atau lalu lintas yang terdengar dari dalam ruangan"}
    rows = ""
    for db in (35, 50, 60, 65):
        ks = [k for k in KOND if k[1:] == str(db)]
        s0 = sum(K[k]["snr0"] for k in ks) / len(ks); s2 = sum(K[k]["snr2"] for k in ks) / len(ks)
        rows += f"<tr><td><b>{db} dB</b></td><td>{ANALOG[db]}</td><td>12</td><td>{f1(s0)}</td><td>{f1(s2)}</td><td><b>{f1(s2 - s0)}</b></td></tr>"
    rows += (f"<tr><td>Tidak diukur</td><td>Ruangan biasa tempat audio direkam</td><td>8</td><td>{f1(AR_['snr0'])}</td><td>{f1(AR_['snr2'])}</td><td><b>{f1(AR_['snr2'] - AR_['snr0'])}</b></td></tr>")
    rows += (f"<tr style='background:#eef1f8'><td><b>Rata-rata</b></td><td>Seluruh peserta</td><td><b>20</b></td><td><b>{f1(SNR20_0)}</b></td><td><b>{f1(SNR20_2)}</b></td><td><b>{f1(SNR20_2 - SNR20_0)}</b></td></tr>")
    return ("<table><thead><tr><th>Kebisingan latar</th><th>Setara dengan</th><th>Jumlah peserta</th><th>Kejernihan suara sebelum praproses (dB)</th><th>Kejernihan suara sesudah praproses (dB)</th><th>Kebisingan berkurang (dB)</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


def tabel_kondisi_pengambilan():
    return ("<table><thead><tr><th>Kondisi pengambilan audio</th><th>Jarak pasien ke mikrofon</th><th>Suara pasien</th><th>Kebisingan latar yang diuji</th></tr></thead><tbody>"
            "<tr><td>Jarak 50 cm, suara pasien normal</td><td>50 cm</td><td>normal</td><td>35, 50, 60, dan 65 dB</td></tr>"
            "<tr><td>Jarak 100 cm, suara pasien pelan</td><td>100 cm (1 meter)</td><td>pelan</td><td>35, 50, dan 60 dB</td></tr></tbody></table>")


def tabel_praproses():
    K = A["kondisi"]; rows = ""
    for k in KOND:
        d = K[k]
        rows += (f"<tr><td>{KN[k[0]]}, {k[1:]} dB</td><td>{f1(d['snr0'])} &rarr; {f1(d['snr2'])} <span class='mut'>(+{f1(d['snr2'] - d['snr0'])})</span></td>"
                 f"<td>{f1(d['n0'])}</td><td>{f1(d['n2'])}</td><td>{sel(d['n2'] - d['n0'])}</td></tr>")
    rows += (f"<tr style='background:#eef1f8'><td><b>Rata-rata 12 audio di atas</b></td><td><b>{f1(AG['snr0'])} &rarr; {f1(AG['snr2'])}</b> <span class='mut'>(+{f1(SNR_NAIK)})</span></td>"
             f"<td><b>{f1(AG['n0'])}</b></td><td><b>{f1(AG['n2'])}</b></td><td>{sel(AG['n2'] - AG['n0'])}</td></tr>")
    rows += (f"<tr><td>Ruangan biasa, kebisingan tidak diukur (8 audio)</td><td>{f1(AR_['snr0'])} &rarr; {f1(AR_['snr2'])} <span class='mut'>(+{f1(AR_['snr2'] - AR_['snr0'])})</span></td>"
             f"<td>{f1(AR_['n0'])}</td><td>{f1(AR_['n2'])}</td><td>{sel(AR_['n2'] - AR_['n0'])}</td></tr>")
    return ("<table><thead><tr><th rowspan=2>Kondisi pengambilan audio</th><th rowspan=2>Kejernihan suara (SNR, dB)<br>apa adanya &rarr; berpraproses</th><th colspan=3>Word error STT (%)</th></tr>"
            "<tr><th>Audio apa adanya</th><th>Audio berpraproses</th><th>Selisih</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


def g_praproses():
    K = A["kondisi"]
    fig, a = plt.subplots(figsize=(8.2, 3.0))
    lab = ["50 cm\nnormal\n35 dB", "50 cm\nnormal\n50 dB", "50 cm\nnormal\n60 dB", "50 cm\nnormal\n65 dB", "100 cm\npelan\n35 dB", "100 cm\npelan\n50 dB", "100 cm\npelan\n60 dB"]
    x = range(7)
    a.bar([i - 0.19 for i in x], [K[k]["n0"] for k in KOND], 0.36, color="#9aa3b5", label="Audio apa adanya")
    a.bar([i + 0.19 for i in x], [K[k]["n2"] for k in KOND], 0.36, color="#2f6fd6", label="Audio berpraproses")
    a.set_xticks(list(x)); a.set_xticklabels(lab, fontsize=7.5); a.set_ylabel("Word error STT (%)", fontsize=8.5)
    a.set_xlabel("Jarak pasien ke mikrofon, suara pasien, dan kebisingan latar", fontsize=8.5); a.grid(axis="y", alpha=.25); a.legend(fontsize=8, frameon=False)
    a.tick_params(axis="y", labelsize=8); fig.tight_layout(); return b64(fig)


def bullets_praproses():
    K = A["kondisi"]
    nm = lambda k: f"{KN[k[0]].lower()}, {k[1:]} dB"
    baik = [k for k in KOND if K[k]["n2"] - K[k]["n0"] <= -0.3]
    buruk = [k for k in KOND if K[k]["n2"] - K[k]["n0"] >= 0.3]
    li = [f"<li><b>Praproses berhasil mengurangi kebisingan.</b> Kejernihan suara (SNR) naik rata-rata {f1(SNR_NAIK)} dB, dari {f1(AG['snr0'])} menjadi {f1(AG['snr2'])} dB, pada semua kondisi. Artinya suara percakapan terdengar lebih jelas dibanding kebisingannya.</li>",
          f"<li><b>Dampak pada ketepatan kata kecil.</b> Word error STT rata-rata turun dari {f1(AG['n0'])}% menjadi {f1(AG['n2'])}% (selisih {f1(abs(AG['n2'] - AG['n0']))} poin).</li>"]
    if baik:
        li.append("<li><b>Membantu pada:</b> " + "; ".join(f"{nm(k)} ({f1(K[k]['n0'])}% &rarr; {f1(K[k]['n2'])}%)" for k in baik) + ".</li>")
    if buruk:
        li.append("<li><b>Tidak membantu (sedikit lebih buruk) pada:</b> " + "; ".join(f"{nm(k)} ({f1(K[k]['n0'])}% &rarr; {f1(K[k]['n2'])}%)" for k in buruk) + ".</li>")
    if AR_["n2"] > AR_["n0"] + 0.3:
        li.append(f"<li><b>Pada ruangan biasa</b> (8 audio), word error naik sedikit dari {f1(AR_['n0'])}% menjadi {f1(AR_['n2'])}% walaupun SNR naik {f1(AR_['snr2'] - AR_['snr0'])} dB.</li>")
    li.append("<li><b>Kesimpulan:</b> praproses sudah efektif menurunkan kebisingan, tetapi belum konsisten memperbaiki ketepatan kata; pada kondisi yang sudah jernih tidak diperlukan, dan pada kondisi paling sulit (pasien pelan dan jauh pada 60 dB) hampir semua kata tetap hilang.</li>")
    return "<ul>" + "".join(li) + "</ul>"


# ============================ PENGUJIAN B ============================
def tabel_metode():
    return ("<table><thead><tr><th>Metode</th><th>Cara kerja</th><th>Rujukan</th></tr></thead><tbody>"
            "<tr><td>Regex</td><td>Mengganti potongan huruf dengan aturan pola, mis. nafas &rarr; napas.</td><td>Brill (1995) [1]</td></tr>"
            "<tr><td>Exact</td><td>Kamus kata salah dan benar yang dicocokkan persis.</td><td>Navarro (2001) [2]</td></tr>"
            "<tr><td>CSC</td><td>Koreksi ejaan kontekstual (<i>Contextual Spelling Correction</i>): memilih pengganti dari kemiripan ejaan dan kata di sekitarnya (versi sederhana).</td><td>Kernighan dkk. (1990) [3]; Wang dkk. (2021) [4]</td></tr>"
            "<tr><td>Fuzzy</td><td>Mencocokkan kata dengan daftar istilah klinis berdasarkan kemiripan (kode sama dengan aplikasi).</td><td>Navarro (2001) [2]</td></tr>"
            "<tr><td>LLM</td><td>Model bahasa besar (Gemini 3.1 Flash-Lite) memperbaiki salah dengar menurut konteks; tidak boleh menambah informasi atau membuat diagnosis. Diuji 3 kali, dilaporkan rata-ratanya.</td><td>Brown dkk. (2020) [5]; Naderi dkk. (2024) [6]; Li dkk. (2024) [7]</td></tr></tbody></table>")


def tabel_hasil():
    rows = ""
    for m in MET:
        d = B["metode"][m]
        rows += f"<tr><td><b>{NAMA[m]}</b></td><td>{f1(d['belum'])}<br>{sel(d['belum'] - STT)}</td><td>{f1(d['latih'])}<br>{sel(d['latih'] - STT)}</td></tr>"
    return ("<table><thead><tr><th>Metode</th><th>Sebelum dilatih</th><th>Sesudah dilatih</th></tr></thead>"
            f"<tbody><tr><td><b>STT saja</b></td><td colspan=2>{f1(STT)}</td></tr>{rows}</tbody></table>")


def tabel_tiga_jalan():
    rows = f"<tr><td>STT saja (pembanding)</td><td>{f1(STT)}</td><td>{f1(STT)}</td></tr>"
    for i in range(min(len(RB), len(RL), 3)):
        rows += f"<tr><td>LLM jalan {i + 1}</td>{warna_sel(RB[i], STT)}{warna_sel(RL[i], STT)}</tr>"
    rows += f"<tr><td><b>LLM rata-rata 3 jalan</b></td>{warna_sel(LLB, STT)}{warna_sel(LLL, STT)}</tr>"
    return ("<table><thead><tr><th>Word error (%)</th><th>Sebelum dilatih</th><th>Sesudah dilatih</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>" + LEGENDA)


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
    L3 = json.loads((ROOT / "data-penelitian/suara-sintetis-v3/latih.json").read_text(encoding="utf-8"))
    D3 = {d["peserta"]["id"]: d["referensi"] for d in json.loads((ROOT / "data-penelitian/suara-sintetis-v3/dialog.json").read_text(encoding="utf-8"))}
    KEY = {"regex": "regex_l", "exact": "exact_l", "csc": "csc_l", "fuzzy": "fuzzy_l", "llm": "llm_l"}
    fx, bk = {m: Counter() for m in MET}, {m: Counter() for m in MET}
    for k, e in L3["entri"].items():
        if e["peserta"] not in AN["peserta_v3"] or e["n"] != "N0":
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
                if w0 != r and w1 == r: fx[m][(w0, r)] += 1
                elif w0 == r and w1 != r: bk[m][(r, w1)] += 1
    return fx, bk


def tabel_perubahan():
    fx, bk = contoh_kata(); rows = ""
    for m in MET:
        d = B["metode"][m]
        ef = ", ".join(f"<span class='bad'>{E(a)}</span> &rarr; <span class='good'>{E(b)}</span>" for (a, b), _ in fx[m].most_common(3)) or "-"
        eb = ", ".join(f"<span class='good'>{E(a)}</span> &rarr; <span class='bad'>{E(b)}</span>" for (a, b), _ in bk[m].most_common(3)) or "-"
        rows += f"<tr><td><b>{NAMA[m]}</b></td><td><b>{round(d['fixed'])}</b></td><td>{ef}</td><td><b>{round(d['broken'])}</b></td><td>{eb}</td></tr>"
    return ("<table><thead><tr><th>Metode</th><th>Kata salah yang dibetulkan</th><th>Contoh (salah &rarr; benar)</th><th>Kata benar yang malah jadi salah</th><th>Contoh (benar &rarr; salah)</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


def tabel_peserta():
    rows = ""
    for p in URUT:
        v = PS[p]; base = v["stt"]["err"]
        cells = "".join(warna_sel(v["met"][m]["latih"]["err"], base) for m in MET)
        rows += f"<tr><td>{v['no']}</td><td>{SLOT[v['slot']]}</td><td>{E(topik(p))}</td><td>{f1(base)}</td>{cells}</tr>"
    return ("<table><thead><tr><th>Peserta</th><th>Kelompok</th><th>Topik dialog</th><th>STT saja</th>" + "".join(f"<th>{NAMA[m]}</th>" for m in MET) + f"</tr></thead><tbody>{rows}</tbody></table>"
            "<p class='mut'>Word error (%) sesudah dilatih; makin kecil makin baik.</p>" + LEGENDA)


def tabel_kelompok():
    rows = ""
    for sl, d in B["kelompok"].items():
        rows += f"<tr><td>{SLOT[sl]}</td><td>{f1(d['stt'])}</td>" + "".join(warna_sel(d[m], d["stt"]) for m in MET) + "</tr>"
    return ("<table><thead><tr><th>Kelompok (5 peserta)</th><th>STT saja</th>" + "".join(f"<th>{NAMA[m]}</th>" for m in MET) + f"</tr></thead><tbody>{rows}</tbody></table>"
            "<p class='mut'>Word error (%) sesudah dilatih; makin kecil makin baik.</p>" + LEGENDA)


def g_metode():
    fig, a = plt.subplots(figsize=(8.2, 2.6))
    xs = ["STT\nsaja"] + [NAMA[m] for m in MET]
    ys = [STT] + [B["metode"][m]["latih"] for m in MET]
    a.bar(range(6), ys, color=["#9aa3b5"] + [WARNA[m] for m in MET])
    for i, y in enumerate(ys): a.text(i, y, f1(y), ha="center", va="bottom", fontsize=8)
    a.set_xticks(range(6)); a.set_xticklabels(xs, fontsize=8.5); a.set_ylabel("Word error (%)", fontsize=8.5); a.set_ylim(0, max(ys) * 1.2); a.grid(axis="y", alpha=.25)
    a.tick_params(axis="y", labelsize=8); fig.tight_layout(); return b64(fig)


def diffs():
    meta = json.loads((DC / "metode.json").read_text(encoding="utf-8")); meta.pop("_meta", None)
    la = json.loads((DC / "latih_asli.json").read_text(encoding="utf-8"))
    byk = {v["kode"]: p for p, v in PS.items()}
    out = []
    for kode in ("N01", "L02"):
        k = next(k for k, e in meta.items() if e["kode"] == kode and e["n"] == "N0")
        p = byk[kode]
        out.append((f"Peserta {NO[p]} ({SLOT[PS[p]['slot']].lower()}, {topik(p).lower()})", meta[k]["t0"], la["entri"][k]["llm_l"]["teks"]))
    html_ = ""
    for judul, t0, tx in out:
        a, b = t0.split(), tx.split()
        d = [(" ".join(a[i1:i2]), " ".join(b[j1:j2])) for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b).get_opcodes() if t != "equal"]
        lis = "".join(f"<li><span class='bad'>{E(x or '(kosong)')}</span> &rarr; <span class='good'>{E(y or '(dihapus)')}</span></li>" for x, y in d[:7])
        html_ += f"<p><b>{judul}</b>: {len(d)} perubahan oleh LLM{' (7 pertama)' if len(d) > 7 else ''}</p><ul>{lis}</ul>"
    return html_


def tabel_data():
    rows = "".join(f"<tr><td>{PS[p]['no']}</td><td>{SLOT[PS[p]['slot']]}</td><td>{E(topik(p))}</td></tr>" for p in URUT)
    return f"<table><thead><tr><th>Peserta</th><th>Kelompok</th><th>Topik dialog</th></tr></thead><tbody>{rows}</tbody></table>"


IMG_B = g_metode()
FZ, RG = B["metode"]["fuzzy"], B["metode"]["regex"]
BODY = f"""
<h1>Laporan Pengujian Praproses dan Koreksi Transkrip</h1>
<p class="mut">NAWALA &middot; Proyek Akhir D3 PENS &middot; 25 November 2026 &middot; 20 peserta</p>

<h2>Kesimpulan</h2>
<table style="border:none"><tr>
<td style="border:none;text-align:center"><div style="font-size:22pt;font-weight:700;color:#2e9a5b">{f1(SNR20_2 - SNR20_0)} dB</div>kebisingan berkurang setelah praproses (kejernihan suara {f1(SNR20_0)} &rarr; {f1(SNR20_2)} dB)</td>
<td style="border:none;text-align:center"><div style="font-size:22pt;font-weight:700;color:#6b7488">{f1(STT)}%</div>word error STT saja</td>
<td style="border:none;text-align:center"><div style="font-size:22pt;font-weight:700;color:#2f6fd6">{f1(LLL)}%</div>setelah koreksi LLM (rata-rata 3 kali uji)</td></tr></table>
<ul>
<li><b>Praproses</b> menurunkan kebisingan rata-rata {f1(SNR20_2 - SNR20_0)} dB pada 20 peserta; makin bising audionya, makin sedikit yang dapat dikurangi.</li>
<li><b>LLM paling efektif</b> memperbaiki word error: dari {f1(STT)}% menjadi {f1(LLL)}%, dan {B['metode']['llm']['membaik']} dari 20 peserta membaik. Metode lain tidak lebih baik daripada STT saja; Fuzzy aman dan cepat tetapi perbaikannya kecil.</li>
<li><b>Rekomendasi:</b> lanjutkan pengujian dengan <b>Fuzzy dan LLM</b> (bagian 4).</li></ul>

<h2>1. Peserta dan alur uji</h2>
<p>Uji memakai 20 peserta, masing-masing satu dialog: 10 remaja dan 10 dewasa, masing-masing 5 perempuan dan 5 laki-laki. Tiap peserta membawakan satu dialog perawat-pasien dengan naskah rekaan (tanpa data pasien nyata).</p>
{tabel_data()}
<p><b>Alur:</b> audio &rarr; praproses peredam derau &rarr; pengenalan suara (STT) &rarr; teks &rarr; koreksi dengan Regex, Exact, CSC, Fuzzy, atau LLM &rarr; teks hasil.</p>
<p><b>Ukuran word error:</b> persentase kata bermakna dalam naskah yang <b>tidak tertangkap</b> pada teks hasil. Makin kecil makin baik, dan arahnya sama dengan WER. Kata sambung dan sapaan tidak dihitung, sehingga ukuran ini tidak terpengaruh kalimat tambahan yang diucapkan peserta di luar naskah. Contoh: word error 18% berarti dari 100 kata bermakna, 18 kata salah atau hilang.</p>

<h2>2. Kebisingan pada audio dan hasil praproses</h2>
<p>Dua belas peserta (nomor 7&ndash;10, 12&ndash;15, dan 17&ndash;20) direkam pada empat tingkat kebisingan latar yang diatur, yaitu <b>35, 50, 60, dan 65 dB</b>; setiap tingkat diuji pada dua cara pengambilan (jarak 50 cm dengan suara pasien normal, dan jarak 100 cm dengan suara pasien pelan) dan hasilnya dirata-rata. Delapan peserta lainnya direkam di ruangan biasa yang kebisingannya tidak diukur.</p>
<p>dB (desibel) adalah satuan kerasnya bunyi: makin besar makin bising, dan setiap kenaikan 10 dB terdengar kira-kira dua kali lebih keras. Kejernihan suara (dB, perkiraan dari rekaman) adalah selisih keras suara percakapan dengan kebisingan; kenaikannya sama dengan kebisingan yang berkurang.</p>
{tabel_kebisingan()}
<p>Setelah praproses, word error STT pada 20 peserta tidak berubah berarti: {f1(ERR20_0)}% menjadi {f1(ERR20_2)}%. Pada pasien yang berbicara pelan dari jarak 100 cm dengan kebisingan 60 dB, sebagian besar kata tetap hilang karena memang tidak terdengar.</p>

<h2>3. Hasil koreksi word error</h2>
<p>Lima metode memperbaiki teks hasil STT. Teks yang dikoreksi adalah hasil STT dari audio apa adanya.</p>
{tabel_metode()}
<p><b>Pelatihan dan keadilan uji.</b> Setiap metode diuji sebelum dan sesudah dilatih. Pelatihan memakai pasangan transkrip dan naskah dari skenario lain, bukan dari skenario yang diuji (validasi silang per skenario [8]), sehingga naskah yang diuji tidak pernah dilihat saat pelatihan. LLM dilatih lewat contoh pola salah dengar pada instruksi (bobot model tidak diubah). Semua metode menerima teks yang sama dan dinilai dengan aturan yang sama. <b>LLM dijalankan 3 kali dan angkanya adalah rata-rata 3 kali.</b></p>
<h3>Word error (%) setelah koreksi</h3>
<p>&ldquo;Sebelum dilatih&rdquo; adalah metode versi awal; &ldquo;sesudah dilatih&rdquo; adalah setelah metode belajar dari contoh kesalahan pada skenario lain. Makin kecil word error makin baik.</p>
{tabel_hasil()}
<img src="data:image/png;base64,{IMG_B}" style="width:100%"/>
<p>Dari 20 peserta, word error {B['metode']['llm']['membaik']} peserta turun dengan LLM, {B['metode']['llm']['sama']} tetap sama, dan {B['metode']['llm']['memburuk']} naik. Pelatihan tidak menambah hasil LLM ({f1(LLB)}% sebelum, {f1(LLL)}% sesudah dilatih).</p>
<h3>LLM diuji 3 kali</h3>
{tabel_tiga_jalan()}
<p class="mut">Selisih antar-jalan paling besar hanya {f1(max(RL) - min(RL))} poin.</p>
<h3>Seberapa banyak kata yang dibetulkan dan yang malah dirusak</h3>
<p>Angka berikut adalah jumlah kata, ditotal untuk 20 percakapan (sesudah dilatih; LLM rata-rata 3 kali). <b>Kata salah yang dibetulkan</b> = kata yang tadinya salah ditulis oleh STT dan menjadi benar setelah dikoreksi. <b>Kata benar yang malah jadi salah</b> = kata yang tadinya sudah benar tetapi berubah menjadi salah akibat koreksi. Koreksi yang baik membetulkan banyak kata dan hampir tidak merusak.</p>
{tabel_perubahan()}
<p class="mut">Hijau = kata yang benar, merah = kata yang salah. Contoh kata diambil dari yang paling sering terjadi.</p>
<h3>Menurut kelompok peserta (word error %, sesudah dilatih)</h3>
{tabel_kelompok()}
<h3>Hasil per peserta untuk semua metode</h3>
{tabel_peserta()}
<h3>Contoh perbaikan nyata oleh LLM</h3>
{diffs()}

<h2>4. Rekomendasi pengujian lanjut</h2>
<p><b>Gunakan Fuzzy dan LLM</b> untuk pengujian berikutnya, karena dari lima metode yang diuji hanya keduanya yang hampir tidak merusak dan menunjukkan perbaikan word error (kecil pada Fuzzy, nyata pada LLM):</p>
<ul>
<li><b>LLM</b> adalah metode utama (word error {f1(STT)}% menjadi {f1(LLL)}%). Kekurangannya: butuh jaringan dan sekitar 2 sampai 3 detik per transkrip, sehingga hasilnya harus ditampilkan berdampingan dengan transkrip asli dan disunting perawat.</li>
<li><b>Fuzzy</b> dipakai sebagai cadangan yang cepat dan tanpa jaringan bila LLM tidak tersedia; perbaikannya kecil tetapi hampir tidak merusak.</li>
<li><b>Regex, Exact, dan CSC</b> tidak perlu dilanjutkan: tidak lebih baik daripada STT saja (Regex membetulkan {round(RG['fixed'])} kata tetapi merusak {round(RG['broken'])}).</li></ul>
<p>Praproses tetap dipertahankan karena menurunkan kebisingan; ujinya dilanjutkan di HP pada kondisi paling sulit (pasien pelan dan jauh, kebisingan 60 dB ke atas), dengan HP diletakkan lebih dekat dengan pasien.</p>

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
    out = ROOT / "Dokumentasi/Laporan-Pengujian-Praproses-dan-Koreksi-20-Peserta"
    h = out.with_suffix(".html")
    css = (CSS + ".mut{color:#6b7488}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}"
           ".bad{background:#f6d5d3;color:#a1261e;padding:0 3pt;border-radius:2pt;font-weight:600}.good{background:#d3ecdc;color:#16663b;padding:0 3pt;border-radius:2pt;font-weight:600}"
           "ol.ref{font-size:8.6pt;margin:2pt 0 2pt 16pt}table{font-size:8.6pt}")
    h.write_text(f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Laporan Pengujian Praproses dan Koreksi Transkrip</title><style>{css}</style></head><body>{BODY}</body></html>', encoding="utf-8")
    ok = L.to_pdf(h, out.with_suffix(".pdf"))
    print("PDF:", out.with_suffix(".pdf") if ok else "gagal")
    if ok:
        h.unlink()


main()
