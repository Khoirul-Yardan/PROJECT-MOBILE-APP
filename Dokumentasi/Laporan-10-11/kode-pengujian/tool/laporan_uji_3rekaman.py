"""Laporan PDF uji 3 rekaman (versi 3: mengikuti rancangan PA v4, bahasa sederhana).

    python tool/laporan_uji_3rekaman.py [folder-uji]

Offline: membaca arsip di data-penelitian/<folder>/ekspor (+ judge-*.json, diagnosa-gagal-llm.json
bila ada). Semua WER dihitung ulang dan HARUS cocok dengan angka di arsip.
Keluaran: Dokumentasi/Laporan-10-11/Laporan-Uji-3-Rekaman-Fuzzy-vs-LLM.pdf
"""
import difflib
import json
import re
from collections import Counter

import laporan_hasil_uji as L
import laporan_3_rekaman as X
from laporan_3_rekaman import (acc, pct, num, e, Raw, table, VAR, KOND, NAMA, fakta_for,
                               fakta_hits, judge_mean, JUDGE, ROOT, WORK, OUT_PDF, FOLDER)

NASKAH = {16: '16-remaja-batuk-tenang', 17: '17-remaja-batuk-kipas-ac', 18: '18-remaja-batuk-jauh-pelan-dialog2'}
VARS = ('raw', 'praproses')

CSS = X.CSS + """
.tag{display:inline-block;padding:1pt 6pt;border-radius:8pt;font-size:7.6pt;font-weight:600;white-space:nowrap}
.tag.g{background:#e3f4ec;color:#17623e}.tag.n{background:#e8ebef;color:#4a5563}.tag.w{background:#fff0d6;color:#8a5200}.tag.r{background:#fbe4e1;color:#9b1c14}
table.form td.l{width:24%;font-weight:600;background:#f5f8fb}
table.form td.t{width:15%}
table.form tr.sec td{background:#14365d;color:#fff;font-weight:700;font-size:9pt}
td.empty{color:#7a8594;font-style:italic}
.eq{display:flex;align-items:center;gap:4pt;margin:6pt 0}
.eq .fb{font-size:9pt}
.card span{display:block}
.mid{color:#9a5b00;font-weight:600}
a{color:#1d4ed8;text-decoration:underline}
table td.w{word-break:break-word}
.flow{page-break-inside:avoid}
"""


# ---------------------------------------------------------------- bantu
def err_keys(m):
    """Satu kunci per kata salah (kata tambahan dipecah per kata) sehingga jumlahnya sama dengan hitungan WER."""
    k = {}
    for i, (op, w) in m['ops'].items():
        k[('o', i)] = '(hilang)' if op == 'D' else w
    for i, ws in m['ins'].items():
        for j, w in enumerate(ws):
            k[('i', i, j)] = w
    return k


def n_err(m):
    return m['S'] + m['D'] + m['I']


def jenis(ref, hyp):
    if hyp == '(hilang)':
        return 'Kata hilang'
    if X.is_num(ref) or X.is_num(hyp):
        return 'Angka ditulis beda'
    if difflib.SequenceMatcher(None, ref, hyp).ratio() >= 0.75:
        return 'Hampir benar (beda 1-2 huruf)'
    return 'Salah dengar (jadi kata lain)'


def compare_variants(rec):
    a, b = err_keys(rec['var']['raw']['M']['STT saja']), err_keys(rec['var']['praproses']['M']['STT saja'])
    ref = rec['var']['raw']['M']['STT saja']['ref']

    def item(k, v):
        return (ref[k[1]] if k[0] == 'o' else '(kata tambahan)', v)

    return [item(k, a[k]) for k in a if k not in b], [item(k, b[k]) for k in b if k not in a], sum(1 for k in a if k in b)


def eq(*items):
    out = []
    for i, (title, body, cls) in enumerate(items):
        out.append(f'<div class="fb {cls}"><b>{title}</b>{body}</div>')
        if i < len(items) - 1:
            out.append('<div class="fa">&#9654;</div>')
    return '<div class="eq">' + ''.join(out) + '</div>'


def diar(rec, var):
    """Ketepatan label peran (perkiraan): tiap ucapan STT dicocokkan ke giliran naskah paling mirip."""
    turns = []
    for ln in (ROOT / 'docs/PAKET-UJI-PA/naskah-v4' / f'{NASKAH[rec["sc"]]}.txt').read_text(encoding='utf-8').splitlines():
        if ln.startswith(('Perawat:', 'Pasien:')):
            role, t = ln.split(':', 1)
            turns.append((role.lower(), Counter(re.findall(r'\w+', t.lower()))))
    ok = tot = 0
    for g in rec['var'][var]['segments']:
        tk = Counter(re.findall(r'\w+', g['text'].lower()))
        best = max(turns, key=lambda t: sum((tk & t[1]).values()))
        tot += 1
        ok += best[0] == g['speaker']
    return ok, tot


def doc_state(d, what):
    """'ok' | 'sebagian' | 'tidak' untuk lima kolom (draft) atau format pengkajian."""
    if not d:
        return 'tidak'
    val = d.get('draft') if what == 'draft' else d.get('pengkajian')
    if val is None:
        return 'tidak'
    if what == 'draft' and len(val) < 5:
        return 'sebagian'
    return 'ok'


def fail_reason(d):
    """Alasan dari bukti arsip (kode aplikasi tidak mencatat pesan galatnya)."""
    parts = []
    s = doc_state(d, 'draft')
    if s == 'sebagian':
        parts.append('lima kolom: model hanya mengembalikan kolom "ringkasan" (jawaban terpotong), ditolak pemeriksa')
    elif s == 'tidak':
        parts.append('lima kolom: tidak ada jawaban yang bisa dipakai')
    if doc_state(d, 'pk') == 'tidak':
        parts.append('format pengkajian: tidak ada jawaban yang bisa dipakai')
    return '; '.join(parts)


