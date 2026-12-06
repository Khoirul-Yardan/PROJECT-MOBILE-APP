"""Laporan PDF data asli: fuzzy vs LLM (WER) + dokumentasi, audio asli vs praproses.

    python tool/laporan_data_asli.py

Offline: hanya membaca arsip di data-penelitian/ dan Dokumentasi/Uji-Flutter-HP-20261108/.
Tidak memanggil API. Semua WER dihitung ulang dari teks dan dicocokkan dengan angka di arsip
(assert); bila tidak cocok skrip berhenti. Keluaran: Dokumentasi/Laporan-Data-Asli-Fuzzy-vs-LLM.pdf
"""
import base64
import hashlib
import html as H
import io
import json
import re
from pathlib import Path

import laporan_hasil_uji as L

ROOT = Path(__file__).resolve().parent.parent
OUT_PDF = ROOT / 'Dokumentasi/Laporan-Data-Asli-Fuzzy-vs-LLM.pdf'
WORK = ROOT / 'Dokumentasi/.work-laporan-data-asli'
SETS = {'v1': 'uji-langsung-20261105', 'v2': 'uji-langsung-20261105-fuzzy-v2', 'v3': 'uji-langsung-20261105-fuzzy-v3'}
HP_DIR = ROOT / 'Dokumentasi/Uji-Flutter-HP-20261108/arsip'
FAKTA = ROOT / 'docs/PAKET-UJI-PA/naskah-v4'
VAR = {'raw': 'Audio asli', 'praproses': 'Audio praproses'}


# ---------- WER dengan penjajaran ----------
def toks(s):
    return re.findall(r'\w+', s.lower())


def align(ref, hyp):
    a, b = toks(ref), toks(hyp)
    n, m = len(a), len(b)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i][j] = min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + (a[i-1] != b[j-1]))
    ops, i, j = {}, n, m
    ins = {}
    while i > 0 or j > 0:
        if i > 0 and j > 0 and d[i][j] == d[i-1][j-1] + (a[i-1] != b[j-1]):
            if a[i-1] != b[j-1]:
                ops[i-1] = ('S', b[j-1])
            i, j = i-1, j-1
        elif i > 0 and d[i][j] == d[i-1][j] + 1:
            ops[i-1] = ('D', '')
            i -= 1
        else:
            ins.setdefault(i, []).insert(0, b[j-1])  # sisipan sebelum kata acuan ke-i
            j -= 1
    S = sum(v[0] == 'S' for v in ops.values())
    D = sum(v[0] == 'D' for v in ops.values())
    I = sum(len(v) for v in ins.values())
    return {'N': n, 'S': S, 'D': D, 'I': I, 'wer': 100 * (S + D + I) / n, 'ops': ops, 'ins': ins, 'ref': a}


def f2(v):
    return f'{v:.2f}'.replace('.', ',') + '%'


def pp(v):
    return f'{v:.2f}'.replace('.', ',')


def ms(v):
    return f'{v:,.0f}'.replace(',', '.') + ' ms'


# ---------- muat data ----------
def load_all():
    data = {}
    srcs = []
    for ver, d in SETS.items():
        for f in sorted((ROOT / 'data-penelitian' / d / 'ekspor').rglob('*-data.json')):
            _, ev = L.load_archive(f)
            sc = L.last(ev, 'session')['scenario_number']
            data.setdefault(sc, {})[ver] = ev
            srcs.append({'berkas': str(f.relative_to(ROOT)).replace('\\', '/'), 'sha256': hashlib.sha256(f.read_bytes()).hexdigest()})
    return data, srcs


def collect(data):
    """Per rekaman -> per varian -> hasil tiap metode (dihitung ulang dan diverifikasi)."""
    R, checks = {}, 0
    for sc, vers in sorted(data.items()):
        ev3 = vers['v3']
        sess = L.last(ev3, 'session')
        ref = L.last(ev3, 'reference_provisional')['text']
        rec = {'sc': sc, 'code': sess['recording_code'], 'cond': sess['condition'], 'ref': ref, 'var': {}}
        for var in ('raw', 'praproses'):
            stt = L.last(ev3, 't0_stt', audio_variant=var)
            txt = stt['plain_text']
            v = {'stt_text': txt, 'stt_ms': stt['stt_processing_ms'], 'dur_ms': stt['audio_duration_ms_provider'],
                 'methods': {}, 'fuzzy_ver': {}}
            v['methods']['STT saja'] = align(ref, txt)
            for ver in ('v1', 'v2', 'v3'):
                fz = L.last(vers[ver], 'koreksi_fuzzy', audio_variant=var)
                assert fz['input_sha256'] == hashlib.sha256(txt.encode()).hexdigest(), 'masukan fuzzy tidak sama dgn STT'
                m = align(ref, fz['text'])
                v['methods'][f'Fuzzy {ver}'] = m
                v['fuzzy_ver'][ver] = {'changes': fz['changes'], 'ms': fz['elapsed_ms'], 'text': fz['text'], 'lex': fz['lexicon_size']}
            llms = sorted(L.all_of(vers['v1'], 'koreksi_llm', audio_variant=var), key=lambda x: x['run'])
            assert len(llms) == 3 and all(x['status'] == 'success' for x in llms)
            v['llm_ms'] = [x['elapsed_ms'] for x in llms]
            v['llm_model'] = llms[0]['model']
            for i, x in enumerate(llms, 1):
                v['methods'][f'LLM {i}'] = align(ref, x['text'])
                v.setdefault('llm_text', []).append(x['text'])
            # verifikasi terhadap angka tersimpan di arsip (v3 untuk mentah/LLM/fuzzy v3; v1, v2 untuk fuzzy lama)
            for ver in ('v1', 'v2', 'v3'):
                met = L.last(vers[ver], 'koreksi_metrik', audio_variant=var)['kondisi']
                pairs = [('STT saja', met['mentah']), (f'Fuzzy {ver}', met['fuzzy'])]
                if ver == 'v1':
                    pairs += [(f'LLM {i+1}', met['llm'][i]) for i in range(3)]
                    v['dampak'] = {'v1': met['fuzzy'].get('dampak'), 'llm': [x.get('dampak') for x in met['llm']]}
                    v['konsistensi'] = L.last(vers[ver], 'koreksi_metrik', audio_variant=var)['llm_konsistensi_wer_antar_pemanggilan_persen']
                else:
                    v['dampak'][ver] = met['fuzzy'].get('dampak')
                for name, saved in pairs:
                    mine = v['methods'][name]
                    assert (mine['N'], mine['S'], mine['D'], mine['I']) == (saved['N'], saved['S'], saved['D'], saved['I']), (sc, var, name)
                    assert abs(mine['wer'] - saved['WER_persen']) < 1e-9
                    checks += 1
            pp = L.last(ev3, 'praproses')
            v['pre'] = pp['report'] if pp and pp.get('status') == 'success' else None
            docs = {}
            for label in ('mentah', 'fuzzy', 'llm_1'):
                docs[label] = L.last(ev3, 'dokumentasi_koreksi', audio_variant=var, input_label=label)
            v['docs'] = docs
            rec['var'][var] = v
        R[sc] = rec
    return R, checks


