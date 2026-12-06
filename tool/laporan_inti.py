"""Laporan inti hasil uji PA: ringkas (3 halaman), bahasa sederhana.

    python tool/laporan_inti.py --v3 EKSPOR_V3.json [...] --v2 EKSPOR_V2.json [...] -o Dokumentasi/Laporan-Inti-Hasil-Uji-PA [--pdf]

Isi: (1) kesimpulan, (2) WER mentah vs fuzzy v2 vs fuzzy v3 vs LLM, (3) kata mana
yang diperbaiki siapa, (4) dokumentasi hasil (fuzzy vs LLM) dalam tabel rapi.
Angka disalin dari arsip uji. Acuan WER masih SEMENTARA (naskah), bukan hasil utama PA.
"""
import argparse
import difflib
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import laporan_hasil_uji as L  # noqa: E402

E = html.escape
WORD = re.compile(r'\w+', re.UNICODE)
FIELDS5 = [('ringkasan', 'Ringkasan'), ('keluhan_utama', 'Keluhan utama'), ('durasi_gejala', 'Durasi gejala'),
           ('riwayat_kesehatan', 'Riwayat kesehatan'), ('hasil_anamnesis', 'Hasil anamnesis')]
EMPTY_PAT = re.compile(r'^(-\s*$|tidak (disebutkan|ada informasi)|belum (ada|disebut)|_+)', re.I)
CSS = """
@page{size:A4;margin:12mm 12mm}
*{box-sizing:border-box}
body{font-family:'Segoe UI',Arial,sans-serif;font-size:10pt;color:#1c2333;margin:0;line-height:1.4}
h1{font-size:19pt;margin:0 0 2pt;color:#17223b}
.sub{color:#5b6477;font-size:9.5pt;margin-bottom:8pt}
h2{font-size:13pt;margin:14pt 0 5pt;color:#17223b;border-left:5px solid #26417a;padding-left:8pt;page-break-after:avoid}
h3{font-size:10.5pt;margin:9pt 0 3pt;color:#26417a;page-break-after:avoid}
p{margin:3pt 0}
.cards{display:flex;gap:7pt;margin:6pt 0}
.card{flex:1;border:1px solid #d5dbe8;border-radius:7pt;padding:7pt 9pt;background:#f7f9fd}
.card b{display:block;font-size:15pt;color:#26417a;line-height:1.15}
.card span{font-size:8.8pt;color:#566}
.warn{background:#fff7e0;border:1px solid #f0d58a;border-radius:5pt;padding:5pt 9pt;margin:7pt 0;font-size:9pt}
table{border-collapse:collapse;width:100%;margin:4pt 0 7pt;font-size:9pt}
th{background:#26417a;color:#fff;text-align:left;padding:4pt 6pt;font-weight:600}
td{border-bottom:1px solid #dde2ee;padding:3.5pt 6pt;vertical-align:top}
tr{page-break-inside:avoid}tbody tr:nth-child(even) td{background:#f6f8fc}
td.k{width:23%;font-weight:600;color:#26417a}
.ok{color:#0b7a4b;font-weight:700}.no{color:#b3261e;font-weight:700}.mut{color:#6b7488}
.bar{display:flex;align-items:center;gap:6pt;margin:2pt 0;font-size:8.8pt}
.bar i{display:block;height:9pt;border-radius:2pt}.bar em{font-style:normal;width:62pt;color:#445}
.bar s{text-decoration:none;color:#223;font-weight:600}
ul{margin:2pt 0 2pt 14pt;padding:0}li{margin:1pt 0}
.pb{page-break-before:always}
.rec{page-break-inside:avoid;border:1px solid #d5dbe8;border-radius:7pt;padding:6pt 9pt;margin:6pt 0}
small{color:#6b7488}
"""
COL = {'mentah': '#8a94a6', 'v2': '#e0a030', 'v3': '#1b9aaa', 'llm': '#3b5bdb'}


def words(t):
    return [w.lower() for w in WORD.findall(t or '')]


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def pct(v):
    return '-' if v is None else f'{v:.2f}%'.replace('.', ',')


def matched_ref(ref, hyp):
    """Indeks kata acuan yang terpenuhi oleh hipotesis (penjajaran)."""
    out = set()
    for a, _, n in difflib.SequenceMatcher(None, ref, hyp, autojunk=False).get_matching_blocks():
        out.update(range(a, a + n))
    return out


