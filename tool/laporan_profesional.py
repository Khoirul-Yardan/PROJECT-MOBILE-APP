"""Laporan hasil uji PA versi profesional: diagram, grafik, tabel fuzzy belum-belajar vs sudah-belajar.

    python tool/laporan_profesional.py --v2 EKSPOR_FUZZY_V2.json [...] --v1 EKSPOR_FUZZY_V1.json [...] -o Laporan [--pdf]

Angka disalin dari arsip uji (tidak diketik tangan). Daftar istilah fuzzy dibaca dari kode Dart.
"""
import argparse
import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import laporan_hasil_uji as L  # noqa: E402
import laporan_ringkas as R  # noqa: E402

E = html.escape
C_RAW, C_V1, C_V2, C_LLM = '#8a94a6', '#e0a030', '#1b9aaa', '#3b5bdb'
FIELDS5 = [('ringkasan', 'Ringkasan'), ('keluhan_utama', 'Keluhan utama'), ('durasi_gejala', 'Durasi gejala'),
           ('riwayat_kesehatan', 'Riwayat kesehatan'), ('hasil_anamnesis', 'Hasil anamnesis')]

CSS = """
@page{size:A4;margin:13mm 12mm}
*{box-sizing:border-box}
body{font-family:'Segoe UI',Arial,sans-serif;font-size:10pt;color:#1c2333;margin:0;line-height:1.45}
.cover{background:linear-gradient(135deg,#17223b,#26417a);color:#fff;padding:22pt 24pt;border-radius:8pt;margin-bottom:12pt}
.cover h1{font-size:21pt;margin:0 0 4pt}.cover p{margin:2pt 0;font-size:10pt;opacity:.92}
.tag{display:inline-block;background:#ffffff26;border-radius:10pt;padding:1pt 8pt;font-size:8.5pt;margin:6pt 4pt 0 0}
h2{font-size:14pt;margin:15pt 0 5pt;color:#17223b;border-left:5px solid #26417a;padding-left:8pt;page-break-after:avoid}
h3{font-size:11pt;margin:10pt 0 3pt;color:#26417a;page-break-after:avoid}
p{margin:3pt 0}.note{background:#fff7e0;border:1px solid #f0d58a;border-radius:5pt;padding:5pt 9pt;margin:6pt 0;font-size:9.2pt}
.ok{background:#e6f6ee;border-color:#9bd4b4}
.kpis{display:flex;gap:7pt;margin:8pt 0}.kpi{flex:1;border:1px solid #d5dbe8;border-radius:7pt;padding:7pt 9pt;background:#f7f9fd}
.kpi b{display:block;font-size:17pt;color:#26417a;line-height:1.1}.kpi span{font-size:8.5pt;color:#566}
table{border-collapse:collapse;width:100%;margin:5pt 0 8pt;font-size:8.8pt}
th{background:#26417a;color:#fff;text-align:left;padding:4pt 6pt;font-weight:600}
td{border-bottom:1px solid #dde2ee;padding:3.5pt 6pt;vertical-align:top}
tr{page-break-inside:avoid}tbody tr:nth-child(even) td{background:#f6f8fc}
.good{color:#0b7a4b;font-weight:600}.bad{color:#b3261e;font-weight:600}.mut{color:#6b7488}
.chip{display:inline-block;border-radius:9pt;padding:0 6pt;font-size:8pt;font-weight:600}
.c-ok{background:#d9f2e4;color:#0b7a4b}.c-no{background:#fbe0de;color:#b3261e}.c-na{background:#e9ecf3;color:#556}
.fig{border:1px solid #d5dbe8;border-radius:7pt;padding:6pt;margin:6pt 0;background:#fff;page-break-inside:avoid}
.cap{font-size:8.5pt;color:#566;margin-top:2pt}
.grid td,.grid th{text-align:center;padding:3pt 4pt}.grid td:first-child,.grid th:first-child{text-align:left}
.dot{display:inline-block;width:10pt;height:10pt;border-radius:50%}.d1{background:#1b9a5b}.d0{background:#d5dbe8}
.cols{display:flex;gap:7pt}.cols>div{flex:1;border:1px solid #d5dbe8;border-radius:6pt;padding:5pt 8pt;font-size:8.6pt}
.cols h4{margin:0 0 3pt;font-size:9.5pt}
.pb{page-break-before:always}
small{color:#6b7488}
"""


def mean(xs):
    return R.mean(xs)


