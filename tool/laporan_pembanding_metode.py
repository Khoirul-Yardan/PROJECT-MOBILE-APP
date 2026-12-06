"""Laporan PDF: uji metode koreksi pembanding (regex, exact, CSC-proxy) vs Fuzzy dan LLM.

    python tool/laporan_pembanding_metode.py

Offline: membaca data-penelitian/uji-pembanding-metode-20261118/hasil.json. Semua WER dihitung ulang dari
teks dan HARUS cocok dengan angka tersimpan. Keluaran: Dokumentasi/Laporan-Uji-Metode-Pembanding.pdf
(sumber HTML di Dokumentasi/sumber/uji-pembanding/laporan.html).
"""
import base64
import html as H
import io
import json
import statistics as st
import sys
from pathlib import Path

sys.argv = sys.argv[:1]
from laporan_data_asli import align  # noqa: E402
import metode_koreksi as M  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data-penelitian/uji-pembanding-metode-20261118/hasil.json'
SRC = ROOT / 'Dokumentasi/sumber/uji-pembanding'
PDF = ROOT / 'Dokumentasi/Laporan-Uji-Metode-Pembanding.pdf'
KODE = ['t0', 'regex', 'exact', 'csc_proxy', 'fuzzy', 'llm']
NAMA = {'t0': 'Tanpa koreksi', 'regex': 'Regex', 'exact': 'Exact matching', 'csc_proxy': 'CSC-proxy', 'fuzzy': 'Fuzzy', 'llm': 'LLM (Claude via Mastra)'}
WARNA = {'t0': '#8a99a3', 'regex': '#b9a37a', 'exact': '#b9a37a', 'csc_proxy': '#b9a37a', 'fuzzy': '#d98c1f', 'llm': '#2563a8'}
COND = {'C0': 'tenang', 'C1': 'kipas/AC', 'C2': 'jauh dan pelan'}
VAR = {'raw': 'asli', 'praproses': 'praproses'}


def f1(v):
    return f'{v:.2f}'.replace('.', ',')


def f0(v):
    return f'{v:,.0f}'.replace(',', '.')


def e(s):
    return H.escape(str(s))


def load():
    h = json.loads(DATA.read_text(encoding='utf-8'))
    cek = 0
    for sc, r in h['rekaman'].items():
        for var, v in r['var'].items():
            ref = v['ref']
            for k, x in v['metode'].items():
                assert abs(align(ref, x['teks'])['wer'] - x['wer']) < 1e-9, (sc, var, k)
                cek += 1
            for x in v['llm']:
                if x['status'] == 'success':
                    assert abs(align(ref, x['teks'])['wer'] - x['wer']) < 1e-9, (sc, var, 'llm')
                    cek += 1
    assert h['aturan_sha256'] == M.rules_sha256(), 'aturan regex/exact berubah setelah dibekukan'
    return h, cek


def inputs(h):
    for sc, r in sorted(h['rekaman'].items()):
        for var, v in r['var'].items():
            yield sc, r, var, v


def wer_rows(h):
    rows = []
    for sc, r, var, v in inputs(h):
        row = {k: v['metode'][k]['wer'] for k in KODE if k != 'llm'}
        ok = [x for x in v['llm'] if x['status'] == 'success']
        row['llm'] = st.mean(x['wer'] for x in ok)
        rows.append((sc, r, var, v, row, [x['wer'] for x in ok]))
    return rows


def totals(h):
    T = {}
    for k in KODE:
        T[k] = {'diperbaiki': 0, 'dirusak': 0, 'kritis_salah': 0, 'kritis_dirusak': 0, 'ms': [], 'n': 0}
    for sc, r, var, v in inputs(h):
        for k in KODE:
            xs = [v['metode'][k]] if k != 'llm' else [x for x in v['llm'] if x['status'] == 'success']
            for x in xs:
                t = T[k]
                t['diperbaiki'] += x.get('diperbaiki', 0)
                t['dirusak'] += x.get('dirusak', 0)
                t['kritis_salah'] += x.get('kritis_salah', x.get('kritis_salah_t0', 0))
                t['kritis_dirusak'] += x.get('kritis_dirusak', 0)
                t['ms'].append(x['ms'] or 0)
                t['n'] += 1
    return T


