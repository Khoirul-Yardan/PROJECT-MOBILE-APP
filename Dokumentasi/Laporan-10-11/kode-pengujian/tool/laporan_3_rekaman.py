"""Laporan PDF: uji 3 rekaman (16, 17, 18) - STT, praproses, fuzzy vs LLM, dokumentasi, LLM-judge.

    python tool/laporan_3_rekaman.py [nama-folder-uji]

Offline: hanya membaca arsip di data-penelitian/<folder>/ekspor (bawaan: uji-langsung-20261110-lengkap).
Semua WER dihitung ulang dari teks dan HARUS cocok dengan angka di arsip (assert).
Keluaran: Dokumentasi/Laporan-Uji-3-Rekaman-Fuzzy-vs-LLM.pdf
"""
import base64
import hashlib
import html as H
import io
import json
import re
import sys
from pathlib import Path

import laporan_hasil_uji as L
from laporan_data_asli import align, Raw, good, bad, table, e

ROOT = Path(__file__).resolve().parent.parent
FOLDER = sys.argv[1] if len(sys.argv) > 1 else 'uji-langsung-20261110-lengkap-v3'
OUT_PDF = ROOT / 'Dokumentasi/Laporan-10-11/Laporan-Uji-3-Rekaman-Fuzzy-vs-LLM.pdf'
WORK = ROOT / 'Dokumentasi/.work-laporan-3-rekaman'
FAKTA = ROOT / 'docs/PAKET-UJI-PA/naskah-v4'
VAR = {'raw': 'Audio asli', 'praproses': 'Audio praproses'}
KOND = {'C0': 'tenang', 'C1': 'kipas/AC', 'C2': 'jauh dan pelan'}
NAMA = {16: 'Rekaman 16 (tenang)', 17: 'Rekaman 17 (kipas/AC)', 18: 'Rekaman 18 (jauh dan pelan)'}
C_STT, C_FZ, C_LLM, C_OK = '#7b8794', '#d98c1f', '#2563a8', '#1f8a5b'


def pct(v, nd=1):
    return f'{v:.{nd}f}'.replace('.', ',') + '%'


def num(v, nd=1):
    return f'{v:.{nd}f}'.replace('.', ',')


def acc(m):
    return max(0.0, 100 - m['wer'])


# ---------------------------------------------------------------- muat data
JUDGE = {'hasil': {}}


def load():
    JUDGE['hasil'], JUDGE['models'] = {}, {}
    for jf in sorted((ROOT / 'data-penelitian' / FOLDER).glob('judge-*.json')):
        d = json.loads(jf.read_text(encoding='utf-8'))
        for k, j in d['hasil'].items():
            if j and k not in JUDGE['hasil']:
                JUDGE['hasil'][k] = j
                JUDGE['models'][k] = d['model']
    JUDGE['model'] = ', '.join(sorted(set(JUDGE['models'].values()))) or None
    R, srcs, checks = {}, [], 0
    for f in sorted((ROOT / 'data-penelitian' / FOLDER / 'ekspor').rglob('*-data.json')):
        _, ev = L.load_archive(f)
        srcs.append({'berkas': str(f.relative_to(ROOT)).replace('\\', '/'),
                     'sha256': hashlib.sha256(f.read_bytes()).hexdigest()})
        sess = L.last(ev, 'session')
        sc = sess['scenario_number']
        ref = L.last(ev, 'reference_provisional')['text']
        rec = {'sc': sc, 'code': sess['recording_code'], 'cond': sess['condition'], 'ref': ref, 'var': {}}
        pre = L.last(ev, 'praproses')
        for var in ('raw', 'praproses'):
            stt = L.last(ev, 't0_stt', audio_variant=var)
            txt = stt['plain_text']
            v = {'stt_text': txt, 'stt_ms': stt['stt_processing_ms'], 'dur_ms': stt['audio_duration_ms_provider'],
                 'speakers': stt.get('speakers_detected'), 'segments': stt['segments'], 'M': {}}
            v['M']['STT saja'] = align(ref, txt)
            fz = L.last(ev, 'koreksi_fuzzy', audio_variant=var)
            assert fz['input_sha256'] == hashlib.sha256(txt.encode()).hexdigest()
            v['M']['Fuzzy'] = align(ref, fz['text'])
            v['fz'] = fz
            llms = sorted([x for x in L.all_of(ev, 'koreksi_llm', audio_variant=var)], key=lambda x: x['run'])
            v['llm_n_ok'] = sum(1 for x in llms if x['status'] == 'success' and x.get('text'))
            v['llm_n_all'] = len(llms)
            v['llm_ms'] = [x['elapsed_ms'] for x in llms if x['status'] == 'success']
            v['llm_model'] = llms[0]['model'] if llms else None
            v['llm_text'] = []
            for x in llms:
                if x['status'] == 'success' and x.get('text'):
                    v['M'][f'LLM {x["run"]}'] = align(ref, x['text'])
                    v['llm_text'].append(x['text'])
            met = L.last(ev, 'koreksi_metrik', audio_variant=var)
            saved = {'STT saja': met['kondisi']['mentah'], 'Fuzzy': met['kondisi']['fuzzy']}
            for i, row in enumerate(met['kondisi'].get('llm', []), 1):
                saved[f'LLM {i}'] = row
            for k, s in saved.items():
                if k in v['M']:
                    m = v['M'][k]
                    assert (m['N'], m['S'], m['D'], m['I']) == (s['N'], s['S'], s['D'], s['I']), (sc, var, k)
                    assert abs(m['wer'] - s['WER_persen']) < 1e-9
                    checks += 1
            v['dampak'] = {'Fuzzy': met['kondisi']['fuzzy'].get('dampak'),
                           'LLM': [r.get('dampak') for r in met['kondisi'].get('llm', [])]}
            v['konsistensi'] = met.get('llm_konsistensi_wer_antar_pemanggilan_persen')
            v['docs'] = {lab: L.last(ev, 'dokumentasi_koreksi', audio_variant=var, input_label=lab)
                         for lab in ('mentah', 'fuzzy', 'llm_1')}
            v['judge'] = {}
            for k, j in JUDGE['hasil'].items():
                a, b, kind, tg = k.split('|')
                if int(a) == sc and b == var and j:
                    v['judge'][(kind, tg)] = j
            v['judge_model'] = JUDGE.get('model') if v['judge'] else None
            rec['var'][var] = v
        rec['pre'] = pre['report'] if pre and pre.get('status') == 'success' else None
        R[sc] = rec
    return R, srcs, checks