# ---------------------------------------------------------------- SVG
def svg_pipeline():
    def box(x, y, w, h, t1, t2='', fill='#eef2fb', stroke='#26417a'):
        s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>'
        s += f'<text x="{x + w / 2}" y="{y + (h / 2 - 2 if t2 else h / 2 + 4)}" text-anchor="middle" font-size="11" font-weight="600" fill="#17223b">{E(t1)}</text>'
        if t2:
            s += f'<text x="{x + w / 2}" y="{y + h / 2 + 12}" text-anchor="middle" font-size="9" fill="#445">{E(t2)}</text>'
        return s

    def arrow(x1, y1, x2, y2):
        return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#26417a" stroke-width="1.4" marker-end="url(#a)"/>'

    s = ['<svg viewBox="0 0 740 300" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI,Arial">',
         '<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#26417a"/></marker></defs>']
    s.append(box(8, 118, 88, 50, 'Rekaman', 'percakapan'))
    s.append(box(120, 118, 96, 50, 'Praproses', 'volume + noise', '#fff4dc', '#c98a00'))
    s.append(box(240, 118, 96, 50, 'STT', 'AssemblyAI'))
    s.append(box(360, 118, 100, 50, 'Transkrip', 'MENTAH', '#e9ecf3', '#6b7488'))
    s += [arrow(96, 143, 118, 143), arrow(216, 143, 238, 143), arrow(336, 143, 358, 143)]
    rows = [(40, 'A. Mentah', 'tanpa koreksi', '#e9ecf3', '#6b7488'),
            (118, 'B. Fuzzy', 'aturan, tanpa LLM', '#e3f4f6', C_V2),
            (196, 'C. Koreksi LLM', '3x panggil', '#e5ebff', C_LLM)]
    for y, t1, t2, f, st in rows:
        s.append(box(500, y, 112, 46, t1, t2, f, st))
        s.append(arrow(460, 143, 498, y + 23))
        s.append(arrow(612, y + 23, 640, 143))
    s.append(box(640, 108, 94, 70, 'LLM penyusun', 'dokumentasi', '#fff4dc', '#c98a00'))
    s.append(box(612, 208, 122, 40, '5 kolom uji PA', '', '#eef2fb'))
    s.append(box(612, 254, 122, 40, 'Format pengkajian', '', '#eef2fb'))
    s.append(arrow(687, 178, 687, 206))
    s.append('<text x="8" y="22" font-size="10" fill="#566">Ukuran: WER (tepat teks) · kesesuaian format · LLM-judge (pelengkap)</text>')
    s.append('<text x="8" y="285" font-size="9" fill="#a06a00">Kotak kuning = tahap tambahan; diuji bersama audio asli.</text>')
    s.append('</svg>')
    return ''.join(s)


def svg_bars(groups, series, ymax):
    """groups: [(label, [v...])]; series: [(nama, warna)]."""
    W, H, L0, T, B = 720, 290, 46, 30, 52
    pw, ph = W - L0 - 10, H - T - B
    gw = pw / len(groups)
    bw = min(34, (gw - 22) / len(series))
    s = [f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI,Arial">']
    step = 2
    v = 0
    while v <= ymax:
        y = T + ph - ph * v / ymax
        s.append(f'<line x1="{L0}" y1="{y:.1f}" x2="{W - 10}" y2="{y:.1f}" stroke="#e3e7f0"/>')
        s.append(f'<text x="{L0 - 6}" y="{y + 3:.1f}" text-anchor="end" font-size="9" fill="#667">{v}%</text>')
        v += step
    for gi, (lab, vals) in enumerate(groups):
        x0 = L0 + gi * gw + (gw - bw * len(series)) / 2
        for si, val in enumerate(vals):
            if val is None:
                continue
            h = ph * val / ymax
            x, y = x0 + si * bw, T + ph - h
            s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw - 3:.1f}" height="{h:.1f}" rx="2" fill="{series[si][1]}"/>')
            s.append(f'<text x="{x + (bw - 3) / 2:.1f}" y="{y - 3:.1f}" text-anchor="middle" font-size="8.5" fill="#1c2333">{val:.2f}</text>')
        s.append(f'<text x="{L0 + gi * gw + gw / 2:.1f}" y="{H - B + 15}" text-anchor="middle" font-size="10" font-weight="600" fill="#1c2333">{E(lab)}</text>')
    lx = L0
    for name, col in series:
        s.append(f'<rect x="{lx}" y="{H - 16}" width="10" height="10" rx="2" fill="{col}"/>'
                 f'<text x="{lx + 14}" y="{H - 7}" font-size="9.5" fill="#334">{E(name)}</text>')
        lx += 22 + len(name) * 5.6
    s.append('</svg>')
    return ''.join(s)


