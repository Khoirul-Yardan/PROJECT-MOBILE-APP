import 'dart:convert';
import 'dart:io';

import 'package:ai_hub/services/assemblyai_service.dart';
import 'package:ai_hub/services/bpjs_research_service.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('WER preserves negation and counts missing/inserted words', () {
    final score = BpjsResearchProtocol.wer(
      'Saya tidak demam sejak kemarin.',
      'Saya demam sejak kemarin.',
    );
    expect(score['N'], 5);
    expect(score['D'], 1);
    expect(score['WER_persen'], 20);
    expect(BpjsResearchProtocol.wer('tidak', 'iya iya iya')['WER_persen'], 300);
    expect(BpjsResearchProtocol.wer('Tidak muntah', '')['D'], 2);
    expect(BpjsResearchProtocol.wer('', 'teks rekaan')['WER_persen'], isNull);
    expect(BpjsResearchProtocol.wer('ora demam', 'tidak demam')['S'], 1);
    expect(BpjsResearchProtocol.wer('empat', '4')['S'], 1);
  });

  test('archive response excludes upload URLs, keys and unknown fields', () {
    final result = AssemblyAiService.archiveResponse({
      'id': 't1',
      'text': 'fiktif',
      'audio_url': 'https://private.invalid/audio',
      'authorization': 'secret',
      'unexpected': 'secret',
      'audio_duration': 1.25,
      'utterances': [],
      'words': [],
      'speech_model': 'example',
    });
    expect(
      result.keys,
      unorderedEquals([
        'id',
        'text',
        'audio_duration',
        'utterances',
        'words',
        'speech_model',
      ]),
    );
    expect(jsonEncode(result), isNot(contains('secret')));
  });

  test('isolated components do not force two speakers; production retains its parameters', () {
    final single = AssemblyAiService.transcriptionOptions(singleSpeaker: true);
    expect(single['speaker_labels'], false);
    expect(single.containsKey('speakers_expected'), false);
    expect(AssemblyAiService.transcriptionOptions(), {
      'speaker_labels': true,
      'speakers_expected': 2,
      'language_code': 'id',
      'punctuate': true,
      'format_text': true,
    });
  });

  test(
    'private archives preserve retries and audio across export and reopening',
    () async {
      final temp = await Directory.systemTemp.createTemp('pa_archive_test_');
      try {
        final rootA = await BpjsResearchArchive.ownerRoot(
          temp,
          'fixture-user-a',
        );
        final rootB = await BpjsResearchArchive.ownerRoot(
          temp,
          'fixture-user-b',
        );
        expect(rootA.path, isNot(rootB.path));
        final archive = await BpjsResearchArchive.create(rootA, {
          'recording_code': 'S01-C0',
        });
        await File('${archive.directory.path}/audio.wav')
            .writeAsBytes([82, 73, 70, 70, 1, 2, 3]);
        await archive.append('stt_failed', {
          'attempt_id': 'A1',
          'status': 'failed',
        });
        final reopened = BpjsResearchArchive(archive.directory);
        await reopened.append('t0_stt', {
          'attempt_id': 'A2',
          'status': 'success',
          'plain_text': 'Tidak demam',
        });
        final events = await reopened.events();
        expect(events.map((e) => e['stage']), [
          'session',
          'stt_failed',
          't0_stt',
        ]);
        final files = await reopened.export(Directory('${temp.path}/export'));
        expect(files.length, 3);
        expect(files.last.path, endsWith('-audio.wav'));
        expect(await files.last.readAsBytes(), [82, 73, 70, 70, 1, 2, 3]);
        expect(
          await File('${archive.directory.path}/audio.wav').exists(),
          true,
        );
        final data = jsonDecode(await files.first.readAsString());
        expect(data['events'].length, 3);
        expect(await rootB.list().length, 0);
      } finally {
        await temp.delete(recursive: true);
      }
    },
  );

  test('CSV does not turn reviewer identifiers into spreadsheet formulas', () {
    final csv = BpjsResearchArchive.stageCsv([
      {
        'stage': 'baseline_final',
        'at_utc': 'test',
        'data': {'reviewer_id': '=1+1', 'status': 'completed'},
      },
    ]);
    expect(csv, contains("'=1+1"));
  });
}