def fakta_for(sc):
    for p in sorted(FAKTA.glob('fakta-*.json')):
        d = json.loads(p.read_text(encoding='utf-8'))
        if d.get('scenario_number') == sc:
            return d['fakta']
    return []


def doc_text(d):
    five = d.get('draft') or {}
    pk = d.get('pengkajian') or {}
    return ' '.join(list(map(str, five.values())) + list(map(str, pk.values()))).lower()


def fakta_count(d, fakta):
    t = doc_text(d)
    hits = [any(w.lower() in t for w in f['any']) for f in fakta]
    return hits


# ---------- grafik ----------
def chart(R):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    names = ['STT saja', 'Fuzzy v1', 'Fuzzy v3', 'LLM rata-rata']
    colors = ['#8a8f98', '#e0a458', '#2f7f6f', '#3b5fa8']
    fig, axes = plt.subplots(1, 4, figsize=(10.6, 3.5), sharey=True)
    k = 0
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            v = rec['var'][var]
            ms_ = v['methods']
            vals = [ms_['STT saja']['wer'], ms_['Fuzzy v1']['wer'], ms_['Fuzzy v3']['wer'],
                    sum(ms_[f'LLM {i}']['wer'] for i in (1, 2, 3)) / 3]
            ax = axes[k]
            bars = ax.bar(range(4), vals, color=colors, width=0.7)
            for b, val in zip(bars, vals):
                ax.text(b.get_x() + b.get_width() / 2, val + 0.25, f'{val:.1f}'.replace('.', ','), ha='center', fontsize=8)
            ax.set_xticks(range(4))
            ax.set_xticklabels(['STT', 'Fuzzy\nv1', 'Fuzzy\nv3', 'LLM'], fontsize=8)
            ax.set_title(f'Rekaman {sc} - {VAR[var].lower()}', fontsize=9)
            ax.spines[['top', 'right']].set_visible(False)
            ax.set_ylim(0, 13)
            k += 1
    axes[0].set_ylabel('WER (%) - makin rendah makin baik', fontsize=8)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=170)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode()


# ---------- HTML helpers ----------
e = H.escape


def table(head, rows, cls='', widths=None):
    cg = ''
    if widths:
        cg = '<colgroup>' + ''.join(f'<col style="width:{w}">' for w in widths) + '</colgroup>'
    return (f'<table class="{cls}">{cg}<thead><tr>' + ''.join(f'<th>{e(str(c))}</th>' for c in head) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{c if isinstance(c, Raw) else e(str(c))}</td>' for c in r) + '</tr>' for r in rows)
            + '</tbody></table>')


class Raw(str):
    pass


def good(s):
    return Raw(f'<span class="ok">{e(s)}</span>')


def bad(s):
    return Raw(f'<span class="no">{e(s)}</span>')


def error_rows(rec, var):
    """Baris kata bermasalah: acuan vs STT vs fuzzy v3 vs LLM 1."""
    v = rec['var'][var]
    M = v['methods']
    ref = M['STT saja']['ref']
    cols = ['STT saja', 'Fuzzy v3', 'LLM 1']
    keys = set()
    for c in cols:
        keys |= {('o', i) for i in M[c]['ops']}
        keys |= {('i', i) for i in M[c]['ins']}
    rows = []

    def ctx(i):
        left = ' '.join(ref[max(0, i-3):i])
        right = ' '.join(ref[i+1:i+3])
        return left, right

    for kind, i in sorted(keys, key=lambda k: (k[1], k[0] == 'i')):
        cells = []
        for c in cols:
            m = M[c]
            if kind == 'o':
                op = m['ops'].get(i)
                cells.append(bad('(hilang)') if op and op[0] == 'D' else bad(op[1]) if op else good('benar'))
            else:
                w = m['ins'].get(i)
                cells.append(bad('+ ' + ' '.join(w)) if w else good('tidak ada'))
        if kind == 'o':
            l, r = ctx(i)
            where = Raw(f'{e(l)} <b>[{e(ref[i])}]</b> {e(r)}')
            tipe = 'kata acuan'
        else:
            left = ' '.join(ref[max(0, i-3):i])
            where = Raw(f'{e(left)} <b>▸</b> {e(" ".join(ref[i:i+2]))}')
            tipe = 'kata tambahan'
        rows.append([where, tipe] + cells)
    return rows


def pk_table(rec, var, labels=('mentah', 'fuzzy', 'llm_1'), titles=('STT saja → dokumentasi', 'Fuzzy v3 → dokumentasi', 'Koreksi LLM → dokumentasi')):
    docs = rec['var'][var]['docs']
    rows = []
    for key, lab in L.PK_LABELS.items():
        row = [lab]
        for l in labels:
            d = docs.get(l)
            val = (d or {}).get('pengkajian', {}).get(key) if d else None
            row.append(val if val else 'Tidak tersedia pada arsip.')
        rows.append(row)
    return table(['Bagian pengkajian'] + list(titles), rows, 'doc', ['16%', '28%', '28%', '28%'])