FORM = [
    ('A. IDENTITAS', [('Identitas pasien dan penanggung jawab', None, 'P')]),
    ('B. RIWAYAT KESEHATAN', [('Keluhan utama', 'pk_keluhan_utama', 'K'),
                               ('Riwayat penyakit sekarang', 'pk_riwayat_penyakit_sekarang', 'K'),
                               ('Riwayat penyakit dahulu', 'pk_riwayat_penyakit_dahulu', 'K'),
                               ('Riwayat penyakit keluarga dan lingkungan', 'pk_riwayat_penyakit_keluarga', 'K')]),
    ('C. POLA KEBIASAAN SEHARI-HARI', [('Personal hygiene (kebersihan diri)', 'pk_pola_kebersihan_diri', 'K'),
                                        ('Aktivitas', 'pk_pola_aktivitas', 'K'),
                                        ('Nutrisi dan metabolisme', 'pk_pola_nutrisi', 'K'),
                                        ('Eliminasi (BAB/BAK)', 'pk_pola_eliminasi', 'K'),
                                        ('Istirahat dan tidur', 'pk_pola_istirahat_tidur', 'K'),
                                        ('Merokok / alkohol', 'pk_kebiasaan_merokok_alkohol', 'K')]),
    ('D. PEMERIKSAAN FISIK', [('Keadaan umum, tekanan darah, nadi, pernapasan, suhu, kesadaran', None, 'P'),
                               ('Pemeriksaan kepala sampai kaki', None, 'P')]),
    ('E. TERAPI OBAT', [('Obat yang sudah digunakan (menurut pasien)', 'pk_terapi_obat_digunakan', 'K'),
                         ('Terapi obat dari dokter', None, 'P')]),
    ('F. CATATAN PERCAKAPAN', [('Pernyataan pasien (data subjektif)', 'pk_data_subjektif', 'K'),
                                ('Hal yang belum ditanyakan', 'pk_belum_tergali', 'K')]),
    ('G. DIAGNOSA KEPERAWATAN DAN RENCANA', [('Diagnosa, tujuan, intervensi', None, 'P')]),
]


def form_html(pk):
    rows = []
    for title, items in FORM:
        rows.append(f'<tr class="sec"><td colspan="3">{e(title)}</td></tr>')
        for label, key, who in items:
            if who == 'P':
                rows.append(f'<tr><td class="l">{e(label)}</td><td class="empty">________________</td>'
                            '<td class="t"><span class="tag n">Diisi perawat</span></td></tr>')
                continue
            v = str(pk.get(key, '')).strip()
            if not v or v.lower().startswith('tidak disebutkan'):
                rows.append(f'<tr><td class="l">{e(label)}</td><td class="empty">Belum dibahas dalam percakapan</td>'
                            '<td class="t"><span class="tag w">Belum dibahas</span></td></tr>')
            elif key == 'pk_belum_tergali':
                labs = [L.PK_LABELS.get('pk_' + t, t.replace('_', ' ')) for t in re.findall(r'[a-z_]+', v) if t != 'pk']
                rows.append(f'<tr><td class="l">{e(label)}</td><td>Belum ditanyakan: {e(", ".join(labs))}</td>'
                            '<td class="t"><span class="tag w">Catatan sistem</span></td></tr>')
            else:
                v = e(v).replace(' - ', '<br>- ').replace('\n', '<br>')
                rows.append(f'<tr><td class="l">{e(label)}</td><td>{v}</td>'
                            '<td class="t"><span class="tag g">Dari percakapan</span></td></tr>')
    return '<table class="form doc"><tbody>' + ''.join(rows) + '</tbody></table>'


def fact_pct(d, sc):
    fk = fakta_for(sc)
    if not d or d.get('status') != 'success' or not fk:
        return None
    h = fakta_hits(d, fk)
    return 100 * sum(h) / len(h)


def status_tag(s):
    cls = {'Sesuai': 'g', 'Sebagian': 'w', 'Belum': 'r'}[s]
    return Raw(f'<span class="tag {cls}">{s}</span>')


# ---------------------------------------------------------------- helper tampilan
NAMA_ASPEK = {'kesesuaian_isi': 'kesesuaian isi', 'tidak_ada_isi_tambahan': 'tidak ada isi tambahan', 'angka_dan_negasi_terjaga': 'angka dan penyangkalan terjaga',
              'perbaikan_istilah_tepat': 'perbaikan istilah tepat', 'kelengkapan': 'kelengkapan', 'konsistensi_fakta': 'konsistensi fakta',
              'tidak_ada_diagnosis_atau_saran': 'tidak ada diagnosis/saran', 'kelengkapan_bagian': 'kelengkapan bagian', 'kepatuhan_format': 'kepatuhan format'}


def pair_html(wrong, right):
    right = '(tidak ada di naskah)' if right in ('(dihapus)', '(kata tambahan)') else right
    return f'<span class="no">{e(wrong)}</span> = <span class="ok">{e(right)}</span>'


def lines_html(pairs):
    """Tiap kata satu baris (jumlah baris = jumlah kata): merah = tulisan STT yang salah, hijau = seharusnya."""
    if not pairs:
        return 'tidak ada'
    return '<br>'.join(pair_html(w, r) for w, r in pairs)


KOND_PENJ = {'C0': 'ruangan tenang', 'C1': 'ada suara kipas/AC di latar', 'C2': 'jauh dan pelan (mikrofon sekitar 1 meter, pasien bicara pelan)'}


def cc(val, base, nd=1):
    """Persen berwarna: hijau bila lebih tinggi dari pembanding, merah bila lebih rendah."""
    t = pct(val, nd)
    if val > base + 1e-9:
        return Raw(f'<b class="ok">{t}</b>')
    if val < base - 1e-9:
        return Raw(f'<b class="no">{t}</b>')
    return Raw(t)


def score_cell(v):
    if v is None:
        return '-'
    cls = 'ok' if v >= 4.5 else 'mid' if v >= 3.5 else 'no'
    return Raw(f'<b class="{cls}">{num(v, 1)}</b>')


def link(url, text):
    return f'<a href="{url}">{e(text)}</a>'


# ---------------------------------------------------------------- grafik praproses
def chart_praproses(R):
    plt = X.style()
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.2))
    labs = [f'Rekaman {sc}\n({KOND.get(R[sc]["cond"], R[sc]["cond"])})' for sc in R]
    xs = list(range(len(labs)))
    specs = [
        (axes[0], [-R[sc]['pre']['before']['noise_floor_dbfs'] for sc in R], [-R[sc]['pre']['after']['noise_floor_dbfs'] for sc in R],
         'Seberapa sepi latar (dB di bawah batas keras)\nmakin tinggi = makin sepi = lebih baik', 50),
        (axes[1], [R[sc]['pre']['before']['snr_estimate_db'] for sc in R], [R[sc]['pre']['after']['snr_estimate_db'] for sc in R],
         'Kejernihan suara bicara, SNR (dB)\nmakin tinggi = makin jernih = lebih baik', 27)]
    for ax, b, a, title, top in specs:
        b1 = ax.bar([x - 0.2 for x in xs], b, 0.38, color=X.C_STT, label='Sebelum praproses')
        b2 = ax.bar([x + 0.2 for x in xs], a, 0.38, color=X.C_OK, label='Sesudah praproses')
        for bar in list(b1) + list(b2):
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + top * 0.015, num(h), ha='center', fontsize=8.5)
        ax.set_xticks(xs)
        ax.set_xticklabels(labs, fontsize=8)
        ax.set_ylim(0, top)
        ax.set_title(title, fontsize=9)
    axes[1].legend(frameon=False, fontsize=8, loc='upper left', ncol=2)
    fig.tight_layout()
    return X.png(fig)


