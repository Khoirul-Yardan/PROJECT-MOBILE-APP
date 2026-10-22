"""Build research worksheets from private Android exports. Never sends data online.
Usage: python web/tests/olah_data_pa.py INPUT_DIRECTORY NEW_OUTPUT_DIRECTORY
"""
import csv
import json
from pathlib import Path
import sys


def write_csv(path, fields, rows):
    with path.open('x', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        for row in rows:
            safe = {k: ("'" + v if isinstance(v, str) and v.startswith(('=', '+', '-', '@', '\t', '\r')) else v)
                    for k, v in row.items()}
            writer.writerow(safe)


def compile_exports(source, destination):
    # Never replace a research result directory. Work in a new named output.
    if destination.exists():
        raise ValueError('Folder keluaran sudah ada. Gunakan nama baru agar hasil lama tidak ditimpa.')
    sessions, stages, utterances = [], [], []
    seen = set()
    for path in sorted(source.glob('*-data.json')):
        bundle = json.loads(path.read_text(encoding='utf-8'))
        archive_id = bundle['archive_id']
        if archive_id in seen:
            raise ValueError('Ada duplikat archive_id; pilih satu ekspor terbaru per arsip.')
        seen.add(archive_id)
        events = bundle['events']
        metadata = next(e['data'] for e in events if e['stage'] == 'session')
        t0_events = [e['data'] for e in events if e['stage'] == 't0_stt']
        t0 = t0_events[-1] if t0_events else {}
        audio = next((e['data'] for e in events if e['stage'] == 'audio'), {})
        score = next((e['data'] for e in reversed(events) if e['stage'] == 'manual_reference_wer'), {})
        warnings = []
        if not t0:
            warnings.append('belum_ada_STT')
        if metadata.get('source_revision') == 'tidak_disematkan':
            warnings.append('versi_build_belum_disematkan')
        if not audio.get('sha256'):
            warnings.append('hash_audio_belum_tersimpan')
        input_hash = t0.get('input_sha256')
        if any(e['data'].get('input_sha256') not in (None, input_hash) for e in events):
            warnings.append('masukan_tahap_berbeda_periksa_arsip')
        sessions.append(dict(archive_id=archive_id, recording_code=metadata.get('recording_code'),
            condition=metadata.get('condition'), mode=metadata.get('mode'),
            pair_code=metadata.get('pair_code'), language=metadata.get('language_reported'),
            speaker_codes=metadata.get('speaker_codes'), device=metadata.get('device'),
            distance_cm_reported=metadata.get('distance_cm_reported'),
            audio_sha256=audio.get('sha256'), audio_duration_ms_provider=t0.get('audio_duration_ms_provider'),
            stt_processing_ms=t0.get('stt_processing_ms'), speakers_detected=t0.get('speakers_detected'),
            input_sha256=input_hash, N=score.get('N'), S=score.get('S'), D=score.get('D'), I=score.get('I'),
            WER_persen=score.get('WER_persen'), source_revision=metadata.get('source_revision'),
            warnings=';'.join(warnings)))
        for index, event in enumerate(events):
            d = event['data']
            stages.append(dict(archive_id=archive_id, event_index=index, stage=event['stage'], at_utc=event['at_utc'],
                status=d.get('status'), attempt_id=d.get('attempt_id'), elapsed_ms=d.get('elapsed_ms'),
                reviewer_id=d.get('reviewer_id'), input_sha256=d.get('input_sha256'),
                pilot_same_device=d.get('pilot_same_device')))
        # These are system segments, not gold boundaries or reference utterances.
        for index, seg in enumerate(t0.get('segments', []), 1):
            utterances.append(dict(archive_id=archive_id, segment_system_id=index,
                start_ms_system=seg.get('start_ms'), role_T0=seg.get('speaker'), text_T0=seg.get('text')))
    if not sessions:
        raise ValueError('Tidak ada berkas *-data.json hasil ekspor aplikasi.')
    destination.mkdir(parents=True)
    write_csv(destination/'rekaman.csv', list(sessions[0]), sessions)
    write_csv(destination/'tahapan.csv', ['archive_id','event_index','stage','at_utc','status','attempt_id','elapsed_ms','reviewer_id','input_sha256','pilot_same_device'], stages)
    write_csv(destination/'segmen-sistem.csv', ['archive_id','segment_system_id','start_ms_system','role_T0','text_T0'], utterances)
    write_csv(destination/'referensi-tuturan-kosong.csv',
        ['archive_id','utterance_id','start_ms_reference','end_ms_reference','role_reference','reference_text','language','overlap','reviewer_id','S','D','I','N','WER_persen','role_correct_T0','role_correct_T1'], [])
    write_csv(destination/'penilaian-fakta-kosong.csv',
        ['archive_id','fact_id','utterance_ids','fact_reference','category','stage','reviewer_id','correctly_present','negation_error','number_error','unit_error','uncertainty_error','notes'], [])
    write_csv(destination/'penilaian-klaim-kosong.csv',
        ['archive_id','stage','claim_id','claim_text','supported','contradicted','unsupported','evidence_utterance_ids','reviewer_id','notes'], [])
    write_csv(destination/'penilaian-catatan-kosong.csv',
        ['archive_id','stage','reviewer_id','relevant_reference_facts','correct_facts','completeness_percent','claims_total','supported_claims','factual_consistency_percent','content_score_0_3','major_minor_if_clinician','notes'], [])
    return len(sessions)


if __name__ == '__main__':
    count = compile_exports(Path(sys.argv[1]), Path(sys.argv[2]))
    print(f'{count} arsip diolah menjadi 7 CSV; isi transkrip tidak dicetak.')