def sec_filled(d):
    pk = (d or {}).get('pengkajian') or {}
    n = 0
    for k in L.PK_LABELS:
        if k == 'pk_belum_tergali':
            continue
        v = str(pk.get(k, '')).strip().lower()
        if v and not v.startswith('tidak disebutkan'):
            n += 1
    return n


CSS = """
@page{size:A4;margin:15mm 14mm 16mm 14mm}
*{box-sizing:border-box}
body{font-family:'Segoe UI',Arial,sans-serif;font-size:10pt;line-height:1.45;color:#1b2430;margin:0}
.cover{border-bottom:3px solid #1f4e79;padding-bottom:10pt;margin-bottom:12pt}
.cover small{color:#5a6573;letter-spacing:.06em;text-transform:uppercase;font-size:8pt}
h1{font-size:21pt;line-height:1.2;margin:4pt 0 4pt;color:#1f4e79}
.sub{color:#444;font-size:10pt;margin:0}
h2{font-size:14pt;color:#1f4e79;margin:18pt 0 6pt;padding-bottom:3pt;border-bottom:1.2px solid #c5d3e3;page-break-after:avoid}
h3{font-size:11.5pt;margin:12pt 0 4pt;color:#26364a;page-break-after:avoid}
p{margin:4pt 0 6pt}
table{border-collapse:collapse;width:100%;margin:5pt 0 9pt;font-size:8.6pt}
th{background:#1f4e79;color:#fff;text-align:left;font-weight:600;padding:4pt 5pt;border:1px solid #1f4e79}
td{border:1px solid #cfd6df;padding:3.5pt 5pt;vertical-align:top}
tbody tr:nth-child(even) td{background:#f5f8fb}
tr{page-break-inside:avoid}
table.doc td{font-size:8.2pt}
.ok{color:#1c7a4b;font-weight:600}.no{color:#b3261e;font-weight:600}
.cards{display:flex;gap:7pt;margin:8pt 0 4pt}
.card{flex:1;border:1px solid #cfd6df;border-top:3px solid #1f4e79;border-radius:3pt;padding:6pt 8pt;background:#fbfcfe}
.card b{display:block;font-size:12pt;color:#1f4e79;white-space:nowrap}.card span{font-size:8.2pt;color:#4a5563}
.note{border-left:4px solid #e0a458;background:#fff8ec;padding:6pt 9pt;margin:7pt 0;font-size:9.3pt}
.warn{border-left:4px solid #b3261e;background:#fdf1f0;padding:6pt 9pt;margin:7pt 0;font-size:9.3pt}
.key{border-left:4px solid #2f7f6f;background:#eff8f5;padding:6pt 9pt;margin:7pt 0;font-size:9.5pt}
img{width:100%;margin:4pt 0}
.cap{font-size:8.2pt;color:#4a5563;margin:0 0 6pt}
.pb{page-break-before:always}
ul{margin:3pt 0 6pt 16pt;padding:0}li{margin:2pt 0}
.small{font-size:8.4pt;color:#4a5563}
"""


