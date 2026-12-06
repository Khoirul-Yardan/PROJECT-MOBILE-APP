"""Dokumen hasil uji PA dari ekspor aplikasi (Pengujian PA - Bot BPJS).

    python tool/laporan_hasil_uji.py EKSPOR1-data.json [EKSPOR2-data.json ...] -o hasil [--pdf] [--fakta DIR]

Menulis hasil.md, hasil.docx, hasil.html (dan hasil.pdf bila --pdf). Offline, tanpa API. Hanya MENYAJIKAN data yang
ada di arsip; tidak menghitung ulang WER dan tidak mengarang angka. Bagian yang
belum diukur ditulis "belum ada", bukan nol.

Isi per rekaman: kondisi, praproses, STT per varian audio, WER mentah/fuzzy/LLM
beserta dampaknya, dokumentasi yang dihasilkan tiap masukan (lima kolom +
format pengkajian keperawatan), kesesuaian format, LLM-judge, dan cek fakta
berbasis kata kunci bila berkas fakta tersedia.
"""
import argparse
import html as htmllib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

FIVE = ['ringkasan', 'keluhan_utama', 'durasi_gejala', 'riwayat_kesehatan', 'hasil_anamnesis']
# Harus sama dengan PengkajianFormat.labels pada app/lib/services/bpjs_format.dart.
PK_LABELS = {
    'pk_keluhan_utama': 'Keluhan utama',
    'pk_riwayat_penyakit_sekarang': 'Riwayat penyakit sekarang',
    'pk_riwayat_penyakit_dahulu': 'Riwayat penyakit dahulu',
    'pk_riwayat_penyakit_keluarga': 'Riwayat penyakit keluarga dan lingkungan',
    'pk_pola_nutrisi': 'Nutrisi / metabolisme',
    'pk_pola_eliminasi': 'Eliminasi',
    'pk_pola_aktivitas': 'Aktivitas',
    'pk_pola_istirahat_tidur': 'Istirahat / tidur',
    'pk_pola_kebersihan_diri': 'Kebersihan diri',
    'pk_kebiasaan_merokok_alkohol': 'Kebiasaan merokok / alkohol',
    'pk_terapi_obat_digunakan': 'Obat yang sudah digunakan (menurut pasien)',
    'pk_data_subjektif': 'Data subjektif (pernyataan pasien)',
    'pk_belum_tergali': 'Belum tergali dalam percakapan',
}
NURSE_ONLY = ['Identitas pasien', 'Pemeriksaan fisik', 'Pemeriksaan penunjang',
              'Data objektif (DO)', 'Diagnosa keperawatan', 'Tujuan, intervensi, rasional']
VARIANT = {'raw': 'audio asli', 'praproses': 'audio praproses'}
NA = 'belum ada'


def num(v, nd=2):
    return NA if v is None else (f'{v:.{nd}f}' if isinstance(v, float) else str(v))


def pct(v):
    return NA if v is None else f'{v:.2f}%'


def load_archive(path):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    return data.get('archive_id', Path(path).stem), data['events']


def last(events, stage, **match):
    for e in reversed(events):
        if e['stage'] == stage and all(e['data'].get(k) == v for k, v in match.items()):
            return e['data']
    return None


def all_of(events, stage, **match):
    return [e['data'] for e in events
            if e['stage'] == stage and all(e['data'].get(k) == v for k, v in match.items())]


def flat(d):
    return '\n'.join(f'{k}: {v}' for k, v in (d or {}).items())


def load_fakta(directory, scenario):
    if not directory or scenario is None:
        return None
    for p in sorted(Path(directory).glob('fakta-*.json')):
        d = json.loads(p.read_text(encoding='utf-8'))
        if d.get('scenario_number') == scenario:
            return d
    return None