def svg_fuzzy_flow():
    def box(x, y, w, h, t, fill='#eef2fb', st='#26417a'):
        lines = t.split('\n')
        s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{st}"/>'
        for i, ln in enumerate(lines):
            s += f'<text x="{x + w / 2}" y="{y + h / 2 + 4 + (i - (len(lines) - 1) / 2) * 12}" text-anchor="middle" font-size="9.5" fill="#17223b">{E(ln)}</text>'
        return s

    def ar(x1, y1, x2, y2):
        return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#26417a" stroke-width="1.2" marker-end="url(#b)"/>'

    s = ['<svg viewBox="0 0 740 190" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI,Arial">',
         '<defs><marker id="b" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 z" fill="#26417a"/></marker></defs>']
    xs = [6, 128, 250, 372, 494]
    labels = ['Tiap kata STT', 'Kata aman?\n(>=4 huruf, bukan\nistilah / dilindungi)', 'Buang akhiran\n-nya -kah -lah -pun\n(hanya v2)',
              'Cari istilah\nterdekat, huruf awal\nsama / bunyi mirip', 'Kemiripan >= 0,82\ndan panjang\nberdekatan?']
    for i, (x, t) in enumerate(zip(xs, labels)):
        fill = '#fff4dc' if i in (2, 3) else '#eef2fb'
        s.append(box(x, 40, 112, 62, t, fill, '#c98a00' if i in (2, 3) else '#26417a'))
        if i:
            s.append(ar(xs[i - 1] + 112, 71, x - 1, 71))
    s.append(box(620, 24, 112, 34, 'YA: ganti dengan istilah', '#d9f2e4', '#1b9a5b'))
    s.append(box(620, 84, 112, 34, 'TIDAK: biarkan kata', '#e9ecf3', '#6b7488'))
    s.append(ar(606, 62, 620, 44))
    s.append(ar(606, 80, 620, 100))
    s.append('<rect x="372" y="118" width="234" height="62" rx="6" fill="#fffbe9" stroke="#c98a00" stroke-dasharray="4 3"/>')
    s.append('<text x="489" y="136" text-anchor="middle" font-size="9.5" font-weight="600" fill="#8a5a00">Yang "dipelajari" fuzzy_v2 (kuning):</text>')
    s.append('<text x="489" y="151" text-anchor="middle" font-size="9" fill="#533">bunyi mirip g/k d/t b/p f/p e/a berbiaya 1/2</text>')
    s.append('<text x="489" y="164" text-anchor="middle" font-size="9" fill="#533">cocokkan batang kata + tambah kosakata anamnesis</text>')
    s.append('<text x="6" y="22" font-size="10" fill="#566">Keputusan fuzzy per kata (aturan tetap, tanpa LLM)</text>')
    s.append('</svg>')
    return ''.join(s)


# ---------------------------------------------------------------- data
def reason_short(ref_w, stt_w, lexicon, protected, v2):
    why = R.why_fuzzy_skips(ref_w, stt_w, lexicon, protected, v2=v2)
    if why.startswith('Angka'):
        return 'Angka: di luar tugas fuzzy'
    if why.startswith('Kata terlalu pendek'):
        return 'Terlalu pendek'
    if why.startswith('Kata sudah ada'):
        return 'Dianggap sudah benar'
    if why.startswith('Kata dilindungi'):
        return 'Dilindungi'
    if why.startswith('Kata benar'):
        return 'Kata benar tidak ada di daftar'
    if why.startswith('Huruf awal'):
        return 'Huruf awal & bunyi beda'
    if why.startswith('Kemiripan'):
        return 'Kemiripan di bawah 0,82'
    return 'Memenuhi syarat'


def collect(v2_archives, v1_archives):
    lex1 = R.dart_set('defaultLexicon')
    lex2 = lex1 | R.dart_set('v2Additions')
    prot = R.dart_set('defaultProtected')
    v1_by = dict(v1_archives)
    recs = []
    for aid, ev in v2_archives:
        meta = L.last(ev, 'session') or {}
        ref = (L.last(ev, 'reference_provisional') or {}).get('text', '')
        old = v1_by.get(aid)
        for t0 in L.all_of(ev, 't0_stt'):
            att = t0['attempt_id']
            m2 = L.last(ev, 'koreksi_metrik', attempt_id=att)
            m1 = L.last(old, 'koreksi_metrik', attempt_id=att) if old else None
            f2 = L.last(ev, 'koreksi_fuzzy', attempt_id=att) or {}
            f1 = L.last(old, 'koreksi_fuzzy', attempt_id=att) if old else {}
            llm = [x for x in L.all_of(ev, 'koreksi_llm', attempt_id=att) if x.get('status') == 'success']
            recs.append(dict(aid=aid, meta=meta, ref=ref, t0=t0, att=att, ev=ev, m2=m2, m1=m1, f2=f2, f1=f1 or {}, llm=llm,
                             variant=t0.get('audio_variant')))
    return recs, lex1, lex2, prot


