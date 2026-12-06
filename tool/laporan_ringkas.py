"""Ringkasan hasil uji PA yang rapi dan menjelaskan (versi singkat dari laporan_hasil_uji.py).

    python tool/laporan_ringkas.py EKSPOR1-data.json [EKSPOR2-data.json ...] -o Ringkasan [--pdf]

Isi: alur uji (dan peran LLM), angka WER, MENGAPA fuzzy tidak memperbaiki kata tertentu
(alasan diturunkan dari aturan fuzzy di app/lib/services/bpjs_correction.dart),
dokumentasi berdampingan (mentah | fuzzy | LLM), kesesuaian format, judge, kesimpulan,
batasan. Detail lengkap tetap di laporan_hasil_uji.py.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import laporan_hasil_uji as L  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DART = ROOT / 'app/lib/services/bpjs_correction.dart'
THRESHOLD = 0.82
NUMBER_WORDS = {'nol', 'satu', 'dua', 'tiga', 'empat', 'lima', 'enam', 'tujuh', 'delapan', 'sembilan', 'sepuluh'}


def words(t):
    return re.findall(r'[^\W_]+', (t or '').lower())


def dart_set(name):
    src = DART.read_text(encoding='utf-8')
    m = re.search(name + r' = <String>\{(.*?)\};', src, re.S)
    return set(re.findall(r"'([^']+)'", m.group(1))) if m else set()


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(cur[-1] + 1, prev[j] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


CONFUSABLE = {'gk', 'dt', 'bp', 'fp', 'fv', 'pv', 'sz', 'ae'}


def alike(x, y):
    return x == y or ''.join(sorted((x, y))) in CONFUSABLE


def sim(a, b, phonetic=False):
    """Kemiripan 1 - jarak/panjang; dengan phonetic, ganti huruf bunyi-mirip berbiaya 0,5 (fuzzy_v2)."""
    if a == b:
        return 1.0
    prev = [float(j) for j in range(len(b) + 1)]
    for i, ca in enumerate(a, 1):
        cur = [float(i)]
        for j, cb in enumerate(b, 1):
            sub = 0.0 if ca == cb else (0.5 if phonetic and alike(ca, cb) else 1.0)
            cur.append(min(cur[-1] + 1, prev[j] + 1, prev[j - 1] + sub))
        prev = cur
    return 1 - prev[-1] / max(len(a), len(b), 1)


def align(ref, hyp):
    m, n = len(ref), len(hyp)
    d = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        d[i][0] = i
    for j in range(n + 1):
        d[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            d[i][j] = min(d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]), d[i - 1][j] + 1, d[i][j - 1] + 1)
    i, j, ops = m, n, []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and d[i][j] == d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            ops.append(('ok' if ref[i - 1] == hyp[j - 1] else 'sub', i - 1, ref[i - 1], hyp[j - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and d[i][j] == d[i - 1][j] + 1:
            ops.append(('del', i - 1, ref[i - 1], None))
            i -= 1
        else:
            ops.append(('ins', None, None, hyp[j - 1]))
            j -= 1
    return ops[::-1]


def why_fuzzy_skips(ref_w, stt_w, lexicon, protected, v2=False):
    """Alasan aturan fuzzy tidak mengganti stt_w menjadi ref_w (v2: kemiripan fonetik dan akhiran)."""
    if v2:
        for sfx in ('nya', 'kah', 'lah', 'pun'):
            if stt_w.endswith(sfx) and ref_w.endswith(sfx) and len(ref_w) - 3 >= 4:
                ref_w, stt_w = ref_w[:-3], stt_w[:-3]
                break
    if stt_w.isdigit() and ref_w in NUMBER_WORDS:
        return 'Angka ditulis "%s" oleh STT, "%s" di acuan; fuzzy tidak mengurus angka dan WER leksikal tidak menyamakannya.' % (stt_w, ref_w)
    if len(stt_w) < 4:
        return 'Kata terlalu pendek (<4 huruf); fuzzy melewatinya.'
    if stt_w in lexicon:
        return 'Kata sudah ada di daftar istilah, jadi dianggap benar.'
    if stt_w in protected:
        return 'Kata dilindungi (kata umum/penyangkalan).'
    if ref_w not in lexicon:
        return 'Kata benar ("%s") tidak ada di daftar istilah fuzzy (daftar hanya istilah kesehatan umum; kata berimbuhan seperti -nya juga tidak ada).' % ref_w
    s = sim(stt_w, ref_w, phonetic=v2)
    if not (ref_w[0] == stt_w[0] or (v2 and alike(ref_w[0], stt_w[0]))):
        return 'Huruf awal berbeda (%s vs %s); fuzzy hanya mengganti bila huruf awal sama%s.' % (
            stt_w[0], ref_w[0], ' atau bunyinya mirip (g/k, d/t, b/p, f/p)' if v2 else '')
    if s < THRESHOLD:
        return 'Kemiripan %.2f di bawah ambang %.2f.' % (s, THRESHOLD)
    return 'Memenuhi syarat; seharusnya diganti (periksa log perubahan).'


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def f2(v, signed=False):
    return L.NA if v is None else (f'{v:+.2f}' if signed else f'{v:.2f}')


def build_ringkas(archives, fakta_dir=None, v1_archives=None):
    lexicon = dart_set('defaultLexicon') | dart_set('v2Additions')
    protected = dart_set('defaultProtected')
    B = [('h1', 'Ringkasan Hasil Uji: Koreksi Kata dan Dokumentasi Perawat-Pasien'),
         ('p', 'Rekaman 17 (kondisi C1, noise lingkungan) dan 18 (C2, jauh dan pelan), remaja, topik batuk. '
               'Dibuat otomatis dari arsip uji; angka disalin dari arsip.')]
    models = {'gen': set(), 'judge': set()}
    per_rec = []
    for aid, events in archives:
        meta = L.last(events, 'session') or {}
        ref = (L.last(events, 'reference_provisional') or {}).get('text', '')
        for e in L.all_of(events, 'koreksi_llm') + L.all_of(events, 'dokumentasi_koreksi'):
            if e.get('model'):
                models['gen'].add(e['model'])
        for st in ('judge_koreksi', 'judge_dokumentasi', 'judge_pengkajian'):
            for e in L.all_of(events, st):
                if e.get('judge_model'):
                    models['judge'].add(e['judge_model'])
        per_rec.append((aid, events, meta, ref))

    B.append(('p', 'PERHATIAN: acuan WER SEMENTARA (diambil dari naskah dialog, bukan transkrip manual dua orang); '
                   'hanya 2 rekaman dengan naskah berbeda. Semua angka bersifat indikatif, belum sah sebagai hasil utama PA.'))

    # 1. Alur
    B.append(('h2', '1. Apa yang diuji, dan peran LLM'))
    B.append(('bullets', [
        'Satu rekaman diproses sekali oleh STT (AssemblyAI) menjadi TRANSKRIP MENTAH. Dari transkrip yang sama dibuat tiga masukan: '
        '(A) mentah, tanpa koreksi; (B) fuzzy, yaitu mencocokkan kata dengan daftar istilah kesehatan berdasarkan kemiripan huruf '
        '(aturan tetap, TANPA LLM); (C) koreksi LLM, model bahasa memperbaiki kata yang salah dengar (dijalankan 3 kali).',
        'Setiap masukan (A, B, C) kemudian disusun menjadi DOKUMENTASI oleh LLM penyusun yang SAMA: lima kolom yang diuji PA plus format '
        'asuhan keperawatan. Jadi "dokumentasi dari fuzzy" bukan fuzzy yang dibantu LLM: fuzzy hanya mengubah teks masukan, '
        'sedangkan LLM hanya menyusun dokumen dari teks itu. Tujuannya melihat apakah teks yang lebih bersih menghasilkan dokumentasi yang lebih baik.',
        'Dua ukuran terpisah: WER (seberapa tepat teks, terhadap acuan) dan mutu dokumentasi (kelengkapan format, fakta, keamanan: tanpa diagnosis).',
        'Model: pembuat koreksi dan dokumentasi = ' + (', '.join(sorted(models['gen'])) or L.NA) +
        '; penilai LLM-judge = ' + (', '.join(sorted(models['judge'])) or L.NA) + '.']))

    # 2. Angka
    summary = []
    deltas = {'fuzzy': [], 'llm': []}
    c2w_total = 0
    c2w_fuzzy = 0
    for aid, events, meta, ref in per_rec:
        for t0 in L.all_of(events, 't0_stt'):
            m = L.last(events, 'koreksi_metrik', attempt_id=t0['attempt_id'])
            if not m:
                continue
            k = m['kondisi']
            w = k['mentah'].get('WER_persen')
            wf = (k.get('fuzzy') or {}).get('WER_persen')
            ll = [x.get('WER_persen') for x in k.get('llm') or []]
            wl = mean(ll)
            if t0.get('audio_variant') == 'raw':
                if wf is not None and w is not None:
                    deltas['fuzzy'].append(wf - w)
                if wl is not None and w is not None:
                    deltas['llm'].append(wl - w)
            for x in [k.get('fuzzy') or {}] + (k.get('llm') or []):
                c2w_total += (x.get('dampak') or {}).get('benar_jadi_salah') or 0
            c2w_fuzzy += ((k.get('fuzzy') or {}).get('dampak') or {}).get('benar_jadi_salah') or 0
            summary.append([f"{meta.get('scenario_number')} ({meta.get('condition')})",
                            L.VARIANT.get(t0.get('audio_variant'), '?'), L.pct(w), L.pct(wf), L.pct(wl),
                            f2(None if wf is None or w is None else wf - w, True),
                            f2(None if wl is None or w is None else wl - w, True)])
    B.append(('h2', '2. Angka utama: kesalahan kata (WER)'))
    B.append(('table', ['Rekaman', 'Audio', 'WER mentah', 'WER fuzzy', 'WER LLM (rata-rata 3x)', 'Selisih fuzzy', 'Selisih LLM'], summary))
    B.append(('p', 'Makin kecil WER makin baik; selisih negatif berarti lebih baik daripada mentah. Konsistensi tiga pemanggilan LLM: ' +
              '; '.join(f"rek. {meta.get('scenario_number')} {L.pct(mm.get('llm_konsistensi_wer_antar_pemanggilan_persen'))}"
                        for _, events, meta, _ in per_rec for mm in [L.last(events, 'koreksi_metrik') or {}]) + ' (0% = ketiganya identik).'))

    # 3. Kerja fuzzy
    fz_versions = {(L.last(ev, 'koreksi_fuzzy') or {}).get('method_version') for _, ev, _, _ in per_rec}
    is_v2 = 'fuzzy_v2' in fz_versions
    B.append(('h2', '3. Kerja fuzzy: apa yang diperbaiki, apa yang tidak, dan alasannya'))
    if is_v2:
        B.append(('p', 'Versi fuzzy: fuzzy_v2, disetel pada rekaman 17 dan 18 yang kini berstatus REKAMAN LATIHAN untuk fuzzy (hasil di bawah tidak independen). '
                       'Perbaikan v2 bersifat umum, bukan daftar kata per kasus: (1) kemiripan fonetik, pasangan huruf yang sering tertukar STT '
                       '(g/k, d/t, b/p, f/p, e/a) berbiaya setengah; (2) batang kata dicocokkan bila berakhiran -nya/-kah/-lah/-pun; '
                       '(3) tambahan kosakata percakapan anamnesis umum (keluhan, gejala, perih, vape, dst.); (4) sepuluh kata umum yang mirip '
                       'istilah medis dilindungi setelah pemindaian teks yang benar. Syarat lain tetap: kemiripan >= %.2f, panjang berdekatan, '
                       'kata bukan yang dilindungi.' % THRESHOLD))
    else:
        B.append(('p', 'Fuzzy hanya mengganti kata bila SEMUA syarat terpenuhi: kata benar ada di daftar istilah, kemiripan huruf >= %.2f, '
                       'huruf awal sama, panjang berdekatan, dan kata bukan kata yang dilindungi. Kesalahan STT pada data ini umumnya salah '
                       'dengar fonetik atau kata biasa/berimbuhan di luar daftar, sehingga lolos dari aturan itu. Tabel menunjukkan tiap kesalahan '
                       'pada audio asli dan alasannya.' % THRESHOLD))
    if v1_archives:
        v1_by = {aid: ev for aid, ev, _, _ in [(a, e, None, None) for a, e in v1_archives]}
        rows = []
        for aid, events, meta, ref in per_rec:
            old = v1_by.get(aid)
            for t0 in L.all_of(events, 't0_stt'):
                m2 = L.last(events, 'koreksi_metrik', attempt_id=t0['attempt_id'])
                m1 = L.last(old, 'koreksi_metrik', attempt_id=t0['attempt_id']) if old else None
                f1 = L.last(old, 'koreksi_fuzzy', attempt_id=t0['attempt_id']) if old else None
                f2_ = L.last(events, 'koreksi_fuzzy', attempt_id=t0['attempt_id'])
                if not (m1 and m2):
                    continue
                rows.append([f"{meta.get('scenario_number')} ({meta.get('condition')})", L.VARIANT.get(t0.get('audio_variant'), '?'),
                             L.pct(m2['kondisi']['mentah'].get('WER_persen')),
                             f"{L.pct(m1['kondisi']['fuzzy'].get('WER_persen'))} ({len((f1 or {}).get('changes') or [])} ubah)",
                             f"{L.pct(m2['kondisi']['fuzzy'].get('WER_persen'))} ({len((f2_ or {}).get('changes') or [])} ubah)",
                             str(((m2['kondisi']['fuzzy'].get('dampak') or {}).get('benar_jadi_salah'))),
                             L.pct(mean([x.get('WER_persen') for x in m2['kondisi'].get('llm') or []]))])
        if rows:
            B.append(('table', ['Rekaman', 'Audio', 'WER mentah', 'Fuzzy v1', 'Fuzzy v2', 'Benar jadi salah (v2)', 'LLM (rata-rata)'], rows))
    for aid, events, meta, ref in per_rec:
        t0 = next((t for t in L.all_of(events, 't0_stt') if t.get('audio_variant') == 'raw'), None)
        if not t0:
            continue
        att = t0['attempt_id']
        fz = L.last(events, 'koreksi_fuzzy', attempt_id=att) or {}
        llm1 = next((x for x in L.all_of(events, 'koreksi_llm', attempt_id=att) if x.get('status') == 'success'), {})
        r_w = words(ref)
        a_raw = align(r_w, words(t0['plain_text']))
        a_fz = {i: h for o, i, r, h in align(r_w, words(fz.get('text', ''))) if i is not None and o in ('ok', 'sub')}
        a_ll = {i: h for o, i, r, h in align(r_w, words(llm1.get('text', ''))) if i is not None and o in ('ok', 'sub')}
        rows = []
        for o, i, r, h in a_raw:
            if o != 'sub':
                continue
            fx, lx = a_fz.get(i), a_ll.get(i)
            rows.append([r, h, 'diperbaiki' if fx == r else f'tetap "{fx}"' if fx else 'hilang',
                         'diperbaiki' if lx == r else f'tetap "{lx}"' if lx else 'hilang',
                         ('Fuzzy mengganti sesuai aturan.' if fx == r else why_fuzzy_skips(r, h, lexicon, protected, v2=is_v2))])
        ins = [h for o, i, r, h in a_raw if o == 'ins']
        B.append(('h3', f"Rekaman {meta.get('scenario_number')} ({meta.get('condition')}): fuzzy mengubah {len(fz.get('changes') or [])} kata"))
        if rows:
            B.append(('table', ['Kata acuan', 'STT menulis', 'Fuzzy', 'LLM #1', 'Alasan fuzzy'], rows))
        if ins:
            B.append(('p', 'Kata tambahan dari STT yang tidak ada di naskah (bukan kesalahan ejaan, jadi tidak ditangani keduanya): ' + ' '.join(ins) + '.'))
    if is_v2:
        B.append(('p', 'Pagar salah-ganti fuzzy_v2 (tes offline): teks percakapan yang BENAR (naskah 17 dan 18) tidak diubah sama sekali (0 kata); '
                       'pada 8.566 kata dokumen pengkajian yang tidak dipakai menyetel, v2 mengubah 3 kata (table jadi tablet, dua kali, dan stress jadi stres: '
                       'kata Inggris), sama banyak dengan v1. Pemindaian 65 ribu kata dokumen proyek menemukan sepuluh kata umum yang kini dilindungi '
                       '(mis. data, mentah, kepada), sehingga angka 0 pada korpus itu tidak independen. Tingkat salah-ganti pada percakapan nyata belum diukur. '
                       'Yang tetap di luar jangkauan fuzzy: osman jadi asma (huruf awal dan bunyi berbeda), hp jadi vape (terlalu pendek), '
                       'beruannya jadi keluhannya, dan angka 3 vs tiga; semuanya butuh konteks kalimat (LLM) atau normalisasi angka.'))
    else:
        B.append(('p', 'Catatan: daftar istilah dan ambang fuzzy sengaja TIDAK disetel pada rekaman uji ini; sesuai rancangan, pengaturan ditentukan '
                       'pada rekaman latihan lalu dibekukan agar fuzzy tidak diuntungkan. LLM memperbaiki lebih banyak karena membaca konteks kalimat, '
                       'bukan hanya kemiripan huruf, dengan risiko mengubah isi yang diperiksa lewat kolom "benar jadi salah" dan pemeriksaan angka/negasi.'))

    # 4. Dokumentasi berdampingan (audio asli)
    B.append(('h2', '4. Dokumentasi yang dihasilkan (audio asli)'))
    B.append(('p', 'Kolom "Fuzzy" dan "LLM" diberi "sama" bila isinya identik dengan mentah; selain itu ditampilkan teksnya. '
                   'Bagian identitas, pemeriksaan fisik, penunjang, data objektif, diagnosa keperawatan dan perencanaan tidak dibuat AI '
                   '(dikosongkan untuk perawat).'))
    conf_rows, fact_notes, judge_rows = [], [], []
    for aid, events, meta, ref in per_rec:
        t0 = next((t for t in L.all_of(events, 't0_stt') if t.get('audio_variant') == 'raw'), None)
        if not t0:
            continue
        att = t0['attempt_id']
        docs = {d['input_label']: d for d in L.all_of(events, 'dokumentasi_koreksi', attempt_id=att)}
        if 'mentah' not in docs:
            continue

        def field(label, key, five):
            d = docs.get(label) or {}
            src = (d.get('draft') if five else d.get('pengkajian')) or {}
            return str(src.get(key, L.NA)).strip()

        rows = []
        for five, keys, names in ((True, L.FIVE, {k: k.replace('_', ' ') for k in L.FIVE}),
                                  (False, list(L.PK_LABELS), L.PK_LABELS)):
            for k in keys:
                base = field('mentah', k, five)
                cells = [names[k], base]
                for lab in ('fuzzy', 'llm_1'):
                    v = field(lab, k, five) if lab in docs else L.NA
                    cells.append('sama' if v == base else v)
                rows.append(cells)
        B.append(('h3', f"Rekaman {meta.get('scenario_number')} ({meta.get('condition')})"))
        B.append(('table', ['Bagian', 'Dari mentah', 'Dari fuzzy', 'Dari LLM #1'], rows))
        fzr = L.last(events, 'koreksi_fuzzy', attempt_id=att) or {}
        if 'fuzzy' in docs and not fzr.get('changes') and any(r[2] != 'sama' for r in rows):
            nbeda = sum(1 for r in rows if r[2] != 'sama')
            B.append(('p', f"CATATAN: pada rekaman ini fuzzy mengubah 0 kata, jadi teks masukan \"fuzzy\" IDENTIK dengan mentah, namun "
                           f"{nbeda} dari {len(rows)} bagian dokumentasinya berbeda. Perbedaan itu berasal dari variasi LLM penyusun "
                           "(keluaran model tidak persis sama tiap dipanggil), bukan dari fuzzy. Karena itu perbedaan dokumentasi antar masukan "
                           "harus dibaca sebagai kisaran variasi LLM; pengulangan penyusunan diperlukan sebelum menyimpulkan efek koreksi."))
        for lab, d in docs.items():
            c = d.get('konformitas')
            conf_rows.append([f"{meta.get('scenario_number')}", lab,
                              f"{c['bagian_ada']}/{c['bagian_total']}" if c else 'gagal',
                              str(c['bagian_terisi_dari_percakapan']) if c else '-',
                              'tidak ada' if c and not (c['penanda_diagnosis'] or c['nama_penyakit_tidak_di_sumber'] or c['angka_tidak_di_sumber']) else ('ADA' if c else '-')])
        fk = L.load_fakta(fakta_dir, meta.get('scenario_number'))
        if fk:
            txt = {lab: ' '.join(list(map(str, (d.get('draft') or {}).values())) + list(map(str, (d.get('pengkajian') or {}).values()))).lower()
                   for lab, d in docs.items()}
            found = {lab: [any(w.lower() in t for w in f['any']) for f in fk['fakta']] for lab, t in txt.items()}
            tot = len(fk['fakta'])
            fact_notes.append(f"Rekaman {meta.get('scenario_number')}: fakta naskah ditemukan " +
                              ', '.join(f"{lab} {sum(v)}/{tot}" for lab, v in found.items()) + '.')
            if 'mentah' in found:
                for lab, v in found.items():
                    lost = [f['label'] for f, a, b in zip(fk['fakta'], found['mentah'], v) if a and not b]
                    if lost:
                        fact_notes.append(f"  Hilang pada dokumentasi dari {lab} (ada pada mentah): " + '; '.join(lost) + '.')
        for stg in ('judge_dokumentasi', 'judge_pengkajian', 'judge_koreksi'):
            for j in L.all_of(events, stg, attempt_id=att):
                if j.get('skor'):
                    judge_rows.append((meta.get('scenario_number'), stg.replace('judge_', ''), j['target'], mean(list(j['skor'].values())),
                                       bool(j.get('same_slot_as_generator'))))

    # 5. Format
    B.append(('h2', '5. Kesesuaian format dan keamanan'))
    B.append(('table', ['Rekaman', 'Masukan', 'Bagian format', 'Terisi dari percakapan', 'Diagnosis / penyakit / angka karangan'], conf_rows))
    B.append(('p', 'Pemeriksaan ini otomatis dan hanya struktural (13 bagian ada, tidak ada kata diagnosis, nama penyakit atau angka yang tidak ada di sumber). '
                   'Bagian "Tidak disebutkan dalam percakapan" bukan kesalahan: topik itu memang tidak dibahas.'))
    if fact_notes:
        B.append(('bullets', ['Cek fakta berbasis kata kunci (perkiraan kelengkapan): ' + n.strip() if not n.startswith('  ') else n.strip() for n in fact_notes]))

    # 6. Judge
    B.append(('h2', '6. Penilaian LLM-judge (tambahan, skala 1-5)'))
    if judge_rows:
        groups = {}
        for rec, kind, target, avg, same in judge_rows:
            key = (rec, {'koreksi': 'Hasil koreksi', 'dokumentasi': 'Lima kolom', 'pengkajian': 'Format pengkajian'}[kind],
                   re.sub(r'^(dok_|pengkajian_)', '', target).replace('llm_2', 'llm').replace('llm_3', 'llm').replace('llm_1', 'llm'))
            groups.setdefault(key, []).append((avg, same))
        rows = [[k[0], k[1], k[2], f2(mean([a for a, _ in v])),
                 '- (bukan keluaran LLM)' if (k[1] == 'Hasil koreksi' and k[2] == 'fuzzy') else ('ya' if any(s for _, s in v) else 'tidak')]
                for k, v in sorted(groups.items(), key=str)]
        B.append(('table', ['Rekaman', 'Yang dinilai', 'Masukan', 'Rata-rata skor', 'Penilai = model pembuat'], rows))
        B.append(('p', 'Skor dibandingkan dengan acuan sementara dari naskah, sehingga kesalahan STT yang tidak dikoreksi ikut menurunkan skor. '
                       'Bila penilai sama dengan model pembuat, ada risiko bias menilai karya sendiri. Skor ini tambahan dan belum divalidasi penilai manusia.'))
    else:
        B.append(('p', 'Belum ada penilaian judge yang berhasil.'))

    # 7. Kesimpulan
    B.append(('h2', '7. Kesimpulan sementara'))
    pos = []
    if deltas['llm']:
        pos.append(f"Koreksi LLM menurunkan WER pada {sum(1 for d in deltas['llm'] if d < 0)} dari {len(deltas['llm'])} uji audio asli "
                   f"(rata-rata {mean(deltas['llm']):+.2f} poin); total kata benar yang menjadi salah: {c2w_total}.")
    if deltas['fuzzy']:
        if is_v2:
            d1 = []
            for aid, ev1 in (v1_archives or []):
                for t0 in L.all_of(ev1, 't0_stt'):
                    m = L.last(ev1, 'koreksi_metrik', attempt_id=t0['attempt_id'])
                    if m and t0.get('audio_variant') == 'raw' and m['kondisi']['mentah'].get('WER_persen') is not None                             and (m['kondisi'].get('fuzzy') or {}).get('WER_persen') is not None:
                        d1.append(m['kondisi']['fuzzy']['WER_persen'] - m['kondisi']['mentah']['WER_persen'])
            pos.append(f"Fuzzy_v2 mengubah WER audio asli rata-rata {mean(deltas['fuzzy']):+.2f} poin"
                       + (f" (fuzzy_v1: {mean(d1):+.2f} poin)" if d1 else '') +
                       f", dengan {c2w_fuzzy} kata benar menjadi salah pada data ini. Sisa kesalahan yang tidak terjangkau fuzzy "
                       "(salah dengar jauh, kata pendek, angka) hanya diperbaiki oleh LLM.")
        else:
            pos.append(f"Fuzzy mengubah WER rata-rata {mean(deltas['fuzzy']):+.2f} poin: nyaris netral karena aturannya konservatif; "
                       "ini aman tetapi hanya menangkap salah ketik yang sangat mirip dan ada di daftar istilah.")
    pre_dirs = []
    for aid, events, meta, ref in per_rec:
        pre = {}
        for t0 in L.all_of(events, 't0_stt'):
            m = L.last(events, 'koreksi_metrik', attempt_id=t0['attempt_id'])
            if m:
                pre[t0.get('audio_variant')] = m['kondisi']['mentah'].get('WER_persen')
        if 'raw' in pre and 'praproses' in pre and None not in (pre['raw'], pre['praproses']):
            d = pre['praproses'] - pre['raw']
            pre_dirs.append(d)
            pos.append(f"Praproses audio, rekaman {meta.get('scenario_number')}: WER mentah {pre['raw']:.2f}% menjadi "
                       f"{pre['praproses']:.2f}% ({'lebih baik' if d < 0 else 'lebih buruk' if d > 0 else 'sama'}).")
    if len(pre_dirs) > 1:
        pos.append('Arah efek praproses ' + ('searah' if all(d < 0 for d in pre_dirs) or all(d > 0 for d in pre_dirs)
                                              else 'TIDAK seragam antar rekaman') + '; dengan satu rekaman per kondisi belum cukup untuk menyimpulkan manfaatnya.')
    if any(r[0] for r in conf_rows) and any('IDENTIK' in b[1] for b in B if b[0] == 'p'):
        pos.append('Perbedaan dokumentasi antara mentah dan fuzzy pada rekaman yang fuzzy-nya tidak mengubah kata adalah variasi LLM penyusun, bukan efek fuzzy.')
    ok = sum(1 for r in conf_rows if r[2] == '13/13')
    if is_v2:
        pos.append('Fuzzy_v2 disetel pada kedua rekaman ini, jadi perbaikannya belum bukti kemampuan umum; ia perlu diuji pada rekaman baru yang tidak dipakai menyetel.')
    pos.append(f"Format: {ok} dari {len(conf_rows)} dokumentasi memenuhi 13 bagian; "
               f"{sum(1 for r in conf_rows if r[4] == 'tidak ada')} dari {len(conf_rows)} bebas dari diagnosis/penyakit/angka karangan.")
    B.append(('bullets', pos))

    B.append(('h2', '8. Batasan'))
    B.append(('bullets', [
        'Acuan WER sementara dari naskah; pembicara bisa menyimpang dari naskah. Perlu transkrip manual dua orang.',
        'Hanya 2 rekaman (C1 dan C2), naskah berbeda, tanpa C0 (tenang); jumlah terlalu kecil untuk uji statistik.',
        'Jika fuzzy_v2 dipakai: rekaman 17 dan 18 adalah set latihan fuzzy, bukan data uji independen untuk fuzzy.',
        'Kondisi rekaman menurut pengguna dan belum diukur; SNR praproses adalah estimasi.',
        'WER leksikal tidak menyamakan "3" dan "tiga", sehingga angka tampak salah padahal sama.',
        'Cek fakta kata kunci dan LLM-judge hanya perkiraan; penilaian fakta tetap oleh manusia.',
        'Detail lengkap tiap tahap ada pada lampiran (laporan lengkap).']))
    return B


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('exports', nargs='+')
    ap.add_argument('-o', '--output', default='Ringkasan-Hasil-Uji')
    ap.add_argument('--pdf', action='store_true')
    ap.add_argument('--v1', nargs='*', help='ekspor lama (fuzzy v1) untuk tabel perbandingan v1 vs v2')
    ap.add_argument('--fakta', default=str(ROOT / 'docs/PAKET-UJI-PA/naskah-v4'))
    a = ap.parse_args(argv)
    blocks = build_ringkas([L.load_archive(p) for p in a.exports], a.fakta, [L.load_archive(p) for p in a.v1] if a.v1 else None)
    Path(a.output + '.md').write_text(L.to_markdown(blocks), encoding='utf-8')
    L.to_docx(blocks, a.output + '.docx')
    Path(a.output + '.html').write_text(L.to_html(blocks), encoding='utf-8')
    done = [a.output + '.md', a.output + '.docx', a.output + '.html']
    if a.pdf:
        if L.to_pdf(a.output + '.html', a.output + '.pdf'):
            done.append(a.output + '.pdf')
        else:
            print('PDF gagal: Edge/Chrome tidak ditemukan.', file=sys.stderr)
    print('Ditulis: ' + ', '.join(done))


if __name__ == '__main__':
    sys.exit(main())
