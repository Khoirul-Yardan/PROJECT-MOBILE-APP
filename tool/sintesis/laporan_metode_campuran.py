"""Laporan PDF: uji metode koreksi transkrip pada 20 peserta sesuai revisi dosen (asli bila ada, sintetis bila belum).
Semua angka dibaca dari analisis_metode.json.

    python -I tool/sintesis/analisis_metode_campuran.py --model gemini-3-flash-preview && python -I tool/sintesis/laporan_metode_campuran.py
Keluaran: Dokumentasi/Uji-Metode-Koreksi-Transkrip-Campuran.pdf (laporan sintetis-saja lama tidak ditimpa).
"""
import difflib, html, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "tool"))
import laporan_hasil_uji as L  # noqa: E402
from laporan_inti import CSS  # noqa: E402
from v4_campuran import DATA  # noqa: E402

AN = json.loads((DATA / "analisis_metode.json").read_text(encoding="utf-8"))
A, ROWS = AN["ringkasan"], AN["baris"]
K, P = A["kelompok"], A["pasang"]
MODEL = A["meta"]["model_llm_dianalisis"]
R = json.loads((DATA / "metode.json").read_text(encoding="utf-8"))
META = {m["id"]: m for f in ("meta_asli", "meta_sintetis") for m in json.loads((DATA / f"{f}.json").read_text(encoding="utf-8"))}
E = html.escape
NAMA = {"t0": "Tanpa koreksi", "regex": "Regex", "exact": "Exact", "csc_proxy": "CSC", "fuzzy_v3": "Fuzzy v3", "llm": "LLM"}
MET = ["t0", "regex", "exact", "csc_proxy", "fuzzy_v3", "llm"]


def f1(x): return f"{x:.1f}".replace(".", ",")


def g(gk, m, key):
    return K.get(gk, {}).get(m, {}).get(key)


def val(gk, m, key, suf=""):
    v = g(gk, m, key)
    return "belum terukur" if v is None else f1(v) + suf


def n_of(gk, m):
    a = K.get(gk, {}).get(m)
    return a["n"] if a else 0


# ---- susunan 20 peserta ----
SLOTS = [("Remaja", "perempuan", "pr"), ("Remaja", "laki-laki", "lk"), ("Dewasa", "perempuan", "pr"), ("Dewasa", "laki-laki", "lk")]
PES = {(p["slot"], p["kode"]): p for p in A["peserta"]}


def susunan():
    rows = ""
    tot = {"asli": 0, "pengganti": 0}
    for kel, jkl, jk in SLOTS:
        slot = f"{kel}-{jk}"
        ps = [p for p in A["peserta"] if p["slot"] == slot]
        cell = []
        for p in ps:
            tot[p["peran"]] += 1
            m = META[p["id"]]
            tag = "ASLI" if p["peran"] == "asli" else "SINTETIS"
            cell.append(f"<span class='{'good' if p['peran'] == 'asli' else 'bad2'}'>{tag}</span> {p['kode']} {E(m['topik'].replace('-', ' '))}")
        rows += f"<tr><td><b>{kel} {jkl}</b></td><td>{len(ps)}/5</td><td>{sum(p['peran'] == 'asli' for p in ps)} asli + {sum(p['peran'] != 'asli' for p in ps)} sintetis</td><td>{'<br>'.join(cell)}</td></tr>"
    return (f"<table><thead><tr><th>Kelompok (revisi dosen)</th><th>Terisi</th><th>Sumber</th><th>Peserta</th></tr></thead><tbody>{rows}</tbody>"
            f"<tfoot><tr><td colspan=4><b>Total {tot['asli'] + tot['pengganti']} peserta: {tot['asli']} rekaman asli + {tot['pengganti']} sintetis pengganti.</b></td></tr></tfoot></table>")


def tabel_peserta():
    rows = ""
    for p in A["peserta"]:
        m = META[p["id"]]
        t0, fz, ll = p.get("t0"), p.get("fuzzy_v3"), p.get("llm")
        asli = p["peran"] == "asli"
        pakai_wer = (not asli) or p["kode"].startswith("L")
        def c(x):
            if not x: return "<td>-</td>"
            return f"<td>{f1(x['wer'])}</td><td>{f1(x['isi'])}</td>"
        rows += (f"<tr><td>{p['slot'].replace('-pr', ' P').replace('-lk', ' L')}</td><td>{p['kode']}</td><td>{'ASLI' if asli else 'SINTETIS 35 dB'}</td><td>{E(m['topik'].replace('-', ' '))}</td>"
                 f"{c(t0)}{c(fz)}{c(ll) if ll else '<td colspan=2>belum terukur</td>'}<td>{'ya' if pakai_wer else 'tidak'}</td></tr>")
    return ("<table><thead><tr><th>Kelompok</th><th>Kode</th><th>Sumber</th><th>Topik</th><th>WER tanpa koreksi</th><th>Kata isi</th><th>WER Fuzzy</th><th>Kata isi</th><th>WER LLM</th><th>Kata isi</th><th>WER valid?</th></tr></thead>"
            f"<tbody>{rows}</tbody></table><p class='mut'>P = perempuan, L = laki-laki. \"WER valid\" = ya bila ucapan mengikuti naskah (sintetis, L01, L02). Pada N01&ndash;N06 pemeran berimprovisasi, jadi kolom WER-nya jangan dipakai; baca kolom kata isi.</p>")


