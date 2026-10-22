import json
import math
from pathlib import Path
import tempfile
import unittest

from olah_data_pa import compile_exports
from siapkan_noise_pa import paired_noise, read_pcm


class ResearchToolsTest(unittest.TestCase):
    def test_paired_noise_matches_snr_without_clipping(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'audio'
            clean = [round(25000*math.sin(2*math.pi*330*i/16000)) for i in range(16000)]
            noise = [round(11000*math.sin(2*math.pi*713*i/16000)) for i in range(4000)]
            result = paired_noise(clean,noise,out,0.1,0.9)
            for snr in (10,15):
                self.assertAlmostEqual(result['variants'][f'N{snr}']['measured_added_noise_snr_db'],snr,places=2)
                self.assertLessEqual(max(abs(v) for v in read_pcm(out/f'N{snr}.wav')),32000)
            with self.assertRaises(ValueError):
                paired_noise(clean,noise,out,0.1,0.9)

    def test_exports_preserve_failures_and_leave_human_scores_blank(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            events = [dict(stage='session',at_utc='t',data={'recording_code':'S01','condition':'C0','source_revision':'test'}),
                      dict(stage='stt_failed',at_utc='t',data={'status':'failed','attempt_id':'A1'}),
                      dict(stage='t0_stt',at_utc='t',data={'input_sha256':'abc','segments':[]}),
                      dict(stage='proposed_final',at_utc='t',data={'input_sha256':'different','reviewer_id':'=2+2'})]
            (root/'a-data.json').write_text(json.dumps({'archive_id':'one','events':events}),encoding='utf-8')
            out = root/'results'
            self.assertEqual(compile_exports(root,out),1)
            self.assertEqual(len(list(out.glob('*.csv'))),7)
            self.assertIn('stt_failed',(out/'tahapan.csv').read_text(encoding='utf-8-sig'))
            self.assertIn("'=2+2",(out/'tahapan.csv').read_text(encoding='utf-8-sig'))
            self.assertIn('masukan_tahap_berbeda',(out/'rekaman.csv').read_text(encoding='utf-8-sig'))
            self.assertEqual(len((out/'penilaian-fakta-kosong.csv').read_text(encoding='utf-8-sig').splitlines()),1)
            with self.assertRaises(ValueError):
                compile_exports(root,out)


if __name__ == '__main__':
    unittest.main()