def chart(mean):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.4, 2.7), dpi=170)
    names = [NAMA[k].replace(' (Claude via Mastra)', '\n(Claude)') for k in KODE]
    bars = ax.bar(names, [mean[k] for k in KODE], color=[WARNA[k] for k in KODE], width=.62)
    for b, k in zip(bars, KODE):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + .25, f1(mean[k]) + '%', ha='center', fontsize=8, fontweight='bold')
    ax.set_ylabel('Rata-rata WER (%)', fontsize=8)
    ax.set_ylim(0, max(mean.values()) * 1.25)
    ax.tick_params(labelsize=7.5)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.axhline(mean['t0'], color='#8a99a3', lw=.8, ls='--')
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format='png')
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


CSS = """@page{size:A4;margin:0}*{box-sizing:border-box}
body{font-family:"Segoe UI",Arial,sans-serif;color:#243744;margin:0;font-size:11px;line-height:1.5}
.page{width:210mm;height:297mm;padding:13mm 15mm;position:relative;page-break-after:always;overflow:hidden}
.page:last-child{page-break-after:auto}
.kicker{color:#17766b;font-size:9.5px;font-weight:700;letter-spacing:1.5px;margin-bottom:6px}
h1{font-size:24px;line-height:1.15;margin:0 0 6px;letter-spacing:-.4px}h1.s{font-size:20px}
h2{font-size:14px;color:#244e57;margin:14px 0 5px}h3{font-size:12px;margin:8px 0 3px}
p{margin:4px 0}.lead{font-size:12px;color:#5d6e78;margin:0 0 8px}.sub{font-size:10px;color:#5d6e78}
table{width:100%;border-collapse:collapse;font-size:9.6px;line-height:1.4;margin:6px 0}
th{background:#233f50;color:#fff;padding:5px 7px;text-align:left}td{padding:5px 7px;border-bottom:1px solid #dbe4e6;vertical-align:top}
td.r,th.r{text-align:right}
tr.hl td{background:#eaf4f0;font-weight:600}
.ok{border-left:4px solid #237b6b;background:#eaf4f0;padding:7px 11px;margin:8px 0}
.note{border-left:4px solid #c99b3b;background:#fbf5e8;padding:7px 11px;margin:8px 0;font-size:10.4px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:10px}.card{border:1px solid #d5e0e3;border-radius:8px;padding:8px 11px}
.fz{background:#fbf5e8;border-color:#e6d3a3}.ll{background:#e9f3fb;border-color:#b5d3ea}
.flow{display:flex;align-items:stretch;gap:4px;margin:6px 0}
.flow div{flex:1;background:#eef3f5;border:1px solid #d5e0e3;border-radius:6px;padding:5px 8px;font-size:10px}
.flow b{display:block;color:#244e57}.flow i{align-self:center;font-style:normal;color:#647680}
ul{margin:3px 0;padding-left:17px}li{margin:2px 0}
img{width:100%}
.refs{font-size:8.6px;line-height:1.35;color:#4d5f6a}.refs p{margin:2px 0}
footer{position:absolute;bottom:8mm;left:15mm;right:15mm;border-top:1px solid #cfd9df;padding-top:5px;display:flex;justify-content:space-between;font-size:8.5px;color:#647680}"""


def foot(n, total):
    return f'<footer><span>NAWALA · Laporan uji metode koreksi pembanding</span><span>18 November 2026 · {n} / {total}</span></footer>'