def tabel(gk_prefix, n, kondisi, fokus):
    """fokus: 'wer' atau 'isi'. kondisi: nama kondisi atau '-'."""
    gk = f"{gk_prefix}|{kondisi}|{n}"
    rows = ""
    for m in MET:
        a = K.get(gk, {}).get(m)
        if not a:
            rows += f"<tr><td>{NAMA[m]}</td><td colspan=6>belum terukur</td></tr>"; continue
        rows += (f"<tr><td>{NAMA[m]}</td><td>{f1(a['wer'])}</td><td>{f1(a['isi_recall'])}</td><td>{f1(a['kritis_recall'])}</td>"
                 f"<td>+{a['isi_fixed']:.0f} / -{a['isi_broken']:.0f}</td><td>{f1(a['diubah'])}</td><td>{a['n']}</td></tr>")
    return ("<table><thead><tr><th>Metode</th><th>WER (%)</th><th>Kata isi tertangkap (%)</th><th>Angka dan negasi (%)</th><th>Kata isi diperbaiki / dirusak</th>"
            f"<th>Kata diubah per rekaman</th><th>n</th></tr></thead><tbody>{rows}</tbody></table>")


def tabel_kondisi(kk, n):
    rows = ""
    for m in MET:
        td = "".join(f"<td>{val(f'{kk}|{c}|{n}', m, 'wer')}</td>" for c in ("D35", "D50", "D60", "semua"))
        rows += f"<tr><td>{NAMA[m]}</td>{td}<td>{n_of(f'{kk}|semua|{n}', m)}</td></tr>"
    return f"<table><thead><tr><th>Metode</th><th>35 dB</th><th>50 dB</th><th>60 dB</th><th>Semua</th><th>n</th></tr></thead><tbody>{rows}</tbody></table>"


def contoh(kode, n="N0"):
    e = next(v for k, v in R.items() if not k.startswith("_") and v["kode"] == kode and v["n"] == n)
    ll = [x for x in e["llm"] if x["status"] == "success" and x.get("model", "gemini-3.5-flash") == MODEL]
    out = []
    for nm, teks in (("Fuzzy v3", e["metode"]["fuzzy_v3"]["teks"]), (f"LLM ({MODEL}, jalan pertama)", ll[0]["teks"] if ll else None), ("CSC", e["metode"]["csc_proxy"]["teks"])):
        if not teks:
            continue
        a, b = e["t0"].split(), teks.split()
        d = [(" ".join(a[i1:i2]), " ".join(b[j1:j2])) for t, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b).get_opcodes() if t != "equal"]
        lis = "".join(f"<li><span class='bad'>{E(x or '(kosong)')}</span> &rarr; <span class='good'>{E(y or '(dihapus)')}</span></li>" for x, y in d[:7])
        out.append(f"<p><b>{nm}</b>: {len(d)} perubahan{' (7 pertama)' if len(d) > 7 else ''}</p><ul>{lis}</ul>")
    return "".join(out)


s_llm = A["status_llm"]
ok_llm, tot_llm = s_llm.get("success", 0), sum(s_llm.values())
n_asli_all = sum(1 for p in A["peserta"] if p["peran"] == "asli")
llm_ai = n_of("asli-improv|-|N0", "llm")
llm_an = n_of("asli-naskah|-|N0", "llm")
llm_pg = n_of("pengganti|semua|N0", "llm")
llm_ps = n_of("pasangan|semua|N0", "llm")
lengkap = llm_ai == 6 and llm_an == 2 and llm_pg == 36 and llm_ps == 18
status_llm_txt = (f"LLM ({E(MODEL)}): {ok_llm} dari {tot_llm} panggilan berhasil. Terukur pada: asli N01&ndash;N06 {llm_ai}/6, asli L01&ndash;L02 {llm_an}/2, "
                  f"sintetis pengganti {llm_pg}/36, sintetis pasangan {llm_ps}/18 rekaman. " + ("Semua masukan terukur." if lengkap else "Sisanya belum terukur karena kuota atau gangguan layanan; lihat bagian 7."))