def build(archives, fakta_dir=None):
    """Mengembalikan daftar blok: (tipe, ...)."""
    B = [('h1', 'Hasil Uji: Koreksi Kata (Fuzzy vs LLM) dan Dokumentasi Perawat-Pasien'),
         ('p', 'Dibuat otomatis dari ekspor arsip aplikasi. Angka disalin dari arsip; '
               'penilaian fakta dan peran pembicara tetap oleh manusia.')]
    summary = []
    sections = []
    conditions = set()
    for aid, events in archives:
        meta = (last(events, 'session') or {})
        code = meta.get('recording_code', aid)
        conditions.add(meta.get('condition'))
        S = [('h2', f'Rekaman {code}')]
        S.append(('table', ['Keterangan', 'Nilai'], [
            ['ID arsip', aid], ['Kondisi', f"{meta.get('condition')} - {meta.get('condition_label', '')}"],
            ['Skenario PDF v4', num(meta.get('scenario_number'))],
            ['Kelompok / topik', f"{meta.get('patient_group', NA)} / {meta.get('topic', NA)}"],
            ['Pemeran', meta.get('speaker_codes', NA)], ['Perangkat', meta.get('device', NA)],
            ['Jarak mikrofon dilaporkan (cm)', num(meta.get('distance_cm_reported'))],
            ['Tahap penelitian', meta.get('study_phase', NA)],
            ['Revisi sumber aplikasi', meta.get('source_revision', NA)],
            ['Catatan', meta.get('notes') or '-']]))
        if last(events, 'reference_provisional'):
            S.append(('p', 'PERHATIAN: acuan WER pada rekaman ini SEMENTARA (diambil dari naskah dialog), bukan transkrip manual '
                           'dari audio oleh dua orang. Angka WER, dampak koreksi, dan skor judge di bawah hanya indikatif dan '
                           'tidak sah sebagai hasil utama PA sampai acuan manual dibuat.'))
        pre = last(events, 'praproses')
        if pre and pre.get('status') == 'success':
            r = pre['report']
            S.append(('h3', 'Praproses audio'))
            S.append(('table', ['Ukuran', 'Sebelum', 'Sesudah'], [
                ['Level suara aktif (dBFS)', num(r['before']['active_rms_dbfs']), num(r['after']['active_rms_dbfs'])],
                ['Lantai noise (dBFS)', num(r['before']['noise_floor_dbfs']), num(r['after']['noise_floor_dbfs'])],
                ['Puncak (dBFS)', num(r['before']['peak_dbfs']), num(r['after']['peak_dbfs'])],
                ['SNR estimasi (dB)', num(r['before']['snr_estimate_db']), num(r['after']['snr_estimate_db'])]]))
            S.append(('p', f"Metode {r['params']['metode']}. SNR adalah estimasi dari rekaman, bukan pengukuran terkalibrasi."))
        elif meta.get('preprocess_requested'):
            S.append(('p', 'Praproses diminta tetapi tidak berhasil/tercatat.'))
        # attempt terakhir per varian audio
        attempts = {}
        for t in all_of(events, 't0_stt'):
            attempts[t.get('audio_variant', 'raw')] = t
        if not attempts:
            S.append(('p', 'Belum ada STT pada arsip ini.'))
        for variant, t0 in attempts.items():
            att = t0['attempt_id']
            title = VARIANT.get(variant, variant)
            S.append(('h3', f'STT {title} (percobaan {att})'))
            S.append(('table', ['Ukuran', 'Nilai'], [
                ['Waktu proses STT (ms)', num(t0.get('stt_processing_ms'))],
                ['Durasi audio layanan (ms)', num(t0.get('audio_duration_ms_provider'))],
                ['Pembicara terdeteksi', num(t0.get('speakers_detected'))]]))
            S.append(('quote', 'Transkrip mentah (tidak ditimpa): ' + (t0.get('plain_text') or '')))
            metrik = last(events, 'koreksi_metrik', attempt_id=att)
            fz = last(events, 'koreksi_fuzzy', attempt_id=att)
            llms = [x for x in all_of(events, 'koreksi_llm', attempt_id=att)]
            if fz and fz.get('status') == 'success':
                ch = fz.get('changes') or []
                S.append(('p', f"Fuzzy ({fz['method_version']}, ambang {fz['threshold']}): {len(ch)} kata diubah, "
                               f"{fz.get('elapsed_ms')} ms."))
                if ch:
                    S.append(('table', ['Dari', 'Ke', 'Kemiripan'], [[c['dari'], c['ke'], num(c['kemiripan'], 3)] for c in ch]))
                S.append(('quote', 'Teks setelah fuzzy: ' + fz['text']))
            for x in llms:
                S.append(('quote', f"LLM #{x['run']} ({x.get('model')}, {x['status']}): " + (x.get('text') or '(gagal/ditolak)')))
            if metrik:
                k = metrik['kondisi']
                rows = []

                def row(name, m):
                    d = m.get('dampak') or {}
                    n = d.get('negasi', {})
                    a = d.get('angka', {})
                    rows.append([name, num(m.get('N')), num(m.get('S')), num(m.get('D')), num(m.get('I')),
                                 pct(m.get('WER_persen')), num(d.get('benar_jadi_salah')), num(d.get('salah_jadi_benar')),
                                 f"{n.get('benar_koreksi', '-')}/{n.get('total', '-')}" if n else '-',
                                 f"{a.get('benar_koreksi', '-')}/{a.get('total', '-')}" if a else '-'])
                row('Mentah (tanpa koreksi)', k['mentah'])
                if 'fuzzy' in k:
                    row('Fuzzy', k['fuzzy'])
                for i, m in enumerate(k.get('llm') or [], 1):
                    row(f'LLM #{i}', m)
                S.append(('table', ['Kondisi koreksi', 'N', 'S', 'D', 'I', 'WER', 'Benar>salah', 'Salah>benar',
                                    'Negasi benar', 'Angka benar'], rows))
                S.append(('p', f"Pemeriksa acuan: {metrik.get('reviewer_id')}. Konsistensi LLM (selisih antar pemanggilan): "
                               f"{pct(metrik.get('llm_konsistensi_wer_antar_pemanggilan_persen'))}. "
                               f"Waktu tambahan (ms): fuzzy {num((metrik.get('waktu_tambahan_ms') or {}).get('fuzzy'))}, "
                               f"LLM {(metrik.get('waktu_tambahan_ms') or {}).get('llm') or NA}."))
                w = k['mentah'].get('WER_persen')
                if w is not None:
                    deltas = []
                    if 'fuzzy' in k and k['fuzzy'].get('WER_persen') is not None:
                        deltas.append(f"fuzzy {k['fuzzy']['WER_persen'] - w:+.2f} poin")
                    for i, m in enumerate(k.get('llm') or [], 1):
                        if m.get('WER_persen') is not None:
                            deltas.append(f"LLM #{i} {m['WER_persen'] - w:+.2f} poin")
                    S.append(('p', 'Selisih WER terhadap mentah (negatif = lebih baik): ' + '; '.join(deltas) + '.'))
                summary.append([code, meta.get('condition'), title, pct(w),
                                pct((k.get('fuzzy') or {}).get('WER_persen')),
                                pct(sum(m['WER_persen'] for m in k['llm'] if m.get('WER_persen') is not None) / len(k['llm']))
                                if k.get('llm') and all(m.get('WER_persen') is not None for m in k['llm']) else NA])
            else:
                S.append(('p', 'Metrik koreksi belum dihitung (referensi manual belum diisi / tombol Hitung metrik belum ditekan).'))
                ref = last(events, 'manual_reference_wer', attempt_id=att)
                summary.append([code, meta.get('condition'), title, pct((ref or {}).get('WER_persen')), NA, NA])

            # dokumentasi
            docs = {}
            for d in all_of(events, 'dokumentasi_koreksi', attempt_id=att):
                docs[d['input_label']] = d
            if docs:
                S.append(('h3', f'Dokumentasi yang dihasilkan ({title})'))
                fk = load_fakta(fakta_dir, meta.get('scenario_number'))
                texts = {}
                for label, d in docs.items():
                    S.append(('h4', f"Dari masukan: {label} - {d['status']} - model {d.get('model')} - {d.get('elapsed_ms')} ms"))
                    five = d.get('draft') or {}
                    pk = d.get('pengkajian') or {}
                    S.append(('table', ['Lima kolom (unit evaluasi PA)', 'Isi'],
                              [[c.replace('_', ' '), str(five.get(c, NA))] for c in FIVE]))
                    rows = [[PK_LABELS[k_], str(pk.get(k_, NA))] for k_ in PK_LABELS]
                    rows += [[n, '________ (diisi perawat; tidak dibuat AI)'] for n in NURSE_ONLY]
                    S.append(('table', ['Format pengkajian keperawatan', 'Isi'], rows))
                    texts[label] = ' '.join(list(map(str, five.values())) + list(map(str, pk.values()))).lower()
                S.append(('h4', 'Kesesuaian format (pemeriksaan otomatis, struktur dan pagar)'))
                rows = []
                for label, d in docs.items():
                    c = d.get('konformitas')
                    if not c:
                        rows.append([label, 'format pengkajian gagal dibuat', '', '', '', ''])
                        continue
                    rows.append([label, f"{c['bagian_ada']}/{c['bagian_total']}" + (' (lengkap)' if c['format_lengkap'] else ' (TIDAK lengkap)'),
                                 f"{c['bagian_terisi_dari_percakapan']}",
                                 ', '.join(c['penanda_diagnosis']) or 'tidak ada',
                                 ', '.join(c['nama_penyakit_tidak_di_sumber']) or 'tidak ada',
                                 ', '.join(c['angka_tidak_di_sumber']) or 'tidak ada'])
                S.append(('table', ['Masukan', 'Bagian format', 'Terisi dari percakapan', 'Penanda diagnosis',
                                    'Nama penyakit di luar sumber', 'Angka di luar sumber'], rows))
                if fk:
                    S.append(('h4', 'Cek fakta berbasis kata kunci (perkiraan kelengkapan, bukan pengganti penilai manusia)'))
                    labs = list(docs)
                    rows = []
                    for f in fk['fakta']:
                        rows.append([f['label']] + ['ada' if any(w.lower() in texts[l] for w in f['any']) else 'TIDAK ADA' for l in labs])
                    tot = len(fk['fakta'])
                    rows.append(['Jumlah fakta ditemukan'] + [
                        f"{sum(any(w.lower() in texts[l] for w in f['any']) for f in fk['fakta'])}/{tot}" for l in labs])
                    S.append(('table', ['Fakta dalam naskah'] + labs, rows))
                    S.append(('p', fk.get('catatan', '')))
            # judge
            judges = []
            for stage in ('judge_koreksi', 'judge_dokumentasi', 'judge_pengkajian'):
                judges += all_of(events, stage, attempt_id=att)
            if judges:
                S.append(('h3', f'LLM-as-judge ({title}) - penilai tambahan'))
                rows = []
                for j in judges:
                    sk = j.get('skor') or {}
                    rows.append([j['target'], j.get('judge_model') or j.get('judge_provider') or '',
                                 ', '.join(f'{k_}={v}' for k_, v in sk.items()) or j['status'],
                                 '; '.join(j.get('temuan') or []) or '-',
                                 'ya' if j.get('same_slot_as_generator') else 'tidak', j.get('source_of_truth', '')])
                S.append(('table', ['Target', 'Model penilai', 'Skor 1-5', 'Temuan', 'Slot sama dgn pembuat', 'Sumber kebenaran'], rows))
                S.append(('p', 'Skor LLM-judge bersifat tambahan dan belum divalidasi terhadap penilai manusia.'))
        sections.append(S)
    if summary:
        B.append(('h2', 'Ringkasan lintas rekaman'))
        B.append(('table', ['Rekaman', 'Kondisi', 'Audio', 'WER mentah', 'WER fuzzy', 'WER LLM (rata-rata)'], summary))
    for S in sections:
        B += S
    missing = [c for c in ('C0', 'C1', 'C2') if c not in conditions]
    B.append(('h2', 'Batasan'))
    B.append(('bullets', [
        'Jumlah rekaman kecil: hasil bersifat deskriptif, bukan generalisasi; uji pasangan (Wilcoxon) baru bermakna setelah 30 rekaman.',
        ('Kondisi yang belum tercakup pada ekspor ini: ' + ', '.join(missing) + '.') if missing else 'Ketiga kondisi (C0, C1, C2) tercakup.',
        'Acuan WER harus transkrip manual dari audio oleh dua orang; naskah dialog bukan acuan.',
        'Naskah antar-rekaman dapat berbeda; perbedaan WER antarkondisi lalu tercampur dengan perbedaan naskah/durasi.',
        'Praproses adalah variabel uji: bandingkan audio asli vs praproses dari tangkapan yang sama. Penghilang noise dapat memperburuk STT.',
        'Dokumentasi tidak berisi diagnosis; identitas, pemeriksaan fisik, penunjang, DO, diagnosa keperawatan dan perencanaan dikosongkan untuk perawat.',
        'Pengecekan kesesuaian format bersifat struktural; kesesuaian isi dinilai manusia (dan LLM-judge sebagai tambahan).',
    ]))
    return B