def fakta_for(sc):
    for p in sorted(FAKTA.glob('fakta-*.json')):
        d = json.loads(p.read_text(encoding='utf-8'))
        if d.get('scenario_number') == sc:
            return d['fakta']
    return []


def doc_text(d):
    five = (d or {}).get('draft') or {}
    pk = (d or {}).get('pengkajian') or {}
    return ' '.join(list(map(str, five.values())) + list(map(str, pk.values()))).lower()


def fakta_hits(d, fakta):
    t = doc_text(d)
    return [any(w.lower() in t for w in f['any']) for f in fakta]


def judge_mean(v, kind, target):
    if target == 'llm':
        target = next((t for (k, t) in v['judge'] if k == 'koreksi' and t.startswith('llm_')), None)
    j = v['judge'].get((kind, target))
    if not j:
        return None
    s = list(j['skor'].values())
    return sum(s) / len(s)


# ---------------------------------------------------------------- grafik
def png(fig):
    import matplotlib.pyplot as plt
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=170, bbox_inches='tight')
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


def style():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.spines.top': False,
                         'axes.spines.right': False, 'axes.edgecolor': '#9aa5b1'})
    return plt


def chart_accuracy(R):
    plt = style()
    fig, axes = plt.subplots(1, 3, figsize=(10.4, 3.3), sharey=True)
    for ax, (sc, rec) in zip(axes, R.items()):
        xs = [0, 1]
        vals = [acc(rec['var'][v]['M']['STT saja']) for v in ('raw', 'praproses')]
        bars = ax.bar(xs, vals, color=[C_STT, C_OK], width=0.55)
        for b, val in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, val + 1, pct(val), ha='center', fontsize=9, fontweight='bold')
        ax.set_xticks(xs)
        ax.set_xticklabels(['Audio asli', 'Audio\npraproses'])
        ax.set_title(NAMA[sc], fontsize=9.5)
        ax.set_ylim(0, 112)
        ax.axhline(100, color='#c5ccd3', lw=0.8, ls='--')
    axes[0].set_ylabel('Kata yang benar (%)')
    fig.tight_layout()
    return png(fig)


def llm_mean_acc(v):
    xs = [acc(v['M'][k]) for k in v['M'] if k.startswith('LLM')]
    return sum(xs) / len(xs) if xs else None


def chart_methods(R):
    plt = style()
    fig, axes = plt.subplots(1, 6, figsize=(11, 3.3), sharey=True)
    k = 0
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            v = rec['var'][var]
            vals = [acc(v['M']['STT saja']), acc(v['M']['Fuzzy']), llm_mean_acc(v)]
            ax = axes[k]
            cols = [C_STT, C_FZ, C_LLM]
            for i, (val, c) in enumerate(zip(vals, cols)):
                if val is None:
                    ax.text(i, 3, 'gagal', ha='center', fontsize=8, color='#b3261e')
                    continue
                ax.bar(i, val, color=c, width=0.62)
                ax.text(i, val + 1, num(val, 0 if val >= 99.5 else 1), ha='center', fontsize=8)
            ax.set_xticks([0, 1, 2])
            ax.set_xticklabels(['STT', 'Fuzzy', 'LLM'], fontsize=8)
            ax.set_title(f'{sc}\n{VAR[var].lower()}', fontsize=8.5)
            ax.set_ylim(60, 106)
            k += 1
    axes[0].set_ylabel('Kata yang benar (%)')
    fig.tight_layout()
    return png(fig)


def chart_snr(R):
    plt = style()
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    labels, before, after = [], [], []
    for sc, rec in R.items():
        if rec['pre']:
            labels.append(str(sc))
            before.append(rec['pre']['before']['snr_estimate_db'])
            after.append(rec['pre']['after']['snr_estimate_db'])
    xs = range(len(labels))
    b1 = ax.bar([x - 0.2 for x in xs], before, 0.38, color=C_STT, label='Sebelum praproses')
    b2 = ax.bar([x + 0.2 for x in xs], after, 0.38, color=C_OK, label='Sesudah praproses')
    for b in list(b1) + list(b2):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.4, num(b.get_height()), ha='center', fontsize=8.5)
    ax.set_xticks(list(xs))
    ax.set_xticklabels([NAMA[int(x)] for x in labels], fontsize=8)
    ax.set_ylabel('Selisih suara bicara dan noise (dB)')
    ax.set_ylim(0, 27)
    ax.legend(frameon=False, fontsize=8.5, ncol=2, loc='upper center')
    fig.tight_layout()
    return png(fig)


def chart_judge(R):
    plt = style()
    fig, axes = plt.subplots(1, 3, figsize=(10.4, 3.1), sharey=True)
    kinds = [('koreksi', 'Teks setelah koreksi', [('fuzzy', 'Fuzzy', C_FZ), ('llm', 'LLM', C_LLM)]),
             ('dokumentasi', 'Dokumentasi 5 kolom', [('dok_mentah', 'STT', C_STT), ('dok_fuzzy', 'Fuzzy', C_FZ), ('dok_llm_1', 'LLM', C_LLM)]),
             ('pengkajian', 'Format pengkajian', [('pengkajian_mentah', 'STT', C_STT), ('pengkajian_fuzzy', 'Fuzzy', C_FZ), ('pengkajian_llm_1', 'LLM', C_LLM)])]
    for ax, (kind, title, items) in zip(axes, kinds):
        for i, (tg, lab, col) in enumerate(items):
            vals = []
            for rec in R.values():
                for var in ('raw', 'praproses'):
                    m = judge_mean(rec['var'][var], kind, tg)
                    if m is not None:
                        vals.append(m)
            if vals:
                mv = sum(vals) / len(vals)
                ax.bar(i, mv, color=col, width=0.6)
                ax.text(i, mv + 0.08, f'{mv:.2f}'.replace('.', ','), ha='center', fontsize=8.5)
            else:
                ax.text(i, 0.3, 'tidak ada', ha='center', fontsize=8, color='#b3261e')
        ax.set_xticks(range(len(items)))
        ax.set_xticklabels([x[1] for x in items])
        ax.set_title(title, fontsize=9.5)
        ax.set_ylim(0, 5.6)
    axes[0].set_ylabel('Skor rata-rata (1-5)')
    fig.tight_layout()
    return png(fig)


