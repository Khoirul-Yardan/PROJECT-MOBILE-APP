import csv
import json
from pathlib import Path
import tempfile
import unittest

from bandingkan_stt_pa import compare_pairs, score_utterances, tables


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def bundle(code, reference, hypothesis, condition='B0', pair='', phase='main', **changes):
    meta = dict(recording_code=code, material_id='K04', repetition=1, condition=condition,
                pair_code=pair, study_phase=phase, mode='single', language_reported='Indonesia',
                speaker_codes='P01', device='fixture', source_revision='fixture-rev')
    meta.update(changes)
    t0 = dict(attempt_id='A1', input_sha256='fixture-hash', plain_text=hypothesis,
              status='success' if hypothesis else 'empty', stt_processing_ms=100,
              evidence={'route':'direct', 'request':{'language_code':'id'},
                        'response':{'speech_model_used':'fixture-model'}})
    events = [dict(stage='session', at_utc='t', data=meta),
              dict(stage='t0_stt', at_utc='t', data=t0),
              dict(stage='manual_reference_wer', at_utc='t', data={
                  'reference':reference, 'attempt_id':'A1', 'input_sha256':'fixture-hash',
                  'reviewer_id':'R1', 'utterance_duration_seconds_manual':2,
                  # Deliberately wrong old cached score: the compiler must recompute.
                  'N':999, 'WER_persen':0})]
    return {'archive_id':code, 'events':events}


class ComparisonTest(unittest.TestCase):
    def run_tables(self, bundles):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        for index, data in enumerate(bundles):
            (root/f'{index}-data.json').write_text(json.dumps(data), encoding='utf-8')
        output = root/'out'
        tables(root, output)
        return output

    def test_micro_wer_uses_word_counts_and_separates_pilot(self):
        out = self.run_tables([bundle('a','tidak','iya'), bundle('b','satu dua tiga empat','satu dua tiga empat'),
                               bundle('c','tidak','iya',phase='pilot')])
        summary = read(out/'perbandingan-kondisi.csv')
        main = next(r for r in summary if r['study_phase'] == 'main')
        self.assertEqual(float(main['WER_micro_persen']),20)
        self.assertEqual(main['N'],'5')
        self.assertEqual(len(summary),2)

    def test_pairs_only_match_identical_material_speaker_and_config(self):
        out = self.run_tables([bundle('base','tidak demam','tidak demam'),
            bundle('fast','tidak demam','demam',condition='TC',pair='base'),
            bundle('other','tidak demam','demam',condition='TC',pair='base',speaker_codes='P02')])
        pairs = read(out/'perbandingan-berpasangan.csv')
        self.assertEqual(pairs[0]['status'],'paired')
        self.assertEqual(float(pairs[0]['delta_WER_pp']),50)
        self.assertEqual(pairs[1]['delta_WER_pp'],'')

    def test_empty_stt_counts_as_deletions_and_failed_session_not_zero(self):
        failed = bundle('failed','tidak demam','')
        failed['events'] = [failed['events'][0], dict(stage='stt_failed',at_utc='t',data={'status':'failed'})]
        out = self.run_tables([bundle('empty','tidak demam',''), failed])
        rows = read(out/'hasil-stt-terverifikasi.csv')
        self.assertEqual(rows[0]['D'],'2')
        self.assertEqual(float(rows[0]['WER_persen']),100)
        self.assertEqual(rows[1]['WER_persen'],'')
        self.assertEqual(rows[1]['failed_attempts'],'1')

    def test_stale_reference_and_multiple_t0_are_excluded(self):
        stale = bundle('stale','tidak','iya')
        stale['events'][-1]['data']['attempt_id'] = 'A0'
        multiple = bundle('multiple','tidak','iya')
        multiple['events'].append(multiple['events'][1])
        out = self.run_tables([stale,multiple])
        rows = read(out/'hasil-stt-terverifikasi.csv')
        self.assertTrue(all(r['WER_persen'] == '' for r in rows))
        self.assertIn('multiple_t0',rows[1]['score_status'])

    def test_model_change_separates_groups_and_prevents_pairing(self):
        other = bundle('changed','tidak demam','demam',condition='TC',pair='base')
        other['events'][1]['data']['evidence']['response']['speech_model_used'] = 'another-model'
        out = self.run_tables([bundle('base','tidak demam','tidak demam'), other])
        pairs = read(out/'perbandingan-berpasangan.csv')
        self.assertEqual(pairs[0]['delta_WER_pp'],'')
        groups = read(out/'perbandingan-kondisi.csv')
        self.assertEqual(len({r['config_id'] for r in groups}),2)

    def test_missing_draft_cannot_pass_shared_input_check(self):
        data = bundle('dialog','tidak demam','tidak demam',mode='dialog')
        for stage in ('proposed_start','proposed_final'):
            data['events'].append(dict(stage=stage,at_utc='t',data={
                'input_sha256':'fixture-hash','status':'completed','reviewer_id':'R2'}))
        out = self.run_tables([data])
        self.assertEqual(read(out/'waktu-dokumentasi.csv')[0]['shared_input_valid'],'False')

    def test_duplicate_pair_reference_is_rejected(self):
        self.assertEqual(compare_pairs([
            {'recording_code':'base','pair_code':''},
            {'recording_code':'base','pair_code':''},
            {'recording_code':'v','pair_code':'base','condition':'TC','study_phase':'main'}
        ])[0]['status'],'acuan_tidak_ada_atau_kode_duplikat')

    def test_utterance_scores_require_reviewed_alignment(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            source=root/'reference.csv'
            source.write_text('archive_id,utterance_id,reference_text,hypothesis_text,reviewer_id,alignment_checked\n'
                              'a,U1,Saya tidak demam,Saya demam,R1,yes\n'
                              'a,U2,iya,,R1,no\n',encoding='utf-8')
            score_utterances(source,root/'result.csv')
            rows=read(root/'result.csv')
            self.assertEqual(rows[0]['D'],'1')
            self.assertEqual(rows[1]['WER_persen'],'')


if __name__ == '__main__':
    unittest.main()
