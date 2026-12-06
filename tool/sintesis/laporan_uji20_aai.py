"""Laporan PDF: uji 20 peserta berbeda dengan STT AssemblyAI + metode koreksi beku. Angka dibaca dari analisis.json (python uji20_aai.py analisis).

    python -I tool/sintesis/laporan_uji20_aai.py
Keluaran: Dokumentasi/Laporan-Uji-20-Peserta-AssemblyAI.pdf
"""
import base64, collections, html, io, json, pathlib, sys

import jiwer
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "tool"))
import laporan_hasil_uji as L  # noqa: E402
from laporan_inti import CSS  # noqa: E402
from skor import norm  # noqa: E402

DX = ROOT / "data-penelitian/uji20-aai-20261202"
AN = json.loads((DX / "analisis.json").read_text(encoding="utf-8"))
MET = json.loads((DX / "metode.json").read_text(encoding="utf-8"))
MAN = {e["kode"]: e for e in json.loads((DX / "manifest.json").read_text(encoding="utf-8"))}
P, R = AN["peserta"], AN["ringkas"]
E = html.escape
NAMA = {"regex": "Regex", "exact": "Exact", "csc": "CSC", "fuzzy": "Fuzzy", "llm": "LLM"}
MM = ["regex", "exact", "csc", "fuzzy", "llm"]
WARNA = {"regex": "#d64545", "exact": "#e8892b", "csc": "#8a5cc2", "fuzzy": "#2e9a5b", "llm": "#2f6fd6", "stt": "#9aa3b5"}
SLOT = {"Remaja-pr": "Remaja perempuan", "Remaja-lk": "Remaja laki-laki", "Dewasa-pr": "Dewasa perempuan", "Dewasa-lk": "Dewasa laki-laki"}
TOPIK = {"N01": "Nyeri haid", "N02": "Demam", "N03": "Diare", "N04": "Cemas ujian", "N05": "Batuk berdahak", "N06": "Mual saat hamil", "N07": "Sulit tidur", "N08": "Nyeri lutut",
         "N09": "Mudah lelah", "N10": "Kontrol gula darah", "L01": "Batuk", "L02": "Batuk", "R17": "Batuk", "R18": "Batuk", "L03": "Nyeri perut", "L04": "Nyeri perut",
         "L05": "Obat dan rokok", "P17": "Nyeri perut", "P18": "Obat dan rokok", "P19": "Menarik diri", "P20": "Jatuh atau cedera", "P02": "Nyeri perut", "P03": "Obat dan rokok", "P04": "Menarik diri", "P05": "Jatuh atau cedera", "P07": "Nyeri perut", "P08": "Obat dan rokok", "P09": "Menarik diri", "P10": "Jatuh atau cedera", "L06": "Obat dan rokok", "L10": "Jatuh dan cedera", "L07": "Menarik diri", "L08": "Menarik diri", "L09": "Jatuh dan cedera"}


def f1(x): return f"{x:.1f}".replace(".", ",")
def f2(x): return f"{x:.2f}".replace(".", ",")
def pv(p): return "&lt; 0,001" if p < 0.001 else f"{p:.3f}".replace(".", ",")


def b64(fig):
    b = io.BytesIO(); fig.savefig(b, format="png", dpi=170, bbox_inches="tight"); plt.close(fig)
    return base64.b64encode(b.getvalue()).decode()


import numpy as np
_syn = [d for d in P if d["derau_spl"]]
_B, _A = np.polyfit([d["snr0"] for d in _syn], [d["derau_spl"] for d in _syn], 1)  # kebisingan (dB) dari kejernihan suara, dilatih pada audio yang kebisingannya diketahui
_RES = float(np.std([d["derau_spl"] - (_A + _B * d["snr0"]) for d in _syn]))
_EST = [round(_A + _B * d["snr0"]) for d in P if not d["derau_spl"]]
def kebisingan(d):
    return f"{d['derau_spl']} dB" if d["derau_spl"] else f"&asymp; {round(_A + _B * d['snr0'])} dB (perkiraan)"


S = R["semua"]; STT = S["stt"]["rata"]
N = S["n"]


def warna(x, base):
    d = x - base
    bg = "#e6e9f0" if abs(d) < 0.15 else ("#d3ecdc" if d < 0 else "#f6d5d3")
    return f"<td style='background:{bg}'>{f1(x)}</td>"


def tag_sel(d, lo, hi):
    if lo > 0 or hi < 0:
        return "<span class='good'>lebih baik</span>" if d < 0 else "<span class='bad'>lebih buruk</span>"
    return "<span style='background:#e6e9f0;padding:0 3pt'>sama saja</span>"


# ------------------------------------------------------------------ contoh kata
def contoh(m, maks=6):
    fixed, broken = collections.Counter(), collections.Counter()
    for d in P:
        k = d["kode"]; ref = norm(MAN[k]["acuan"] if d["status_acuan"] != "x" else "")
        # acuan dibaca ulang seperti analisis
        import uji20_aai as U
        ref = norm(U.acuan(k, MAN[k]["kondisi"])[0])
        t0 = MET["entri"][k]["t0"]
        if m == "llm":
            ru = [x for x in MET["entri"][k]["llm_l"] if x.get("model") == AN["model"] and x["status"] == "success"]
            if not ru: continue
            tm = ru[0]["teks"]
        else:
            tm = MET["entri"][k]["metode"][{"regex": "regex_l", "exact": "exact_l", "csc": "csc_l", "fuzzy": "fuzzy_l"}[m]]["teks"]

        def peta(h):
            o = jiwer.process_words(" ".join(ref), " ".join(norm(h)) or "x"); sub = {}; ok = {}
            hw = norm(h)
            for c in o.alignments[0]:
                if c.type == "equal":
                    for i in range(c.ref_end_idx - c.ref_start_idx): ok[c.ref_start_idx + i] = hw[c.hyp_start_idx + i]
                elif c.type == "substitute" and c.ref_end_idx - c.ref_start_idx == c.hyp_end_idx - c.hyp_start_idx:
                    for i in range(c.ref_end_idx - c.ref_start_idx): sub[c.ref_start_idx + i] = hw[c.hyp_start_idx + i]
            return ok, sub
        ok0, sub0 = peta(t0); ok1, sub1 = peta(tm)
        for i in range(len(ref)):
            if i not in ok0 and i in ok1 and i in sub0: fixed[(sub0[i], ref[i])] += 1
            if i in ok0 and i not in ok1 and i in sub1: broken[(ref[i], sub1[i])] += 1
    return fixed.most_common(maks), broken.most_common(maks)