# ---------------------------------------------------------------- analisis kesalahan
NUMW = {'nol', 'satu', 'dua', 'tiga', 'empat', 'lima', 'enam', 'tujuh', 'delapan', 'sembilan', 'sepuluh',
        'sebelas', 'seratus', 'seribu', 'belas', 'puluh'}


def is_num(t):
    return t.isdigit() or t in NUMW


def classify(m):
    """Kelompokkan kesalahan satu hasil (dibanding acuan) menjadi kategori sederhana."""
    c = {'Angka ditulis beda': 0, 'Salah dengar / salah tulis': 0, 'Kata hilang': 0, 'Kata tambahan': 0}
    for i, (op, w) in m['ops'].items():
        r = m['ref'][i]
        if op == 'D':
            c['Kata hilang'] += 1
        elif is_num(r) or is_num(w):
            c['Angka ditulis beda'] += 1
        else:
            c['Salah dengar / salah tulis'] += 1
    c['Kata tambahan'] = sum(len(v) for v in m['ins'].values())
    return c


def error_list(m, limit=60):
    """Daftar kesalahan: (konteks, acuan, hasil)."""
    ref = m['ref']
    rows = []
    keys = sorted([('o', i) for i in m['ops']] + [('i', i) for i in m['ins']], key=lambda k: (k[1], k[0] == 'i'))
    for kind, i in keys[:limit]:
        left = ' '.join(ref[max(0, i - 3):i])
        if kind == 'o':
            op, w = m['ops'][i]
            right = ' '.join(ref[i + 1:i + 3])
            rows.append((f'{left} [{ref[i]}] {right}', ref[i], '(tidak ada)' if op == 'D' else w))
        else:
            rows.append((f'{left} ▸ {" ".join(ref[i:i + 2])}', '(tidak ada)', '+ ' + ' '.join(m['ins'][i])))
    return rows


# ---------------------------------------------------------------- HTML
CSS = """
@page{size:A4;margin:14mm 13mm 15mm 13mm}
*{box-sizing:border-box}
body{font-family:'Segoe UI',Arial,sans-serif;font-size:10.2pt;line-height:1.5;color:#1b2430;margin:0}
.cover{background:#14365d;color:#fff;padding:20pt 20pt 16pt;border-radius:5pt;margin-bottom:12pt}
.cover small{letter-spacing:.07em;text-transform:uppercase;font-size:8pt;opacity:.8}
.cover h1{font-size:22pt;line-height:1.2;margin:5pt 0 6pt;color:#fff}
.cover p{margin:0;font-size:10pt;opacity:.92}
h2{font-size:14.5pt;color:#14365d;margin:16pt 0 6pt;padding-bottom:3pt;border-bottom:2px solid #cfdbea;page-break-after:avoid}
h3{font-size:11.5pt;margin:11pt 0 4pt;color:#26364a;page-break-after:avoid}
p{margin:4pt 0 6pt}
table{border-collapse:collapse;width:100%;margin:5pt 0 9pt;font-size:8.8pt}
th{background:#14365d;color:#fff;text-align:left;font-weight:600;padding:4pt 5pt;border:1px solid #14365d}
td{border:1px solid #cfd6df;padding:3.5pt 5pt;vertical-align:top}
tbody tr:nth-child(even) td{background:#f5f8fb}
tr{page-break-inside:avoid}
table.doc td{font-size:8.3pt}
td.n,th.n{text-align:right;white-space:nowrap}
.ok{color:#1b7a4d;font-weight:600}.no{color:#b3261e;font-weight:600}
.cards{display:flex;gap:7pt;margin:8pt 0 6pt}
.card{flex:1;border:1px solid #cfd6df;border-top:4px solid #14365d;border-radius:3pt;padding:7pt 9pt;background:#fbfcfe}
.card b{display:block;font-size:16pt;color:#14365d;line-height:1.15}
.card span{font-size:8.4pt;color:#4a5563}
.key{border-left:5px solid #1f8a5b;background:#eef8f3;padding:7pt 10pt;margin:8pt 0;font-size:9.8pt}
.note{border-left:5px solid #d98c1f;background:#fff7e8;padding:7pt 10pt;margin:8pt 0;font-size:9.4pt}
.warn{border-left:5px solid #b3261e;background:#fdf1f0;padding:7pt 10pt;margin:8pt 0;font-size:9.4pt}
img{width:100%;margin:4pt 0}
img.half{width:62%;display:block;margin:4pt auto}
.cap{font-size:8.3pt;color:#4a5563;margin:0 0 7pt}
.pb{page-break-before:always}
ul{margin:3pt 0 6pt 16pt;padding:0}li{margin:2.5pt 0}
.small{font-size:8.5pt;color:#4a5563}
.flow{display:flex;align-items:stretch;gap:4pt;margin:8pt 0}
.fb{flex:1;border:1.5px solid #14365d;border-radius:4pt;padding:6pt 5pt;text-align:center;font-size:8.6pt;background:#f2f6fb}
.fb b{display:block;color:#14365d;margin-bottom:2pt;font-size:9pt}
.fa{display:flex;align-items:center;color:#14365d;font-weight:700;font-size:13pt}
.fb.g{background:#eef8f3;border-color:#1f8a5b}.fb.g b{color:#1f8a5b}
.fb.o{background:#fff7e8;border-color:#d98c1f}.fb.o b{color:#a8650c}
.fb.b{background:#eef4fc;border-color:#2563a8}.fb.b b{color:#2563a8}
.split{display:flex;gap:6pt}.split>div{flex:1}
.bar{height:11pt;background:#e3e8ee;border-radius:3pt;overflow:hidden;margin:2pt 0 5pt}
.bar i{display:block;height:100%;background:#1f8a5b}
.bar i.r{background:#d98c1f}
"""