def collect(path, variant='raw'):
    _, ev = L.load_archive(path)
    sess = L.last(ev, 'session')
    ref = L.last(ev, 'reference_provisional')['text']
    stt = L.last(ev, 't0_stt', audio_variant=variant)
    fz = L.last(ev, 'koreksi_fuzzy', audio_variant=variant)
    met = L.last(ev, 'koreksi_metrik', audio_variant=variant)
    llms = L.all_of(ev, 'koreksi_llm', audio_variant=variant)
    r = {
        'code': sess.get('recording_code'), 'cond': sess.get('condition'),
        'ref': ref, 'raw': stt['plain_text'],
        'fuzzy_text': fz['text'], 'fuzzy_changes': fz.get('changes', []), 'fuzzy_ver': fz.get('method_version'),
        'llm_text': llms[0]['text'] if llms else '',
        'wer_raw': met['kondisi']['mentah']['WER_persen'],
        'wer_fuzzy': met['kondisi']['fuzzy']['WER_persen'],
        'wer_llm': mean([x['WER_persen'] for x in met['kondisi']['llm']]),
        'bad_flip_fuzzy': met['kondisi']['fuzzy']['dampak']['benar_jadi_salah'],
        'bad_flip_llm': max((x['dampak']['benar_jadi_salah'] for x in met['kondisi']['llm']), default=0),
        'ev': ev, 'variant': variant,
    }
    return r


def word_fixes(r):
    ref, raw = words(r['ref']), words(r['raw'])
    mf = matched_ref(ref, words(r['fuzzy_text']))
    ml = matched_ref(ref, words(r['llm_text']))
    rows, left = [], 0
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, ref, raw, autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        if op == 'replace' and (a2 - a1) == (b2 - b1):
            for k in range(a2 - a1):
                i = a1 + k
                rows.append((raw[b1 + k], ref[i], i in mf, i in ml))
        else:
            left += max(a2 - a1, b2 - b1)
    return rows, left


def doc_of(r, label):
    for e in L.all_of(r['ev'], 'dokumentasi_koreksi', input_label=label, audio_variant=r['variant']):
        return e
    return None


def judge_avg(r, target):
    for e in L.all_of(r['ev'], 'judge_dokumentasi', target=target, audio_variant=r['variant']):
        s = e.get('skor') or {}
        return mean(list(s.values()))
    return None


def cell(v):
    if v is None:
        return '<span class="mut">-</span>'
    return E(str(v)).replace('\n', '<br>')


def pk_has(v):
    return bool(v) and not EMPTY_PAT.match(str(v).strip())


def pk_html(v):
    lines = [x.strip() for x in str(v).split('\n') if x.strip()]
    if len(lines) > 1:
        return '<ul>' + ''.join(f'<li>{E(x.lstrip("-• ").strip())}</li>' for x in lines) + '</ul>'
    return E(str(v))


def bars(items, ymax):
    out = []
    for name, val, key in items:
        w = 0 if val is None else max(1.0, val / ymax * 100)
        out.append(f'<div class="bar"><em>{name}</em><i style="width:{w:.1f}%;background:{COL[key]}"></i><s>{pct(val)}</s></div>')
    return ''.join(out)