def tabel_contoh():
    rows = ""
    for m in ("llm", "fuzzy"):
        if m not in S["met"]: continue
        fx, br = contoh(m)
        a = ", ".join(f"<span class='bad'>{E(x)}</span> &rarr; <span class='good'>{E(y)}</span>" for (x, y), _ in fx) or "&ndash;"
        b = ", ".join(f"<span class='good'>{E(x)}</span> &rarr; <span class='bad'>{E(y)}</span>" for (x, y), _ in br) or "&ndash;"
        rows += f"<tr><td><b>{NAMA[m]}</b></td><td>{a}</td><td>{b}</td></tr>"
    return ("<table><thead><tr><th>Metode</th><th>Kata yang dibetulkan (salah dengar &rarr; benar)</th><th>Kata yang dirusak (benar &rarr; salah)</th></tr></thead>"
            f"<tbody>{rows}</tbody></table><p class='mut'>Merah = kata salah, hijau = kata benar. Contoh diambil dari yang paling sering terjadi.</p>")


# ------------------------------------------------------------------ tabel & grafik
def tabel_peserta_dasar():
    rows = ""
    for d in P:
        kb = f"{d['derau_spl']} dB" if d["derau_spl"] else "&ndash;"
        rows += (f"<tr><td>{d['no']}</td><td>{SLOT[d['slot']]}</td><td>{TOPIK[d['kode']]}</td><td>{f1(d['durasi'])} dtk</td><td>{kb}</td><td>{f1(d['snr0'])}</td><td>{f1(d['derau0'])}</td></tr>")
    return ("<table><thead><tr><th>No</th><th>Kelompok</th><th>Topik dialog</th><th>Durasi</th><th>Kebisingan latar saat pengambilan (dB)</th><th>Kejernihan suara, SNR (dB)</th><th>Derau pada rekaman (dBFS)</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


def tabel_utama():
    rows = f"<tr style='background:#eef1f8'><td><b>STT saja</b></td><td><b>{f1(STT)}</b> <span class='mut'>({f1(S['stt']['lo'])}&ndash;{f1(S['stt']['hi'])})</span></td><td>&ndash;</td><td>&ndash;</td><td>&ndash;</td><td>&ndash;</td></tr>"
    for m in MM:
        if m not in S["met"]: continue
        v = S["met"][m]
        rows += (f"<tr><td><b>{NAMA[m]}</b></td><td><b>{f1(v['rata'])}</b> <span class='mut'>({f1(v['lo'])}&ndash;{f1(v['hi'])})</span></td>"
                 f"<td>{f2(v['selisih']).replace('-', '&minus;')} <span class='mut'>({f2(v['s_lo']).replace('-', '&minus;')} s.d. {f2(v['s_hi']).replace('-', '&minus;')})</span><br>{tag_sel(v['selisih'], v['s_lo'], v['s_hi'])}</td>"
                 f"<td>{pv(v['p'])} / {pv(v['p_holm'])}</td><td>{v['membaik']} / {v['sama']} / {v['memburuk']}</td><td>{round(v['dibetulkan'])} / {round(v['dirusak'])}</td></tr>")
    return ("<table><thead><tr><th>Metode</th><th>Word error rata-rata % <span style='font-weight:400'>(rentang 95%)</span></th><th>Selisih dari STT saja (poin) <span style='font-weight:400'>(rentang 95%)</span></th>"
            "<th>Nilai p Wilcoxon<br>mentah / sesudah koreksi Holm</th><th>Peserta membaik / sama / memburuk</th><th>Kata dibetulkan / dirusak</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


def g_utama():
    fig, a = plt.subplots(figsize=(7.6, 3.0))
    ks = ["stt"] + [m for m in MM if m in S["met"]]
    val = [STT] + [S["met"][m]["rata"] for m in ks[1:]]
    lo = [STT - S["stt"]["lo"]] + [S["met"][m]["rata"] - S["met"][m]["lo"] for m in ks[1:]]
    hi = [S["stt"]["hi"] - STT] + [S["met"][m]["hi"] - S["met"][m]["rata"] for m in ks[1:]]
    a.bar(range(len(ks)), val, color=[WARNA[k] for k in ks], yerr=[lo, hi], capsize=3, ecolor="#444")
    a.set_xticks(range(len(ks))); a.set_xticklabels(["Tanpa koreksi\n(titik acuan)"] + [NAMA[k] for k in ks[1:]], fontsize=8.5)
    a.set_ylabel("Word error rata-rata (%)", fontsize=9); a.grid(axis="y", alpha=.25)
    for i, v in enumerate(val): a.text(i, v + 0.3, f1(v), ha="center", fontsize=8)
    fig.tight_layout(); return b64(fig)


def g_snr():
    fig, a = plt.subplots(figsize=(7.4, 3.0))
    a.scatter([d["snr0"] for d in P], [d["stt"]["wer"] for d in P], c=WARNA["stt"], s=26, label="STT saja")
    if "llm" in P[0]["met"]:
        a.scatter([d["snr0"] for d in P], [d["met"]["llm"]["wer"] for d in P], c=WARNA["llm"], s=26, marker="^", label="LLM")
    a.set_xlabel("Kejernihan suara (SNR, dB): makin besar makin jernih", fontsize=9); a.set_ylabel("Word error per peserta (%)", fontsize=9)
    a.grid(alpha=.25); a.legend(fontsize=8, frameon=False); fig.tight_layout(); return b64(fig)


def tabel_bin():
    cols = [m for m in MM if m in AN["bin_snr"][0]]
    h = "".join(f"<th>{NAMA[m]}</th>" for m in cols)
    rows = ""
    for b in AN["bin_snr"]:
        rows += f"<tr><td>{b['nama']}</td><td>{b['n']}</td><td>{f1(b['stt'])}</td>" + "".join(warna(b[m], b["stt"]) for m in cols) + "</tr>"
    return f"<table><thead><tr><th>Kejernihan suara</th><th>Peserta</th><th>Tanpa koreksi</th>{h}</tr></thead><tbody>{rows}</tbody></table>"


def tabel_peserta():
    cols = [m for m in MM if m in P[0]["met"]]
    h = "".join(f"<th>{NAMA[m]}</th>" for m in cols)
    rows = ""
    for d in P:
        rows += f"<tr><td>{d['no']}</td><td>{TOPIK[d['kode']]}</td><td>{f1(d['snr0'])}</td><td>{f1(d['stt']['wer'])}</td>" + "".join(warna(d["met"][m]["wer"], d["stt"]["wer"]) for m in cols) + "</tr>"
    return (f"<table><thead><tr><th>No</th><th>Topik</th><th>SNR (dB)</th><th>Tanpa koreksi</th>{h}</tr></thead><tbody>{rows}</tbody></table>"
            "<p class='mut'>Hijau = word error turun (membaik), merah = naik (memburuk), abu-abu = sama. LLM: rata-rata 3 kali jalan.</p>")


def tabel_kelompok():
    rows = ""
    for sl in ("Remaja-pr", "Remaja-lk", "Dewasa-pr", "Dewasa-lk"):
        sub = [d for d in P if d["slot"] == sl]
        rows += (f"<tr><td>{SLOT[sl]}</td><td>{len(sub)}</td><td>{f1(sum(d['stt']['wer'] for d in sub) / len(sub))}</td>"
                 + "".join(warna(sum(d["met"][m]["wer"] for d in sub) / len(sub), sum(d["stt"]["wer"] for d in sub) / len(sub)) for m in MM if m in sub[0]["met"]) + "</tr>")
    return ("<table><thead><tr><th>Kelompok</th><th>Peserta</th><th>Tanpa koreksi</th>" + "".join(f"<th>{NAMA[m]}</th>" for m in MM if m in P[0]["met"]) + f"</tr></thead><tbody>{rows}</tbody></table>")


def tabel_sebelum():
    SB = AN["sebelum_dilatih"]; rows = ""
    for m in ("regex", "exact", "csc", "fuzzy"):
        v = SB[m]; t = S["met"][m]
        rows += (f"<tr><td>{NAMA[m]}</td><td>{f1(v['rata'])}</td><td>{v['dibetulkan']} / {v['dirusak']}</td><td>{f1(t['rata'])}</td><td>{t['dibetulkan']} / {t['dirusak']}</td></tr>")
    return ("<table><thead><tr><th>Metode</th><th>Word error % sebelum dilatih</th><th>Dibetulkan / dirusak</th><th>Word error % sesudah dilatih</th><th>Dibetulkan / dirusak</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


# ------------------------------------------------------------------ kesimpulan berbasis angka
sig_baik = [m for m in MM if m in S["met"] and S["met"][m]["s_hi"] < 0]  # rentang 95% selisih seluruhnya di bawah nol
sig_holm = [m for m in MM if m in S["met"] and S["met"][m]["s_hi"] < 0 and S["met"][m]["p_holm"] < 0.05]
sig_buruk = [m for m in MM if m in S["met"] and S["met"][m]["s_lo"] > 0]
rank = sorted([m for m in MM if m in S["met"]], key=lambda m: S["met"][m]["rata"])
PR = AN["praproses"]
LLM = S["met"].get("llm"); FZ = S["met"].get("fuzzy")
nm_sig = ", ".join(NAMA[m] for m in sig_baik) or "tidak ada metode"
PEMB = AN["pembicara"]
STAT = AN["status_acuan"]
n_draf = STAT.get("DRAF", 0)

KES = (f"<li>Pada 20 peserta berbeda, word error STT AssemblyAI saja rata-rata <b>{f1(STT)}%</b>.</li>")
if LLM:
    KES += (f"<li><b>LLM</b> menurunkannya menjadi <b>{f1(LLM['rata'])}%</b> (selisih {f2(LLM['selisih']).replace('-', '&minus;')} poin, rentang 95% {f2(LLM['s_lo']).replace('-', '&minus;')} s.d. {f2(LLM['s_hi']).replace('-', '&minus;')}): "
            f"{LLM['membaik']} dari {N} peserta membaik, {LLM['sama']} sama, {LLM['memburuk']} memburuk; {round(LLM['dibetulkan'])} kata dibetulkan dan {round(LLM['dirusak'])} dirusak. "
            f"Rentangnya seluruhnya di bawah nol dan nilai p mentah {pv(LLM['p'])}; sesudah koreksi untuk lima perbandingan (Holm) nilai p menjadi {pv(LLM['p_holm'])}, sehingga LLM <b>hampir pasti lebih baik</b>, tetapi peserta yang lebih banyak masih diperlukan untuk memastikannya sesudah koreksi.</li>")
if FZ:
    KES += (f"<li><b>Fuzzy</b> praktis sama dengan STT saja ({f1(FZ['rata'])}%; selisih {f2(FZ['selisih']).replace('-', '&minus;')} poin, rentang 95% {f2(FZ['s_lo']).replace('-', '&minus;')} s.d. {f2(FZ['s_hi']).replace('-', '&minus;')} melewati nol): "
            f"{FZ['dibetulkan']} kata dibetulkan dan {FZ['dirusak']} dirusak. Pada pengujian ini Fuzzy <b>tidak menurunkan word error</b>; hasilnya setara STT saja.</li>")
bur = [m for m in MM if m in S["met"] and S["met"][m]["s_lo"] > 0]
if bur:
    KES += f"<li>Metode yang cenderung menaikkan word error: <b>{', '.join(NAMA[m] + ' (+' + f2(S['met'][m]['selisih']) + ' poin)' for m in bur)}</b> (rentang 95% di atas nol; Exact merusak {S['met']['exact']['dirusak']} kata tanpa membetulkan satu pun).</li>"
KES += "<li>Regex dan CSC nyaris tidak mengubah apa pun pada transkrip AssemblyAI (selisih di bawah 0,2 poin); aturan sederhana hampir tidak menemukan kesalahan yang bisa diperbaiki.</li>"


LLM_S = LLM["ms"] / 1000
FZ_MS = FZ["ms"]
STT_DET = sum(d["stt"]["detik"] for d in P) / len(P)
DUR = sum(d["durasi"] for d in P) / len(P)
KR_N = sum(d["met"]["llm"]["kritis_n"] for d in P)
KR_R = sum(S["met"][m]["kritis_rusak"] for m in S["met"])
SB = AN["sebelum_dilatih"]


from ilustrasi_uji20 import g_alur, g_dulu_sekarang, g_beku, g_bandingkan, g_pasangan, g_skala_snr, g_peta_jalur, g_panel_jalur, g_hasil_ringkas, g_kartu_jalur, g_audio_praproses, g_jalur2  # noqa: E402



KRB = S["met"]["exact"]
PAS = S["pasangan"]
_hp = [x["p_holm"] for x in PAS]
PH = f"{pv(min(_hp))} sampai {pv(max(_hp))}".replace("&lt; 0,001", "0,001")
OLD = {"stt": 18.1, "regex": 18.3, "exact": 18.3, "csc": 18.1, "fuzzy": 18.1, "llm": 13.8}
OLDK = {"regex": (6, 11), "exact": (3, 7), "csc": (1, 1), "fuzzy": (10, 7), "llm": (98, 2)}
_lama = [(OLD[m] - OLD["stt"]) / OLD["stt"] * 100 for m in MM]
_baru = [(S["met"][m]["rata"] - STT) / STT * 100 for m in MM]


def urut(d):
    it = sorted(d.items(), key=lambda kv: round(kv[1], 1))
    out = f"{NAMA[it[0][0]]} ({f1(it[0][1])})"
    for (m0, v0), (m1, v1) in zip(it, it[1:]):
        out += (" = " if round(v0, 1) == round(v1, 1) else " &lt; ") + f"{NAMA[m1]} ({f1(v1)})"
    return out


def mn(x): return x.replace("-", "&minus;")


def waktu(ms):
    return f"{f1(ms / 1000)} dtk" if ms >= 1000 else ("&lt; 1 md" if ms < 1 else f"{f1(ms)} md")


def tabel_metode():
    rows = (f"<tr style='background:#eef1f8'><td><b>Tanpa koreksi</b> <span class='mut'>(titik acuan)</span></td><td><b>{f1(STT)}</b> <span class='mut'>({f1(S['stt']['lo'])}&ndash;{f1(S['stt']['hi'])})</span></td><td>&ndash;</td><td>&ndash;</td></tr>")
    for m in MM:
        v = S["met"][m]
        rows += f"<tr><td><b>{NAMA[m]}</b></td><td><b>{f1(v['rata'])}</b> <span class='mut'>({f1(v['lo'])}&ndash;{f1(v['hi'])})</span></td><td>{round(v['dibetulkan'])} / {v['dirusak']}</td><td>{waktu(v['ms'])}</td></tr>"
    return ("<table><thead><tr><th>Metode koreksi</th><th>Word error rata-rata % <span style='font-weight:400'>(rentang 95%)</span></th><th>Kata dibetulkan / dirusak</th><th>Waktu per transkrip</th></tr></thead>"
            f"<tbody>{rows}</tbody></table><p class='mut'>md = milidetik. &ldquo;Tanpa koreksi&rdquo; hanya titik acuan, bukan pesaing: ia belum dikoreksi, sedangkan kelima metode lain sudah.</p>")


def tabel_pasangan():
    rows = ""
    for x in PAS:
        lab = ("<span class='good'>LLM lebih baik</span>" if x["s_hi"] < 0 else "<span class='bad'>metode lain lebih baik</span>" if x["s_lo"] > 0 else "<span style='background:#e6e9f0;padding:0 3pt'>sama saja</span>")
        rows += (f"<tr><td><b>{NAMA[x['m']]}</b></td><td>{f1(x['pembanding'])}</td><td>{f1(x['llm'])}</td><td>{mn(f2(x['selisih']))} <span class='mut'>({mn(f2(x['s_lo']))} s.d. {mn(f2(x['s_hi']))})</span></td>"
                 f"<td>{x['llm_baik']} / {x['sama']} / {x['llm_buruk']}</td><td>{pv(x['p_holm'])}</td><td>{lab}</td></tr>")
    return ("<table><thead><tr><th>LLM dibanding</th><th>Word error metode lain %</th><th>Word error LLM %</th><th>Selisih LLM dikurangi metode lain (poin) <span style='font-weight:400'>(rentang 95%)</span></th>"
            "<th>Peserta: LLM lebih baik / sama / lebih buruk</th><th>Nilai p (Holm)</th><th>Kesimpulan</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


def tabel_banding():
    rows = f"<tr style='background:#eef1f8'><td><b>Tanpa koreksi</b> (titik acuan)</td><td>{f1(OLD['stt'])}</td><td>&ndash;</td><td>{f1(STT)}</td><td>&ndash;</td></tr>"
    for i, m in enumerate(MM):
        ol = mn(f"{_lama[i]:+.0f}%".replace("+0%", "0%").replace("-0%", "0%"))
        nw = mn(f"{_baru[i]:+.0f}%".replace("+0%", "0%").replace("-0%", "0%"))
        rows += (f"<tr><td><b>{NAMA[m]}</b></td><td>{f1(OLD[m])} <span class='mut'>({OLDK[m][0]} dibetulkan, {OLDK[m][1]} dirusak)</span></td><td>{ol}</td>"
                 f"<td>{f1(S['met'][m]['rata'])} <span class='mut'>({round(S['met'][m]['dibetulkan'])} dibetulkan, {S['met'][m]['dirusak']} dirusak)</span></td><td>{nw}</td></tr>")
    return ("<table><thead><tr><th>Metode</th><th>Uji sebelumnya: word error %</th><th>Perubahan dari tanpa koreksi</th><th>Uji ini: word error %</th><th>Perubahan dari tanpa koreksi</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


H1 = f"Hasil kita: LLM lebih baik dari Fuzzy\n(selisih {f2(PAS[3]['selisih'])} poin; p Holm {pv(PAS[3]['p_holm'])})".replace(".", ",").replace("-", "−")
H2 = f"Hasil kita: LLM lebih baik dari keempat\nmetode lain (p Holm {PH})".replace(".", ",")
H3 = "Belum diuji pada data ini"


def setara(snr):
    if snr >= 30: return "ruangan tertutup yang sunyi (35 dB)"
    if snr >= 20: return "antara ruangan ber-AC (50 dB) dan ruangan sunyi (35 dB)"
    if snr >= 17: return "ruangan tertutup dengan AC atau kipas (50 dB)"
    if snr >= 13.5: return "antara ruangan ber-AC (50 dB) dan ruang tunggu ramai (60 dB)"
    return "ruang tunggu yang ramai (60 dB)"


_acu = {50: [d["snr0"] for d in P if d["derau_spl"] == 50], 35: [d["snr0"] for d in P if d["derau_spl"] == 35], 60: [d["snr0"] for d in P if d["derau_spl"] == 60]}
def rg(db): return f"{min(_acu[db]):.0f}&ndash;{max(_acu[db]):.0f} dB"


def tabel_acuan_db():
    return ("<table><thead><tr><th>Kebisingan latar</th><th>Setara dengan</th><th>Kejernihan suara (SNR) terukur pada audio acuan</th><th>Artinya untuk transkrip</th></tr></thead><tbody>"
            f"<tr><td><b>35 dB</b></td><td>Ruangan tertutup yang sunyi, mis. kamar tidur malam hari atau perpustakaan</td><td>{rg(35)}</td><td>Suara percakapan jauh lebih keras daripada derau; sangat jernih</td></tr>"
            f"<tr><td><b>50 dB</b></td><td>Ruangan tertutup dengan AC atau kipas berdengung, atau hujan rintik</td><td>{rg(50)}</td><td>Derau terdengar, tetapi percakapan masih jelas</td></tr>"
            f"<tr><td><b>60 dB</b></td><td>Ruang tunggu atau ruangan ramai dengan percakapan di sekitar</td><td>{rg(60)}</td><td>Derau cukup mengganggu; suara pasien dapat tenggelam</td></tr>"
            "</tbody></table>")


def tabel_peserta_jelas():
    rows = ""
    for d in P:
        kb = f"{d['derau_spl']} dB" if d["derau_spl"] else "&ndash;"
        rows += f"<tr><td>{d['no']}</td><td>{SLOT[d['slot']]}</td><td>{TOPIK[d['kode']]}</td><td>{f1(d['durasi'])} dtk</td><td>{kb}</td><td><b>{f1(d['snr0'])}</b></td><td>{setara(d['snr0'])}</td></tr>"
    return ("<table><thead><tr><th>No</th><th>Kelompok</th><th>Topik dialog</th><th>Durasi</th><th>Kebisingan latar saat pengambilan</th><th>SNR (dB)</th><th>Kejernihannya setara dengan</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


_IDX = {"Remaja-pr": 0, "Remaja-lk": 1, "Dewasa-pr": 2, "Dewasa-lk": 3}
_TIT = [(d["no"], d["snr0"], _IDX[d["slot"]]) for d in P]
BIN = AN["bin_snr"]
STK = S["stt"]


def tabel_kata_penting():
    rows = (f"<tr style='background:#eef1f8'><td><b>Tanpa koreksi</b> (titik acuan)</td><td>{STK['kritis_benar']} dari {STK['kritis_n']}</td><td>{STK['neg_benar']} dari {STK['neg_n']}</td><td>{STK['ang_benar']} dari {STK['ang_n']}</td><td>&ndash;</td></tr>")
    for m in MM:
        v = S["met"][m]
        rows += f"<tr><td><b>{NAMA[m]}</b></td><td>{round(v['kritis_benar'])} dari {STK['kritis_n']}</td><td>{round(v['neg_benar'])} dari {STK['neg_n']}</td><td>{round(v['ang_benar'])} dari {STK['ang_n']}</td><td>{v['kritis_rusak']}</td></tr>"
    return ("<table><thead><tr><th>Metode</th><th>Kata penting yang benar</th><th>Negasi (tidak, belum, bukan, tanpa, kurang)</th><th>Angka</th><th>Kata penting dirusak</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


CSS_EXTRA = ""


def setara(snr):
    if snr >= 30: return "ruangan tertutup yang sunyi (35 dB)"
    if snr >= 20: return "antara ruangan ber-AC (50 dB) dan ruangan sunyi (35 dB)"
    if snr >= 17: return "ruangan tertutup dengan AC atau kipas (50 dB)"
    if snr >= 13.5: return "antara ruangan ber-AC (50 dB) dan lingkungan ramai (60 dB)"
    return "lingkungan ramai seperti warung kopi (60 dB)"


KB = {35: "35 dB, ruangan sunyi", 50: "50 dB, ruangan ber-AC", 60: "60 dB, lingkungan ramai (warung kopi)"}


def tabel_acuan_db():
    return ("<table><thead><tr><th>Kebisingan latar</th><th>Setara dengan suasana sehari-hari</th><th>Kejernihan suara (SNR) terukur pada audio acuan</th><th>Artinya untuk transkrip</th></tr></thead><tbody>"
            f"<tr><td><b>35 dB</b></td><td><b>Ruangan tertutup yang sunyi</b>: kamar tidur malam hari, perpustakaan</td><td>{rg(35)}</td><td>Suara percakapan jauh lebih keras daripada derau; sangat jernih</td></tr>"
            f"<tr><td><b>50 dB</b></td><td><b>Ruangan tertutup dengan AC atau kipas berdengung</b>, hujan rintik, kantor yang tenang</td><td>{rg(50)}</td><td>Derau terdengar, tetapi percakapan masih jelas</td></tr>"
            f"<tr><td><b>60 dB</b></td><td><b>Lingkungan ramai</b>: warung kopi, ruang tunggu, percakapan biasa di sekitar</td><td>{rg(60)}</td><td>Derau cukup mengganggu; suara pasien dapat tenggelam</td></tr>"
            "</tbody></table>")


def tabel_peserta_jelas():
    rows = ""
    for d in P:
        kb = KB[d["derau_spl"]] if d["derau_spl"] else "&ndash;"
        rows += f"<tr><td>{d['no']}</td><td>{SLOT[d['slot']]}</td><td>{TOPIK[d['kode']]}</td><td>{f1(d['durasi'])} dtk</td><td>{kb}</td><td><b>{f1(d['snr0'])}</b></td><td>{setara(d['snr0'])}</td></tr>"
    return ("<table><thead><tr><th>No</th><th>Kelompok</th><th>Topik dialog</th><th>Durasi</th><th>Kebisingan latar saat pengambilan</th><th>SNR (dB)</th><th>Kejernihannya setara dengan</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")


def ket_snr(snr):
    if snr >= 30: return "sangat jernih"
    if snr >= 20: return "jernih"
    if snr >= 17: return "derau terdengar, percakapan jelas"
    if snr >= 13.5: return "derau cukup terasa"
    return "derau mengganggu"


def kb_setara(snr):
    if snr >= 30: return "setara 35 dB: ruangan tertutup yang sunyi"
    if snr >= 20: return "setara 35 sampai 50 dB: antara ruangan sunyi dan ruangan ber-AC"
    if snr >= 17: return "setara 50 dB: ruangan tertutup dengan AC atau kipas"
    if snr >= 13.5: return "setara 50 sampai 60 dB: antara ruangan ber-AC dan lingkungan ramai"
    return "setara 60 dB: lingkungan ramai (warung kopi)"


KB2 = {35: "35 dB: ruangan tertutup yang sunyi", 50: "50 dB: ruangan tertutup dengan AC atau kipas", 60: "60 dB: lingkungan ramai (warung kopi)"}


def tabel_peserta_jelas():
    rows = ""
    for d in P:
        kb = KB2[d["derau_spl"]] if d["derau_spl"] else kb_setara(d["snr0"]) + " *"
        rows += f"<tr><td>{d['no']}</td><td>{SLOT[d['slot']]}</td><td>{TOPIK[d['kode']]}</td><td>{f1(d['durasi'])} dtk</td><td>{kb}</td><td><b>{f1(d['snr0'])} dB</b>: {ket_snr(d['snr0'])}</td></tr>"
    return ("<table><thead><tr><th>No</th><th>Kelompok</th><th>Topik dialog</th><th>Durasi</th><th>Kebisingan latar</th><th>Kejernihan suara (SNR)</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")

_RATA = {"Tanpa koreksi": S["stt"]["rata"]}
_LO = {"Tanpa koreksi": S["stt"]["lo"]}
_HI = {"Tanpa koreksi": S["stt"]["hi"]}
for _m in MM:
    _RATA[NAMA[_m]] = S["met"][_m]["rata"]; _LO[NAMA[_m]] = S["met"][_m]["lo"]; _HI[NAMA[_m]] = S["met"][_m]["hi"]
_bw = lambda x: f2(x).replace("-", "\u2212")
J1 = dict(judul="JALUR 1: Fuzzy dan LLM", warna="#2e9a5b", fc="#e3f1e8", baris=[
    ("Pertanyaan", "Seberapa jauh LLM lebih akurat daripada Fuzzy, dan apa harganya?"),
    ("Yang diuji", "2 metode (Fuzzy dan LLM) dari 5 sisi: ketepatan, kata dirusak, waktu, kebutuhan jaringan, dan kualitas catatan akhir."),
    ("Hasil sekarang", f"LLM {f1(LLM['rata'])}% lawan Fuzzy {f1(FZ['rata'])}%. LLM butuh jaringan dan {f1(LLM['ms']/1000)} dtk; Fuzzy {f1(FZ['ms'])} md tanpa jaringan."),
    ("Diharapkan", "LLM tetap lebih akurat; Fuzzy tetap lebih cepat."),
    ("Pustaka", "PMF-CEC (2025); Naderi dkk. (2024).")])
J2 = dict(judul="JALUR 2: LLM dengan semua metode", warna="#26417a", fc="#eef2fb", baris=[
    ("Pertanyaan", "Apakah LLM lebih baik daripada semua metode koreksi lain?"),
    ("Yang diuji", "5 metode dalam lingkup STT (Regex, Exact, CSC, Fuzzy, LLM). LLM dibandingkan berpasangan dengan tiap metode lain."),
    ("Hasil sekarang", f"LLM lebih baik dari keempat metode lain (p Holm {PH})."),
    ("Diharapkan", "LLM tetap terbaik pada peserta lebih banyak."),
    ("Pustaka", "Liu & Peng (2019); Fairness Benchmarking ASR (2026).")])
J3 = dict(judul="JALUR 3: tahan terhadap kebisingan (dB)", warna="#e8892b", fc="#fdf1e0", baris=[
    ("Pertanyaan", "Metode koreksi mana yang tetap baik saat kebisingan naik (kejernihan suara turun)?"),
    ("Yang diuji", "5 metode pada tiap tingkat kejernihan suara: apakah urutan metode berubah, dan di titik kejernihan mana masih layak."),
    ("Hasil sekarang", f"Tanpa koreksi lawan LLM: di bawah 15 dB {f1(BIN[0]['stt'])}% lawan {f1(BIN[0]['llm'])}%; 15 sampai 25 dB {f1(BIN[1]['stt'])}% lawan {f1(BIN[1]['llm'])}%; di atas 25 dB {f1(BIN[2]['stt'])}% lawan {f1(BIN[2]['llm'])}%. Pola hubungan dB dengan word error belum jelas (korelasi {f2(AN['spearman']['rho'])}; p {pv(AN['spearman']['p'])})."),
    ("Diharapkan (hipotesis kerja)", "LLM tetap lebih baik pada semua tingkat kejernihan; manfaat metode lain bisa berubah menurut kondisi."),
    ("Dasar pustaka", "Moser dkk. (2025); Chondhekar dkk. (2025); ASR Under Noise (2025); Beyond WER (2026).")])
J4 = dict(judul="JALUR 4: kata klinis penting", warna="#8a5cc2", fc="#f3e8f6", baris=[
    ("Pertanyaan", "Metode koreksi mana yang paling menjaga kata yang menentukan makna: negasi, angka, istilah medis?"),
    ("Yang diuji", "5 metode, dinilai hanya pada kata penting: berapa yang tetap benar, berapa yang dirusak, dan perbedaan antarjenis (negasi, angka, istilah medis, nama obat)."),
    ("Hasil sekarang", f"Dari {STK['kritis_n']} kata penting ({STK['neg_n']} negasi, {STK['ang_n']} angka): tanpa koreksi {STK['kritis_benar']} benar, LLM {round(LLM['kritis_benar'])}, metode lain {round(S['met']['fuzzy']['kritis_benar'])}. LLM membetulkan 1 negasi; tidak ada yang dirusak; {STK['kritis_n'] - STK['kritis_benar']} kata penting masih salah pada STT."),
    ("Diharapkan (hipotesis kerja)", "LLM menjaga atau menambah kata penting dibanding metode lain; sisa kesalahan bersumber dari STT."),
    ("Dasar pustaka", "Ellis dkk. (2026); Moser dkk. (2025); Beyond WER (2026).")])

# ====================================================================== DOKUMEN 1: alasan, peserta, jalur
BODY1 = f"""
<h1>Pengujian 20 Peserta: Alasan, Hasil, dan Jalur Penelitian</h1>
<div class="sub">Pengembangan Aplikasi Mobile untuk Otomatisasi Dokumentasi Percakapan Perawat-Pasien sebagai Pendukung Verifikasi Diagnosis Pasien Menggunakan Speech-to-Text dan Large Language Model &middot; 2 Desember 2026</div>
<div class="cards">
<div class="card"><b>20 orang</b><span>peserta berbeda, satu skenario masing-masing</span></div>
<div class="card"><b>LLM terbaik</b><span>lebih baik dari keempat metode koreksi lain (p Holm {PH})</span></div>
<div class="card"><b>2 jalur utama</b><span>penelitian: Fuzzy dan LLM; LLM dengan semua metode</span></div>
</div>
<p class="mut" style="margin:2pt 0 0"><b>Isi:</b> 1 Latar &middot; 2 Mengapa 20 orang &middot; 3 Cara pengujian &middot; 4 Peserta dan dB &middot; 5 Hasil 20 orang &middot; 6 Jalur penelitian &middot; Lampiran</p>

<h2>1. Latar belakang dan tujuan</h2>
<p><b>Pengamatan.</b> Pada pengamatan awal penulis, sebagian perawat masih <b>menulis catatan dengan tangan</b> setelah selesai bertanya kepada pasien (belum menjadi data penelitian; akan dikonfirmasi lewat observasi di rumah sakit studi kasus). <b>Gagasan:</b> percakapan <b>direkam sebagai audio</b>, lalu aplikasi menyusun catatan yang sudah siap seperti catatan asli perawat; perawat tinggal memeriksa dan menyunting, sehingga <b>alur pemeriksaan lebih cepat</b>.</p>
<img src="data:image/png;base64,{g_alur()}" style="width:98%">
<p><b>Dasar.</b> Dokumentasi memakan 35,3% waktu praktik perawat di 36 rumah sakit (Hendrich dkk., 2008). Pengenalan suara dapat membantu, tetapi hasilnya beragam (Blackley dkk., 2019; Sasseville dkk., 2025). Penelitian umumnya memakai percakapan dokter dan pasien berbahasa Inggris (Tran dkk., 2022); untuk bahasa Indonesia masih sangat sedikit (studi ePuskesmas, 2024). Satu negasi atau angka yang salah dengar bisa membalik makna (Ellis dkk., 2026), sehingga yang diuji adalah <b>metode koreksi mana yang paling baik memperbaiki transkrip</b>.</p>
<p><b>Kontribusi.</b> (1) Aplikasi dokumentasi otomatis dari audio untuk perawat berbahasa Indonesia, tanpa diagnosis oleh AI dan dengan transkrip asli tetap terlihat. (2) Perbandingan metode koreksi pada transkrip yang sama dengan banyak orang berbeda. (3) Temuan metode koreksi yang unggul pada STT modern. Ini bukan klaim pertama menggabungkan STT dan LLM; kontribusinya adalah evaluasi pada tugas, bahasa, dan pengguna tertentu.</p>

<h2>2. Mengapa pengujian diubah dari 1 orang 3 skenario menjadi 20 orang</h2>
<img src="data:image/png;base64,{g_dulu_sekarang()}" style="width:98%">
<p><b>Dulu.</b> Satu orang membawakan tiga skenario, dan metode koreksi disetel pada data yang sama atau tumpang tindih. Di bawah ini alasan mengapa diganti menjadi 20 orang.</p>
<p><b>Mengapa kurang cocok.</b> Penelitian kesehatan umumnya memakai <b>banyak rekaman dari banyak orang</b>: 36 percakapan (Tran dkk., 2022), 500 rekaman medis pada sembilan kondisi derau (Chondhekar dkk., 2025), 99 dialog darurat dengan lima tingkat kebisingan (Moser dkk., 2025). Alasannya, <b>ucapan dari satu orang saling terkait</b> sehingga hasilnya hanya mewakili satu suara (Liu &amp; Peng, 2019), dan pengujian yang baik <b>memisahkan pembicara</b> antara data belajar dan data uji; bila tidak, skor terlalu bagus (Liu dkk., 2023; EMO-SUPERB, 2024; WAXAL, 2026).</p>
<p><b>Mengapa 20 orang dan desibel.</b> Banyak penelitian melaporkan <b>kebisingan dalam dB atau SNR</b>: Moser dkk. memakai lima tingkat SNR, Chondhekar dkk. mencatat kebisingan rumah sakit sering melebihi 40 dB anjuran WHO, dan studi bahasa Sunda dan Jawa menemukan word error naik saat SNR turun (ASR Under Noise, 2025). Satu orang tidak bisa menunjukkan pengaruh dB pada banyak suara, maka dipakai <b>20 orang berbeda (10 remaja, 10 dewasa; perempuan dan laki-laki seimbang), satu skenario apa adanya, dengan dB tercatat per orang</b>. Dua puluh cukup untuk hasil awal karena perekaman manusia dengan persetujuan memakan waktu; selisih kecil memerlukan lebih banyak pembicara (Fairness Benchmarking ASR, 2026).</p>
<img src="data:image/png;base64,{g_beku()}" style="width:92%">
<div class="warn"><b>&ldquo;Dibekukan&rdquo; = pengaturan metode dikunci sebelum diuji.</b> Daftar kata, ambang kemiripan, dan contoh untuk LLM ditetapkan dari <b>data lama</b>, lalu <b>tidak diubah</b> setelah hasil 20 orang terlihat. Ibaratnya ujian: soal tidak boleh dilihat saat belajar; bila metode disetel sambil melihat soal, nilainya tampak bagus tetapi tidak jujur (Raschka, 2018).</div>
<p><b>Mengapa sesama metode koreksi.</b> STT mentah lawan STT dengan LLM seperti membandingkan <b>benang dengan kain jadi</b>: yang satu belum diolah, yang lain sudah. Yang sebanding adalah <b>sesama metode koreksi</b> pada transkrip STT yang sama; STT tanpa koreksi hanya <b>titik acuan</b>.</p>

<h2>3. Cara pengujian</h2>
<table><thead><tr><th style="width:14%">Metode</th><th>Cara kerja</th></tr></thead><tbody>
<tr><td><b>Regex</b></td><td>Mengganti pola salah ketik yang ditulis sebagai aturan (mis. huruf yang berulang).</td></tr>
<tr><td><b>Exact</b></td><td>Mengganti kata salah menjadi benar bila persis ada pada daftar pasangan salah dan benar.</td></tr>
<tr><td><b>CSC</b></td><td>Memilih kata terdekat yang paling masuk akal menurut konteks kalimat (versi sederhana).</td></tr>
<tr><td><b>Fuzzy</b></td><td>Mengganti kata yang mirip istilah medis pada daftar, berdasarkan kemiripan huruf.</td></tr>
<tr><td><b>LLM</b></td><td>Model bahasa (Gemini) yang diminta hanya membetulkan salah dengar, tanpa menambah isi.</td></tr>
</tbody></table>
<ul>
<li><b>STT</b>: AssemblyAI dengan pengaturan seperti di aplikasi (bahasa Indonesia, 2 pembicara). <b>Word error rate (WER)</b>: persentase kata yang salah, hilang, atau tersisip terhadap transkrip acuan; makin kecil makin baik.</li>
<li><b>Dibekukan</b>: metode dilatih dari {AN['model_latih']['semua']['pasangan_latih']} transkrip data lama, skenario yang sama dikeluarkan, lalu diuji pada 20 orang. LLM dijalankan 3 kali per peserta dan dirata-rata.</li>
<li><b>Statistik</b>: LLM dibandingkan dengan tiap metode lain pada peserta yang sama (bootstrap berpasangan untuk rentang 95%, uji Wilcoxon, koreksi Holm untuk empat perbandingan; Holm, 1979; Wilcoxon, 1945).</li>
</ul>

<h2>4. Peserta dan tingkat dB</h2>
<p><b>Apa arti angka dB?</b> <b>Kebisingan latar</b> adalah kerasnya bunyi sekitar saat audio diambil. <b>Kejernihan suara (SNR)</b> adalah selisih kerasnya suara percakapan dengan derau: SNR 33 dB berarti suara percakapan 33 dB lebih keras daripada derau, setara audio yang direkam di ruangan tertutup yang sunyi. Makin besar SNR makin jernih; selisih 10 dB terdengar kira-kira dua kali lebih keras. Tabel berikut mengaitkan angka dengan suasana sehari-hari, memakai 12 audio yang kebisingannya diketahui sebagai acuan.</p>
{tabel_acuan_db()}
<img src="data:image/png;base64,{g_skala_snr(_TIT)}" style="width:98%">
<p class="mut">Angka di dalam lingkaran adalah nomor peserta pada tabel berikut; warna menunjukkan kelompok.</p>
{tabel_peserta_jelas()}
<p class="mut">* Rekaman langsung: kebisingan latar tidak diukur dengan alat, jadi yang tertulis adalah padanan dari SNR terhadap 12 audio acuan; itu bukan ukuran kerasnya bunyi di ruangan aslinya.</p>

<h2 class="pb">5. Hasil 20 orang: audio asli sampai setelah praproses</h2>
<p>Dua puluh orang diuji dengan audio asli (apa adanya), lalu dibandingkan dengan audio setelah praproses peredam derau.</p>
<img src="data:image/png;base64,{g_audio_praproses(PR['snr0'], PR['snr2'], PR['wer0'], PR['wer2'], ['Tanpa koreksi'] + [NAMA[m] for m in MM], [S['stt']['rata']] + [S['met'][m]['rata'] for m in MM], [S['stt']['lo']] + [S['met'][m]['lo'] for m in MM], [S['stt']['hi']] + [S['met'][m]['hi'] for m in MM], [d['stt']['wer'] for d in P], [d['wer_n2'] for d in P], PR['membaik'], PR['memburuk'])}" style="width:98%">
<ul>
<li><b>Audio asli</b>: word error STT {f1(STT)}%. Dari lima metode koreksi, <b>LLM paling baik ({f1(LLM['rata'])}%)</b> dan lebih baik dari keempat metode lain (p Holm {PH}); metode lain hampir sama dengan tanpa koreksi, dan Exact paling buruk ({f1(KRB['rata'])}%).</li>
<li><b>Setelah praproses</b>: kejernihan suara naik dari {f1(PR['snr0'])} menjadi {f1(PR['snr2'])} dB, tetapi word error STT tidak berubah berarti ({f1(PR['wer0'])}% menjadi {f1(PR['wer2'])}%).</li>
</ul>

<h2 class="pb">6. Jalur penelitian dari hasil tersebut</h2>
<p>Semua jalur membandingkan <b>sesama metode koreksi dalam lingkup STT</b>; STT tanpa koreksi hanya titik acuan.</p>
<img src="data:image/png;base64,{g_kartu_jalur([J1, J2])}" style="width:98%">
<img src="data:image/png;base64,{g_jalur2()}" style="width:88%">
<p class="mut"><b>Jalur lain yang juga baik:</b> (3) <b>tahan terhadap kebisingan</b>: metode koreksi mana yang tetap baik saat SNR turun (Moser dkk., 2025; Beyond WER, 2026); (4) <b>kata klinis penting</b>: metode mana yang paling menjaga negasi, angka, dan istilah medis (Ellis dkk., 2026). Pada data ini pola dB dengan word error belum jelas (korelasi {f2(AN['spearman']['rho'])}), dan dari {STK['kritis_n']} kata penting tidak ada yang dirusak oleh metode koreksi apa pun.</p>

<h2>Rujukan</h2>
<ol class="ref">
<li>Hendrich, A., dkk. (2008). A 36-hospital time and motion study. <i>The Permanente Journal</i>, 12(3), 25&ndash;34.</li>
<li>Blackley, S. V., dkk. (2019). Speech recognition for clinical documentation from 1990 to 2018. <i>JAMIA</i>, 26(4), 324&ndash;338.</li>
<li>Sasseville, M., dkk. (2025). The impact of AI scribes on streamlining clinical documentation. <i>Healthcare</i>, 13(12), 1447.</li>
<li>Tran, B. D., dkk. (2022). Automatic speech recognition performance for digital scribe: four engines on 36 primary care conversations. <i>AMIA Annual Symposium</i>, 1072&ndash;1080.</li>
<li>Ellis, Z., dkk. (2026). WER is unaware: assessing how ASR errors distort clinical understanding in patient facing dialogue. <i>arXiv:2511.16544</i>.</li>
<li>Studi ePuskesmas (2024). Using LLM for real-time transcription and summarization of doctor-patient interactions into ePuskesmas in Indonesia. <i>arXiv:2409.17054</i>.</li>
<li>Naderi, M., dkk. (2024). Towards interfacing large language models with ASR systems using confidence measures and prompting. <i>arXiv:2407.21414</i>.</li>
<li>Moser dkk. (2025). Evaluasi enam sistem STT pada 99 dialog darurat medis dengan empat jenis derau dan lima tingkat SNR. <i>PMC12628192</i>.</li>
<li>Chondhekar, S., dkk. (2025). When de-noising hurts: a systematic study of speech enhancement effects on modern medical ASR systems. <i>arXiv:2512.17562</i>.</li>
<li>ASR Under Noise (2025). Exploring robustness for Sundanese and Javanese. <i>arXiv:2509.25878</i>.</li>
<li>Beyond WER (2026). A paired acoustic stress test for ambient clinical scribes. <i>arXiv:2606.05909</i>.</li>
<li>Liu, Z., &amp; Peng, F. (2019). Statistical testing on ASR performance via blockwise bootstrap. <i>arXiv:1912.09508</i>.</li>
<li>Liu, Z., Spence, J., &amp; Prud'hommeaux, E. (2023). Investigating data partitioning strategies for crosslinguistic low-resource ASR evaluation. <i>EACL</i>.</li>
<li>EMO-SUPERB (2024). An in-depth look at speech emotion recognition. <i>arXiv:2402.13018</i>.</li>
<li>WAXAL (2026). A large-scale multilingual African language speech corpus. <i>arXiv:2602.02734</i>.</li>
<li>Raschka, S. (2018). Model evaluation, model selection, and algorithm selection in machine learning. <i>arXiv:1811.12808</i>.</li>
<li>Fairness Benchmarking ASR (2026). Responsible benchmarking of fairness for automatic speech recognition. <i>arXiv:2605.10615</i>.</li>
<li>PMF-CEC (2025). Phoneme-augmented multimodal fusion for context-aware ASR error correction. <i>arXiv:2506.11064</i>.</li>
<li>Holm, S. (1979). A simple sequentially rejective multiple test procedure. <i>Scandinavian Journal of Statistics</i>, 6(2), 65&ndash;70.</li>
<li>Wilcoxon, F. (1945). Individual comparisons by ranking methods. <i>Biometrics Bulletin</i>, 1(6), 80&ndash;83.</li>
</ol>

<h2 class="pb">Lampiran. Hasil per peserta (word error %)</h2>
{tabel_peserta()}
"""

def buat(nama, judul, body):
    out = ROOT / "Dokumentasi" / nama
    h = out.with_suffix(".html")
    css = (CSS + ".mut{color:#6b7488}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}"
           ".bad{background:#f6d5d3;color:#a1261e;padding:0 3pt;border-radius:2pt;font-weight:600}.good{background:#d3ecdc;color:#16663b;padding:0 3pt;border-radius:2pt;font-weight:600}"
           "ol.ref{font-size:8.2pt;margin:2pt 0 2pt 16pt}table{font-size:8.6pt}")
    h.write_text(f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>{judul}</title><style>{css}</style></head><body>{body}</body></html>', encoding="utf-8")
    ok = L.to_pdf(h, out.with_suffix(".pdf"))
    print("PDF:", out.with_suffix(".pdf") if ok else "gagal")
    if ok:
        h.unlink()


buat("Laporan-Uji-20-Peserta-AssemblyAI", "Pengujian 20 Peserta: Alasan, Hasil, dan Jalur Penelitian", BODY1)