def change_txt(items, better):
    """Daftar kata yang berubah, dikelompokkan: '"keluhan" (tadinya "geluhan")'."""
    if not items:
        return 'tidak ada'
    cnt = Counter(items)
    parts = []
    for (r, h), n in cnt.items():
        if r == '(kata tambahan)':
            t = f'kata tambahan "{h}" ' + ('hilang' if better else 'muncul')
        else:
            t = f'"{r}" ' + (f'(tadinya ditulis "{h}")' if better else f'(sekarang ditulis "{h}")')
        parts.append(t + (f' ×{n}' if n > 1 else ''))
    return '; '.join(parts[:4]) + (f'; +{len(parts) - 4} lainnya' if len(parts) > 4 else '')


def fixed_words(a, b):
    """Kata yang salah di hasil a tetapi benar di hasil b: daftar ('ditulis', 'seharusnya')."""
    ka, kb = err_keys(a), err_keys(b)
    ref = a['ref']
    out = []
    for k, v in ka.items():
        if k not in kb:
            out.append((v if k[0] == 'o' else v, ref[k[1]] if k[0] == 'o' else '(dihapus)'))
    return out


def words_txt(pairs, limit=6):
    if not pairs:
        return 'tidak ada'
    t = '; '.join(f'"{h}" → "{r}"' if r != '(dihapus)' else f'hapus "{h}"' for h, r in pairs[:limit])
    return t + (f' (+{len(pairs) - limit} lainnya)' if len(pairs) > limit else '')


