"""Audit offline arsip fuzzy v3 dan laporan ringkas; tidak memanggil API."""
import hashlib
import json
import re
from pathlib import Path
import laporan_hasil_uji as L

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'Dokumentasi/Perbandingan-Fuzzy-LLM-2-Rekaman'


def wer(ref, hyp):
    a, b = [re.findall(r'\w+', s.lower()) for s in (ref, hyp)]
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j-1] + (x != y)))
        prev = cur
    return len(a), prev[-1], 100 * prev[-1] / len(a)


def main():
    files = sorted((ROOT / 'data-penelitian/uji-langsung-20261105-fuzzy-v3/ekspor').rglob('*-data.json'))
    assert len(files) == 2
    checks, rows, timing, records, sources = [], [], [], [], []
    appendix = [('h1', 'Lampiran audit: transkrip dan hasil koreksi')]
    for f in files:
        _, ev = L.load_archive(f)
        sess = L.last(ev, 'session')
        code = sess['recording_code']
        ref = L.last(ev, 'reference_provisional')['text']
        sources.append({'path': str(f.relative_to(ROOT)), 'sha256': hashlib.sha256(f.read_bytes()).hexdigest()})
        records.append((code, ev))
        for variant in ('raw', 'praproses'):
            stt = L.last(ev, 't0_stt', audio_variant=variant)
            fuzzy = L.last(ev, 'koreksi_fuzzy', audio_variant=variant)
            llms = sorted(L.all_of(ev, 'koreksi_llm', audio_variant=variant), key=lambda x: x['run'])
            met = L.last(ev, 'koreksi_metrik', audio_variant=variant)
            assert fuzzy['method_version'] == 'fuzzy_v3' and len(llms) == 3
            candidates = [('mentah', stt['plain_text'], met['kondisi']['mentah']),
                          ('fuzzy', fuzzy['text'], met['kondisi']['fuzzy'])]
            candidates += [(f'LLM {i+1}', x['text'], met['kondisi']['llm'][i]) for i, x in enumerate(llms)]
            for label, text, saved in candidates:
                n, errors, value = wer(ref, text)
                assert n == saved['N'] and errors == saved['S'] + saved['D'] + saved['I']
                assert abs(value - saved['WER_persen']) < 1e-9
                checks.append({'record': code, 'variant': variant, 'method': label, 'N': n, 'errors': errors, 'wer': value, 'passed': True})
            for x in [fuzzy] + llms:
                assert x['attempt_id'] == stt['attempt_id']
                assert x['input_sha256'] == hashlib.sha256(stt['plain_text'].encode()).hexdigest()
            k = met['kondisi']
            fmt = lambda v: f'{v:.2f}%'.replace('.', ',')
            rows.append([str(sess['scenario_number']), L.VARIANT[variant], fmt(k['mentah']['WER_persen']), fmt(k['fuzzy']['WER_persen']), ' / '.join(fmt(x['WER_persen']) for x in k['llm'])])
            if variant == 'raw':
                timing.append([str(sess['scenario_number']), str(fuzzy['elapsed_ms']), ' / '.join(str(x['elapsed_ms']) for x in llms)])
            appendix += [('h2', code + ' — ' + L.VARIANT[variant]), ('h3', 'Acuan sementara (naskah)'), ('p', ref)]
            appendix += [(t, v) for label, text, _ in candidates for t, v in [('h3', label), ('p', text)]]

    blocks = [
        ('h1', 'Perbandingan Fuzzy dan LLM pada Dua Rekaman'),
        ('p', 'Rekaman 17 dan 18 • Arsip percobaan 5 November 2026 • Pemeriksaan ulang 8 November 2026'),
        ('h2', '1. Tujuan dan cara membandingkan'),
        ('p', 'Membandingkan koreksi teks STT dengan fuzzy v3 yang telah disetel dan koreksi dengan LLM, serta hasil dokumentasi pengkajian keperawatannya. “Sudah dipelajari” berarti kamus dan aturan fuzzy disesuaikan oleh pengembang; bukan model yang belajar otomatis.'),
        ('p', 'Alur A: audio → STT → fuzzy v3 → LLM penyusun dokumentasi. Alur B: audio → STT → koreksi LLM → LLM penyusun dokumentasi. Kedua jalur memakai teks STT yang sama per varian audio. LLM koreksi diulang 3 kali; dokumentasi jalur B memakai hasil koreksi pertama. Model pada arsip: gemini-3.1-flash-lite.'),
        ('quote', 'Hasil ini bersifat awal: dua rekaman juga digunakan untuk menyetel fuzzy v3. Acuan WER masih naskah sementara, belum transkrip manual terverifikasi dari audio. Angka berikut bukan hasil uji independen atau bukti keunggulan umum.'),
        ('h2', '2. Hasil koreksi teks'),
        ('p', 'WER adalah persentase kesalahan kata: (substitusi + penghapusan + penambahan) / jumlah kata acuan × 100%. Semakin kecil semakin baik. Huruf diseragamkan dan tanda baca diabaikan; angka “3” dan kata “tiga” tetap berbeda.'),
        ('table', ['Rekaman', 'Masukan', 'STT saja', 'Fuzzy v3', 'LLM ulangan 1 / 2 / 3'], rows),
        ('p', 'Pada audio asli, fuzzy v3 setara dengan LLM ulangan pertama: WER 4,62% (rekaman 17) dan 3,64% (rekaman 18). Pada audio praproses, lihat hasil per rekaman; praproses tidak selalu memperbaiki hasil. Empat baris di atas berasal dari dua rekaman, bukan empat sampel independen.'),
        ('table', ['Audio asli', 'Waktu fuzzy (ms)', 'Waktu koreksi LLM 1 / 2 / 3 (ms)'], timing),
        ('p', 'Waktu hanya tahap koreksi, belum termasuk STT dan penyusunan dokumentasi. Nilai berasal dari percobaan tersimpan, bukan tolok ukur kecepatan perangkat secara umum. Nilai 0 ms berarti di bawah resolusi pencatatan.'),
    ]
    for code, ev in records:
        docs = [L.last(ev, 'dokumentasi_koreksi', audio_variant='raw', input_label=x) for x in ('fuzzy', 'llm_1')]
        blocks += [('h2', '3.' + ('1' if '-17-' in code else '2') + ' Pengkajian keperawatan — ' + code),
                   ('p', 'Perbandingan berikut memakai audio asli. Isi dikutip dari keluaran tersimpan, bukan ditulis ulang sebagai hasil percobaan baru. Bagian yang tidak tersedia ditandai secara eksplisit.')]
        result = []
        for key, label in L.PK_LABELS.items():
            result.append([label] + [(d or {}).get('pengkajian', {}).get(key) or 'Tidak tersedia pada hasil tersimpan.' for d in docs])
        blocks.append(('table', ['Bagian pengkajian', 'Fuzzy → dokumentasi LLM', 'Koreksi LLM → dokumentasi LLM'], result))
        for label, d in zip(('Jalur fuzzy', 'Jalur LLM'), docs):
            c = (d or {}).get('konformitas') or {}
            blocks.append(('p', f'{label}: status {(d or {}).get("status", "tidak tersedia")}; bagian format {c.get("bagian_ada", "belum dapat dinilai")}/{c.get("bagian_total", 13)}.'))
        if '-17-' in code:
            blocks.append(('p', 'Temuan isi: kedua jalur mempertahankan durasi 6 hari, batuk kering, penyangkalan sesak/nyeri dada, dan penggunaan sirup. Pada data subjektif, jalur LLM mencantumkan “Hari ini kayaknya sudah tidak demam”, sedangkan jalur fuzzy tidak. Kedua bagian riwayat penyakit sekarang masih menyebut demam tanpa memperjelas keadaan hari ini. Artinya, format lengkap belum menjamin rincian waktu gejala tersampaikan lengkap.'))
        else:
            blocks.append(('p', 'Temuan isi: kedua jalur mempertahankan durasi 3 hari, dahak kuning, tidak demam, koreksi aktivitas dari lari menjadi naik tangga, serta berhenti vape selama 3 hari. Perbedaan utama berupa pilihan kalimat dan penempatan informasi; tidak tampak pertentangan pada fakta-fakta tersebut. Ini pemeriksaan deskriptif keluaran, belum penilaian klinis oleh perawat.'))
    blocks += [
        ('h2', '4. Makna hasil dan batas kesimpulan'),
        ('p', 'Fuzzy yang telah disetel mampu menyamai WER LLM pada dua audio asli ini. Namun kesamaan WER tidak menjamin dokumentasi identik atau seluruh fakta benar. Perbedaan dokumentasi juga dipengaruhi proses generasi LLM, yang belum diulang secara seimbang pada kedua jalur.'),
        ('p', 'Kelengkapan 13 bagian hanya menilai struktur format aplikasi; bukan pengesahan klinis atau kelengkapan semua fakta. Isian “tidak disebutkan” tidak berarti pasien tidak mengalami kondisi tersebut. Keluaran yang gagal dibuat tidak boleh dinilai sebagai dokumentasi benar atau diberi skor nol akurasi.'),
        ('p', 'Format yang dibandingkan adalah pengkajian keperawatan aplikasi, bukan keseluruhan asuhan keperawatan. Identitas, pemeriksaan fisik, data objektif, diagnosis, dan intervensi tetap diisi tenaga kesehatan. AI hanya mengekstrak dan merangkum percakapan; hasil perlu ditinjau perawat sebelum dibagikan.'),
        ('h2', '5. Pengujian ulang yang dilakukan'),
        ('p', f'Dilakukan audit offline, tanpa mengulang STT atau memanggil API LLM: {len(checks)} perhitungan WER dihitung ulang dari teks dan semuanya sesuai arsip. Identitas percobaan serta hash masukan fuzzy dan LLM juga cocok dengan teks STT. Teks asli dan seluruh hasil koreksi disertakan pada lampiran terpisah untuk audit.'),
        ('p', 'Penilaian kesesuaian isi dan factual consistency oleh perawat belum tersedia dalam audit ini. Skor penilai LLM tidak dijadikan bukti klinis. Uji berikutnya: bekukan aturan fuzzy, gunakan rekaman baru, buat transkrip acuan terverifikasi, lalu nilai fakta yang benar, hilang, atau ditambahkan pada tiap bagian pengkajian secara buta.'),
        ('p', 'Sumber: data-penelitian/uji-langsung-20261105-fuzzy-v3/ekspor, dua arsip rekaman 17–18. Daftar berkas dan SHA-256 tersedia pada file verifikasi.json pendamping.'),
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    for name, content in [('Laporan', blocks), ('Lampiran-Transkrip', appendix)]:
        (OUT / (name + '.md')).write_text(L.to_markdown(content), encoding='utf-8')
        (OUT / (name + '.html')).write_text(L.to_html(content), encoding='utf-8')
        L.to_docx(content, OUT / (name + '.docx'))
    (OUT / 'verifikasi.json').write_text(json.dumps({'sources': sources, 'checks': checks, 'input_hash_checks_passed': 16}, indent=2), encoding='utf-8')
    print(f'PASS: {len(checks)} WER, 16 hash masukan; laporan dan lampiran dibuat.')


if __name__ == '__main__':
    main()