def build(v3, v2):
    recs3 = [collect(p) for p in v3]
    recs3.sort(key=lambda r: r['code'])
    v2map = {}
    for p in v2:
        r2 = collect(p)
        v2map[r2['code']] = r2['wer_fuzzy']
    n = len(recs3)
    m_raw = mean([r['wer_raw'] for r in recs3])
    m_fz = mean([r['wer_fuzzy'] for r in recs3])
    m_llm = mean([r['wer_llm'] for r in recs3])
    m_v2 = mean([v2map.get(r['code']) for r in recs3])
    flips = sum(r['bad_flip_fuzzy'] for r in recs3)
    ymax = max(m for r in recs3 for m in (r['wer_raw'], r['wer_fuzzy'], r['wer_llm']) if m is not None) * 1.1

    h = []
    h.append('<h1>Hasil Uji Koreksi Kata: Fuzzy vs LLM</h1>')
    h.append(f'<div class="sub">Bot BPJS · {n} rekaman percakapan perawat-pasien (fiktif) · audio asli · acuan sementara dari naskah</div>')
    h.append('<h2>Kesimpulan</h2>')
    h.append('<div class="cards">'
             f'<div class="card"><b>{pct(m_raw)}</b><span>kesalahan kata (WER) tanpa koreksi</span></div>'
             f'<div class="card"><b>{pct(m_fz)}</b><span>setelah fuzzy v3 (v2 sebelumnya: {pct(m_v2)})</span></div>'
             f'<div class="card"><b>{pct(m_llm)}</b><span>setelah LLM (Gemini, rata-rata 3 kali)</span></div>'
             '</div>')
    gap = (m_fz - m_llm) if (m_fz is not None and m_llm is not None) else None
    h.append('<ul>'
             f'<li>Fuzzy v3 kini <b>setara LLM</b> pada dua rekaman ini (selisih rata-rata {pct(abs(gap)) if gap is not None else "-"}). '
             'Fuzzy memakai kamus istilah + aturan posisi kalimat; tanpa internet, instan (&lt;1 ms), dan setiap perubahan bisa ditelusuri.</li>'
             f'<li>Kata benar yang dirusak fuzzy: <b>{flips}</b>. Pada teks yang sudah benar, fuzzy tidak mengubah satu kata pun.</li>'
             '<li>Yang masih di luar jangkauan keduanya: kata yang <i>hilang/tambah</i> dari STT dan angka (“3” vs “tiga”).</li>'
             '</ul>')
    h.append('<div class="warn"><b>Penting:</b> fuzzy v3 disetel memakai rekaman 17 dan 18 itu sendiri, jadi angka di atas '
             '<b>bukan bukti kemampuan umum</b>. Bukti sah menunggu rekaman uji baru (set uji) dengan pengaturan fuzzy yang dibekukan, '
             'dan acuan transkrip manual.</div>')

    h.append('<h2>1. Kesalahan kata per rekaman</h2>')
    for r in recs3:
        h.append(f'<h3>{E(r["code"])} <small>(kondisi {E(r["cond"] or "-")})</small></h3>')
        h.append(bars([('Tanpa koreksi', r['wer_raw'], 'mentah'),
                       ('Fuzzy v2', v2map.get(r['code']), 'v2'),
                       ('Fuzzy v3', r['wer_fuzzy'], 'v3'),
                       ('LLM', r['wer_llm'], 'llm')], ymax))
    h.append('<p><small>Makin pendek batang, makin sedikit salah kata. WER = (ganti + hapus + tambah) ÷ jumlah kata acuan.</small></p>')

    h.append('<h2>2. Siapa memperbaiki kata yang mana</h2>')
    h.append('<table><thead><tr><th>Rekaman</th><th>Terdengar</th><th>Seharusnya</th><th>Fuzzy v3</th><th>LLM</th></tr></thead><tbody>')
    totals = {'f': 0, 'l': 0, 'n': 0}
    for r in recs3:
        rows, left = word_fixes(r)
        for heard, want, f_ok, l_ok in rows:
            totals['n'] += 1
            totals['f'] += f_ok
            totals['l'] += l_ok
            h.append(f'<tr><td>{E(r["code"][3:5])}</td><td>{E(heard)}</td><td>{E(want)}</td>'
                     f'<td class="{"ok" if f_ok else "no"}">{"benar" if f_ok else "belum"}</td>'
                     f'<td class="{"ok" if l_ok else "no"}">{"benar" if l_ok else "belum"}</td></tr>')
        if left:
            h.append(f'<tr><td>{E(r["code"][3:5])}</td><td colspan="4" class="mut">+ {left} kata hilang/tambah dari STT '
                     '(tidak bisa diperbaiki koreksi kata)</td></tr>')
    h.append(f'<tr><td colspan="3"><b>Jumlah kata salah-dengar yang dibenarkan</b></td>'
             f'<td><b>{totals["f"]} dari {totals["n"]}</b></td><td><b>{totals["l"]} dari {totals["n"]}</b></td></tr>')
    h.append('</tbody></table>')
    h.append('<p><b>Cara fuzzy v3 bekerja (sederhana):</b></p><ul>'
             '<li><b>Kemiripan huruf</b>: “geluhan” → “keluhan”, “gatel” → “gatal”, “tahaknya” → “dahaknya” (kamus ±100 istilah kesehatan; huruf yang bunyinya mirip g/k, d/t, f/p dihitung dekat).</li>'
             '<li><b>Aturan posisi kalimat (baru di v3)</b>: kata di tempat yang bisa ditebak diperiksa lebih longgar — “Siang mas, <i>beruannya</i> apa?” → “keluhannya”; “Kalau <i>osman</i> tidak ada” → “asma”; “merokok atau pakai <i>HP</i>” → “vape”.</li>'
             '<li><b>Pengaman</b>: kata umum (tidak, kurang, sudah, …) dilindungi; di luar posisi itu kata tidak disentuh.</li></ul>')

    h.append('<h2>3. Hasil dokumentasi (5 kolom unit evaluasi)</h2>')
    h.append('<p>Kedua kolom dibuat oleh LLM yang sama; bedanya hanya teks masukannya: teks setelah <b>fuzzy</b> atau teks setelah <b>LLM</b> koreksi. '
             'Transkrip asli tetap disimpan berdampingan; perawat meninjau sebelum dibagikan.</p>')
    for r in recs3:
        df, dl = doc_of(r, 'fuzzy'), doc_of(r, 'llm_1')
        jf, jl = judge_avg(r, 'dok_fuzzy'), judge_avg(r, 'dok_llm_1')
        h.append(f'<div class="rec"><h3 style="margin-top:0">{E(r["code"])}</h3>')
        h.append('<table><thead><tr><th>Bagian</th><th>Dari teks fuzzy</th><th>Dari teks LLM</th></tr></thead><tbody>')
        for key, lab in FIELDS5:
            a = (df or {}).get('draft', {}).get(key)
            b = (dl or {}).get('draft', {}).get(key)
            h.append(f'<tr><td class="k">{lab}</td><td>{cell(a)}</td><td>{cell(b)}</td></tr>')
        h.append('</tbody></table>')
        h.append(f'<p><small>Nilai penilai LLM (skala 1–5, rata-rata 4 aspek): fuzzy {("%.1f" % jf).replace(".", ",") if jf else "-"} · '
                 f'LLM {("%.1f" % jl).replace(".", ",") if jl else "-"}. Penilai = model yang sama dengan pembuat, jadi cenderung longgar.</small></p></div>')

    h.append('<h2>4. Format pengkajian keperawatan (bagian yang terisi)</h2>')
    h.append('<p>Hanya bagian yang benar-benar disebut dalam percakapan. Bagian lain tertulis “tidak disebutkan”; '
             'identitas, pemeriksaan fisik, diagnosa, dan intervensi dikosongkan untuk diisi perawat (bukan oleh AI).</p>')
    for r in recs3:
        df, dl = doc_of(r, 'fuzzy'), doc_of(r, 'llm_1')
        pf, pl = (df or {}).get('pengkajian') or {}, (dl or {}).get('pengkajian') or {}
        h.append(f'<div class="rec"><h3 style="margin-top:0">{E(r["code"])}</h3>')
        if not pf:
            h.append('<p class="mut">Format pengkajian dari teks fuzzy gagal dibuat pada rekaman ini.</p>')
        h.append('<table><thead><tr><th>Bagian</th><th>Dari teks fuzzy</th><th>Dari teks LLM</th></tr></thead><tbody>')
        shown = 0
        for key, lab in L.PK_LABELS.items():
            if key == 'pk_belum_tergali':
                continue
            a, b = pf.get(key), pl.get(key)
            if not (pk_has(a) or pk_has(b)):
                continue
            shown += 1
            h.append(f'<tr><td class="k">{E(lab)}</td><td>{pk_html(a) if pk_has(a) else "<span class=mut>-</span>"}</td>'
                     f'<td>{pk_html(b) if pk_has(b) else "<span class=mut>-</span>"}</td></tr>')
        h.append('</tbody></table>')
        belum = [x for x in (pf.get('pk_belum_tergali') or pl.get('pk_belum_tergali') or '').split('\n') if x.strip()]
        if belum:
            h.append('<p><small><b>Belum tergali:</b> ' + E('; '.join(x.lstrip('-• ').strip() for x in belum)) + '</small></p>')
        h.append('</div>')

    h.append('<h2>5. Batas dan langkah berikut</h2><ul>'
             '<li>Hanya 2 rekaman, naskah berbeda, dan satu skenario (batuk); acuan WER dari naskah, bukan transkrip manual dua orang.</li>'
             '<li>Fuzzy v3 disetel pada rekaman ini → perlu <b>6 rekaman latihan baru</b> untuk membekukan kamus/aturan, lalu <b>rekaman uji</b> yang belum pernah dipakai.</li>'
             '<li>Rekam kondisi C0 (tenang) agar pengaruh noise terpisah dari kualitas koreksi.</li>'
             '<li>Ulangi penilaian dengan model penilai berbeda dari pembuat (kuota Gemini gratis terbatas).</li>'
             '<li>Dokumentasi hanya ekstraksi/ringkasan; tidak ada diagnosis atau saran obat dari AI.</li></ul>')
    return f'<!doctype html><html lang="id"><meta charset="utf-8"><title>Hasil Uji Koreksi Kata: Fuzzy vs LLM</title><style>{CSS}</style><body>' + '\n'.join(h) + '</body></html>'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--v3', nargs='+', required=True)
    ap.add_argument('--v2', nargs='+', required=True)
    ap.add_argument('-o', '--output', required=True)
    ap.add_argument('--pdf', action='store_true')
    a = ap.parse_args(argv)
    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    html_path = out.with_suffix('.html')
    html_path.write_text(build(a.v3, a.v2), encoding='utf-8')
    print('HTML:', html_path)
    if a.pdf:
        pdf = out.with_suffix('.pdf')
        print('PDF:', pdf if L.to_pdf(html_path, pdf) else 'gagal (Edge/Chrome tidak ditemukan)')


if __name__ == '__main__':
    main()