def flow_main():
    return """
<div class="flow">
 <div class="fb"><b>1. Rekaman</b>percakapan perawat-pasien (3 rekaman)</div><div class="fa">&#9654;</div>
 <div class="fb g"><b>2. Dua versi audio</b>audio asli<br>audio praproses</div><div class="fa">&#9654;</div>
 <div class="fb"><b>3. STT</b>suara jadi teks (AssemblyAI)</div><div class="fa">&#9654;</div>
 <div class="fb"><b>4. Teks mentah</b>pembanding, tidak diubah</div>
</div>
<div class="flow">
 <div class="fb"><b>4. Teks mentah</b>(sama untuk kedua metode)</div><div class="fa">&#9654;</div>
 <div class="fb o"><b>5a. Fuzzy</b>cocokkan kata dengan daftar istilah<br>1 kali</div>
 <div class="fa" style="font-size:10pt">atau</div>
 <div class="fb b"><b>5b. LLM</b>model bahasa memperbaiki salah dengar<br>3 kali</div><div class="fa">&#9654;</div>
 <div class="fb"><b>6. Hitung WER</b>dibanding naskah acuan</div>
</div>
<div class="flow">
 <div class="fb"><b>7. Dokumentasi</b>dari teks mentah, fuzzy, dan LLM</div><div class="fa">&#9654;</div>
 <div class="fb"><b>8. Format pengkajian</b>13 bagian, mengikuti contoh formulir</div><div class="fa">&#9654;</div>
 <div class="fb b"><b>9. LLM-judge</b>model lain menilai skor 1-5</div>
</div>"""


