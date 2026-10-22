"""Private, offline tables from Bot BPJS research exports; no API calls.

python web/tests/bandingkan_stt_pa.py INPUT NEW_OUTPUT [--tuturan ANNOTATIONS.csv]
Keeps the original seven worksheets and adds comparisons with explicit exclusions.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

from olah_data_pa import compile_exports, write_csv
from score_wer import score


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def latest(events, stage):
    return next((e['data'] for e in reversed(events) if e['stage'] == stage), {})


def metric(reference, hypothesis):
    if not reference.strip():
        return {}
    try:
        result = score(reference, hypothesis)
    except ValueError:
        return {}
    return {**{k: result[k] for k in ('N', 'S', 'D', 'I')}, 'WER_persen': 100 * result['WER']}


def summarize(rows):
    groups = defaultdict(list)
    keys = ('study_phase', 'mode', 'language', 'condition', 'config_id')
    for row in rows:
        groups[tuple(row[k] for k in keys)].append(row)
    result = []
    for key, group in sorted(groups.items()):
        valid = [r for r in group if r['score_status'] == 'scored']
        counts = {k: sum(r[k] for r in valid) for k in ('N', 'S', 'D', 'I')}
        result.append(dict(zip(keys, key), recordings=len(group), scored=len(valid),
            unscored=len(group)-len(valid), stt_failed=sum(r['stt_status'] == 'failed' for r in group),
            stt_empty=sum(r['stt_status'] == 'empty' for r in group),
            **counts, WER_micro_persen=(100*(counts['S']+counts['D']+counts['I'])/counts['N'] if counts['N'] else None)))
    return result


def compare_pairs(rows):
    by_code = defaultdict(list)
    for row in rows:
        by_code[row['recording_code']].append(row)
    result = []
    for row in rows:
        if not row['pair_code']:
            continue
        candidates = by_code[row['pair_code']]
        reason = ''
        base = candidates[0] if len(candidates) == 1 else {}
        if not base:
            reason = 'acuan_tidak_ada_atau_kode_duplikat'
        elif base['archive_id'] == row['archive_id']:
            reason = 'acuan_adalah_diri_sendiri'
        elif base['condition'] not in ('B0', 'C0'):
            reason = 'acuan_bukan_B0_atau_C0'
        elif any('konfigurasi_STT_tidak_lengkap' in r.get('warnings', '') for r in (base, row)):
            reason = 'konfigurasi_STT_tidak_lengkap'
        elif any(not row[k] or row[k] != base[k] for k in
                 ('material_id', 'speaker_codes', 'repetition', 'mode', 'study_phase', 'config_id', 'device')):
            reason = 'bahan_penutur_ulangan_mode_tahap_konfigurasi_perangkat_tidak_sama_atau_kosong'
        elif row['score_status'] != 'scored' or base['score_status'] != 'scored':
            reason = 'skor_belum_valid'
        result.append(dict(recording_code=row['recording_code'], reference_code=row['pair_code'],
            condition=row['condition'], study_phase=row['study_phase'],
            status=reason or 'paired', WER_condition=row.get('WER_persen'),
            WER_reference=base.get('WER_persen'),
            warnings=';'.join(filter(None, (row.get('warnings', ''), base.get('warnings', '')))),
            delta_WER_pp=None if reason else row['WER_persen']-base['WER_persen']))
    return result


def tables(source, destination, annotations=None):
    rows, tasks = [], []
    for path in sorted(source.glob('*-data.json')):
        bundle = json.loads(path.read_text(encoding='utf-8-sig'))
        events = bundle['events']
        meta = latest(events, 'session')
        t0s = [e['data'] for e in events if e['stage'] == 't0_stt']
        # Never silently select the best retry; multiple completed responses need an audit.
        t0 = t0s[0] if len(t0s) == 1 else {}
        ref = latest(events, 'manual_reference_wer')
        evidence = t0.get('evidence', {})
        response = evidence.get('response', {})
        config = {'route': evidence.get('route'), 'request': evidence.get('request'),
                  'model': {k: response.get(k) for k in ('speech_model', 'speech_models', 'speech_model_used')},
                  'source_revision': meta.get('source_revision'), 'normalization': 'lowercase_unicode_words_v1'}
        warnings = []
        if not config['route'] or not config['request']:
            warnings.append('konfigurasi_STT_tidak_lengkap')
        if not any(config['model'].values()):
            warnings.append('model_tidak_dilaporkan')
        if not meta.get('source_revision') or meta['source_revision'] == 'tidak_disematkan':
            warnings.append('versi_build_tidak_diketahui')
        status = 'unscored'
        metrics = {}
        if len(t0s) > 1:
            status = 'multiple_t0_requires_selection'
        elif ref and t0:
            if (ref.get('attempt_id') != t0.get('attempt_id') or
                    ref.get('input_sha256') != t0.get('input_sha256') or
                    not ref.get('input_sha256') or not ref.get('reviewer_id')):
                status = 'reference_link_or_reviewer_missing'
            else:
                metrics = metric(ref.get('reference', ''), t0.get('plain_text', ''))
                status = 'scored' if metrics else 'empty_reference'
        duration = ref.get('utterance_duration_seconds_manual')
        valid_duration = isinstance(duration, (int, float)) and not isinstance(duration, bool) and 0 < duration < float('inf')
        row = dict(archive_id=bundle['archive_id'], recording_code=meta.get('recording_code', ''),
            material_id=meta.get('material_id', ''), repetition=meta.get('repetition', ''),
            pair_code=meta.get('pair_code', ''), study_phase=meta.get('study_phase', 'unspecified'),
            condition=meta.get('condition', ''), mode=meta.get('mode', ''),
            language=meta.get('language_reported', ''), speaker_codes=meta.get('speaker_codes', ''),
            device=meta.get('device', ''), config_id=digest(config),
            config_json=json.dumps(config, ensure_ascii=False, sort_keys=True),
            stt_status=t0.get('status', 'failed' if not t0s else 'ambiguous'), score_status=status,
            N=metrics.get('N'), S=metrics.get('S'), D=metrics.get('D'), I=metrics.get('I'),
            WER_persen=metrics.get('WER_persen'),
            duration_seconds_manual=duration if valid_duration else None,
            duration_band=('short_lt3' if duration < 3 else 'medium_3_to15' if duration <= 15 else 'long_gt15') if valid_duration else '',
            WPM_reference=(60*metrics['N']/duration if valid_duration and metrics and meta.get('mode') == 'single' else None),
            stt_ms=t0.get('stt_processing_ms'), failed_attempts=sum(e['stage'] == 'stt_failed' for e in events),
            warnings=';'.join(warnings))
        rows.append(row)
        for arm in ('baseline', 'proposed'):
            final = latest(events, arm+'_final')
            if not final:
                continue
            start = latest(events, arm+'_start')
            draft = latest(events, 'd0_draft') if arm == 'proposed' else {}
            input_ok = bool(t0.get('input_sha256')) and all(
                item.get('input_sha256') == t0['input_sha256']
                for item in [start, final] + ([draft] if arm == 'proposed' else []))
            tasks.append(dict(archive_id=bundle['archive_id'], recording_code=row['recording_code'],
                study_phase=row['study_phase'], condition=row['condition'], arm=arm,
                reviewer_id=final.get('reviewer_id'), human_ms=final.get('elapsed_ms'),
                llm_ms=draft.get('elapsed_ms'), shared_input_valid=input_ok,
                pilot_same_device=start.get('pilot_same_device'),
                status=final.get('status'), input_sha256=final.get('input_sha256')))
    if not rows:
        raise ValueError('Tidak ada ekspor penelitian.')
    # The original tool rejects duplicate archive IDs and existing output directories.
    compile_exports(source, destination)
    write_csv(destination/'hasil-stt-terverifikasi.csv', list(rows[0]), rows)
    summary = summarize(rows)
    write_csv(destination/'perbandingan-kondisi.csv', list(summary[0]), summary)
    pairs = compare_pairs(rows)
    write_csv(destination/'perbandingan-berpasangan.csv',
        ['recording_code','reference_code','condition','study_phase','status','WER_condition','WER_reference','delta_WER_pp','warnings'], pairs)
    write_csv(destination/'waktu-dokumentasi.csv',
        ['archive_id','recording_code','study_phase','condition','arm','reviewer_id','human_ms','llm_ms','shared_input_valid','pilot_same_device','status','input_sha256'], tasks)
    if annotations:
        score_utterances(annotations, destination/'hasil-tuturan.csv')
    return len(rows)


def score_utterances(source, destination):
    """Gold segmentation is supplied by humans; never infer it from punctuation."""
    import csv
    results, seen = [], set()
    with source.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        required = {'archive_id', 'utterance_id', 'reference_text', 'hypothesis_text', 'reviewer_id', 'alignment_checked'}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError('Kolom anotasi tuturan tidak lengkap.')
        for row in reader:
            key = row['archive_id'], row['utterance_id']
            if key in seen or not all(key):
                raise ValueError('ID tuturan kosong atau duplikat.')
            seen.add(key)
            valid = row['alignment_checked'] == 'yes' and bool(row['reviewer_id'].strip())
            metrics = metric(row['reference_text'], row['hypothesis_text']) if valid else {}
            results.append(dict(archive_id=key[0], utterance_id=key[1],
                status='scored' if metrics else 'reference_or_alignment_unverified', **metrics))
    write_csv(destination, ['archive_id','utterance_id','status','N','S','D','I','WER_persen'], results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--tuturan', type=Path)
    args = parser.parse_args()
    count = tables(args.source, args.destination, args.tuturan)
    print(f'{count} arsip diolah. Tabel tersimpan; isi transkrip tidak dicetak.')
