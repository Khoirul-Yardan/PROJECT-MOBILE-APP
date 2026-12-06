"""Tes generator dokumen hasil uji. Data SINTETIS: bukan hasil PA.

    python tool/laporan_hasil_uji_test.py
"""
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import laporan_hasil_uji as L  # noqa: E402
import laporan_ringkas as R  # noqa: E402

FAKTA = Path(__file__).resolve().parent.parent / 'docs/PAKET-UJI-PA/naskah-v4'


def ev(stage, **data):
    return {'stage': stage, 'at_utc': '2026-11-05T00:00:00Z', 'data': data}


def wer(n, s, d, i):
    return {'N': n, 'S': s, 'D': d, 'I': i, 'WER_persen': 100 * (s + d + i) / n}


def synthetic():
    pk = {k: L.PK_LABELS[k] + ' (sintetis)' for k in L.PK_LABELS}
    pk['pk_riwayat_penyakit_sekarang'] = 'Batuk enam hari, memberat malam'
    pk['pk_pola_nutrisi'] = 'Tidak disebutkan dalam percakapan.'
    five = {k: 'sintetis' for k in L.FIVE}
    conf = {'bagian_total': 13, 'bagian_ada': 13, 'format_lengkap': True, 'bagian_terisi_dari_percakapan': 12,
            'penanda_diagnosis': [], 'nama_penyakit_tidak_di_sumber': ['ispa'], 'angka_tidak_di_sumber': []}
    impact = {'benar_jadi_salah': 1, 'salah_jadi_benar': 2, 'negasi': {'total': 3, 'benar_mentah': 3, 'benar_koreksi': 3},
              'angka': {'total': 2, 'benar_mentah': 1, 'benar_koreksi': 2}}
    events = [
        ev('session', recording_code='SINTETIS-17', condition='C1', condition_label='Kipas/AC', scenario_number=17,
           patient_group='remaja', topic='BATUK', preprocess_requested=True),
        ev('praproses', status='success', report={
            'params': {'metode': 'highpass+spectral_gating+agc_v1'},
            'before': {'active_rms_dbfs': -17.3, 'noise_floor_dbfs': -30.9, 'peak_dbfs': -3.9, 'snr_estimate_db': 13.7},
            'after': {'active_rms_dbfs': -18.8, 'noise_floor_dbfs': -39.1, 'peak_dbfs': -1.9, 'snr_estimate_db': 20.3}}),
        ev('t0_stt', attempt_id='A1', audio_variant='raw', plain_text='teks stt sintetis', stt_processing_ms=1000),
        ev('koreksi_fuzzy', status='success', attempt_id='A1', method_version='fuzzy_v1', threshold=0.82, elapsed_ms=3,
           changes=[{'dari': 'mutah', 'ke': 'muntah', 'kemiripan': 0.833}], text='teks fuzzy'),
        ev('koreksi_llm', status='success', attempt_id='A1', run=1, model='m', text='teks llm'),
        ev('koreksi_metrik', attempt_id='A1', reviewer_id='R', kondisi={
            'mentah': wer(100, 10, 3, 1),
            'fuzzy': {**wer(100, 9, 3, 1), 'dampak': impact},
            'llm': [{**wer(100, 8, 3, 1), 'dampak': impact}]},
            llm_konsistensi_wer_antar_pemanggilan_persen=0.0, waktu_tambahan_ms={'fuzzy': 3, 'llm': [900]}),
        ev('dokumentasi_koreksi', status='success', attempt_id='A1', input_label='mentah', model='m', elapsed_ms=10,
           draft=five, pengkajian=pk, konformitas=conf),
        ev('judge_pengkajian', status='success', attempt_id='A1', target='pengkajian_mentah', judge_model='j',
           skor={'kesesuaian_isi': 4}, temuan=['x'], same_slot_as_generator=False, source_of_truth='stt_mentah'),
    ]
    return [('SINTETIS-ID', events)]


class ReportTest(unittest.TestCase):
    def test_markdown_memuat_semua_bagian(self):
        md = L.to_markdown(L.build(synthetic(), FAKTA))
        for needle in ['Ringkasan lintas rekaman', 'Mentah (tanpa koreksi)', 'Fuzzy', 'LLM #1', '12.00%',
                       'Format pengkajian keperawatan', 'diisi perawat; tidak dibuat AI', 'Kesesuaian format',
                       'ispa', 'Cek fakta berbasis kata kunci', 'LLM-as-judge', 'C0']:
            self.assertIn(needle, md)
        self.assertIn('Kondisi yang belum tercakup pada ekspor ini: C0, C2.', md)
        # fakta "Durasi 6 hari" ditemukan lewat 'enam hari'
        self.assertIn('| Durasi 6 hari (koreksi diri dari 5 hari) | ada |', md)

    def test_belum_ada_bukan_nol(self):
        events = [ev('session', recording_code='X', condition='C0'), ev('t0_stt', attempt_id='A1', audio_variant='raw',
                                                                       plain_text='t')]
        md = L.to_markdown(L.build([('X', events)], FAKTA))
        self.assertIn('Metrik koreksi belum dihitung', md)
        self.assertIn('belum ada', md)

    def test_ringkas_menjelaskan_alur_dan_alasan_fuzzy(self):
        md = L.to_markdown(R.build_ringkas(synthetic(), FAKTA))
        for needle in ['Apa yang diuji, dan peran LLM', 'bukan fuzzy yang dibantu LLM', 'Kerja fuzzy: apa yang diperbaiki',
                       'Dokumentasi yang dihasilkan', 'Kesesuaian format dan keamanan', 'Kesimpulan sementara', 'Batasan']:
            self.assertIn(needle, md)

    def test_alasan_fuzzy(self):
        lex, prot = {'gatal', 'asma', 'dahak'}, set()
        self.assertIn('ambang', R.why_fuzzy_skips('gatal', 'gatel', lex, prot))
        self.assertIn('Huruf awal', R.why_fuzzy_skips('asma', 'osman', lex, prot))
        self.assertIn('tidak ada di daftar', R.why_fuzzy_skips('dahaknya', 'tahaknya', lex, prot))
        self.assertIn('Angka', R.why_fuzzy_skips('tiga', '3', lex, prot))
        self.assertIn('pendek', R.why_fuzzy_skips('vape', 'hp', lex | {'vape'}, prot))

    def test_docx_valid(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'h.docx'
            L.to_docx(L.build(synthetic(), FAKTA), out)
            with zipfile.ZipFile(out) as z:
                self.assertIsNone(z.testzip())
                import xml.dom.minidom as m
                m.parseString(z.read('word/document.xml'))  # XML sah
                self.assertIn(b'Hasil Uji', z.read('word/document.xml'))

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / 'a-data.json'
            src.write_text(json.dumps({'archive_id': 'A', 'events': synthetic()[0][1]}), encoding='utf-8')
            L.main([str(src), '-o', str(Path(d) / 'hasil'), '--fakta', str(FAKTA)])
            self.assertTrue((Path(d) / 'hasil.md').exists())
            self.assertTrue((Path(d) / 'hasil.docx').exists())


if __name__ == '__main__':
    unittest.main()