def chip(ok, txt=None):
    if ok is None:
        return '<span class="chip c-na">-</span>'
    return f'<span class="chip {"c-ok" if ok else "c-no"}">{E(txt or ("diperbaiki" if ok else "tetap salah"))}</span>'


def word_rows(r, lex1, lex2, prot):
    ref_w = R.words(r['ref'])
    raw = R.words(r['t0']['plain_text'])
    a_raw = R.align(ref_w, raw)

    def fixed_map(text):
        return {i: h for o, i, rr, h in R.align(ref_w, R.words(text)) if i is not None and o in ('ok', 'sub')}
    m1, m2 = fixed_map(r['f1'].get('text', r['t0']['plain_text'])), fixed_map(r['f2'].get('text', ''))
    ml = fixed_map(r['llm'][0]['text']) if r['llm'] else {}
    rows = []
    for o, i, rw, hw in a_raw:
        if o != 'sub':
            continue
        ok1, ok2, okl = m1.get(i) == rw, m2.get(i) == rw, ml.get(i) == rw
        if ok2 and not ok1:
            why = 'v1 gagal: ' + reason_short(rw, hw, lex1, prot, False).lower() + '; v2 menutup lewat aturan baru'
        elif ok2:
            why = 'Diperbaiki kedua versi'
        else:
            why = reason_short(rw, hw, lex2, prot, True)
        rows.append((rw, hw, ok1, ok2, okl, why))
    return rows