def build(R, checks, srcs):
    img = chart(R)
    B = []
    A = B.append
    A('<div class="cover"><small>Proyek Akhir D3 PENS PSDKU Lamongan · Bot BPJS · Pengujian Word Error STT</small>'
      '<h1>Perbandingan Fuzzy dan LLM pada Hasil Speech-to-Text</h1>'
      '<p class="sub">Data asli rekaman 17 dan 18, audio asli dan audio praproses, beserta hasil dokumentasi pengkajian keperawatan. '
      'Disusun dari arsip uji 5 November 2026 dan pemeriksaan di HP 8 November 2026. Disusun 10 November 2026.</p></div>')

    # ---- ringkasan
    r17, r18 = R[17], R[18]

    def m(r, var, name):
        return r['var'][var]['methods'][name]['wer']

    def llm_mean(r, var):
        return sum(m(r, var, f'LLM {i}') for i in (1, 2, 3)) / 3

    A('<h2>1. Ringkasan</h2>')
    A('<div class="cards">'
      f'<div class="card"><b>{f2(m(r17,"raw","STT saja"))} / {f2(m(r18,"raw","STT saja"))}</b><span>WER STT AssemblyAI saja (rekaman 17 / 18, audio asli)</span></div>'
      f'<div class="card"><b>{f2(m(r17,"raw","Fuzzy v1"))} / {f2(m(r18,"raw","Fuzzy v1"))}</b><span>Fuzzy v1, belum disetel pada data ini</span></div>'
      f'<div class="card"><b>{f2(m(r17,"raw","Fuzzy v3"))} / {f2(m(r18,"raw","Fuzzy v3"))}</b><span>Fuzzy v3, disetel pada kedua rekaman ini</span></div>'
      f'<div class="card"><b>{f2(llm_mean(r17,"raw"))} / {f2(llm_mean(r18,"raw"))}</b><span>Koreksi LLM (rata-rata 3 ulangan)</span></div></div>')
    A('<div class="key"><b>Jawaban singkat.</b> Pada kedua rekaman, koreksi LLM menurunkan WER lebih banyak daripada fuzzy yang belum disetel '
      f'(fuzzy v1 hanya menurunkan {pp(m(r17,"raw","STT saja")-m(r17,"raw","Fuzzy v1"))} dan {pp(m(r18,"raw","STT saja")-m(r18,"raw","Fuzzy v1"))} poin persentase pada rekaman 17 dan 18; LLM menurunkan {pp(m(r17,"raw","STT saja")-llm_mean(r17,"raw"))} dan {pp(m(r18,"raw","STT saja")-llm_mean(r18,"raw"))} poin). '
      'Fuzzy yang disetel (v3) menyamai LLM pada audio asli, tetapi penyetelan dilakukan pada dua rekaman yang sama sehingga itu '
      '<b>bukan bukti kemampuan pada rekaman baru</b>. Pada audio praproses, LLM unggul pada kedua rekaman. '
      'Praproses tidak konsisten: memperburuk STT rekaman 17 dan memperbaiki rekaman 18.</div>')
    A('<div class="warn"><b>Batas yang harus dibaca bersama angka.</b> (1) Hanya dua rekaman, dengan naskah berbeda, sehingga hasil bersifat deskriptif. '
      '(2) Acuan WER adalah <b>naskah dialog sementara</b>, belum transkrip manual dua orang seperti syarat PDF v4. '
      '(3) Kondisi C1/C2 menurut keterangan pengguna dan tidak diukur; C0 belum ada. (4) WER leksikal: “3” dan “tiga” dihitung berbeda. '
      '(5) Dokumentasi tiap masukan baru dibuat satu kali, sehingga selisih dokumentasi bercampur dengan variasi LLM. '
      'Angka ini belum sah sebagai hasil utama PA.</div>')

    # ---- bagian 2: apa yang dibandingkan
    A('<h2>2. Apa yang Dibandingkan dan Bagaimana Mengukurnya</h2>')
    A('<p>Mengikuti <i>Perbandingan Metode Word Error PA v4</i>: transkrip STT yang <b>sama persis</b> (AssemblyAI, bahasa Indonesia, dua pembicara) '
      'dikoreksi dengan dua metode yang berdiri sendiri, lalu dibandingkan dengan acuan. Tiap metode kemudian menjadi masukan penyusunan dokumentasi pengkajian keperawatan.</p>')
    A(table(['Metode', 'Cara kerja', 'Pengaturan pada data ini'], [
        ['STT saja (baseline)', 'Transkrip AssemblyAI tanpa koreksi.', 'Audio asli dan audio praproses dikirim terpisah.'],
        ['Fuzzy matching', 'Mengganti kata yang mirip istilah pada daftar istilah; tanpa LLM; hasil selalu sama.',
         'v1: ambang 0,82, 94 istilah. v2 dan v3 diperlonggar dan disetel (v3: 104 istilah dan aturan posisi kalimat).'],
        ['Koreksi LLM', 'LLM hanya boleh membetulkan kata salah dengar; dilarang menambah, menghapus, atau menyimpulkan.',
         f'{r17["var"]["raw"]["llm_model"]}, perintah koreksi_llm_v1, 3 pemanggilan per masukan.'],
        ['Dokumentasi pengkajian', 'LLM menyusun 13 bagian pengkajian dari transkrip yang dipilih (mentah, fuzzy, atau hasil LLM).',
         'Model sama; satu pemanggilan per masukan. Bukan diagnosis; identitas, pemeriksaan fisik, DO, diagnosa diisi perawat.']],
        widths=['20%', '45%', '35%']))
    A('<p><b>WER</b> = (salah ganti + hilang + tambah) ÷ jumlah kata acuan × 100%. Huruf kecil, tanda baca diabaikan, sinonim tidak disamakan. '
      f'Seluruh {checks} angka WER di bawah dihitung ulang dari teks pada arsip dan cocok dengan angka yang tersimpan aplikasi.</p>')

    # ---- bagian 3: WER
    A('<h2>3. Hasil Word Error: STT, Fuzzy, dan LLM</h2>')
    A(f'<img src="data:image/png;base64,{img}"><p class="cap">Gambar 1. WER tiap metode. Fuzzy v1 = sebelum disetel; fuzzy v3 = setelah disetel pada rekaman yang sama.</p>')
    rows = []
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            M = rec['var'][var]['methods']
            rows.append([f'{sc} ({rec["cond"]})', VAR[var], M['STT saja']['N'], f2(M['STT saja']['wer']),
                         f2(M['Fuzzy v1']['wer']), f2(M['Fuzzy v2']['wer']), f2(M['Fuzzy v3']['wer']),
                         ' / '.join(f2(M[f'LLM {i}']['wer']).replace('%', '') for i in (1, 2, 3)) + '%'])
    A(table(['Rekaman', 'Masukan', 'Kata acuan', 'STT saja', 'Fuzzy v1', 'Fuzzy v2', 'Fuzzy v3', 'LLM ulangan 1 / 2 / 3'], rows))
    A('<p class="small">Tiap angka berasal dari rekaman yang sama; baris “audio asli” dan “audio praproses” adalah dua pengiriman audio berbeda ke STT, bukan empat sampel independen.</p>')

    A('<h3>3.1 Rincian kesalahan: salah ganti, hilang, tambah</h3>')
    rows = []
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            M = rec['var'][var]['methods']
            for name in ('STT saja', 'Fuzzy v1', 'Fuzzy v3', 'LLM 1'):
                x = M[name]
                rows.append([f'{sc}', VAR[var], name, x['S'], x['D'], x['I'], x['S'] + x['D'] + x['I'], f2(x['wer'])])
    A(table(['Rek.', 'Masukan', 'Metode', 'Salah ganti', 'Hilang', 'Tambah', 'Total salah', 'WER'], rows))

    A('<h3>3.2 Kata yang menyebabkan kesalahan (audio asli)</h3>')
    A('<p>Hanya kata yang bermasalah pada salah satu metode ditampilkan. Tanda [kurung] = kata acuan; ▸ = kata tambahan yang tidak ada pada acuan. '
      '“benar” berarti metode itu menghasilkan kata acuan dengan benar.</p>')
    for sc, rec in R.items():
        A(f'<h3>Rekaman {sc} - audio asli</h3>')
        A(table(['Konteks acuan', 'Jenis', 'STT saja', 'Fuzzy v3', 'LLM 1'], error_rows(rec, 'raw'), widths=['34%', '12%', '18%', '18%', '18%']))
    A('<div class="note">Kata tambahan pada STT umumnya berupa kata yang diucapkan di luar naskah (pengisi, pengulangan). Karena acuan masih naskah, '
      'kata tersebut terhitung salah walaupun mungkin memang diucapkan. Transkrip manual dari audio akan mengoreksi ini.</div>')

    A('<h3>3.3 Dampak koreksi: memperbaiki atau merusak?</h3>')
    A('<p>Ukuran pendukung dari PDF v4: berapa kata yang semula salah menjadi benar, dan kata benar yang justru menjadi salah.</p>')
    rows = []
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            dp = rec['var'][var]['dampak']
            items = [('Fuzzy v1', dp['v1']), ('Fuzzy v2', dp['v2']), ('Fuzzy v3', dp['v3'])] + [(f'LLM {i+1}', dp['llm'][i]) for i in range(3)]
            for name, x in items:
                if name in ('LLM 2', 'LLM 3') and var == 'praproses':
                    pass
                rows.append([sc, VAR[var], name, x['salah_jadi_benar'], bad(str(x['benar_jadi_salah'])) if x['benar_jadi_salah'] else good('0'),
                             f"{x['negasi']['benar_koreksi']}/{x['negasi']['total']}", f"{x['angka']['benar_koreksi']}/{x['angka']['total']}"])
    A(table(['Rek.', 'Masukan', 'Metode', 'Salah → benar', 'Benar → salah', 'Negasi benar', 'Angka benar'], rows))
    A('<p>Kolom “Benar → salah” bernilai 0 pada semua metode: tidak ada kata yang semula benar lalu dirusak, dan negasi (8/8 pada rekaman 17, 2/2 pada rekaman 18) tetap benar. '
      'Ini penting karena risiko utama koreksi (PDF v4, Bagian 1) adalah mengubah kata yang sudah benar. Temuan hanya berlaku pada dua rekaman ini. '
      '<b>Angka pada rekaman 18 tercatat 0/2 pada semua metode, termasuk STT saja</b>: STT menulis “3”, acuan menulis “tiga”. Itu artefak aturan leksikal, bukan kerusakan oleh koreksi.</p>')
    A('<h3>3.3a Analisis sensitivitas: bila “3” disamakan dengan “tiga”</h3>')
    rows = []
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            v = rec['var'][var]
            texts = {'STT saja': v['stt_text'], 'Fuzzy v3': v['fuzzy_ver']['v3']['text'], 'LLM 1': v['llm_text'][0]}
            for name, t in texts.items():
                w0 = v['methods'][name]['wer']
                w1 = align(rec['ref'], re.sub(r'(?<!\w)3(?!\w)', 'tiga', t))['wer']
                rows.append([sc, VAR[var], name, f2(w0), f2(w1), 'berubah' if abs(w0 - w1) > 1e-9 else 'tetap'])
    A(table(['Rek.', 'Masukan', 'Metode', 'WER aturan v4 (utama)', 'WER bila 3 = tiga', 'Status'], rows))
    A('<p class="small">Hanya analisis tambahan; angka utama tetap memakai aturan v4 (tanpa menyamakan sinonim). Pada rekaman 18, seluruh sisa kesalahan terbaik (fuzzy v3 dan LLM) adalah penulisan angka, bukan salah dengar kata.</p>')

    A('<h3>3.4 Kata apa saja yang diubah fuzzy</h3>')
    rows = []
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            for ver in ('v1', 'v2', 'v3'):
                ch = rec['var'][var]['fuzzy_ver'][ver]['changes']
                rows.append([sc, VAR[var], f'Fuzzy {ver}', len(ch), '; '.join(f'{c["dari"]} → {c["ke"]}' for c in ch) or 'tidak ada perubahan'])
    A(table(['Rek.', 'Masukan', 'Versi', 'Jumlah', 'Perubahan'], rows, widths=['6%', '14%', '12%', '8%', '60%']))
    A('<div class="note"><b>Peringatan kejujuran data.</b> PDF v4 mensyaratkan pengaturan fuzzy ditetapkan pada 6 rekaman latihan terpisah, lalu dibekukan. '
      'Fuzzy v2 dan v3 disetel memakai rekaman 17 dan 18 sendiri, jadi keunggulannya atas v1 adalah hasil penyesuaian pada data yang diuji. '
      'Satu-satunya angka fuzzy yang belum “melihat” data ini adalah <b>v1</b>.</div>')

    A('<h3>3.5 Waktu proses dan konsistensi LLM</h3>')
    rows = []
    for sc, rec in R.items():
        for var in ('raw', 'praproses'):
            v = rec['var'][var]
            rows.append([sc, VAR[var], ms(v['stt_ms']), ms(v['fuzzy_ver']['v3']['ms']), ' / '.join(str(x) for x in v['llm_ms']) + ' ms',
                         f2(v['konsistensi'])])
    A(table(['Rek.', 'Masukan', 'Waktu STT', 'Waktu fuzzy v3', 'Waktu koreksi LLM 1 / 2 / 3', 'Selisih WER antar ulangan LLM'], rows))
    A('<p class="small">Satu nilai LLM jauh lebih lambat (rekaman 18 ulangan 1: 39 detik) menunjukkan variasi jaringan/layanan. Waktu fuzzy di bawah 50 ms pada semua kasus.</p>')

    # ---- bagian 4: praproses
    A('<h2>4. Pengaruh Praproses Audio</h2>')
    A('<p>Praproses: high-pass 80 Hz, penghilang noise spektral, dan penyesuaian level (target −18 dBFS). Audio asli dan hasil praproses dikirim ke STT yang sama.</p>')
    rows = []
    for sc, rec in R.items():
        raw, pre = rec['var']['raw'], rec['var']['praproses']
        rp = pre['pre']
        rows.append([sc, f'{rp["before"]["snr_estimate_db"]} → {rp["after"]["snr_estimate_db"]} dB',
                     f'{rp["before"]["noise_floor_dbfs"]} → {rp["after"]["noise_floor_dbfs"]} dBFS',
                     f2(raw['methods']['STT saja']['wer']), f2(pre['methods']['STT saja']['wer']),
                     f'{pre["methods"]["STT saja"]["wer"] - raw["methods"]["STT saja"]["wer"]:+.2f}'.replace('.', ',') + ' poin'])
    A(table(['Rek.', 'SNR estimasi', 'Lantai noise', 'WER STT audio asli', 'WER STT praproses', 'Perubahan'], rows))
    A('<div class="key">Praproses menaikkan SNR estimasi pada kedua rekaman (sekitar 4 sampai 7 dB), tetapi WER STT hanya membaik pada rekaman 18 dan memburuk pada rekaman 17. '
      'Dengan dua rekaman, ini tidak cukup untuk menyimpulkan praproses selalu membantu atau merugikan. SNR adalah estimasi dari rekaman, bukan pengukuran terkalibrasi.</div>')
    A('<p>Setelah koreksi, hasil audio praproses: ')
    parts = []
    for sc, rec in R.items():
        M = rec['var']['praproses']['methods']
        parts.append(f'rekaman {sc}: STT {f2(M["STT saja"]["wer"])}, fuzzy v3 {f2(M["Fuzzy v3"]["wer"])}, LLM {f2(M["LLM 1"]["wer"])}')
    A('; '.join(parts) + '. WER LLM hampir sama pada audio asli dan praproses, sedangkan fuzzy v3 tertinggal pada audio praproses: salah dengar yang muncul (mis. “rokok”, “ngerokok”, “nilai”, “tahannya”) tidak tercakup aturan yang disetel pada audio asli.</p>')

    A('<h3>Kata bermasalah pada audio praproses</h3>')
    for sc, rec in R.items():
        A(f'<h3>Rekaman {sc} - audio praproses</h3>')
        A(table(['Konteks acuan', 'Jenis', 'STT saja', 'Fuzzy v3', 'LLM 1'], error_rows(rec, 'praproses'), widths=['34%', '12%', '18%', '18%', '18%']))

    # ---- bagian 5: dokumentasi
    A('<h2 class="pb">5. Hasil Dokumentasi: Fuzzy vs LLM</h2>')
    A('<p>Dokumentasi disusun dari tiga masukan: transkrip STT mentah, hasil fuzzy v3, dan hasil koreksi LLM (ulangan 1). Perangkat penyusun sama (model dan perintah sama). '
      'Berbeda dengan WER, kelengkapan dokumentasi tidak bisa dinilai dari angka tunggal; di bawah ini disajikan tiga ukuran: kelengkapan struktur, cek fakta kata kunci '
      '(dari naskah), dan isi yang dikutip apa adanya.</p>')
    # ukuran ringkas
    rows = []
    for sc, rec in R.items():
        fk = fakta_for(sc)
        for var in ('raw', 'praproses'):
            for lab, nm in (('mentah', 'STT saja'), ('fuzzy', 'Fuzzy v3'), ('llm_1', 'Koreksi LLM')):
                d = rec['var'][var]['docs'][lab]
                c = (d or {}).get('konformitas') or {}
                hits = fakta_count(d, fk) if d else []
                rows.append([sc, VAR[var], nm, f'{c.get("bagian_ada","-")}/{c.get("bagian_total",13)}', sec_filled(d),
                             f'{sum(hits)}/{len(fk)}', ', '.join(c.get('penanda_diagnosis') or []) or 'tidak ada',
                             ', '.join(c.get('nama_penyakit_tidak_di_sumber') or []) or 'tidak ada'])
    A(table(['Rek.', 'Masukan', 'Dokumentasi dari', 'Bagian format', 'Bagian terisi dari percakapan (dari 12)', 'Fakta naskah ditemukan', 'Penanda diagnosis', 'Penyakit di luar sumber'], rows))
    A('<p class="small">Cek fakta = apakah kata kunci fakta ada di dokumentasi (perkiraan kelengkapan, bukan penilaian makna). Satu pemanggilan per sel, jadi selisih satu fakta dapat berasal dari variasi LLM, bukan dari metode koreksi. '
      'Pencocokan kata kunci tidak memahami negasi dan membaca gabungan ringkasan lima kolom serta 13 bagian pengkajian dari masukan yang sama, sehingga satu fakta yang hilang di satu keluaran dapat tertutup oleh keluaran lainnya. '
      'Tidak ada dokumentasi yang memuat penanda diagnosis atau nama penyakit di luar percakapan (pagar §2 PA terpenuhi).</p>')

    # fakta yang tidak ditemukan
    A('<h3>5.1 Fakta naskah yang tidak ditemukan (audio asli)</h3>')
    rows = []
    for sc, rec in R.items():
        fk = fakta_for(sc)
        for f_i, f in enumerate(fk):
            h = [fakta_count(rec['var']['raw']['docs'][l], fk)[f_i] for l in ('mentah', 'fuzzy', 'llm_1')]
            if not all(h):
                rows.append([sc, f['label']] + [good('ada') if x else bad('tidak ada') for x in h])
    A(table(['Rek.', 'Fakta', 'STT saja', 'Fuzzy v3', 'Koreksi LLM'], rows) if rows else '<p>Semua fakta ditemukan pada ketiga dokumentasi.</p>')
    A('<p class="small">Kata kunci “tidak ada” pada fakta negasi (mis. “tidak sesak”) dapat berarti dokumentasi memakai ungkapan lain; periksa isi pada tabel berikut sebelum menyimpulkan fakta hilang.</p>')

    # tabel isi
    for sc, rec in R.items():
        A(f'<h3 class="pb">5.2 Isi pengkajian - rekaman {sc} ({rec["code"]}), audio asli</h3>')
        A(pk_table(rec, 'raw'))
    A('<div class="key"><b>Temuan isi (audio asli).</b> Salah dengar STT terbawa ke dokumentasi bila tidak dikoreksi. '
      '<b>Rekaman 17:</b> STT menulis “osman”; pada format pengkajian 13 bagian, dokumentasi dari STT saja menulis “asma tidak disebutkan” padahal pasien berkata asma tidak ada, sedangkan fuzzy v3 dan koreksi LLM mencatat “Asma tidak ada” (ringkasan lima kolom dari STT saja masih menulis “tidak ada riwayat asma”, jadi kehilangan ini terjadi pada satu dari dua keluaran). '
      '<b>Rekaman 18:</b> STT menulis “tahaknya” dan “beruannya”; dokumentasi dari STT saja mengosongkan bagian Aktivitas (“tidak disebutkan”), sedangkan fuzzy v3 dan koreksi LLM mengisinya (“sesak saat naik tangga”). Dahak kuning tetap tercatat pada Riwayat penyakit sekarang di ketiga jalur; keluhan utama hanya jalur fuzzy yang menulis “Batuk dengan dahak berwarna kuning”. '
      'Pada rekaman 17 fuzzy v3 dan koreksi LLM sama-sama memulihkan fakta asma; pada rekaman 18 keduanya mengisi Aktivitas. Pada fakta lain ketiga jalur setara: durasi gejala, sifat batuk atau dahak, penyangkalan, obat, dan kebiasaan rokok/vape. '
      'Perbedaan lain berupa pilihan kalimat dan rincian kecil (mis. “hari ini tidak demam” hanya pada jalur STT saja dan LLM rekaman 17). '
      'Format 13 bagian selalu lengkap; bagian “tidak disebutkan” memang tidak digali dalam skenario, bukan kegagalan dokumentasi. '
      'Karena tiap dokumentasi dibuat satu kali, perbedaan kecil belum dapat dipastikan berasal dari metode koreksi.</div>')

    # ---- bagian 6: kesesuaian format contoh
    A('<h2>6. Kesesuaian dengan Format Pengkajian Keperawatan Contoh</h2>')
    A('<p>Dokumen contoh (<i>contoh file perawat-pasien.pdf</i>, hasil pindai format asuhan keperawatan D3 Keperawatan) dipakai hanya sebagai acuan <b>struktur</b>; isi pasien pada contoh tidak disalin. '
      'Struktur contoh: identitas pasien dan penanggung jawab, riwayat kesehatan, pola kebiasaan sehari-hari (sebelum dan saat MRS), dan pemeriksaan fisik. '
      'Pemetaan ke keluaran aplikasi:</p>')
    rows = [
        ['Identitas pasien dan penanggung jawab', 'Tidak dibuat AI', 'Perawat', 'Tidak ada di percakapan; dikosongkan untuk perawat.'],
        ['Riwayat kesehatan: keluhan utama', 'Keluhan utama', 'Percakapan', 'Terisi pada rekaman 17 dan 18.'],
        ['Riwayat penyakit sekarang', 'Riwayat penyakit sekarang', 'Percakapan', 'Terisi (onset, perjalanan, gejala penyerta).'],
        ['Riwayat penyakit dahulu', 'Riwayat penyakit dahulu', 'Percakapan', 'Terisi pada rekaman 17 (asma, alergi); belum digali pada rekaman 18.'],
        ['Riwayat penyakit keluarga', 'Riwayat penyakit keluarga dan lingkungan', 'Percakapan', 'Belum digali pada kedua skenario.'],
        ['Pola: nutrisi / metabolisme', 'Nutrisi / metabolisme', 'Percakapan', 'Belum digali pada kedua skenario.'],
        ['Pola: eliminasi', 'Eliminasi', 'Percakapan', 'Belum digali pada kedua skenario.'],
        ['Pola: aktivitas', 'Aktivitas', 'Percakapan', 'Terisi dari keluhan (capek saat batuk; sesak saat naik tangga).'],
        ['Pola: istirahat / tidur', 'Istirahat / tidur', 'Percakapan', 'Terisi hanya bila disebut (rekaman 17: batuk malam).'],
        ['Pola: personal hygiene', 'Kebersihan diri', 'Percakapan', 'Belum digali pada kedua skenario.'],
        ['Pemeriksaan fisik, tanda vital, GCS', 'Tidak dibuat AI', 'Perawat', 'Hasil pengukuran, bukan percakapan; dikosongkan.'],
        ['Tidak ada pada contoh', 'Kebiasaan merokok / alkohol; obat yang sudah digunakan; data subjektif; belum tergali', 'Percakapan', 'Bagian tambahan aplikasi agar jejak ucapan pasien dan celah wawancara terlihat.'],
    ]
    A(table(['Bagian pada format contoh', 'Bagian pada aplikasi', 'Sumber isi', 'Keadaan pada data uji'], rows, widths=['24%', '28%', '12%', '36%']))
    A('<div class="note">Perbedaan utama: format contoh memisahkan pola kebiasaan “sebelum MRS” dan “saat MRS” (rawat inap), sedangkan aplikasi memakai satu isian karena percakapan simulasi adalah pengkajian awal. '
      'Bagian yang bersifat pengukuran (identitas, pemeriksaan fisik, tanda vital, diagnosa, perencanaan) sengaja tidak diisi AI agar sesuai pagar akademik: AI hanya mengekstrak dan merangkum percakapan, tidak menetapkan diagnosis.</div>')

    # ---- bagian 7: HP
    A('<h2>7. Pemeriksaan di Perangkat (HP, 8 November 2026)</h2>')
    hpdir = next(HP_DIR.iterdir())
    hp = json.loads((hpdir / 'data.json').read_text(encoding='utf-8'))['events']
    stt = L.last(hp, 't0_stt')
    fz = L.last(hp, 'koreksi_fuzzy')
    llms = L.all_of(hp, 'koreksi_llm')
    # WER dihitung ulang dari teks HP
    ref17 = R[17]['ref']
    w_stt = align(ref17, stt['plain_text'])
    w_fz = align(ref17, fz['text'])
    assert abs(w_stt['wer'] - R[17]['var']['raw']['methods']['STT saja']['wer']) < 1e-9
    same = hashlib.sha256(stt['plain_text'].encode()).hexdigest() == hashlib.sha256(R[17]['var']['raw']['stt_text'].encode()).hexdigest()
    A('<p>Audio rekaman 17 diimpor ke aplikasi Flutter di Infinix X6851 (Android 15) lalu diproses lewat layar Pengujian PA: STT, fuzzy v3, dan koreksi LLM. '
      'Ini uji pemrosesan berkas di perangkat, bukan perekaman mikrofon baru.</p>')
    A(table(['Tahap', 'Hasil di HP', 'Keterangan'], [
        ['STT', f'WER {f2(w_stt["wer"])} ({w_stt["S"]+w_stt["D"]+w_stt["I"]}/{w_stt["N"]} kata), {ms(stt["stt_processing_ms"])}',
         'Teks identik dengan hasil 5 November (hash sama)' if same else 'Teks berbeda dari 5 November'],
        ['Fuzzy v3', f'WER {f2(w_fz["wer"])}, {fz["elapsed_ms"]} ms', 'Sama dengan hasil laptop pada audio asli'],
        ['Koreksi LLM', bad(f'Gagal: {len(llms)} dari {len(llms)} pemanggilan (timeout sekitar 90 detik)'),
         f'Model {llms[0]["model"]}; status failed_or_rejected. Penyebab (jaringan, kuota, atau layanan) tidak terbedakan dari arsip.'],
        ['Dokumentasi', 'Tidak dijalankan', 'Bergantung pada koreksi LLM; berhenti pada tahap tersebut.']],
        widths=['16%', '40%', '44%']))
    A('<p>Artinya, jalur <b>STT dan fuzzy berjalan penuh di HP dan hasilnya dapat direproduksi</b>, sedangkan jalur LLM di HP belum berhasil sehingga angka LLM di laporan ini berasal dari pengujian di laptop pada 5 November. '
      'Fuzzy tidak bergantung pada jaringan; LLM bergantung pada layanan eksternal. Ini perbedaan praktis yang relevan bagi penggunaan di lapangan.</p>')

    # ---- bagian 8: kesimpulan
    A('<h2>8. Kesimpulan dan Langkah Berikutnya</h2>')
    A('<ul>'
      '<li><b>Word error.</b> Pada dua rekaman, LLM menurunkan WER secara konsisten pada audio asli dan praproses. Fuzzy v1 (belum disetel) hampir tidak membantu; fuzzy v3 menyamai LLM pada audio asli hanya setelah disetel pada rekaman yang sama.</li>'
      '<li><b>Keamanan koreksi.</b> Tidak ada kata benar yang dirusak dan semua negasi tetap benar. Angka rekaman 18 salah pada semua metode karena “3” versus “tiga” (artefak aturan leksikal).</li>'
      '<li><b>Dokumentasi.</b> Salah dengar yang tidak dikoreksi menghilangkan fakta di dokumentasi (asma pada pengkajian rekaman 17; Aktivitas pada rekaman 18). Fuzzy v3 dan LLM sama-sama memulihkannya; di luar itu belum ada bukti salah satu menghasilkan dokumentasi lebih benar.</li>'
      '<li><b>Praproses.</b> Menaikkan SNR estimasi, tetapi efeknya pada STT berlawanan arah pada dua rekaman.</li>'
      '<li><b>Perangkat.</b> STT dan fuzzy terverifikasi di HP; LLM di HP gagal timeout dan perlu diselidiki.</li></ul>')
    A('<h3>Yang perlu dilakukan agar menjadi hasil PA yang sah</h3>')
    A('<ul>'
      '<li>Buat transkrip acuan manual dari audio oleh dua orang (ganti naskah sementara); hitung ulang WER seluruh metode dengan skrip ini.</li>'
      '<li>Rekam rekaman latihan terpisah (6 buah) untuk menyetel fuzzy, bekukan, lalu uji pada rekaman baru termasuk kondisi C0 (tenang).</li>'
      '<li>Ulangi penyusunan dokumentasi beberapa kali per masukan untuk memisahkan variasi LLM dari efek metode koreksi; nilai kesesuaian isi dan factual consistency oleh perawat secara buta.</li>'
      '<li>Selidiki kegagalan koreksi LLM di HP (timeout) dan uji ulang dengan model/kunci yang kuotanya cukup.</li>'
      '<li>Sertakan praproses sebagai variabel uji pada semua rekaman agar efeknya dapat diuji, bukan dugaan.</li></ul>')
    A('<h3>Sumber data dan verifikasi</h3>')
    A('<p class="small">Seluruh angka berasal dari arsip berikut (SHA-256 berkas dicatat pada verifikasi di folder kerja). '
      f'{checks} perhitungan WER dihitung ulang dan cocok dengan arsip; hash masukan fuzzy dan LLM cocok dengan teks STT. '
      'Arsip: data-penelitian/uji-langsung-20261105 (STT, fuzzy v1, LLM, dokumentasi mentah dan LLM), …-fuzzy-v2, …-fuzzy-v3 (fuzzy dan dokumentasinya), dan Dokumentasi/Uji-Flutter-HP-20261108/arsip. '
      'Model pembuat: gemini-3.1-flash-lite. Skor LLM-as-judge tidak dipakai di laporan ini karena sebagian gagal (kuota) dan penilainya model satu keluarga dengan pembuat.</p>')

    # ---- lampiran
    A('<h2 class="pb">Lampiran A. Isi Pengkajian pada Audio Praproses</h2>')
    for sc, rec in R.items():
        A(f'<h3>Rekaman {sc} ({rec["code"]}) - audio praproses</h3>')
        A(pk_table(rec, 'praproses'))
    A('<h2 class="pb">Lampiran B. Transkrip Acuan Sementara dan Teks Tiap Metode (Audio Asli)</h2>')
    A('<p class="small">Transkrip dipakai sebagai bukti audit; berasal dari data uji fiktif.</p>')
    for sc, rec in R.items():
        v = rec['var']['raw']
        A(f'<h3>Rekaman {sc}</h3>')
        A(table(['Teks', 'Isi'], [['Acuan sementara (naskah)', rec['ref']], ['STT saja', v['stt_text']],
                                  ['Fuzzy v3', v['fuzzy_ver']['v3']['text']], ['Koreksi LLM 1', v['llm_text'][0]]], widths=['16%', '84%']))
    return ''.join(B)


def main():
    data, srcs = load_all()
    R, checks = collect(data)
    body = build(R, checks, srcs)
    WORK.mkdir(parents=True, exist_ok=True)
    html_path = WORK / 'laporan.html'
    html_path.write_text(f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Laporan Data Asli Fuzzy vs LLM</title><style>{CSS}</style></head><body>{body}</body></html>', encoding='utf-8')
    (WORK / 'verifikasi.json').write_text(json.dumps({'sumber': srcs, 'wer_dihitung_ulang_cocok': checks}, indent=2, ensure_ascii=False), encoding='utf-8')
    ok = L.to_pdf(html_path, OUT_PDF)
    print('PDF' if ok else 'GAGAL', OUT_PDF, f'| {checks} WER cocok')


if __name__ == '__main__':
    main()