def build(h, cek):
    rows = wer_rows(h)
    mean = {k: st.mean(r[4][k] for r in rows) for k in KODE}
    T = totals(h)
    n_llm = T['llm']['n']
    llm_fix = T['llm']['diperbaiki'] / n_llm
    t0_krit = sum(v['metode']['t0']['kritis_salah_t0'] for _, _, _, v in inputs(h))
    t0_ref_krit = sum(v['metode']['t0']['kritis_total'] for _, _, _, v in inputs(h))
    llm_krit = T['llm']['kritis_salah'] / n_llm
    ms = {k: st.mean(T[k]['ms']) for k in KODE}
    korp = h['korpus_csc']
    n_exact, n_regex = len(M.EXACT_PAIRS), len(M.REGEX_RULES)

    # tabel WER
    tw = ['<table><tr><th>Rekaman</th><th>Audio</th><th class="r">Kata acuan</th>' + ''.join(f'<th class="r">{e(NAMA[k]).replace(" (Claude via Mastra)", "")}</th>' for k in KODE) + '</tr>']
    for sc, r, var, v, row, _ in rows:
        tw.append(f'<tr><td>{sc} ({COND[r["kondisi"]]})</td><td>{VAR[var]}</td><td class="r">{v["metode"]["t0"]["N"]}</td>'
                  + ''.join(f'<td class="r">{f1(row[k])}%</td>' for k in KODE) + '</tr>')
    tw.append('<tr class="hl"><td colspan="3">Rata-rata 6 masukan</td>' + ''.join(f'<td class="r">{f1(mean[k])}%</td>' for k in KODE) + '</tr></table>')

    # tabel dampak
    td = ['<table style="table-layout:fixed"><colgroup><col style="width:19%"><col style="width:27%"><col style="width:17%"><col style="width:25%"><col style="width:12%"></colgroup><tr><th>Metode</th><th class="r">Kata diperbaiki</th><th class="r">Kata benar dirusak</th><th class="r">Salah pada angka/negasi</th><th class="r">Waktu</th></tr>']
    for k in KODE:
        t = T[k]
        if k == 'llm':
            fx = f'{f1(t["diperbaiki"] / n_llm)} per panggilan (total {t["diperbaiki"]}/{n_llm})'
            br = f'{t["dirusak"]} (dari {n_llm} panggilan)'
            kr = f'{f1(llm_krit)} per panggilan (tanpa koreksi {f1(t0_krit / 6)})'
            wk = f'{f1(ms[k] / 1000)} detik'
        else:
            fx, br, kr = t['diperbaiki'], t['dirusak'], t['kritis_salah']
            wk = '-' if k == 't0' else (f'{ms[k]:.1f} ms'.replace('.', ','))
        td.append(f'<tr><td>{e(NAMA[k])}</td><td class="r">{fx}</td><td class="r">{br}</td><td class="r">{kr}</td><td class="r">{wk}</td></tr>')
    td.append('</table>')

    # contoh
    def contoh(k, kind, n=5):
        out, seen = [], set()
        for sc, r, var, v, *_ in rows:
            for a in v['metode'][k]['contoh_' + kind]:
                key = tuple(a)
                if key not in seen:
                    seen.add(key)
                    out.append(key)
        return out[:n]

    def fmt_fix(items):
        return ', '.join(f'“{e(b)}” → “{e(a)}”' for a, b in items) or '—'

    def fmt_bad(items):
        return ', '.join(f'“{e(a)}” → “{e(b)}”' for a, b in items) or '—'

    llm_fix_ex = []
    for sc, r, var, v, *_ in rows:
        for x in v['llm']:
            for a, b in x.get('contoh_diperbaiki', []):
                if (a, b) not in llm_fix_ex:
                    llm_fix_ex.append((a, b))
    fzk, llk = T['fuzzy'], T['llm']
    spl = h['llm']
    pages = 5

    p1 = f"""<section class="page"><div class="kicker">LAPORAN PENGUJIAN · NAWALA</div>
<h1>Uji metode koreksi pembanding<br>Regex, Exact matching, CSC, Fuzzy, dan LLM</h1>
<p class="lead">Pembanding untuk memastikan pilihan Fuzzy dan LLM pada koreksi hasil STT percakapan perawat–pasien.</p>
<div class="ok"><b>Ringkasan hasil (3 rekaman, 6 masukan):</b>
<ul>
<li>Rata-rata WER: tanpa koreksi <b>{f1(mean['t0'])}%</b>, regex {f1(mean['regex'])}%, exact {f1(mean['exact'])}%, CSC-proxy {f1(mean['csc_proxy'])}%, <b>Fuzzy {f1(mean['fuzzy'])}%</b>, <b>LLM {f1(mean['llm'])}%</b>. Makin kecil makin baik.</li>
<li>Hanya <b>Fuzzy</b> dan <b>LLM</b> memperbaiki cukup banyak kata tanpa merusak satu kata benar pun (Fuzzy {fzk['diperbaiki']} kata diperbaiki, 0 dirusak; LLM rata-rata {f1(llm_fix)} kata per panggilan, 0 dirusak).</li>
<li><b>Regex</b> dan <b>exact</b> aman tetapi jangkauannya sempit ({T['regex']['diperbaiki']} dan {T['exact']['diperbaiki']} kata diperbaiki). <b>CSC-proxy</b> memperbaiki {T['csc_proxy']['diperbaiki']} kata tetapi merusak <b>{T['csc_proxy']['dirusak']}</b> kata yang tadinya benar.</li>
<li>Tidak ada metode yang memperbaiki kesalahan pada angka dan negasi ({t0_krit} dari {t0_ref_krit} kata kritis salah sejak STT), sehingga tinjauan perawat tetap wajib.</li>
</ul></div>
<h2>1. Tujuan dan bahan uji</h2>
<p>Fuzzy dan LLM dipilih sebagai metode koreksi utama karena alasan teoretis (lihat ringkasan metode). Laporan ini mengujinya <b>bersama tiga metode lain</b> pada transkrip yang sama, supaya pilihan itu didukung data dan bukan hanya pustaka.</p>
<div class="flow"><div><b>1. Rekaman</b>3 rekaman remaja–batuk (16, 17, 18), 2 jenis audio (asli dan praproses) = 6 masukan</div><i>→</i>
<div><b>2. STT</b>Transkrip mentah AssemblyAI dari uji 10 November (tidak diulang)</div><i>→</i>
<div><b>3. Koreksi</b>regex, exact, CSC-proxy, fuzzy (tersimpan), LLM 3 kali lewat Mastra</div><i>→</i>
<div><b>4. Penilaian</b>WER terhadap acuan, dampak per kata, waktu</div></div>
<p>Acuan yang dipakai adalah <b>acuan sementara dari naskah dialog fiktif</b>, bukan transkrip manual dari audio oleh dua orang. Perhitungan WER memakai penjajaran kata dan normalisasi yang sama dengan laporan 10 November; {cek} angka dihitung ulang dari teks dan cocok dengan data tersimpan.</p>
<h2>2. Metode yang diuji</h2>
<table><tr><th style="width:15%">Metode</th><th style="width:43%">Cara kerja dan dasar</th><th>Cara dibuat pada uji ini</th></tr>
<tr><td>Regex</td><td>Pola penulisan tangan: kata yang cocok pola diganti [1].</td><td>{n_regex} aturan (huruf berulang, konsonan akhir ganda, f→p, dan sebagainya), ditulis <b>sebelum</b> hasil STT dilihat, lalu <b>tidak diubah lagi</b> selama pengujian agar tidak disesuaikan dengan jawaban.</td></tr>
<tr><td>Exact matching</td><td>Daftar pasangan salah → benar; hanya cocok bila persis sama [2].</td><td>{n_exact} pasangan ejaan umum, juga ditulis lebih dulu dan tidak diubah lagi selama pengujian.</td></tr>
<tr><td>CSC-proxy</td><td>Pengganti sederhana untuk <i>neural contextual spelling correction</i> [4]: kata di luar kosakata diganti kandidat terdekat yang paling cocok dengan kata sekitarnya (model bahasa bigram).</td><td>Dilatih hanya dari {korp['kalimat']} kalimat naskah <b>lain</b> (kosakata {korp['kosakata']} kata); naskah rekaman 16–18 tidak dipakai. <b>Bukan neural CSC</b> dan tidak dilatih pada pasangan STT–acuan.</td></tr>
<tr><td>Fuzzy</td><td>Kata diganti istilah kamus yang paling mirip, ambang 0,82 [2].</td><td>Hasil <b>tersimpan</b> dari uji 10 November. Disetel pada rekaman 17–18, jadi kedua rekaman itu menguntungkan fuzzy.</td></tr>
<tr><td>LLM</td><td>Model bahasa memperbaiki kata yang salah dengar menurut konteks [3][7].</td><td>Claude (Sonnet) lewat Mastra NAWALA. Instruksi koreksinya <b>sama persis</b> dengan uji sebelumnya, dijalankan 3 kali per masukan, dengan pemeriksaan kewajaran hasil yang sama.</td></tr></table>
<div class="note">LLM pada uji 10 November adalah Gemini dan hanya 1 dari 18 panggilan berhasil, jadi tidak dibandingkan di sini. Hasil LLM di laporan ini berasal dari Claude lewat Mastra dan berhasil 18 dari 18 panggilan.</div>
{foot(1, pages)}</section>"""


    D = h['dasar_audio']
    rows_d = []
    for sc, r, var, v in inputs(h):
        d, dv = D[sc], D[sc]['var'][var]
        nT0 = len(M.norm_words(v['t0']))
        rows_d.append(f'<tr><td>{sc} ({COND[r["kondisi"]]})</td><td>{e(d["berkas_audio"])}</td><td>{VAR[var]}</td>'
                      f'<td class="r">{dv["durasi_ms"] // 1000} dtk</td><td class="r">{f1(dv["stt_ms"] / 1000)} dtk</td>'
                      f'<td class="r">{nT0}</td><td class="r">{v["metode"]["t0"]["N"]}</td></tr>')
    pre = D['16']['praproses']
    stt = D['16']['var']['raw']['pengaturan_stt']
    pd = f"""<section class="page"><div class="kicker">LAPORAN PENGUJIAN · NAWALA</div>
<h1 class="s">3. Dasar pengujian: audio dan transkrip yang sama</h1>
<p class="lead">Semua metode koreksi berangkat dari <b>satu audio dan satu transkrip mentah yang sama</b>. Jadi perbedaan hasil hanya berasal dari cara mengoreksinya, bukan dari audio, mesin STT, atau acuannya.</p>
<div class="flow"><div><b>Audio</b>1 berkas rekaman per skenario (AAC → WAV 16 kHz mono)</div><i>→</i>
<div><b>STT</b>AssemblyAI, <b>sekali</b> per jenis audio; bahasa Indonesia, {stt['speakers_expected']} pembicara</div><i>→</i>
<div><b>Transkrip T0</b>satu teks yang dipakai <b>semua</b> metode (persis sama)</div><i>→</i>
<div><b>Koreksi</b>regex, exact, CSC-proxy, Fuzzy, LLM ×3</div><i>→</i>
<div><b>Penilaian</b>acuan, penjajaran, dan aturan WER yang sama</div></div>
<table><tr><th>Rekaman</th><th>Berkas audio</th><th>Jenis</th><th class="r">Durasi</th><th class="r">Proses STT</th><th class="r">Kata T0</th><th class="r">Kata acuan</th></tr>{''.join(rows_d)}</table>
<div class="two">
<div class="card"><h3>Yang sama untuk semua metode</h3><ul>
<li><b>Audio:</b> rekaman yang sama; kondisi tenang (16), kipas/AC (17), jauh dan pelan (18).</li>
<li><b>Mesin STT dan pengaturannya:</b> AssemblyAI, bahasa Indonesia, pelabelan pembicara, tanda baca aktif. STT tidak dijalankan ulang di eksperimen ini.</li>
<li><b>Teks masukan (T0):</b> teks yang identik. Fuzzy, regex, exact, CSC-proxy, dan 3 panggilan LLM menerima teks yang sama persis; kesamaannya dicek dengan sidik jari digital (hash) teks.</li>
<li><b>Acuan dan cara menilai:</b> acuan sementara yang sama, penjajaran kata dan normalisasi WER yang sama dengan laporan 10 November.</li></ul></div>
<div class="card"><h3>Satu-satunya yang berbeda</h3><ul>
<li><b>Cara mengoreksi:</b> aturan pola, daftar pasangan, model bahasa kecil, kemiripan kata, atau LLM.</li>
<li>Waktu proses tiap metode dicatat terpisah dari STT.</li></ul>
<h3>Dua jenis audio</h3>
<p><b>Asli</b>: WAV hasil konversi rekaman. <b>Praproses</b>: audio yang sama setelah diolah (penyaring suara rendah di bawah {f0(pre['high_pass_hz'])} Hz, penekan derau, dan penyetel volume otomatis). STT dijalankan sekali pada tiap jenis, sehingga satu rekaman punya dua T0. Setiap metode hanya dibandingkan dengan T0 dari <b>audio yang sama</b>; hasil audio asli dan praproses tidak dicampur.</p></div></div>
<div class="note"><b>Bukti masukan yang sama:</b> setiap teks T0 diberi sidik jari digital (hash) dan dicocokkan saat eksperimen dijalankan. Audio asli dan praproses dicatat dengan cara yang sama di data hasil. Audio tidak disertakan di dokumen ini karena berisi suara; naskah dan acuan berasal dari dialog fiktif.</div>
{foot(2, pages)}</section>"""

    p2 = f"""<section class="page"><div class="kicker">LAPORAN PENGUJIAN · NAWALA</div>
<h1 class="s">4. Hasil: tingkat kesalahan kata (WER)</h1>
<p class="sub">WER = persentase kata yang salah terhadap acuan. LLM: rata-rata 3 panggilan. Makin kecil makin baik.</p>
<img src="data:image/png;base64,{chart(mean)}">
{''.join(tw)}
<h2>5. Dampak per kata dan waktu</h2>
{''.join(td)}
<p class="sub">“Diperbaiki” = kata yang salah di transkrip mentah tetapi benar setelah koreksi. “Dirusak” = kata yang benar di transkrip mentah tetapi salah setelah koreksi. Waktu LLM termasuk panggilan ke Claude lewat bridge laptop.</p>
{foot(3, pages)}</section>"""

    p3 = f"""<section class="page"><div class="kicker">LAPORAN PENGUJIAN · NAWALA</div>
<h1 class="s">6. Contoh koreksi</h1>
<p class="sub">Perbaikan ditulis “tertulis di STT → benar”. Kerusakan ditulis “benar → hasil koreksi”.</p>
<table><tr><th style="width:18%">Metode</th><th>Kata yang diperbaiki</th><th style="width:34%">Kata benar yang dirusak</th></tr>
<tr><td>Regex</td><td>{fmt_fix(contoh('regex', 'diperbaiki'))}</td><td>—</td></tr>
<tr><td>Exact matching</td><td>{fmt_fix(contoh('exact', 'diperbaiki'))}</td><td>—</td></tr>
<tr><td>CSC-proxy</td><td>{fmt_fix(contoh('csc_proxy', 'diperbaiki', 4))}</td><td>{fmt_bad(contoh('csc_proxy', 'dirusak', 6))}</td></tr>
<tr><td>Fuzzy</td><td>{fmt_fix(contoh('fuzzy', 'diperbaiki', 6))}</td><td>—</td></tr>
<tr><td>LLM</td><td>{fmt_fix(llm_fix_ex[:8])}</td><td>—</td></tr></table>
<h2>7. Mengapa Fuzzy dan LLM adalah pilihan yang pas</h2>
<div class="two">
<div class="card fz"><h3>Fuzzy dipilih karena</h3><ul>
<li>Memperbaiki {fzk['diperbaiki']} kata dan <b>tidak merusak satu kata benar pun</b>.</li>
<li>Menangkap varian ejaan lewat kemiripan, tanpa mendaftar tiap varian. Exact ({T['exact']['diperbaiki']} kata) dan regex ({T['regex']['diperbaiki']} kata) hanya menangkap kesalahan yang sudah diantisipasi penulis aturan.</li>
<li>Cepat ({f1(ms['fuzzy'])} ms) dan setiap perubahan tercatat.</li></ul></div>
<div class="card ll"><h3>LLM dipilih karena</h3><ul>
<li>WER terendah ({f1(mean['llm'])}%), rata-rata {f1(llm_fix)} kata diperbaiki per panggilan, <b>0 kata benar dirusak</b> dalam {n_llm} panggilan.</li>
<li>Pada rekaman 16, yang tidak dipakai menyetel fuzzy, Fuzzy {f1(rows[0][4]['fuzzy'])}% pada audio asli sedangkan LLM {f1(rows[0][4]['llm'])}%.</li>
<li>Tidak perlu daftar aturan atau data latih; cukup instruksi [3].</li></ul></div></div>
<div class="ok"><b>Alasan metode lain tidak dipilih:</b> regex dan exact aman tetapi daya jangkaunya kecil dan harus terus ditulis tangan. CSC-proxy merusak {T['csc_proxy']['dirusak']} kata benar karena kosakata latihnya hanya {korp['kosakata']} kata, sehingga kata yang wajar tetapi belum pernah dilihat ikut diganti. Ini menunjukkan <b>mengapa CSC butuh data latih besar</b> [4], tetapi tidak membuktikan kinerja neural CSC yang sebenarnya, karena yang diuji hanya pengganti sederhana.</div>
<p><b>Kelemahan yang tetap ada:</b> Fuzzy hanya melihat bentuk huruf dan tidak memahami konteks; LLM bisa berubah antar panggilan (selisih WER antar panggilan rata-rata {f1(st.mean(v['llm_konsistensi_wer_antar_pemanggilan'] for _, _, _, v in inputs(h) if 'llm_konsistensi_wer_antar_pemanggilan' in v))} poin) dan memakan waktu rata-rata {f1(ms['llm'] / 1000)} detik per panggilan. Karena itu keduanya diukur berdampingan dan transkrip asli selalu disimpan.</p>
{foot(4, pages)}</section>"""

    refs = """<p>[1] Python Software Foundation. <i>Regular Expression HOWTO</i>.</p>
<p>[2] Navarro, G. (2001). A Guided Tour to Approximate String Matching. <i>ACM Computing Surveys</i>, 33(1), 31–88. DOI 10.1145/375360.375365</p>
<p>[3] Naderi, M., dkk. (2024). Towards interfacing large language models with ASR systems using confidence measures and prompting. <i>Interspeech</i>, 2980–2984. DOI 10.21437/Interspeech.2024-989</p>
<p>[4] Wang, X., dkk. (2021). A Light-Weight Contextual Spelling Correction Model for Customizing Transducer-Based Speech Recognition Systems. <i>Interspeech</i>, 1982–1986. DOI 10.21437/Interspeech.2021-379</p>
<p>[5] Rancangan PA v4 (3 November 2026), <i>Perbandingan-Metode-Word-Error-PA-v4.pdf</i>.</p>
<p>[6] Laporan Uji 3 Rekaman (10 November 2026), <i>Laporan-10-11/</i> (data STT, acuan sementara, dan keluaran Fuzzy).</p>
<p>[7] Li, S., dkk. (2024). Investigating ASR Error Correction with Large Language Model and Multilingual 1-best Hypotheses. <i>Interspeech</i>, 1315–1319. DOI 10.21437/Interspeech.2024-368</p>
<p>[8] Data hasil dan skrip penghitung laporan ini ada di proyek NAWALA (folder data-penelitian dan tool). Aturan regex dan exact ditulis sebelum hasil STT dilihat dan tidak diubah lagi; keutuhannya diperiksa dengan sidik jari digital (hash) saat laporan dibuat.</p>"""
    p4 = f"""<section class="page"><div class="kicker">LAPORAN PENGUJIAN · NAWALA</div>
<h1 class="s">8. Batas klaim</h1>
<ul>
<li><b>Jumlah data kecil:</b> 3 rekaman dari satu topik (batuk remaja) dan 2 jenis audio. Selisih antar metode belum dapat dinyatakan bermakna secara statistik; hasil ini bersifat deskriptif.</li>
<li><b>Acuan sementara:</b> kata acuan berasal dari naskah dialog, bukan transkrip manual dari audio oleh dua orang. Bila pembicara menyimpang dari naskah, kesalahan dan perbaikan dapat terhitung keliru.</li>
<li><b>Fuzzy dulu disetel memakai rekaman 17–18</b>, sehingga hasilnya pada dua rekaman itu terlalu baik. Hanya rekaman 16 yang tidak dipakai menyetel Fuzzy.</li>
<li><b>Regex dan exact buatan kami.</b> Hasilnya mencerminkan aturan yang kami tulis; aturan yang lebih lengkap dapat memperbaiki lebih banyak kata, dengan biaya penulisan dan pemeliharaan.</li>
<li><b>CSC yang diuji hanya pengganti sederhana</b> (bigram, {korp['kalimat']} kalimat), bukan neural CSC. Tidak boleh dibaca sebagai kinerja metode Wang dkk. [4].</li>
<li><b>LLM:</b> Claude (Sonnet) lewat Claude Code di laptop, berbeda dari uji 10 November (Gemini). Hasil dapat berbeda untuk model lain. 3 panggilan per masukan, tanpa pengulangan hari lain.</li>
<li>Kesalahan pada <b>angka dan negasi</b> ({t0_krit} dari {t0_ref_krit} kata kritis) tidak diperbaiki oleh metode mana pun; koreksi otomatis tidak menggantikan tinjauan perawat.</li>
<li>Tidak ada klaim kebaruan global. Ini evaluasi penerapan metode yang sudah ada pada data PA ini.</li></ul>
<h2>9. Kesimpulan</h2>
<div class="ok">Pada data PA ini, <b>Fuzzy dan LLM</b> adalah dua metode yang menurunkan kesalahan kata tanpa merusak kata yang sudah benar, dan keduanya bekerja dengan prinsip berbeda (kemiripan bentuk dan konteks kalimat). Regex dan exact terlalu sempit, dan pengganti CSC tanpa data latih memadai justru merusak. Ini mendukung pilihan Fuzzy dan LLM sebagai metode utama, dengan batas klaim di atas.</div>
<h2>Sumber</h2><div class="refs">{refs}</div>
{foot(5, pages)}</section>"""
    return f'<!doctype html><html lang="id"><meta charset="utf-8"><title>Laporan Uji Metode Pembanding</title><style>{CSS}</style><body>{p1}{pd}{p2}{p3}{p4}</body></html>'


def render(src, out):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(channel='chrome')
        except Exception:
            b = p.chromium.launch()
        pg = b.new_page()
        pg.goto(src.resolve().as_uri())
        pg.wait_for_timeout(500)
        pg.pdf(path=str(out), prefer_css_page_size=True, print_background=True)
        b.close()


def main():
    h, cek = load()
    SRC.mkdir(parents=True, exist_ok=True)
    (SRC / 'laporan.html').write_text(build(h, cek), encoding='utf-8')
    render(SRC / 'laporan.html', PDF)
    print('PDF:', PDF, '| angka dicek ulang:', cek)


if __name__ == '__main__':
    main()