BODY = f"""
<h1>Uji Metode Koreksi Transkrip pada 20 Peserta: Rekaman Asli dan Sintetis Pengganti</h1>
<p class="mut">25 November 2026 &middot; lanjutan K-029, K-031 &middot; Claude Code &middot; Proyek NAWALA</p>
<div class="guide"><b>Ringkasan.</b> Susunan peserta mengikuti revisi dosen: 10 remaja dan 10 dewasa, masing-masing 5 perempuan dan 5 laki-laki (20 peserta). Slot yang sudah punya <b>rekaman asli</b> memakai rekaman itu
(8 peserta); slot yang belum direkam diisi <b>sintetis</b> (12 peserta). Lima metode koreksi (Regex, Exact, CSC, Fuzzy v3, LLM) diuji pada transkrip Whisper lokal, versi <i>sebelum dilatih</i>.
Data asli dan sintetis selalu dipisah pada tabel dan tidak digabung menjadi satu angka.</div>

<h2>1. Susunan 20 peserta</h2>
{susunan()}
<p>Rekaman asli: N01&ndash;N06 (naskah baru, <i>NASKAH-PERCAKAPAN-10-PASIEN.pdf</i>), L01 (suara dari video WhatsApp, naskah lama no.1, pasien laki-laki dewasa), L02 (rekaman 16 &ldquo;Remaja Batuk tenang&rdquo;, naskah lama no.2).
Jenis kelamin pemeran L02 tidak tercatat; diduga laki-laki karena median nada suara 117 Hz (L01 laki-laki: 137 Hz; N01 perempuan: 284 Hz). <b>Mohon dikonfirmasi</b>; bila perempuan, slot Remaja laki-laki berisi 0 asli.
Sintetis pengganti: N07&ndash;N10 (Dewasa perempuan, naskah baru) dan L03&ndash;L10 (laki-laki, naskah lama v5 no.3&ndash;10, suara TTS jawa/sunda dengan variasi nada).
Sintetis N01&ndash;N06 tetap dibuat sebagai <b>pembanding berpasangan</b> (naskah sama dengan rekaman asli) dan <b>tidak dihitung</b> dalam 20 peserta.</p>

<h2>2. Data, berkas, dan cara uji</h2>
<ul>
<li>Berkas: <code>audio/asli/</code> (m4a/aac/mp3; turunan WAV 16 kHz di <code>wav16k/</code>, praproses di <code>praproses/</code>) dan <code>audio/sintetis/</code> (<code>wav/</code>, <code>praproses/</code>). Penamaan: <code>kode-jenis-kelompok-jk-topik[-kondisi]</code>, mis. <code>L01-asli-dewasa-lk-batuk-dari-video</code>.</li>
<li>Suara video dikonversi menjadi audio terpisah: <code>L01-asli-dewasa-lk-batuk-dari-video.mp3</code> (dan m4a tanpa re-encode); yang diuji hanya 0&ndash;104,7 detik (percakapan), setelah itu obrolan kru.</li>
<li>STT: Whisper <code>large-v3-turbo</code> lokal; N0 = audio apa adanya, N2 = praproses aplikasi. L01 memakai VAD karena tanpa VAD 30 detik pertama hilang. Sintetis: derau 35, 50, 60 dB SPL.</li>
<li>LLM: {E(MODEL)}, prompt <code>koreksi_llm_v1</code> tidak berubah, 3 jalan per rekaman asli dan 1 jalan per rekaman sintetis bila kuota harian tersedia. {status_llm_txt}</li>
<li>Pagar: percakapan perawat-pasien saja; data fiktif; LLM hanya memperbaiki salah dengar; transkrip asli tetap disimpan.</li>
</ul>
<div class="guide"><b>Cara membaca metrik.</b><ul>
<li><b>WER</b> = persen kata salah terhadap naskah (makin kecil makin baik). Valid bila ucapan mengikuti naskah: sintetis, L01, L02.</li>
<li>Pada <b>N01&ndash;N06</b> pemeran berimprovisasi (transkrip 1,63 kali lebih panjang dari naskah), sehingga WER-nya tidak dipakai. Gantinya <b>kata isi naskah yang tertangkap</b> (tidak terpengaruh kalimat tambahan) serta <b>angka dan negasi</b>.</li>
<li>&ldquo;Diperbaiki / dirusak&rdquo; = kata isi naskah yang semula salah lalu benar, dan sebaliknya.</li></ul></div>

<h2>3. Hasil per peserta (20 peserta)</h2>
{tabel_peserta()}

<h2>4. Hasil rekaman ASLI</h2>
<h3>4a. N01&ndash;N06 (pemeran berimprovisasi), audio apa adanya (N0)</h3>
{tabel("asli-improv", "N0", "-", "isi")}
<h3>4b. N01&ndash;N06, audio berpraproses (N2)</h3>
{tabel("asli-improv", "N2", "-", "isi")}
<h3>4c. L01 dan L02 (pemeran mengikuti naskah), N0</h3>
{tabel("asli-naskah", "N0", "-", "wer")}
<h3>4d. L01 dan L02, N2</h3>
{tabel("asli-naskah", "N2", "-", "wer")}
<h3>Contoh perubahan nyata</h3>
<p><b>N01</b></p>{contoh("N01")}
<p><b>L02</b></p>{contoh("L02")}

<h2>5. Hasil SINTETIS pengganti (12 peserta, 36 rekaman): WER terhadap naskah (%)</h2>
<h3>N0</h3>{tabel_kondisi("pengganti", "N0")}
<h3>N2</h3>{tabel_kondisi("pengganti", "N2")}

<h2>6. Pembanding berpasangan: sintetis N01&ndash;N06 (di luar 20 peserta)</h2>
<p>Naskah sama dengan rekaman asli N01&ndash;N06, tetapi ucapan sintetis mengikuti naskah persis, sehingga WER valid. Hanya untuk melihat perbedaan perilaku metode pada data bersih dibanding rekaman manusia.</p>
<h3>N0</h3>{tabel_kondisi("pasangan", "N0")}

<h2>7. Temuan dan batasan</h2>
<ul>
<li><b>Rekaman asli:</b> kata isi naskah yang tertangkap tanpa koreksi {val("asli-improv|-|N0", "t0", "isi_recall", "%")}; Regex/Exact {val("asli-improv|-|N0", "regex", "isi_recall", "%")}; Fuzzy v3 {val("asli-improv|-|N0", "fuzzy_v3", "isi_recall", "%")};
CSC {val("asli-improv|-|N0", "csc_proxy", "isi_recall", "%")} (merusak); LLM {val("asli-improv|-|N0", "llm", "isi_recall", "%")} (n = {llm_ai}).</li>
<li><b>Regex, Exact, Fuzzy v3</b> nyaris tidak mengubah apa pun (0,2&ndash;1 kata per rekaman): aman tetapi dampak kecil. <b>CSC merusak</b> di semua kelompok, konsisten dengan K-029.</li>
<li><b>Praproses (N2)</b> tidak membuat transkrip atau koreksi lebih baik dibanding N0.</li>
<li><b>Sintetis lebih mudah daripada manusia:</b> WER sintetis pengganti tanpa koreksi {val("pengganti|semua|N0", "t0", "wer", "%")} dibanding {val("asli-naskah|-|N0", "t0", "wer", "%")} pada L01&ndash;L02 (dua rekaman manusia yang mengikuti naskah). Sintetis tidak boleh dipakai sebagai pengganti angka rekaman asli, hanya pelengkap slot.</li>
<li><b>LLM:</b> {status_llm_txt}</li>
<li>Batasan: hanya 8 dari 20 peserta asli; kondisi rekaman asli tak terkalibrasi; WER asli yang valid untuk N01&ndash;N06 menunggu acuan manual (<code>acuan-manual/</code>, status DIVERIFIKASI); Whisper lokal, bukan AssemblyAI; versi sebelum dilatih; model LLM berbeda dari K-029 sehingga angkanya tidak boleh digabung.</li>
</ul>
<p><b>Mengulang:</b> <code>python -I tool/sintesis/uji_metode_campuran.py --model {E(MODEL)}</code> (hanya melanjutkan panggilan yang belum berhasil; kunci Gemini dibaca dari variabel lingkungan <code>GEMINI_API_KEY</code>, tidak disimpan), lalu <code>analisis_metode_campuran.py --model {E(MODEL)}</code> dan <code>laporan_metode_campuran.py</code>.</p>
"""


def main():
    out = ROOT / "Dokumentasi/Uji-Metode-Koreksi-Transkrip-Campuran"
    h = out.with_suffix(".html")
    css = (CSS + ".mut{color:#6b7488}.bad{background:#f6d5d3;color:#a1261e;padding:0 3pt;border-radius:2pt}.bad2{background:#fde7c8;color:#8a4b00;padding:0 3pt;border-radius:2pt;font-size:8pt;font-weight:700}"
           ".good{background:#d3ecdc;color:#16663b;padding:0 3pt;border-radius:2pt;font-size:8pt;font-weight:700}.guide{background:#eef3fb;border:1px solid #c9d6ee;border-radius:5pt;padding:6pt 10pt;margin:6pt 0;font-size:9.2pt}"
           "table{font-size:8.6pt}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}")
    h.write_text(f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Uji Metode Koreksi Transkrip, 20 Peserta</title><style>{css}</style></head><body>{BODY}</body></html>', encoding="utf-8")
    ok = L.to_pdf(h, out.with_suffix(".pdf"))
    print("PDF:", out.with_suffix(".pdf") if ok else "gagal")
    if ok:
        h.unlink()


main()