# ---------------------------------------------------------------- isi
def build(R, srcs, checks):
    A = []
    P = A.append
    recs = list(R.values())
    img_met = X.chart_methods(R)
    img_pre = chart_praproses(R)

    def M(sc, var, k='STT saja'):
        return R[sc]['var'][var]['M'][k]

    def V(sc, var):
        return R[sc]['var'][var]

    def lab(sc):
        return f'{sc} ({KOND.get(R[sc]["cond"], R[sc]["cond"])})'

    def llm_runs(sc, var):
        return [V(sc, var)['M'].get(f'LLM {i}') for i in (1, 2, 3)]

    def llm_mean(sc, var):
        w = [m['wer'] for m in llm_runs(sc, var) if m]
        return 100 - sum(w) / len(w) if w else None

    rusak_llm = sum(d['benar_jadi_salah'] for sc in R for var in VARS for d in V(sc, var)['dampak']['LLM'])
    rusak_fz = sum((V(sc, var)['dampak']['Fuzzy'] or {}).get('benar_jadi_salah', 0) for sc in R for var in VARS)
    unjudged = [f'rekaman {sc} ({VAR[var].lower()})' for sc in R for var in VARS if not V(sc, var)['judge']]
    fz = V(17, 'raw')['fz']

    # ---- sampul
    P('<div class="cover"><small>Proyek Akhir D3 PENS PSDKU Lamongan · Bot BPJS</small>'
      '<h1>Hasil Uji 3 Rekaman: STT, Praproses Audio, Fuzzy, dan LLM</h1>'
      '<p>Pengujian awal 3 rekaman (rancangan penuh PA v4: 30 rekaman, belum direkam). Laporan 10 November 2026. Data fiktif.</p></div>')

    # ---- 1
    P('<h2>1. Ringkasan</h2>')
    P('<p><b>Yang diuji:</b> apakah (a) <b>praproses audio</b> (mengurangi noise), (b) koreksi <b>fuzzy</b>, dan (c) koreksi <b>LLM</b> membuat teks hasil STT '
      '(mesin suara-ke-teks) lebih akurat, dan apakah dokumentasi pengkajian yang dibuat dari teks itu tetap lengkap. '
      '<b>Data:</b> 3 rekaman percakapan perawat-pasien: 16 (tenang), 17 (ada kipas/AC), 18 (jauh dan pelan).</p>')
    P('<h3>Skor akurasi teks (persen kata yang benar dibanding naskah; makin tinggi makin baik)</h3>')
    head = ('<thead><tr><th rowspan="2">Rekaman</th><th colspan="2">Tanpa koreksi</th><th colspan="2">Dengan koreksi fuzzy</th><th colspan="2">Dengan koreksi LLM (rata-rata 3 panggilan)</th></tr>'
            '<tr><th>audio asli (pembanding)</th><th>audio praproses</th><th>audio asli</th><th>audio praproses</th><th>audio asli</th><th>audio praproses</th></tr></thead>')
    body = ''
    for sc in R:
        base = acc(M(sc, 'raw'))
        cells = [lab(sc), Raw(f'<b>{pct(base)}</b>'), cc(acc(M(sc, 'praproses')), base),
                 cc(acc(M(sc, 'raw', 'Fuzzy')), base), cc(acc(M(sc, 'praproses', 'Fuzzy')), base),
                 cc(llm_mean(sc, 'raw'), base), cc(llm_mean(sc, 'praproses'), base)]
        body += '<tr>' + ''.join(f'<td>{c if isinstance(c, Raw) else e(str(c))}</td>' for c in cells) + '</tr>'
    P(f'<table>{head}<tbody>{body}</tbody></table>')
    P('<p class="small">Semua warna dibandingkan dengan satu pembanding: STT dari audio asli tanpa koreksi. '
      '<span class="ok">Hijau</span> = lebih baik, <span class="no">merah</span> = lebih buruk. 100% = sama persis dengan naskah. '
      'Koreksi fuzzy dan LLM bekerja pada teks STT dari audio yang bersangkutan (asli atau praproses).</p>')

    def best(sc):
        f_, l_ = acc(M(sc, 'raw', 'Fuzzy')), llm_mean(sc, 'raw')
        return 'LLM lebih baik' if l_ > f_ + 0.05 else 'fuzzy lebih baik' if f_ > l_ + 0.05 else 'sama'
    P('<div class="key"><b>Intinya</b><ol>'
      f'<li><b>Praproses audio tidak menaikkan skor.</b> Suara memang lebih bersih, tetapi skornya sama (rekaman 16 dan 18) atau turun (rekaman 17: {pct(acc(M(17, "raw")))} menjadi {pct(acc(M(17, "praproses")))}) '
      'karena sebagian kata membaik dan sebagian lain justru memburuk (Bagian 3).</li>'
      f'<li><b>Fuzzy dan LLM sama-sama menaikkan skor</b> tanpa merusak kata yang sudah benar ({rusak_fz + rusak_llm} kata dirusak). '
      f'Contoh rekaman 17: {pct(acc(M(17, "raw")))} menjadi {pct(acc(M(17, "raw", "Fuzzy")))} (fuzzy) dan {pct(llm_mean(17, "raw"))} (LLM). Detail kata per kata ada di Bagian 5.</li>'
      f'<li><b>Mana yang lebih baik tergantung rekaman:</b> rekaman 16 ({best(16)}), rekaman 17 ({best(17)}), rekaman 18 ({best(18)}). '
      'Fuzzy sangat cepat dan hasilnya selalu sama, tetapi sudah disetel dengan rekaman 17 dan 18; LLM butuh beberapa detik dan hasilnya bisa sedikit berbeda tiap panggilan.</li>'
      '<li><b>Dokumentasi pengkajian tetap lengkap</b> (hampir semua fakta penting muncul) dan dinilai tinggi oleh LLM-judge, walau teks STT belum sempurna (Bagian 6 dan 7).</li>'
      '</ol></div>')
    P('<p class="small"><b>Batas:</b> acuan hitung adalah naskah yang dibacakan (bukan transkrip dari audio) dan hanya 3 rekaman, jadi hasil bersifat awal (Bagian 8).</p>')

    # ---- 2
    P('<h2 class="pb">2. Cara Uji dan Teknologi yang Dipakai</h2>')
    P(X.flow_main())
    rows = [
        ['Rekaman', 'HP pengguna (AAC), diubah ffmpeg menjadi WAV 16 kHz mono', 'Format standar masukan STT dan praproses.',
         Raw(link('https://ffmpeg.org/documentation.html', 'ffmpeg'))],
        ['Naskah dan acuan', 'Dialog fiktif buatan sendiri, disusun sesuai kategori SDKI, dibacakan saat rekaman', 'Pembahasan jelas dan aman (tanpa data pasien nyata); naskah jadi acuan hitung WER.',
         'Dokumen PA v4 (lokal)'],
        ['Aplikasi dan uji', 'Flutter 3.47 / Dart 3.13', 'Uji memakai kode yang sama dengan aplikasi Bot BPJS.',
         Raw(link('https://flutter.dev', 'Flutter') + ' · ' + link('https://dart.dev', 'Dart'))],
        ['STT', 'AssemblyAI, bahasa Indonesia, 2 pembicara', 'Sudah dipakai Bot BPJS; satu layanan dijaga tetap.',
         Raw(link('https://www.assemblyai.com/docs/pre-recorded-audio/supported-languages', 'Bahasa') + ' · ' +
             link('https://www.assemblyai.com/docs/pre-recorded-audio/label-speakers', 'Pemisah pembicara'))],
        ['Praproses audio', 'Kode Dart sendiri: filter 80 Hz, pengurang noise (spectral gating), penyama volume −18 dBFS', 'Mengurangi noise tanpa aplikasi tambahan; efeknya diukur, bukan diasumsikan.',
         Raw(link('https://timsainburg.com/noise-reduction-python.html', 'Spectral gating') + ' · ' +
             link('https://arxiv.org/html/2512.17562v1', 'Risiko de-noising pada ASR'))],
        ['Fuzzy', f'Kode Dart sendiri, {fz["method_version"]}, ambang {fz["threshold"]}, {fz["lexicon_size"]} istilah', 'Aturan tetap: cepat dan hasil selalu sama.',
         Raw(link('https://en.wikipedia.org/wiki/Levenshtein_distance', 'Jarak Levenshtein'))],
        ['LLM', 'Google Gemini: gemini-3.5-flash-lite (koreksi dan dokumentasi)', 'Dipanggil 3 kali per kondisi; diulang otomatis bila server sibuk.',
         Raw(link('https://ai.google.dev/gemini-api/docs/models', 'Daftar model') + ' · ' + link('https://ai.google.dev/api/generate-content', 'API') + ' · ' +
             link('https://arxiv.org/abs/2407.21414', 'LLM memperbaiki ASR'))],
        ['LLM-judge', 'Google Gemini: gemini-3-flash-preview dan gemini-3.5-flash', 'Model berbeda dari pembuat agar tidak menilai karyanya sendiri.',
         Raw(link('https://arxiv.org/abs/2306.05685', 'LLM-as-a-Judge'))],
        ['Hitung WER dan laporan', 'Dart + Python 3.10 (hitung ulang), matplotlib, PDF via Edge', 'Dua penghitung terpisah harus cocok; laporan otomatis dari arsip.',
         Raw(link('https://en.wikipedia.org/wiki/Word_error_rate', 'WER') + ' · ' + link('https://matplotlib.org', 'matplotlib') + ' · ' + link('https://www.python.org', 'Python'))],
    ]
    P(table(['Komponen', 'Teknologi', 'Alasan', 'Referensi (klik)'], rows, widths=['13%', '34%', '28%', '25%']))
    P('<h3>Kesesuaian dengan rancangan PA v4</h3>')
    rows = [
        ['Metode koreksi (tanpa koreksi, fuzzy, LLM 3 kali) dan isi wajib naskah (angka, penyangkalan, koreksi diri)', 'Sesuai'],
        ['STT AssemblyAI bahasa Indonesia, 2 pembicara', 'Sesuai'],
        ['Ukuran: WER, kata benar↔salah, penyangkalan/angka, peran pembicara, konsistensi LLM, waktu', 'Sesuai'],
        ['3 kondisi rekaman (tenang, kipas/AC, jauh-pelan): 1 rekaman tiap kondisi, kondisi tidak diukur', 'Sebagian'],
        ['Kelompok dan topik: hanya remaja dan batuk', 'Sebagian'],
        ['Acuan hitung: naskah buatan sendiri (sesuai SDKI) yang dibacakan; belum ada transkrip dari audio oleh dua orang', 'Sebagian'],
        ['30 rekaman + 6 latihan, uji Wilcoxon, fuzzy dibekukan dari rekaman latihan', 'Belum'],
    ]
    P(table(['Hal', 'Status'], [[a, status_tag(b)] for a, b in rows], widths=['85%', '15%']))

    # ---- 3
    P('<h2>3. Hasil STT: Audio Asli dan Audio Praproses</h2>')
    P('<p>Skor = persen kata benar (<b>makin tinggi makin baik</b>). Warna skor praproses: <span class="ok">hijau</span> = lebih baik dari audio asli, <span class="no">merah</span> = lebih buruk. '
      'Di kolom kata: tulisan STT yang <span class="no">salah</span> = tulisan seharusnya yang <span class="ok">benar</span> (menurut naskah).</p>')
    rows = []
    for sc, rec in R.items():
        better, worse, same = compare_variants(rec)
        if len(worse) > len(better):
            hasil = f'Skor turun: {len(worse)} kata memburuk, hanya {len(better)} membaik.'
        elif len(worse) < len(better):
            hasil = f'Skor naik: {len(better)} kata membaik, {len(worse)} memburuk.'
        else:
            hasil = f'Skor sama: jumlah kata yang membaik ({len(better)}) sama dengan yang memburuk ({len(worse)}).'
        rows.append([lab(sc), Raw(f'<b>{pct(acc(M(sc, "raw")))}</b>'), cc(acc(M(sc, 'praproses')), acc(M(sc, 'raw'))),
                     Raw(f'<b>{len(better)} kata</b><br>' + lines_html([(h, r) for r, h in better])), Raw(f'<b>{len(worse)} kata</b><br>' + lines_html([(h, r) for r, h in worse])), hasil])
    P(table(['Rekaman', 'Skor audio asli', 'Skor audio praproses', 'Membaik (+): tadinya salah, kini benar', 'Memburuk (−): tadinya benar, kini salah', 'Hasil'], rows,
            widths=['11%', '8%', '10%', '25%', '25%', '21%']))
    P('<h3>Apa yang dilakukan praproses?</h3>')
    P('<p>Praproses mengurangi <b>noise latar</b> (suara kipas, dengung) dan menjernihkan suara bicara. Satuannya <b>dBFS</b> = ukuran kerasnya suara digital (0 paling keras, makin negatif makin pelan). '
      'Dua diagram di bawah memakai aturan yang sama: batang hijau = sesudah praproses, <b>makin tinggi makin baik</b>. Kiri: seberapa sepi latar. Kanan: kejernihan suara bicara dibanding noise (SNR).</p>')
    P(f'<img src="data:image/png;base64,{img_pre}">')
    rows = []
    for sc, rec in R.items():
        b, a = rec['pre']['before'], rec['pre']['after']
        rows.append([lab(sc), Raw(f'{num(-b["noise_floor_dbfs"])} menjadi {num(-a["noise_floor_dbfs"])} dB <b class="ok">(sepi +{num(b["noise_floor_dbfs"] - a["noise_floor_dbfs"])} dB)</b>'),
                     Raw(f'{num(b["snr_estimate_db"])} menjadi {num(a["snr_estimate_db"])} dB <b class="ok">(jernih +{num(a["snr_estimate_db"] - b["snr_estimate_db"])} dB)</b>')])
    P(table(['Rekaman', 'Seberapa sepi latar', 'Kejernihan suara bicara (SNR)'], rows))
    P('<p class="small">Contoh membaca: noise rekaman 16 semula −33,9 dBFS menjadi −35,6 dBFS, artinya latar menjadi 1,7 dB lebih sepi (angka sepi = nilai dBFS tanpa tanda minus).</p>')
    P('<div class="key"><b>Hasilnya:</b> noise berkurang dan suara lebih jernih di ketiga rekaman (paling besar di rekaman 17, kipas/AC), tetapi skor STT tidak ikut naik. '
      'Kemungkinan penyebab: pengurang noise ikut menipiskan bunyi huruf-huruf halus sehingga sebagian kata justru salah dengar, sementara kata lain membaik (dugaan, belum diuji terpisah). '
      'Audio hasil praproses ada di <code>audio/hasil-praproses/</code> (asli dan praproses, 2 berkas per rekaman).</div>')

    # ---- 4
    P('<h2>4. Kenapa Belum 100%?</h2>')
    P('<p class="small">Merah = tulisan STT yang salah, hijau = tulisan seharusnya.</p>')
    P('<ul>'
      f'<li><b>Rekaman 16, tenang (75%)</b>: STT banyak salah dengar bunyi mirip, misal {pair_html("batu", "batuk")} dan {pair_html("miri", "nyeri")}. '
      'Rekaman ini dari WhatsApp (terkompres) dengan alat rekam berbeda; praproses tidak bisa memperbaiki bunyi yang sudah rusak.</li>'
      f'<li><b>Rekaman 17, kipas/AC (92%)</b>: sebagian besar bukan salah dengar sungguhan, hanya ejaan sehari-hari ({pair_html("gatel", "gatal")}, {pair_html("nafas", "napas")}) dan ucapan pemeran di luar naskah ("oke terima kasih"). '
      f'Salah dengar nyata: {pair_html("osman", "asma")}. Praproses noise belum menolong: "keluhan" dan "asma" membaik, tetapi "merokok" dan "riwayat" jadi salah.</li>'
      f'<li><b>Rekaman 18, jauh dan pelan (89%)</b>: naskahnya hanya 55 kata, jadi 1 kata salah = 1,8%. Dua kesalahan hanya angka ({pair_html("3", "tiga")} ×2); sisanya salah dengar ({pair_html("hp", "vape")}).</li></ul>')

    # ---- 5
    P('<h2>5. Perbandingan Fuzzy dengan LLM</h2>')
    P('<p>Skor = persen kata benar (<b>makin tinggi makin baik</b>). Warna: <span class="ok">hijau</span> = lebih baik dari "tanpa koreksi", <span class="no">merah</span> = lebih buruk. '
      'LLM dipanggil 3 kali pada teks yang sama; ketiga hasilnya ditampilkan karena jawaban LLM bisa berbeda tiap panggilan.</p>')
    rows = []
    for sc in R:
        for var in VARS:
            base = acc(M(sc, var))
            runs = llm_runs(sc, var)
            rows.append([lab(sc) if var == 'raw' else '', VAR[var], pct(base), cc(acc(M(sc, var, 'Fuzzy')), base),
                         *[cc(acc(r), base) if r else 'gagal' for r in runs], Raw(f'<b>{pct(llm_mean(sc, var))}</b>')])
    P(table(['Rekaman', 'Audio', 'Tanpa koreksi', 'Fuzzy', 'LLM panggilan 1', 'LLM panggilan 2', 'LLM panggilan 3', 'LLM rata-rata'], rows))
    P(f'<img src="data:image/png;base64,{img_met}"><p class="cap">Skor akurasi (makin tinggi makin baik). Batang LLM = rata-rata 3 panggilan.</p>')
    P('<h3>Kata per kata: siapa yang berhasil membetulkan? (audio asli)</h3>')
    P('<p>Tiap tabel mendaftar kata yang <b>salah di STT</b>. Tulisan <span class="ok">hijau</span> = sudah dibetulkan menjadi kata yang benar. '
      'Tulisan <span class="no">merah</span> = masih salah (itulah yang tertulis). '
      'Tabel hanya menampilkan kata yang berhasil dibetulkan minimal satu metode; sisa kata yang tidak terbetulkan dihitung di baris bawah dan diberi contoh di bawah tabel.</p>')
    for sc in R:
        stt = M(sc, 'raw')
        ref = stt['ref']
        se = err_keys(stt)
        names = ['Fuzzy', 'LLM 1', 'LLM 2', 'LLM 3']
        mk = [err_keys(M(sc, 'raw', n_)) for n_ in names]
        fixed = [0] * 4
        shown = []
        stuck = []
        for k, hyp in se.items():
            hyp = '(tidak tertulis)' if hyp == '(hilang)' else hyp
            flags = [k not in m_ for m_ in mk]
            for i, f_ in enumerate(flags):
                fixed[i] += f_
            benar = ref[k[1]] if k[0] == 'o' else '(dihapus: tidak ada di naskah)'
            if not any(flags):
                stuck.append((hyp, benar))
                continue
            cells = [Raw(f'<b class="ok">{e(benar)}</b>') if f_ else Raw(f'<span class="no">{e(mk[i][k])}</span>') for i, f_ in enumerate(flags)]
            shown.append([Raw(f'<span class="ok">{e(benar)}</span>'), Raw(f'<span class="no">{e(hyp)}</span>')] + cells)
        broke = [sum(1 for k in m_ if k not in se) for m_ in mk]
        P(f'<h4 style="margin:8pt 0 3pt;font-size:10pt">{e(lab(sc))}: STT salah menulis {len(se)} kata (itu yang membuat skor tidak 100%)</h4>')
        rows = shown + [[Raw(f'<b>Kata yang berhasil dibetulkan</b> <span class="small">(dari {len(se)} kata salah)</span>'), ''] + [Raw(f'<b class="ok">{n_} kata</b>') for n_ in fixed],
                        [Raw('<b>Kata yang masih salah</b>'), ''] + [Raw(f'{len(se) - n_} kata') for n_ in fixed],
                        [Raw('<b>Kata benar yang dirusak koreksi</b>'), ''] + [Raw(f'<b class="{"ok" if n_ == 0 else "no"}">{n_} kata</b>') for n_ in broke]]
        P(table(['Kata yang benar (naskah)', 'Ditulis STT', 'Fuzzy', 'LLM panggilan 1', 'LLM panggilan 2', 'LLM panggilan 3'], rows))
        if stuck:
            ex = '<br>'.join(f'<span class="no">{e(h)}</span> &nbsp;seharusnya&nbsp; <span class="ok">{e(b)}</span>' for h, b in stuck[:6])
            P(f'<p class="small"><b>Contoh dari {len(stuck)} kata yang tidak terbetulkan oleh fuzzy maupun LLM</b> (tulisan STT, lalu yang seharusnya):<br>{ex}'
              + (f'<br>… dan {len(stuck) - 6} kata lainnya.' if len(stuck) > 6 else '') + '</p>')
    P('<p class="small">Pola yang tidak terjangkau: salah dengar bunyi mirip yang tidak ada di daftar istilah fuzzy, kata hilang atau tambahan, dan penulisan angka ("3" untuk "tiga").</p>')

    P('<h3>Perbandingan lain: kecepatan, kestabilan, dan keamanan</h3>')
    fz_ms = [V(sc, var)['fz']['elapsed_ms'] for sc in R for var in VARS]
    llm_s = [sum(V(sc, var)['llm_ms']) / len(V(sc, var)['llm_ms']) / 1000 for sc in R for var in VARS if V(sc, var)['llm_ms']]
    konsis = [V(sc, var)['konsistensi'] for sc in R for var in VARS]
    n_same = sum(1 for k in konsis if k == 0)
    big = max(konsis)
    neg_broken = 0
    for sc in R:
        for var in VARS:
            v = V(sc, var)
            dz, dl = v['dampak']['Fuzzy'], v['dampak']['LLM']
            base_ = dz['negasi']['benar_mentah']
            neg_broken += max(0, base_ - min(d['negasi']['benar_koreksi'] for d in ([dz] + list(dl))))
    rows = [
        ['Kecepatan (tambahan waktu di luar STT)', Raw(f'<b class="ok">hampir seketika</b> ({min(fz_ms)} sampai {max(fz_ms)} milidetik)'),
         Raw(f'<span class="mid">{min(llm_s):.0f} sampai {max(llm_s):.0f} detik</span> per panggilan (tergantung server Google)')],
        ['Kestabilan (diulang berkali-kali)', Raw('<b class="ok">selalu sama persis</b> (aturan tetap)'),
         Raw(f'<span class="mid">sama persis di {n_same} dari {len(konsis)} kondisi; sisanya sedikit berbeda (paling besar {num(big, 1)} dari tiap 100 kata)</span>')],
        ['Merusak kata yang sudah benar', Raw(f'<b class="ok">{rusak_fz} kata</b>'), Raw(f'<b class="ok">{rusak_llm} kata</b>')],
        ['Merusak kata penyangkalan ("tidak", "belum")', Raw('<b class="ok">tidak ada</b>' if neg_broken == 0 else '<b class="no">ada</b>'),
         Raw('<b class="ok">tidak ada</b>' if neg_broken == 0 else '<b class="no">ada</b>')],
    ]
    P(table(['Yang dibandingkan', 'Fuzzy', 'LLM'], rows, widths=['30%', '30%', '40%']))
    all_role = all(diar(rec, v)[0] == diar(rec, v)[1] for rec in R.values() for v in VARS)
    P('<p class="small"><b>Penyangkalan</b> penting karena bila "tidak sesak" berubah menjadi "sesak", maknanya terbalik. '
      '(Satu kata penyangkalan di rekaman 16 sudah salah sejak STT: "tidak, sesak"; itu bukan akibat koreksi.) '
      + ('<b>Peran pembicara</b> (siapa perawat, siapa pasien) terbaca benar pada semua ucapan di ketiga rekaman, baik audio asli maupun praproses.' if all_role else '') + '</p>')
    P('<div class="note"><b>Catatan:</b> fuzzy disetel memakai rekaman 17 dan 18, jadi bagusnya di sana belum tentu berlaku di rekaman baru. '
      'Pada rekaman 16 (tenang) fuzzy tidak mengubah apa pun, sedangkan LLM menaikkan skor dari 75,4% menjadi 79,5%. Waktu LLM bergantung pada kondisi server Google.</div>')

    # ---- 6
    P('<h2>6. Hasil Dokumentasi Format Pengkajian Perawat</h2>')
    P('<p>Dari tiap teks (tanpa koreksi, hasil fuzzy, hasil LLM) sistem menyusun dokumentasi mengikuti <b>formulir Format Asuhan Keperawatan</b>. Label di kanan menunjukkan <b>siapa yang mengisi</b>: '
      '<span class="tag g">Dari percakapan</span> dirangkum dari ucapan; <span class="tag w">Belum dibahas</span> tidak muncul di percakapan; '
      '<span class="tag n">Diisi perawat</span> sengaja tidak diisi sistem (pemeriksaan, diagnosa; sistem tidak membuat diagnosis).</p>')
    P(f'<h3>Contoh: rekaman 17, {KOND_PENJ[R[17]["cond"]]}</h3>')
    P('<p class="small">Skenario: remaja dengan keluhan batuk, naskah Dialog 1, audio asli (tanpa praproses). Dokumentasi di bawah dibuat dari teks yang sudah dikoreksi LLM.</p>')
    d17 = V(17, 'raw')['docs'].get('llm_1')
    if d17 and d17.get('pengkajian'):
        P(form_html(d17['pengkajian']))
    P('<h3>Kelengkapan fakta penting</h3>')
    P('<p>Naskah memuat fakta penting (misal "enam hari", "tidak sesak", "belum minum obat hari ini"). Persen di bawah = fakta yang muncul di dokumentasi; <b>makin tinggi makin baik</b> (<span class="ok">hijau</span> = semua muncul, <span class="mid">oranye</span> = ada yang tidak muncul). Pencocokan kata kunci otomatis, perkiraan saja.</p>')

    def missing(d, sc):
        fk = fakta_for(sc)
        h = fakta_hits(d, fk)
        return [f['label'] for f, x in zip(fk, h) if not x]
    rows = []
    for sc in R:
        for var in VARS:
            v = V(sc, var)
            cells = []
            for l in ('mentah', 'fuzzy', 'llm_1'):
                fp = fact_pct(v['docs'].get(l), sc)
                cells.append('-' if fp is None else Raw(f'<b class="ok">{pct(fp, 0)}</b>') if fp >= 99.5 else Raw(f'<span class="mid">{pct(fp, 0)}</span>'))
            ms_ = missing(v['docs'].get('llm_1'), sc) if v['docs'].get('llm_1') else []
            rows.append([lab(sc) if var == 'raw' else '', VAR[var]] + cells + [', '.join(ms_) if ms_ else 'semua muncul'])
    P(table(['Rekaman', 'Audio', 'Dari teks tanpa koreksi', 'Dari hasil fuzzy', 'Dari hasil LLM', 'Fakta yang tidak muncul (hasil LLM)'], rows, widths=['14%', '12%', '13%', '12%', '12%', '37%']))
    P('<p><b>Kenapa rekaman 16 lebih rendah:</b> teks STT-nya banyak salah dengar, sehingga kata kunci tidak terbaca (misal "gatal" ditulis "saya", "sekamar" ditulis "semalaman"). '
      'Koreksi fuzzy dan LLM menaikkan persennya karena sebagian kata kembali benar. Di rekaman 17 dan 18 teks STT cukup jelas sehingga semua fakta muncul. '
      'Kekurangan lain: "perokok di sekitar pasien" kadang ditaruh di riwayat keluarga. Semua isi wajib diperiksa perawat; verifikasi dokter di luar aplikasi.</p>')

    # ---- 7
    P('<h2>7. Penilaian LLM-judge</h2>')
    models = sorted(set(JUDGE['models'].values()))
    P('<p><b>Apa ini:</b> model AI lain (<b>' + ' dan '.join(e(m) for m in models) + '</b>, berbeda dari pembuat <b>gemini-3.5-flash-lite</b>) membaca naskah dan hasil yang dinilai, lalu memberi skor 1 (sangat buruk) sampai 5 (sangat baik) '
      'untuk beberapa aspek. <b>Angka di tabel = rata-rata skor semua aspek</b> pada satu hasil. Makin tinggi makin baik. Warna: <span class="ok">4,5 ke atas</span>, <span class="mid">3,5 sampai 4,4</span>, <span class="no">di bawah 3,5</span>. '
      'Dua model dipakai karena kuota harian satu model habis; rubriknya sama.</p>')
    P('<table><thead><tr><th>Yang dinilai</th><th>Aspek yang diberi skor 1-5</th></tr></thead><tbody>'
      '<tr><td>Teks setelah koreksi</td><td>kesesuaian isi · tidak ada isi tambahan · angka dan penyangkalan terjaga · perbaikan istilah tepat</td></tr>'
      '<tr><td>Dokumentasi lima kolom</td><td>kesesuaian isi · kelengkapan · konsistensi fakta · tidak ada diagnosis/saran</td></tr>'
      '<tr><td>Format pengkajian</td><td>kesesuaian isi · kelengkapan bagian · konsistensi fakta · tidak ada diagnosis/saran · kepatuhan format</td></tr>'
      '</tbody></table>')
    ex = next(((k, j) for k, j in V(16, 'raw')['judge'].items() if k[0] == 'koreksi' and k[1].startswith('llm_')), None)
    if ex:
        (kind, tg), j = ex
        asp = ', '.join(f'{NAMA_ASPEK.get(a_, a_)} <b>{n_}</b>' for a_, n_ in j['skor'].items())
        mean_ = sum(j['skor'].values()) / len(j['skor'])
        why = j['temuan'][0] if j.get('temuan') else ''
        P(f'<p><b>Contoh membaca:</b> teks hasil koreksi LLM pada rekaman 16 (audio asli) mendapat skor {asp}; rata-rata = <b class="no">{num(mean_, 1)}</b>. '
          f'Alasan penilai: <i>"{e(why[:170])}"</i>. Skor rendah karena teks STT-nya memang banyak salah, bukan karena penilai keliru menghitung.</p>')

    def jc(sc, var, kind, tg):
        return score_cell(judge_mean(V(sc, var), kind, tg))

    def avg(kind, tg):
        vals = [judge_mean(V(sc, var), kind, tg) for sc in R for var in VARS]
        vals = [x for x in vals if x is not None]
        return sum(vals) / len(vals) if vals else None
    P('<h3>Intinya: rata-rata semua rekaman</h3>')
    rows = [['Teks setelah koreksi', '(tidak dinilai)', score_cell(avg('koreksi', 'fuzzy')), score_cell(avg('koreksi', 'llm'))],
            ['Dokumentasi lima kolom', score_cell(avg('dokumentasi', 'dok_mentah')), score_cell(avg('dokumentasi', 'dok_fuzzy')), score_cell(avg('dokumentasi', 'dok_llm_1'))],
            ['Format pengkajian', score_cell(avg('pengkajian', 'pengkajian_mentah')), score_cell(avg('pengkajian', 'pengkajian_fuzzy')), score_cell(avg('pengkajian', 'pengkajian_llm_1'))]]
    P(table(['Yang dinilai', 'Bersumber dari teks tanpa koreksi', 'Bersumber dari hasil fuzzy', 'Bersumber dari hasil LLM'], rows))
    dv = [avg('dokumentasi', t) for t in ('dok_mentah', 'dok_fuzzy', 'dok_llm_1')] + [avg('pengkajian', t) for t in ('pengkajian_mentah', 'pengkajian_fuzzy', 'pengkajian_llm_1')]
    k16 = [judge_mean(V(16, var), 'koreksi', t) for var in VARS for t in ('fuzzy', 'llm')]
    k17 = [judge_mean(V(sc, var), 'koreksi', t) for sc in (17, 18) for var in VARS for t in ('fuzzy', 'llm')]
    P('<ul>'
      f'<li><b>Dokumentasi dan pengkajian bernilai tinggi</b> (rata-rata {num(min(dv), 1)} sampai {num(max(dv), 1)} dari 5), apa pun sumber teksnya. '
      'Artinya isi dokumentasi sesuai percakapan, dan memperbaiki teks dengan fuzzy atau LLM tidak mengubah mutu dokumentasi secara berarti.</li>'
      f'<li><b>Teks setelah koreksi</b> bernilai rendah hanya pada rekaman 16 ({num(min(k16), 1)} sampai {num(max(k16), 1)}) karena teks STT-nya memang banyak salah; '
      f'pada rekaman 17 dan 18 nilainya {num(min(k17), 1)} sampai {num(max(k17), 1)}. Penilai juga menandai kalimat yang maknanya sudah berubah sejak STT, mis. "tidak sesak" tertulis "tidak, sesak".</li>'
      '<li>Penilai adalah AI dan hanya membandingkan dengan naskah: skor pelengkap WER, bukan hasil utama.</li></ul>')
    P('<h3>Rincian per rekaman</h3>')
    head = ('<thead><tr><th rowspan="2">Rekaman</th><th rowspan="2">Audio</th><th colspan="2">Teks setelah koreksi</th><th colspan="3">Dokumentasi lima kolom</th><th colspan="3">Format pengkajian</th></tr>'
            '<tr><th>fuzzy</th><th>LLM</th><th>dari teks tanpa koreksi</th><th>dari fuzzy</th><th>dari LLM</th><th>dari teks tanpa koreksi</th><th>dari fuzzy</th><th>dari LLM</th></tr></thead>')
    body = ''
    for sc in R:
        for var in VARS:
            cells = [lab(sc) if var == 'raw' else '', VAR[var], jc(sc, var, 'koreksi', 'fuzzy'), jc(sc, var, 'koreksi', 'llm'),
                     jc(sc, var, 'dokumentasi', 'dok_mentah'), jc(sc, var, 'dokumentasi', 'dok_fuzzy'), jc(sc, var, 'dokumentasi', 'dok_llm_1'),
                     jc(sc, var, 'pengkajian', 'pengkajian_mentah'), jc(sc, var, 'pengkajian', 'pengkajian_fuzzy'), jc(sc, var, 'pengkajian', 'pengkajian_llm_1')]
            body += '<tr>' + ''.join(f'<td>{c if isinstance(c, Raw) else e(str(c))}</td>' for c in cells) + '</tr>'
    P(f'<table>{head}<tbody>{body}</tbody></table>')

    # ---- 8
    P('<h2>8. Kesimpulan dan Batasan</h2>')
    P('<ol>'
      '<li>STT baik pada rekaman jelas (89% sampai 92%), rendah pada rekaman bermutu buruk (75%).</li>'
      '<li>Praproses audio belum terbukti membantu: audio lebih bersih, tetapi kata yang salah hanya berganti.</li>'
      '<li>Fuzzy dan LLM sama-sama menaikkan skor tanpa merusak kata benar. Fuzzy lebih cepat dan stabil; LLM lebih unggul pada rekaman yang banyak salah dengar dan pada audio praproses.</li>'
      '<li>Dokumentasi berformat pengkajian tetap berguna selama diperiksa perawat.</li></ol>')
    P('<h3>Batasan</h3><ul>'
      '<li><b>Acuan hitung = naskah buatan sendiri</b> (disusun sesuai SDKI) yang dibacakan saat rekaman. Kelemahannya: bila pemeran mengucapkan sedikit berbeda dari naskah '
      '(misal menambah "oke terima kasih"), selisih itu terhitung sebagai kesalahan STT. Rancangan v4 meminta transkrip dari audio oleh dua orang; itu belum dibuat.</li>'
      '<li>Hanya <b>3 rekaman</b> (remaja, topik batuk): hasil bersifat awal. Dokumentasi dibuat satu kali per teks (LLM bisa berbeda tiap panggilan).</li>'
      '<li>Fuzzy disetel pada rekaman 17 dan 18. Rekaman 16 berasal dari WhatsApp dan alat rekam berbeda. Kondisi rekaman tidak diukur.</li>'
      '<li>Uji awal banyak gagal karena kesalahan aplikasi membaca jawaban Gemini (diperbaiki, K-021); laporan memakai uji setelah perbaikan. Satu pengkajian yang tetap gagal 3 kali (gangguan server) dibuat ulang terpisah dan ditandai di arsip.</li>'
      '</ul>')
    P('<p><b>Langkah berikut:</b> transkrip dari audio oleh dua orang sebagai pembanding naskah; 6 rekaman latihan untuk menyetel fuzzy; lengkapi 30 rekaman (dewasa dan topik lain). '
      'Cara mengulang: <code>README-LANGKAH.md</code>. '
      f'{checks} hitungan WER diperiksa ulang dan cocok.</p>')

    # ---- lampiran
    P('<h2 class="pb">Lampiran. Dokumentasi Rekaman 16 dan 18</h2>')
    P('<p>Hasil dokumentasi untuk dua rekaman lainnya, dengan format yang sama seperti contoh rekaman 17 di Bagian 6. Dipisah di lampiran supaya isi utama laporan tidak terlalu panjang.</p>')
    for sc in (16, 18):
        d = V(sc, 'raw')['docs'].get('llm_1')
        P(f'<h3>Rekaman {sc}, {KOND_PENJ[R[sc]["cond"]]}</h3>')
        P(f'<p class="small">Skenario: remaja dengan keluhan batuk, naskah Dialog {"2" if sc == 18 else "1"}, audio asli. Dokumentasi dibuat dari teks yang sudah dikoreksi LLM.</p>')
        if d and d.get('pengkajian'):
            P(form_html(d['pengkajian']))
    return '\n'.join(A)


def main():
    R, srcs, checks = X.load()
    body = build(R, srcs, checks)
    WORK.mkdir(parents=True, exist_ok=True)
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    html = f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Hasil Uji 3 Rekaman</title><style>{CSS}</style></head><body>{body}</body></html>'
    hp = WORK / 'laporan.html'
    hp.write_text(html, encoding='utf-8')
    ok = L.to_pdf(hp, OUT_PDF)
    print('PDF' if ok else 'GAGAL PDF', OUT_PDF)


if __name__ == '__main__':
    main()