def build(R, srcs, checks):
    A = []
    P = A.append
    recs = list(R.values())
    img_acc = chart_accuracy(R)
    img_met = chart_methods(R)
    img_snr = chart_snr(R)
    img_judge = chart_judge(R)

    P('<div class="cover"><small>Proyek Akhir D3 PENS PSDKU Lamongan · Bot BPJS · Pengujian word error STT</small>'
      '<h1>Hasil Uji 3 Rekaman: Fuzzy dan LLM untuk Memperbaiki Hasil Speech-to-Text</h1>'
      '<p>Data asli, audio asli dan audio praproses, dokumentasi pengkajian keperawatan, dan penilaian LLM-judge. '
      'Disusun 10 November 2026 mengikuti dokumen <i>Perbandingan Metode Word Error PA v4</i>.</p></div>')

    # ---------------- 1. jawaban singkat
    def stt(sc, var): return R[sc]['var'][var]['M']['STT saja']
    P('<h2>1. Jawaban Singkat</h2>')
    P('<div class="cards">')
    for sc, rec in R.items():
        a, b = acc(stt(sc, 'raw')), acc(stt(sc, 'praproses'))
        P(f'<div class="card"><span>{e(NAMA[sc])}</span><b>{pct(a)} → {pct(b)}</b>'
          f'<span>kata benar: audio asli → audio praproses (STT saja)</span></div>')
    P('</div>')
    P('<p class="small">Angka "kata benar" = 100% dikurangi WER (word error rate). Contoh: WER 12% berarti 88% kata benar.</p>')
    P('<div id="ringkas-temuan"></div>')
    P('@@TEMUAN@@')

    # ---------------- 2. cara uji
    P('<h2>2. Cara Pengujian</h2>')
    P('<p>Pertanyaan yang dijawab: bila hasil STT yang <b>sama</b> diperbaiki dengan <b>fuzzy matching</b> atau dengan <b>LLM</b>, '
      'apakah kata yang salah menjadi lebih sedikit atau justru lebih banyak? Alurnya:</p>')
    P(flow_main())
    P('<table><thead><tr><th>Istilah</th><th>Artinya dalam bahasa sederhana</th></tr></thead><tbody>'
      '<tr><td><b>STT</b></td><td>Speech-to-Text: mesin yang mengubah suara menjadi tulisan. Hasilnya dipakai sebagai pembanding ("tanpa koreksi").</td></tr>'
      '<tr><td><b>Praproses audio</b></td><td>Audio dibersihkan sebelum dikirim ke STT: suara dinaikkan sampai cukup keras dan noise dikurangi.</td></tr>'
      '<tr><td><b>Fuzzy matching</b></td><td>Aturan tetap: kata yang mirip istilah kesehatan di daftar (misalnya "mutah") diganti ke bentuk benar ("muntah"). Tidak memakai AI, hasilnya selalu sama.</td></tr>'
      '<tr><td><b>LLM</b></td><td>Model bahasa (AI) yang diminta memperbaiki kata salah dengar tanpa menambah atau mengurangi isi. Dipanggil 3 kali karena jawabannya bisa berbeda tiap kali.</td></tr>'
      '<tr><td><b>WER</b></td><td>Persentase kata yang salah ganti, hilang, atau tertambah dibanding naskah acuan. Makin kecil makin baik.</td></tr>'
      '<tr><td><b>LLM-judge</b></td><td>Model AI <u>lain</u> yang menilai hasil dengan rubrik skor 1-5. Hanya pelengkap, bukan pengganti penilaian manusia.</td></tr>'
      '</tbody></table>')
    P('<div class="note"><b>Aturan adil (sesuai v4):</b> fuzzy dan LLM menerima teks STT yang identik; teks asli tidak ditimpa; '
      'dokumentasi hanya merangkum isi percakapan dan tidak menetapkan diagnosis; verifikasi dokter dilakukan di luar aplikasi.</div>')

    P('<h3>Tiga rekaman yang diuji</h3>')
    rows = []
    for sc, rec in R.items():
        v = rec['var']['raw']
        rows.append([sc, f'Remaja, batuk ({"Dialog 2" if sc == 18 else "Dialog 1"})', KOND.get(rec['cond'], rec['cond']),
                     f'{v["dur_ms"] / 1000:.0f} detik', f'{v["M"]["STT saja"]["N"]} kata'])
    P(table(['No', 'Isi', 'Kondisi menurut pengguna', 'Durasi', 'Kata pada naskah acuan'], rows))

    # ---------------- 3. hasil STT & praproses
    P('<h2 class="pb">3. Hasil STT: Audio Asli dan Audio Praproses</h2>')
    P(f'<img src="data:image/png;base64,{img_acc}"><p class="cap">Persentase kata yang benar setelah STT (tanpa koreksi apa pun). 100% berarti sama persis dengan naskah.</p>')
    rows = []
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            m = rec['var'][var]['M']['STT saja']
            ben = m['N'] - m['S'] - m['D']
            rows.append([sc if var == 'raw' else '', VAR[var], f'{ben} dari {m["N"]}', Raw(f'<b>{pct(acc(m))}</b>'), pct(m['wer'], 2),
                         m['S'], m['D'], m['I']])
    P(table(['Rekaman', 'Versi audio', 'Kata benar', 'Kata benar (%)', 'WER', 'Salah ganti', 'Hilang', 'Tambah'], rows))
    P('<h3>Apa yang dilakukan praproses?</h3>')
    P(f'<img class="half" src="data:image/png;base64,{img_snr}"><p class="cap">SNR = seberapa jelas suara bicara dibanding noise latar. Makin tinggi makin bersih (estimasi dari rekaman, bukan alat ukur terkalibrasi).</p>')
    rows = []
    for sc, rec in R.items():
        pr = rec['pre']
        if not pr:
            continue
        rows.append([sc, f'{num(pr["before"]["snr_estimate_db"])} → {num(pr["after"]["snr_estimate_db"])} dB',
                     f'{num(pr["before"]["noise_floor_dbfs"])} → {num(pr["after"]["noise_floor_dbfs"])} dBFS',
                     f'{num(pr["before"]["active_rms_dbfs"])} → {num(pr["after"]["active_rms_dbfs"])} dBFS',
                     'highpass 80 Hz + pengurang noise + penyeimbang volume'])
    P(table(['Rekaman', 'SNR (makin tinggi makin bersih)', 'Level noise (makin rendah makin baik)', 'Level suara bicara', 'Langkah'], rows))
    P('@@PRAPROSES@@')

    # ---------------- 4. kenapa belum 100%
    P('<h2 class="pb">4. Mengapa Belum 100%?</h2>')
    P('<p>Hampir tidak ada STT yang menghasilkan 100% pada ucapan sehari-hari. Kesalahan dikelompokkan menjadi empat jenis agar mudah dibaca:</p>')
    P('<ul><li><b>Salah dengar / salah tulis</b>: kata diganti kata lain yang bunyinya mirip.</li>'
      '<li><b>Angka ditulis beda</b>: "tiga" ditulis "3" atau sebaliknya. Maknanya sama, tetapi hitungan WER menganggapnya salah.</li>'
      '<li><b>Kata hilang</b>: ucapan tidak tertangkap, biasanya karena pelan, tertutup noise, atau pembicara bertumpuk.</li>'
      '<li><b>Kata tambahan</b>: STT menulis kata yang tidak ada di naskah, misalnya "ya", "oke", atau kata ulang.</li></ul>')
    cats = ['Salah dengar / salah tulis', 'Angka ditulis beda', 'Kata hilang', 'Kata tambahan']
    rows = []
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            c = classify(rec['var'][var]['M']['STT saja'])
            rows.append([sc if var == 'raw' else '', VAR[var]] + [c[k] for k in cats] + [sum(c.values())])
    P(table(['Rekaman', 'Versi audio'] + cats + ['Total salah'], rows))
    P('@@PENYEBAB@@')
    for sc, rec in R.items():
        P(f'<h3>{e(NAMA[sc])}: kata yang berbeda dari naskah (audio asli, STT saja)</h3>')
        el = error_list(rec['var']['raw']['M']['STT saja'])
        if not el:
            P('<p class="ok">Tidak ada selisih.</p>')
            continue
        P(table(['Di sekitar kalimat (kata acuan dalam [ ])', 'Seharusnya (naskah)', 'Ditulis STT'], [[a, Raw(f'<b>{e(b)}</b>'), Raw(f'<span class="no">{e(c)}</span>')] for a, b, c in el],
                widths=['56%', '20%', '24%']))

    # ---------------- 5. fuzzy vs LLM
    P('<h2 class="pb">5. Fuzzy Melawan LLM</h2>')
    P(f'<img src="data:image/png;base64,{img_met}"><p class="cap">Persentase kata benar. Batang LLM = rata-rata dari semua pemanggilan yang berhasil (bukan hanya yang terbaik). Sumbu dimulai dari 60% agar selisih kecil terlihat.</p>')
    rows = []
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            v = rec['var'][var]
            M = v['M']
            llm = [M[k] for k in M if k.startswith('LLM')]
            lm = sum(x['wer'] for x in llm) / len(llm) if llm else None
            rows.append([sc if var == 'raw' else '', VAR[var], pct(M['STT saja']['wer'], 2), pct(M['Fuzzy']['wer'], 2),
                         pct(lm, 2) if lm is not None else 'gagal',
                         f'{pct(min(x["wer"] for x in llm), 2)} - {pct(max(x["wer"] for x in llm), 2)}' if llm else '-',
                         f'{v["llm_n_ok"]}/3'])
    P('<h3>Tabel WER (makin kecil makin baik)</h3>')
    P(table(['Rekaman', 'Versi audio', 'STT saja', 'Fuzzy', 'LLM (rata-rata)', 'LLM (rentang 3 panggilan)', 'LLM berhasil'], rows))
    P('<h3>Apakah koreksi merusak kata yang tadinya benar?</h3>')
    P('<p>Inilah risiko utama menurut dokumen v4: koreksi bisa memperbaiki kata salah, tetapi juga bisa mengubah kata benar menjadi salah.</p>')
    rows = []
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            v = rec['var'][var]
            dz = v['dampak']['Fuzzy']
            row = [sc if var == 'raw' else '', VAR[var]]
            def fmt(d):
                if not d:
                    return '-'
                return f'{d.get("salah_jadi_benar", "?")} diperbaiki / {d.get("benar_jadi_salah", "?")} dirusak'
            row.append(fmt(dz))
            row.append(' ; '.join(fmt(d) for d in v['dampak']['LLM']) or 'gagal')
            row.append(f'{num(v["konsistensi"], 2)} poin' if v['konsistensi'] is not None else '-')
            rows.append(row)
    P(table(['Rekaman', 'Versi audio', 'Fuzzy', 'LLM (panggilan 1 ; 2 ; 3)', 'Selisih antar panggilan LLM'], rows))
    P('<h3>Waktu tambahan</h3>')
    rows = []
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            v = rec['var'][var]
            rows.append([sc if var == 'raw' else '', VAR[var], f'{v["stt_ms"] / 1000:.1f} dtk',
                         f'{v["fz"]["elapsed_ms"]} ms', ' ; '.join(f'{x / 1000:.1f} dtk' for x in v['llm_ms']) or '-'])
    P(table(['Rekaman', 'Versi audio', 'Waktu STT', 'Waktu fuzzy', 'Waktu LLM (tiap panggilan)'], rows))
    P('@@FUZZYLLM@@')

    # ---------------- 6. dokumentasi
    P('<h2 class="pb">6. Hasil Dokumentasi dan Format Pengkajian</h2>')
    P('<p>Dari tiap masukan (teks mentah, hasil fuzzy, hasil LLM) sistem menyusun <b>dokumentasi lima kolom</b> dan <b>format pengkajian keperawatan</b> '
      'dengan 13 bagian yang mengikuti contoh formulir <i>Format Asuhan Keperawatan</i> (D3 Keperawatan). Bagian yang hanya bisa diisi perawat '
      '(identitas, pemeriksaan fisik, tanda vital, diagnosa) sengaja dikosongkan: sistem hanya merangkum percakapan dan <b>tidak menetapkan diagnosis</b>.</p>')
    rows = []
    for sc, rec in R.items():
        fk = fakta_for(sc)
        for var in ('raw', 'praproses'):
            v = rec['var'][var]
            cells = []
            for lab in ('mentah', 'fuzzy', 'llm_1'):
                d = v['docs'].get(lab)
                if not d or not d.get('pengkajian'):
                    cells.append('gagal dibuat')
                    continue
                c = d.get('konformitas') or {}
                h = fakta_hits(d, fk)
                cells.append(f'{c.get("bagian_terisi_dari_percakapan", "?")} dari 13 bagian terisi · {sum(h)}/{len(h)} fakta')
            rows.append([sc if var == 'raw' else '', VAR[var]] + cells)
    P(table(['Rekaman', 'Versi audio', 'Dari teks mentah', 'Dari hasil fuzzy', 'Dari hasil LLM'], rows))
    P('<p class="small">"Fakta" = jumlah hal penting pada naskah (misalnya durasi 6 hari, tidak sesak, belum minum obat hari ini) yang muncul di dokumentasi; '
      'pemeriksaan kata kunci otomatis, perkiraan kelengkapan saja.</p>')
    P('@@DOKUMENTASI@@')

    # ---------------- 7. judge
    P('<h2 class="pb">7. Penilaian LLM-judge</h2>')
    jm = next((rec['var'][var]['judge_model'] for rec in recs for var in ('raw', 'praproses') if rec['var'][var]['judge_model']), 'tidak tersedia')
    gm = next((rec['var'][var]['llm_model'] for rec in recs for var in ('raw', 'praproses') if rec['var'][var]['llm_model']), 'tidak tersedia')
    P(f'<p><b>Apa itu:</b> satu model AI diminta membaca naskah acuan dan hasil yang dinilai, lalu memberi skor 1 (sangat buruk) sampai 5 (sangat baik) '
      f'berdasarkan rubrik tetap, beserta temuan singkat. <b>Siapa:</b> pembuat koreksi dan dokumentasi = <code>{e(str(gm))}</code>, '
      f'penilai = <code>{e(str(jm))}</code> (<b>model berbeda</b> agar tidak menilai karyanya sendiri). Sumber kebenaran penilai: naskah acuan sementara.</p>')
    P('<table><thead><tr><th>Yang dinilai</th><th>Aspek (skor 1-5)</th></tr></thead><tbody>'
      '<tr><td>Teks setelah koreksi</td><td>kesesuaian isi · tidak ada isi tambahan · angka dan penyangkalan terjaga · perbaikan istilah tepat</td></tr>'
      '<tr><td>Dokumentasi 5 kolom</td><td>kesesuaian isi · kelengkapan · konsistensi fakta · tidak ada diagnosis atau saran obat</td></tr>'
      '<tr><td>Format pengkajian</td><td>kesesuaian isi · kelengkapan bagian · konsistensi fakta · tidak ada diagnosis/saran · kepatuhan format</td></tr>'
      '</tbody></table>')
    P(f'<img src="data:image/png;base64,{img_judge}"><p class="cap">Skor rata-rata semua rekaman dan kedua versi audio. Hanya hasil yang sempat dinilai (kuota harian penilai habis); jumlahnya tertera pada tabel di bawah.</p>')
    rows = []
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            v = rec['var'][var]
            def g(kind, tg):
                m = judge_mean(v, kind, tg)
                return num(m, 2) if m is not None else 'belum dinilai'
            rows.append([sc if var == 'raw' else '', VAR[var], g('koreksi', 'fuzzy'), g('koreksi', 'llm'),
                         g('dokumentasi', 'dok_mentah'), g('dokumentasi', 'dok_fuzzy'), g('dokumentasi', 'dok_llm_1'),
                         g('pengkajian', 'pengkajian_mentah'), g('pengkajian', 'pengkajian_fuzzy'), g('pengkajian', 'pengkajian_llm_1')])
    P(table(['Rekaman', 'Versi audio', 'Koreksi: fuzzy', 'Koreksi: LLM', 'Dok: STT', 'Dok: fuzzy', 'Dok: LLM', 'Pengkajian: STT', 'Pengkajian: fuzzy', 'Pengkajian: LLM'], rows))
    ndone = len(JUDGE['hasil'])
    P(f'<p class="small">Jumlah hasil yang sempat dinilai: {ndone}. Sel "belum dinilai" berarti kuota harian penilai habis, bukan nilai nol.</p>')
    P('<h3>Temuan dari penilai (maksimal 5 per rekaman)</h3>')
    seen, rows = set(), []
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            for (kind, tg), j in rec['var'][var]['judge'].items():
                for t in j.get('temuan', [])[:2]:
                    key = (sc, t[:50])
                    if key in seen or len(rows) >= 14 or sum(1 for r in rows if r[0] == sc) >= 5:
                        continue
                    seen.add(key)
                    rows.append([sc, VAR[var], tg.replace('_', ' '), t])
    P(table(['Rekaman', 'Versi audio', 'Yang dinilai', 'Temuan penilai'], rows, widths=['9%', '14%', '17%', '60%']) if rows else '<p>Tidak ada temuan tercatat.</p>')
    P('<div class="warn"><b>Batas LLM-judge:</b> penilai adalah AI, bisa keliru atau terlalu murah hati, dan hanya membandingkan dengan naskah sementara. '
      'Skor dipakai sebagai pelengkap WER dan kata kunci, bukan sebagai hasil utama. Untuk PA, sebagian hasil perlu diperiksa manusia.</div>')

    # ---------------- 8. kesimpulan & batas
    P('<h2 class="pb">8. Kesimpulan dan Batasan</h2>')
    P('@@KESIMPULAN@@')
    P('<h3>Batasan yang harus disebut jujur di laporan PA</h3>')
    P('<ul>'
      '<li><b>Acuan WER masih naskah sementara</b>, bukan transkrip manual dua orang seperti syarat v4. Bila pemeran mengubah kata saat berbicara, selisihnya dihitung sebagai kesalahan STT padahal bukan.</li>'
      '<li><b>Hanya 3 rekaman</b> (2 dengan naskah Dialog 1, 1 dengan Dialog 2); rancangan penuh v4 adalah 30 rekaman. Hasil bersifat indikatif, belum bisa diuji statistik.</li>'
      '<li><b>Fuzzy disetel pada rekaman 17 dan 18</b> (tahap sebelumnya), sehingga pada keduanya fuzzy diuntungkan. Rekaman 16 memakai naskah yang sama dengan 17, jadi tidak sepenuhnya independen.</li>'
      '<li><b>Kondisi rekaman</b> (tenang, kipas/AC, jauh-pelan) berasal dari keterangan pengguna, tidak diukur. Rekaman 16 berasal dari WhatsApp (dikompres ulang) dan alat rekam berbeda dari 17-18.</li>'
      '<li><b>Dokumentasi dibuat satu kali per masukan</b>, padahal LLM bisa berbeda tiap pemanggilan; beda antar masukan belum tentu karena koreksinya.</li>'
      '<li>Data fiktif; tidak ada data pasien nyata.</li></ul>')
    P('<h3>Jejak data</h3>')
    P(f'<p class="small">Sumber: {len(srcs)} arsip di <code>data-penelitian/{e(FOLDER)}/ekspor</code>. {checks} hitungan WER dihitung ulang dari teks dan cocok dengan angka di arsip. '
      'Hash arsip: ' + ', '.join(s['sha256'][:10] for s in srcs) + '.</p>')

    # ---------------- lampiran: dokumentasi lengkap
    P('<h2 class="pb">Lampiran A. Contoh Dokumentasi Format Pengkajian (dari hasil LLM, audio asli)</h2>')
    P('<p class="small">Bagian bertanda "________" diisi perawat dan tidak dibuat AI. Isi di bawah dibuat oleh model dari teks hasil koreksi LLM, bukan oleh dokter.</p>')
    for sc, rec in R.items():
        d = rec['var']['raw']['docs'].get('llm_1')
        P(f'<h3>{e(NAMA[sc])}</h3>')
        if not d or not d.get('pengkajian'):
            P('<p class="no">Gagal dibuat pada uji ini.</p>')
            continue
        pk = d['pengkajian']
        rows = [[lab, pk.get(k, '-')] for k, lab in L.PK_LABELS.items()]
        rows += [[n, '________ (diisi perawat)'] for n in L.NURSE_ONLY]
        P(table(['Bagian', 'Isi'], rows, 'doc', ['26%', '74%']))
    return '\n'.join(A)