def to_markdown(blocks):
    out = []
    for b in blocks:
        t = b[0]
        if t in ('h1', 'h2', 'h3', 'h4'):
            out.append('#' * int(t[1]) + ' ' + b[1])
        elif t == 'p':
            out.append(b[1])
        elif t == 'quote':
            out.append('> ' + b[1].replace('\n', '\n> '))
        elif t == 'bullets':
            out.append('\n'.join('- ' + x for x in b[1]))
        elif t == 'table':
            head, rows = b[1], b[2]
            esc = lambda x: str(x).replace('|', '\\|').replace('\n', '<br>')
            out.append('| ' + ' | '.join(map(esc, head)) + ' |\n|' + '---|' * len(head) + '\n' +
                       '\n'.join('| ' + ' | '.join(map(esc, r)) + ' |' for r in rows))
        out.append('')
    return '\n'.join(out)


def to_html(blocks):
    css = ("body{font-family:Segoe UI,Arial,sans-serif;font-size:10.5pt;margin:0;color:#111}"
           "h1{font-size:19pt;margin:0 0 6pt}h2{font-size:15pt;margin:16pt 0 6pt;border-bottom:1px solid #999;page-break-after:avoid}"
           "h3{font-size:12.5pt;margin:12pt 0 4pt;page-break-after:avoid}h4{font-size:11pt;margin:10pt 0 3pt;page-break-after:avoid}"
           "table{border-collapse:collapse;width:100%;margin:4pt 0 8pt;font-size:9pt}"
           "th,td{border:1px solid #888;padding:3pt 5pt;vertical-align:top;white-space:pre-wrap;word-break:break-word}"
           "th{background:#e8e8e8}tr{page-break-inside:avoid}"
           "blockquote{margin:4pt 0 6pt;padding:3pt 8pt;border-left:3px solid #aaa;background:#f6f6f6;font-style:italic}"
           "p{margin:4pt 0}@page{size:A4;margin:14mm}")
    e = htmllib.escape
    out = [f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Hasil Uji PA</title><style>{css}</style></head><body>']
    for b in blocks:
        t = b[0]
        if t in ('h1', 'h2', 'h3', 'h4'):
            out.append(f'<{t}>{e(b[1])}</{t}>')
        elif t == 'p':
            out.append(f'<p>{e(b[1])}</p>')
        elif t == 'quote':
            out.append(f'<blockquote>{e(b[1])}</blockquote>')
        elif t == 'bullets':
            out.append('<ul>' + ''.join(f'<li>{e(x)}</li>' for x in b[1]) + '</ul>')
        elif t == 'table':
            out.append('<table><thead><tr>' + ''.join(f'<th>{e(str(c))}</th>' for c in b[1]) + '</tr></thead><tbody>'
                       + ''.join('<tr>' + ''.join(f'<td>{e(str(c))}</td>' for c in r) + '</tr>' for r in b[2]) + '</tbody></table>')
    out.append('</body></html>')
    return ''.join(out)


def to_pdf(html_path, pdf_path):
    """Cetak HTML ke PDF lewat Edge/Chrome headless. Mengembalikan True bila berhasil."""
    candidates = [shutil.which('msedge'), shutil.which('chrome'),
                  r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
                  r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
                  r'C:\Program Files\Google\Chrome\Application\chrome.exe']
    for exe in candidates:
        if exe and Path(exe).exists():
            subprocess.run([exe, '--headless', '--disable-gpu', '--no-pdf-header-footer',
                            f'--print-to-pdf={Path(pdf_path).resolve()}', Path(html_path).resolve().as_uri()],
                           check=False, capture_output=True, timeout=180)
            if Path(pdf_path).exists():
                return True
    return False


# ---- DOCX minimal (tanpa pustaka) ----
def _run(text, bold=False, italic=False, size=None):
    pr = ('<w:b/>' if bold else '') + ('<w:i/>' if italic else '') + (f'<w:sz w:val="{size}"/>' if size else '')
    parts = str(text).split('\n')
    inner = '<w:br/>'.join(f'<w:t xml:space="preserve">{escape(p)}</w:t>' for p in parts)
    return f'<w:r><w:rPr>{pr}</w:rPr>{inner}</w:r>'


def _para(text, **kw):
    return f'<w:p>{_run(text, **kw)}</w:p>'


def to_docx(blocks, path):
    body = []
    sizes = {'h1': 36, 'h2': 30, 'h3': 26, 'h4': 22}
    for b in blocks:
        t = b[0]
        if t in sizes:
            body.append(_para(b[1], bold=True, size=sizes[t]))
        elif t == 'p':
            body.append(_para(b[1]))
        elif t == 'quote':
            body.append(_para(b[1], italic=True))
        elif t == 'bullets':
            body += [_para('\u2022 ' + x) for x in b[1]]
        elif t == 'table':
            border = ''.join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
                             for s in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'))
            rows = []
            for i, r in enumerate([b[1]] + b[2]):
                cells = ''.join(f'<w:tc><w:p>{_run(c, bold=(i == 0), size=18)}</w:p></w:tc>' for c in r)
                rows.append(f'<w:tr>{cells}</w:tr>')
            body.append(f'<w:tbl><w:tblPr><w:tblW w:w="5000" w:type="pct"/><w:tblBorders>{border}</w:tblBorders></w:tblPr>'
                        + ''.join(rows) + '</w:tbl>')
            body.append('<w:p/>')
    ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    doc = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {ns}><w:body>'
           + ''.join(body) + '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" '
           'w:bottom="1134" w:left="1134" w:header="708" w:footer="708" w:gutter="0"/></w:sectPr></w:body></w:document>')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml',
                   '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/>'
                   '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        z.writestr('_rels/.rels',
                   '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr('word/document.xml', doc)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('exports', nargs='+', help='berkas *-data.json hasil ekspor aplikasi')
    ap.add_argument('-o', '--output', default='hasil-uji', help='awalan berkas keluaran (tanpa ekstensi)')
    ap.add_argument('--pdf', action='store_true', help='juga buat PDF (butuh Edge/Chrome)')
    ap.add_argument('--fakta', default=str(Path(__file__).resolve().parent.parent / 'docs/PAKET-UJI-PA/naskah-v4'))
    a = ap.parse_args(argv)
    blocks = build([load_archive(p) for p in a.exports], a.fakta)
    Path(a.output + '.md').write_text(to_markdown(blocks), encoding='utf-8')
    to_docx(blocks, a.output + '.docx')
    Path(a.output + '.html').write_text(to_html(blocks), encoding='utf-8')
    done = [a.output + '.md', a.output + '.docx', a.output + '.html']
    if a.pdf:
        if to_pdf(a.output + '.html', a.output + '.pdf'):
            done.append(a.output + '.pdf')
        else:
            print('PDF gagal: Edge/Chrome tidak ditemukan.', file=sys.stderr)
    print('Ditulis: ' + ', '.join(done))


if __name__ == '__main__':
    sys.exit(main())