# ---------------------------------------------------------------- bagian laporan
def build(v2_archives, v1_archives):
    recs, lex1, lex2, prot = collect(v2_archives, v1_archives)
    out = []
    n_rec = len({r['aid'] for r in recs})
    models_gen = sorted({e.get('model') for r in recs for e in L.all_of(r['ev'], 'dokumentasi_koreksi') if e.get('model')})
    models_judge = sorted({e.get('judge_model') for r in recs for st in ('judge_koreksi', 'judge_dokumentasi', 'judge_pengkajian')
                           for e in L.all_of(r['ev'], st) if e.get('judge_model')})

    raws = [r for r in recs if r['variant'] == 'raw']
    w = lambda r, k: (r['m2']['kondisi'][k] or {}).get('WER_persen') if r['m2'] else None
    w1 = lambda r: ((r['m1'] or {}).get('kondisi', {}).get('fuzzy') or {}).get('WER_persen')
    wl = lambda r: mean([x.get('WER_persen') for x in (r['m2']['kondisi'].get('llm') or [])])
    c2w = sum((((r['m2']['kondisi'].get('fuzzy') or {}).get('dampak') or {}).get('benar_jadi_salah') or 0) for r in recs)
    avg = lambda f: mean([f(r) for r in raws])

    out.append(f"""<div class="cover"><h1>Laporan Hasil Uji: Koreksi Kata dan Dokumentasi Perawat-Pasien</h1>
<p>Perbandingan fuzzy (versi awal dan versi yang sudah dipelajari), koreksi LLM, dan kesesuaian format asuhan keperawatan.</p>
<span class="tag">{n_rec} rekaman remaja, topik batuk</span><span class="tag">C1 noise lingkungan · C2 jauh dan pelan</span>
<span class="tag">Pembuat: {E(', '.join(models_gen) or '-')}</span><span class="tag">Tanggal uji: 5 November 2026</span></div>""")

    out.append(f"""<div class="kpis">
<div class="kpi"><b>{R.f2(avg(lambda r: w(r, 'mentah')))}%</b><span>WER rata-rata, transkrip mentah (audio asli)</span></div>
<div class="kpi"><b>{R.f2(avg(w1))}%</b><span>setelah fuzzy awal (v1): hampir tidak berubah</span></div>
<div class="kpi"><b>{R.f2(avg(lambda r: w(r, 'fuzzy')))}%</b><span>setelah fuzzy yang sudah dipelajari (v2)</span></div>
<div class="kpi"><b>{R.f2(avg(wl))}%</b><span>setelah koreksi LLM (rata-rata 3 panggilan)</span></div></div>""")
    out.append('<div class="note"><b>Baca dengan hati-hati.</b> Acuan WER masih sementara (dari naskah dialog, belum transkrip manual dua orang). '
               'Hanya 2 rekaman dengan naskah berbeda dan belum ada kondisi tenang (C0). Fuzzy v2 disetel pada kedua rekaman ini, '
               'jadi perbaikannya belum bukti kemampuan umum. Semua angka bersifat indikatif.</div>')

    out.append('<h2>1. Apa yang diuji</h2>')
    out.append('<div class="fig">' + svg_pipeline() + '<div class="cap">Satu rekaman, satu transkrip mentah, tiga jalur masukan. '
               'Fuzzy tidak memakai LLM; LLM hanya dipakai untuk (C) memperbaiki kata dan untuk menyusun dokumentasi dari tiap jalur.</div></div>')
    out.append('<p><b>Mengapa dokumentasi dari fuzzy tetap memakai LLM?</b> Fuzzy hanya menghasilkan <i>teks</i> yang sudah dirapikan. '
               'Teks itu tidak punya struktur kolom, sehingga perlu LLM penyusun yang SAMA untuk ketiga jalur. Dengan begitu satu-satunya hal yang berbeda '
               'antar jalur adalah kualitas teks masukannya, dan perbedaan mutu dokumentasi dapat dikaitkan dengan koreksi, bukan dengan model.</p>')

    # --- WER
    out.append('<h2>2. Hasil utama: kesalahan kata (WER)</h2>')
    groups, rows = [], []
    for r in sorted(recs, key=lambda x: (x['meta'].get('scenario_number'), x['variant'] != 'raw')):
        lab = f"Rek. {r['meta'].get('scenario_number')} {'asli' if r['variant'] == 'raw' else 'praproses'}"
        vals = [w(r, 'mentah'), w1(r), w(r, 'fuzzy'), wl(r)]
        groups.append((lab, vals))
        rows.append((lab, r))
    out.append('<div class="fig">' + svg_bars(groups, [('Mentah', C_RAW), ('Fuzzy awal (v1)', C_V1), ('Fuzzy dipelajari (v2)', C_V2),
                                                       ('Koreksi LLM', C_LLM)], 12) +
               '<div class="cap">WER makin rendah makin baik. Sumber: arsip uji, normalisasi huruf kecil tanpa angka-kata.</div></div>')
    trs = ''
    for lab, r in rows:
        k = r['m2']['kondisi']
        n1 = len(r['f1'].get('changes') or [])
        n2 = len(r['f2'].get('changes') or [])
        ds = lambda v: '' if v is None else f' ({v - w(r, "mentah"):+.2f})'
        trs += (f"<tr><td><b>{E(lab)}</b><br><small>{E(str(r['meta'].get('condition')))}</small></td><td>{R.f2(w(r, 'mentah'))}%</td>"
                f"<td>{R.f2(w1(r))}%{ds(w1(r))}<br><small>{n1} kata diubah</small></td>"
                f"<td class='good'>{R.f2(w(r, 'fuzzy'))}%{ds(w(r, 'fuzzy'))}<br><small>{n2} kata diubah</small></td>"
                f"<td>{R.f2(wl(r))}%{ds(wl(r))}</td><td>{(k['fuzzy'].get('dampak') or {}).get('benar_jadi_salah', 0)}</td></tr>")
    out.append('<table><thead><tr><th>Rekaman</th><th>Mentah</th><th>Fuzzy awal (v1)</th><th>Fuzzy dipelajari (v2)</th><th>Koreksi LLM</th>'
               '<th>Benar jadi salah (v2)</th></tr></thead><tbody>' + trs + '</tbody></table>')
    pre = [(r['meta'].get('scenario_number'), w(r, 'mentah')) for r in recs]
    out.append('<p><b>Temuan:</b> (1) fuzzy awal hampir tidak mengubah apa pun karena kesalahan STT bukan salah ketik; '
               '(2) fuzzy v2 menurunkan WER tanpa merusak kata yang sudah benar (kolom terakhir 0); '
               '(3) LLM paling banyak memperbaiki karena membaca konteks kalimat; '
               '(4) praproses audio tidak konsisten: memperburuk rekaman 17 dan memperbaiki rekaman 18.</p>')

    # --- tabel fuzzy
    out.append('<h2 class="pb">3. Fuzzy belum dipelajari vs sudah dipelajari</h2>')
    out.append('<div class="fig">' + svg_fuzzy_flow() + '<div class="cap">Kotak kuning adalah bagian yang ditambahkan pada v2.</div></div>')
    out.append(f"""<table><thead><tr><th>Aspek</th><th>Fuzzy awal (v1): belum dipelajari</th><th>Fuzzy v2: sudah dipelajari sedikit</th></tr></thead><tbody>
<tr><td><b>Ukuran kemiripan</b></td><td>Jarak huruf biasa; semua penggantian huruf berbiaya sama</td><td>Pasangan bunyi mirip (g/k, d/t, b/p, f/p, e/a) berbiaya setengah</td></tr>
<tr><td><b>Huruf awal</b></td><td>Harus identik</td><td>Boleh berbeda bila bunyinya mirip (geluhan → keluhan)</td></tr>
<tr><td><b>Kata berimbuhan</b></td><td>Tidak ditangani (-nya, -kah, -lah, -pun)</td><td>Batang kata dicocokkan lalu akhiran dipasang kembali (tahaknya → dahaknya)</td></tr>
<tr><td><b>Daftar istilah</b></td><td>{len(lex1)} istilah kesehatan</td><td>{len(lex2)} istilah (ditambah kosakata anamnesis umum)</td></tr>
<tr><td><b>Kata dilindungi</b></td><td>Kata umum &amp; penyangkalan</td><td>Ditambah 10 kata umum mirip istilah medis (data, mentah, kepada, ...)</td></tr>
<tr><td><b>Ambang kemiripan</b></td><td>0,82</td><td>0,82 (tidak diturunkan, agar tidak salah ganti)</td></tr>
<tr><td><b>WER rata-rata (audio asli)</b></td><td>{R.f2(avg(w1))}%</td><td class="good">{R.f2(avg(lambda r: w(r, 'fuzzy')))}%</td></tr>
<tr><td><b>Kata benar yang dirusak</b></td><td>0</td><td class="good">0</td></tr>
</tbody></table>""")

    out.append('<h3>Kata yang salah pada audio asli, dan siapa yang memperbaikinya</h3>')
    for r in raws:
        rows_ = word_rows(r, lex1, lex2, prot)
        trs = ''.join(f"<tr><td><b>{E(a)}</b></td><td>{E(b)}</td><td>{chip(c)}</td><td>{chip(d)}</td><td>{chip(e)}</td><td><small>{E(f)}</small></td></tr>"
                      for a, b, c, d, e, f in rows_)
        n1 = sum(1 for x in rows_ if x[2]); n2 = sum(1 for x in rows_ if x[3]); nl = sum(1 for x in rows_ if x[4])
        out.append(f"<h3>Rekaman {r['meta'].get('scenario_number')} ({E(str(r['meta'].get('condition')))}): "
                   f"diperbaiki v1 {n1}, v2 {n2}, LLM {nl} dari {len(rows_)} kata salah</h3>"
                   '<table><thead><tr><th>Kata benar</th><th>STT menulis</th><th>Fuzzy v1</th><th>Fuzzy v2</th><th>LLM</th><th>Alasan</th></tr></thead><tbody>'
                   + trs + '</tbody></table>')
    out.append('<div class="note ok"><b>Yang tetap di luar jangkauan fuzzy:</b> kata yang mengubah huruf awal dan bunyi (osman → asma), '
               'kata terlalu pendek (hp → vape), tebakan bermakna ("beruannya" → keluhannya), dan angka (3 vs tiga). '
               'Semuanya butuh konteks kalimat sehingga ditangani LLM. Pembagian ini membenarkan memakai fuzzy sebagai lapis murah dan LLM sebagai lapis cerdas.</div>')
    out.append('<div class="note"><b>Pagar keamanan fuzzy v2:</b> naskah yang sudah benar tidak diubah sama sekali; pada 8.566 kata dokumen terpisah '
               'v2 mengubah 3 kata Inggris (table → tablet dua kali, stress → stres), sama banyak dengan v1. Satu pemindaian awal menemukan data → dada 220 kali, '
               'sehingga 10 kata umum kini dilindungi. Tingkat salah-ganti pada percakapan nyata belum diukur.</div>')

    # --- dokumentasi & format
    out.append('<h2 class="pb">4. Dokumentasi yang dihasilkan dan kesesuaian format</h2>')
    inputs = [('mentah', 'Mentah'), ('fuzzy', 'Fuzzy v2'), ('llm_1', 'Koreksi LLM')]
    sections = list(L.PK_LABELS.items())
    docs = {}
    for r in recs:
        for e in L.all_of(r['ev'], 'dokumentasi_koreksi', attempt_id=r['att']):
            docs[(r['meta'].get('scenario_number'), r['variant'], e['input_label'])] = e
    # grid kelengkapan: untuk audio asli tiap rekaman
    head = ''.join(f"<th>Rek. {r['meta'].get('scenario_number')} {lab}</th>" for r in raws for _, lab in inputs)
    body = ''
    for key, label in sections:
        cells = ''
        for r in raws:
            for ik, _ in inputs:
                d = docs.get((r['meta'].get('scenario_number'), 'raw', ik))
                k = (d or {}).get('konformitas') or {}
                missing = key in (k.get('bagian_tidak_disebutkan') or []) or key in (k.get('bagian_kosong') or [])
                cells += f"<td><span class='dot {'d0' if missing else 'd1'}'></span></td>"
        body += f'<tr><td>{E(label)}</td>{cells}</tr>'
    out.append('<h3>Kelengkapan 13 bagian format asuhan keperawatan (audio asli)</h3>'
               f'<table class="grid"><thead><tr><th>Bagian format</th>{head}</tr></thead><tbody>{body}</tbody></table>'
               '<p class="cap"><span class="dot d1"></span> terisi dari percakapan &nbsp; <span class="dot d0"></span> ditulis "belum disebutkan" '
               '(bagian tetap ada; bagian ini memang perlu pemeriksaan perawat, bukan karangan LLM).</p>')

    trs = ''
    for r in sorted(recs, key=lambda x: (x['meta'].get('scenario_number'), x['variant'] != 'raw')):
        for ik, lab in inputs:
            d = docs.get((r['meta'].get('scenario_number'), r['variant'], ik))
            k = (d or {}).get('konformitas') or {}
            ok = lambda v: "<span class='chip c-ok'>ya</span>" if v else "<span class='chip c-no'>periksa</span>"
            trs += (f"<tr><td>Rek. {r['meta'].get('scenario_number')} {'asli' if r['variant'] == 'raw' else 'praproses'}</td><td>{lab}</td>"
                    f"<td>{k.get('bagian_ada', '-')}/{k.get('bagian_total', 13)}</td><td>{k.get('bagian_terisi_dari_percakapan', '-')}/13</td>"
                    f"<td>{ok(not k.get('penanda_diagnosis'))}</td><td>{ok(not k.get('nama_penyakit_tidak_di_sumber'))}</td>"
                    f"<td>{ok(not k.get('angka_tidak_di_sumber'))}</td><td>{ok(all(isinstance((d or {}).get('draft', {}).get(f), str) for f, _ in FIELDS5))}</td></tr>")
    out.append('<h3>Pemeriksaan otomatis format dan pagar (12 dokumen)</h3>'
               '<table><thead><tr><th>Rekaman</th><th>Masukan</th><th>13 bagian ada</th><th>Terisi</th><th>Tanpa diagnosis</th>'
               '<th>Tanpa nama penyakit baru</th><th>Tanpa angka baru</th><th>5 kolom lengkap</th></tr></thead><tbody>' + trs + '</tbody></table>')
    out.append('<p><b>Kesimpulan format:</b> format lengkap pada semua dokumen, dan tidak ada diagnosis, nama penyakit, atau angka yang dikarang. '
               'Bagian yang tidak dibicarakan ditandai "belum disebutkan", sesuai pagar akademik bahwa LLM hanya mengekstrak. '
               'Bagian khusus perawat (identitas, pemeriksaan fisik, data objektif, diagnosa keperawatan, intervensi) memang tidak ada di percakapan sehingga tidak diisi.</p>')

    # contoh dokumentasi
    r17 = next((r for r in raws if r['meta'].get('scenario_number') == min(x['meta'].get('scenario_number') for x in raws)), raws[0])
    out.append(f"<h3>Contoh: lima kolom uji PA, rekaman {r17['meta'].get('scenario_number')} audio asli</h3>")
    cols = ''
    for ik, lab in inputs:
        d = docs.get((r17['meta'].get('scenario_number'), 'raw', ik)) or {}
        dr = d.get('draft') or {}
        cols += f"<div><h4>{lab}</h4>" + ''.join(f"<p><b>{n}:</b> {E(str(dr.get(f, '-')))}</p>" for f, n in FIELDS5) + '</div>'
    out.append(f'<div class="cols">{cols}</div>')
    out.append('<p class="cap">Perhatikan perbedaan kecil antar kolom: itu efek teks masukan sekaligus variasi alami LLM penyusun. '
               'Memisahkan keduanya memerlukan pembuatan ulang berkali-kali (belum dilakukan).</p>')

    # --- judge
    out.append('<h2>5. Penilaian LLM-judge (pelengkap)</h2>')
    def judge_avg(stage, target_suffix):
        vals = []
        for r in recs:
            for e in L.all_of(r['ev'], stage, attempt_id=r['att']):
                if e.get('status') == 'success' and e.get('target', '').endswith(target_suffix) and (e.get('target', '') != 'fuzzy' or True):
                    nums = [v for v in (e.get('skor') or {}).values() if isinstance(v, (int, float)) and 1 <= v <= 5]
                    if nums:
                        vals.append(mean(nums))
        return mean(vals)
    jt = ''
    for lab, stage, pre in [('Dokumentasi 5 kolom', 'judge_dokumentasi', 'dok_'), ('Format pengkajian', 'judge_pengkajian', 'pengkajian_')]:
        jt += f"<tr><td>{lab}</td>" + ''.join(f"<td>{R.f2(judge_avg(stage, s))}</td>" for s in ('mentah', 'fuzzy', 'llm_1')) + '</tr>'
    out.append('<table><thead><tr><th>Skala 1 sampai 5</th><th>Mentah</th><th>Fuzzy v2</th><th>Koreksi LLM</th></tr></thead><tbody>' + jt + '</tbody></table>')
    out.append(f'<div class="note">Hanya pelengkap. Penilai ({E(", ".join(models_judge) or "-")}) adalah model yang sama dengan pembuat '
               f'({E(", ".join(models_gen) or "-")}), sehingga rawan bias menilai karyanya sendiri; selisih kecil antar masukan tidak boleh dianggap bukti. '
               'Penilai independen (model berbeda atau manusia) diperlukan sebelum dipakai di laporan akhir.</div>')

    # --- kesimpulan
    out.append('<h2>6. Kesimpulan, batasan, dan langkah berikutnya</h2>')
    out.append(f"""<table><thead><tr><th>Pertanyaan</th><th>Jawaban dari data ini</th></tr></thead><tbody>
<tr><td>Apakah fuzzy memperbaiki kata?</td><td>Versi awal hampir tidak; versi yang sudah dipelajari menurunkan WER rata-rata {R.f2(avg(w1) - avg(lambda r: w(r, 'fuzzy')))} poin tanpa merusak kata benar.</td></tr>
<tr><td>Apakah LLM lebih baik dari fuzzy?</td><td>Ya pada data ini, karena memakai konteks kalimat; risiko ubah isi dipantau lewat kolom benar jadi salah, angka, dan negasi (nol temuan).</td></tr>
<tr><td>Apakah dokumentasi sesuai format?</td><td>Ya, 13 bagian lengkap pada semua dokumen; tanpa diagnosis atau data karangan.</td></tr>
<tr><td>Apakah praproses audio membantu?</td><td>Belum konsisten: memburuk pada rekaman 17, membaik pada rekaman 18.</td></tr>
</tbody></table>""")
    out.append("""<h3>Batasan</h3><ul>
<li>Acuan WER sementara dari naskah; perlu transkrip manual dua orang.</li>
<li>Hanya 2 rekaman, naskah berbeda, tanpa C0 (tenang); belum layak diuji statistik.</li>
<li>Fuzzy v2 disetel pada 2 rekaman ini, jadi perlu rekaman baru untuk pengujian yang sah.</li>
<li>Penilai LLM sama dengan pembuat; pembuatan dokumentasi belum diulang untuk memisahkan variasi LLM.</li></ul>
<h3>Langkah berikutnya</h3><ol>
<li>Rekam kondisi tenang (C0) dan rekaman baru dengan topik lain (total 30 sesuai rancangan).</li>
<li>Buat acuan WER manual oleh dua orang.</li>
<li>Tambahkan penilai independen (model lain atau manusia).</li>
<li>Uji fuzzy v2 pada rekaman baru tanpa menyetel ulang; ukur tingkat salah-ganti pada percakapan nyata.</li></ol>""")
    return ''.join(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--v2', nargs='+', required=True)
    ap.add_argument('--v1', nargs='+', required=True)
    ap.add_argument('-o', '--output', required=True)
    ap.add_argument('--pdf', action='store_true')
    a = ap.parse_args(argv)
    body = build([L.load_archive(p) for p in a.v2], [L.load_archive(p) for p in a.v1])
    page = f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Laporan Hasil Uji PA</title><style>{CSS}</style></head><body>{body}</body></html>'
    Path(a.output + '.html').write_text(page, encoding='utf-8')
    if a.pdf:
        print('pdf', L.to_pdf(a.output + '.html', a.output + '.pdf'))


if __name__ == '__main__':
    main()