def make_narasi(R):
    def llm_wers(v):
        return [m['wer'] for k, m in v['M'].items() if k.startswith('LLM')]

    def lm(v):
        w = llm_wers(v)
        return sum(w) / len(w) if w else None

    def g(sc, var):
        return R[sc]['var'][var]

    def A(sc, var):
        return pct(acc(g(sc, var)['M']['STT saja']))

    def W(sc, var, k):
        return pct(g(sc, var)['M'][k]['wer'])

    maxk = max((x['konsistensi'] or 0) for r in R.values() for x in r['var'].values())
    N = {}
    N['TEMUAN'] = (
        '<div class="key"><b>Kesimpulan utama</b><ul>'
        f'<li><b>STT saja</b> (audio asli): rekaman 16 = {A(16, "raw")}, rekaman 17 = {A(17, "raw")}, rekaman 18 = {A(18, "raw")} kata benar. Tidak ada yang 100%; alasannya dijelaskan di Bagian 4.</li>'
        f'<li><b>Praproses audio</b> membuat suara lebih bersih (SNR naik di ketiga rekaman) tetapi <b>tidak menaikkan akurasi STT</b>: 16 tetap {A(16, "praproses")}, 17 turun ke {A(17, "praproses")}, 18 tetap {A(18, "praproses")}. Bersih di telinga belum tentu lebih mudah bagi STT.</li>'
        f'<li><b>Fuzzy</b> menurunkan kesalahan pada rekaman 17 dan 18 (audio asli: {W(17, "raw", "STT saja")} → {W(17, "raw", "Fuzzy")} dan {W(18, "raw", "STT saja")} → {W(18, "raw", "Fuzzy")}) dan tidak merusak satu pun kata benar. Tetapi fuzzy sudah disetel pada dua rekaman itu; pada rekaman 16 (rekaman baru) ia tidak mengubah apa pun pada audio asli.</li>'
        f'<li><b>LLM</b> memperbaiki lebih banyak pada rekaman yang banyak salah dengar (rekaman 16 praproses: {W(16, "praproses", "STT saja")} → rata-rata {pct(lm(g(16, "praproses")))}). Namun hasilnya berbeda antar panggilan (selisih sampai {num(maxk, 1)} poin WER) dan sempat merusak kata benar pada satu panggilan.</li>'
        '<li><b>LLM-judge</b> baru menilai sebagian hasil karena kuota harian penilai habis (Bagian 7); arahnya sejalan dengan WER.</li>'
        '</ul></div>')
    N['PRAPROSES'] = (
        '<div class="note"><b>Mengapa praproses tidak menaikkan akurasi?</b> Praproses hanya menaikkan volume dan mengurangi noise yang tetap (kipas, dengung). '
        'Ia tidak bisa mengembalikan bunyi yang sudah rusak oleh kompresi atau suara pasien yang terlalu pelan. Pengurang noise juga dapat ikut menipiskan konsonan halus sehingga STT salah di kata lain '
        '(rekaman 17: "merokok" menjadi "ngerokok"). Ini dugaan dari pola kesalahan; belum diuji lewat percobaan terpisah.</div>')
    N['PENYEBAB'] = (
        '<h3>Penyebab di tiap rekaman</h3><ul>'
        '<li><b>Rekaman 16 (75,4%)</b>: hampir seluruhnya salah dengar bunyi mirip (batuk menjadi "batu", nyeri menjadi "miri", tenggorokan menjadi "dengar"). '
        'Rekaman ini berasal dari WhatsApp (sudah dikompres ulang) dan alat rekam berbeda, padahal kondisinya paling tenang. Penyebab paling mungkin adalah <b>mutu rekaman</b>, bukan kebisingan.</li>'
        '<li><b>Rekaman 17 (92,3%)</b>: sebagian besar bukan salah dengar sungguhan: "gatal" ditulis "gatel", "napas" ditulis "nafas" (ejaan sehari-hari), dan STT mencatat ucapan pemeran yang tidak ada di naskah ("ada demam", "oke terima kasih"). '
        'Satu salah dengar nyata: "asma" menjadi "osman". Akurasi sebenarnya lebih tinggi dari angka ini karena acuannya naskah, bukan transkrip manual.</li>'
        '<li><b>Rekaman 18 (89,1%)</b>: naskahnya hanya 55 kata sehingga satu kata salah = 1,8%. Dua dari enam kesalahan adalah "tiga" ditulis "3" (maknanya sama). Salah dengar nyata: "keluhannya", "dahaknya", "merokok", dan "vape" menjadi "hp".</li>'
        '</ul>'
        '<div class="key"><b>Jawaban "mengapa kurang dari 100%":</b> (1) STT salah dengar kata yang bunyinya mirip, terutama saat rekaman buruk atau suara pelan; '
        '(2) angka ditulis lain ("3" dan "tiga") dan ejaan sehari-hari dianggap salah oleh hitungan WER; (3) pemeran berbicara sedikit berbeda dari naskah, sehingga selisih dihitung sebagai kesalahan STT; '
        '(4) acuan masih naskah sementara, bukan transkrip manual dua orang.</div>')
    N['FUZZYLLM'] = (
        '<div class="key"><b>Cara membaca:</b> fuzzy sangat cepat (paling lama 22 milidetik), hasilnya selalu sama, dan aman karena hanya mengganti kata yang mirip daftar istilah. Kelemahannya: ia hanya bisa memperbaiki kata yang ada di daftar. '
        'LLM lebih luwes tetapi lambat (beberapa detik sampai puluhan detik), hasilnya bisa berbeda tiap panggilan, dan berisiko mengubah isi.</div>'
        '<div class="note"><b>Catatan keadilan:</b> fuzzy disetel pada rekaman 17 dan 18 sehingga hasil baiknya di sana tidak independen. Panggilan LLM yang gagal (model sibuk atau kuota) tidak dihitung; kolom "LLM berhasil" menunjukkan jumlahnya.</div>')
    N['DOKUMENTASI'] = (
        '<p>Dokumentasi berhasil dibuat untuk hampir semua masukan dan memuat sebagian besar fakta penting walaupun teks STT salah di beberapa kata. '
        'Contoh: pada rekaman 16 teks mentah menulis "batu" untuk "batuk", tetapi dokumentasi tetap menangkap durasi, sifat batuk kering, dan tidak adanya asma. '
        'Namun ada beberapa kekurangan yang ditemukan penilai: sebagian dokumentasi terpotong atau melewatkan fakta (tenggorokan gatal dan perih pada rekaman 16), dan teman sekamar yang merokok ditempatkan pada kolom riwayat keluarga. '
        'Karena itu dokumentasi wajib diperiksa dan diedit perawat sebelum dibagikan; verifikasi dokter dilakukan di luar aplikasi.</p>')
    N['KESIMPULAN'] = (
        '<ol>'
        '<li><b>STT saja sudah cukup baik pada rekaman yang jelas</b> (89-92% kata benar) dan jauh lebih rendah pada rekaman bermutu buruk (75%).</li>'
        '<li><b>Praproses audio belum terbukti membantu</b> pada tiga rekaman ini. Perlu diuji pada lebih banyak rekaman, terutama kondisi kipas/AC dan jauh-pelan yang benar-benar diukur.</li>'
        '<li><b>Fuzzy aman tetapi terbatas; LLM lebih kuat tetapi kurang stabil.</b> Pada rekaman yang banyak salah dengar LLM unggul; pada audio asli rekaman 17 dan 18, fuzzy yang sudah disetel setara atau lebih baik dari LLM dan jauh lebih cepat; pada audio praproses LLM lebih baik.</li>'
        '<li><b>Dokumentasi tetap berguna</b> walau teks STT belum sempurna, selama perawat memeriksanya.</li>'
        '<li><b>Langkah berikut:</b> buat transkrip manual dua orang sebagai acuan; rekam 6 rekaman latihan baru untuk menyetel fuzzy; lengkapi sampai 30 rekaman; ulangi LLM-judge saat kuota tersedia; ulangi pembuatan dokumentasi beberapa kali per masukan.</li>'
        '</ol>')
    return N


def wrap(body):
    return f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Hasil Uji 3 Rekaman Fuzzy vs LLM</title><style>{CSS}</style></head><body>{body}</body></html>'


def main():
    R, srcs, checks = load()
    body = build(R, srcs, checks)
    WORK.mkdir(parents=True, exist_ok=True)
    n = make_narasi(R)
    for key, val in n.items():
        body = body.replace(f'@@{key}@@', val)
    html_path = WORK / 'laporan.html'
    html_path.write_text(wrap(body), encoding='utf-8')
    ok = L.to_pdf(html_path, OUT_PDF)
    (WORK / 'verifikasi.json').write_text(json.dumps({'folder': FOLDER, 'wer_dicek': checks, 'arsip': srcs}, indent=1), encoding='utf-8')
    print('PDF' if ok else 'GAGAL PDF', OUT_PDF)


if __name__ == '__main__':
    main()
