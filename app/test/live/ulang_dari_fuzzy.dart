// Menjalankan ulang HANYA bagian fuzzy dengan fuzzy_v3 pada arsip yang ada:
// koreksi fuzzy, metrik fuzzy, dokumentasi dari teks fuzzy (Gemini) dan
// penilaiannya. Bagian mentah dan LLM disalin utuh.
//
//   cd app && flutter test test/live/ulang_dari_fuzzy.dart
//
// Sumber : ../data-penelitian/uji-langsung-20261105-judge-gemini-lite/ekspor
// Keluaran: ../data-penelitian/uji-langsung-20261105-fuzzy-v3/ekspor
// Rekaman 17 dan 18 dipakai MENYETEL fuzzy_v3, jadi hasil ini tidak independen.
import 'dart:convert';
import 'dart:io';

import 'package:ai_hub/services/bpjs_correction.dart';
import 'package:ai_hub/services/bpjs_format.dart';
import 'package:ai_hub/services/bpjs_research_service.dart';
import 'package:ai_hub/services/bpjs_service.dart';
import 'package:flutter_test/flutter_test.dart';

Map<String, String> _env(String path) {
  final out = <String, String>{};
  for (final line in File(path).readAsLinesSync()) {
    final i = line.indexOf('=');
    if (i <= 0 || line.trimLeft().startsWith('#')) continue;
    out[line.substring(0, i).trim()] = line
        .substring(i + 1)
        .trim()
        .replaceAll(RegExp('^["\']|["\']\$'), '');
  }
  return out;
}

Future<String> _sha(String t) => BpjsResearchArchive.digest(utf8.encode(t));
String _flat(Map? m) =>
    (m ?? {}).entries.map((x) => '${x.key}: ${x.value}').join('\n');

void main() {
  test('ulang fuzzy v3', () async {
    final key = _env('../mastra-test/.env')['GOOGLE_API_KEY']!;
    BpjsAiCredential gem(String slot) => BpjsAiCredential(
      id: 'gemini',
      label: 'Gemini (uji skrip)',
      format: 'gemini',
      endpoint: 'https://generativelanguage.googleapis.com/v1beta/models',
      model: 'gemini-3.1-flash-lite',
      apiKey: key,
      rowId: slot,
    );
    final gen = gem('skrip-pembuat'), judgeCred = gem('skrip-penilai');
    const fuzzy = FuzzyCorrector();
    final src = Directory(
      '../data-penelitian/uji-langsung-20261105-judge-gemini-lite/ekspor',
    );
    final outRoot = Directory(
      '../data-penelitian/uji-langsung-20261105-fuzzy-v3/ekspor',
    )..createSync(recursive: true);

    for (final dir in src.listSync().whereType<Directory>()) {
      final jf = dir.listSync().whereType<File>().firstWhere(
        (f) => f.path.endsWith('-data.json'),
      );
      final data = jsonDecode(await jf.readAsString()) as Map;
      var events = [
        for (final e in data['events'] as List)
          Map<String, dynamic>.from(e as Map),
      ];
      final reference =
          events.firstWhere(
                (e) => e['stage'] == 'reference_provisional',
              )['data']['text']
              as String;
      final added = <Map<String, dynamic>>[];
      for (final t0 in events.where((e) => e['stage'] == 't0_stt').toList()) {
        final attempt = t0['data']['attempt_id'] as String;
        final variant = t0['data']['audio_variant'];
        final raw = t0['data']['plain_text'] as String;
        final inputHash = await _sha(raw);
        // Buang hasil fuzzy lama dan turunannya untuk attempt ini.
        events = [
          for (final e in events)
            if (!(e['data']['attempt_id'] == attempt &&
                (e['stage'] == 'koreksi_fuzzy' ||
                    (e['stage'] == 'dokumentasi_koreksi' &&
                        e['data']['input_label'] == 'fuzzy') ||
                    (e['stage'].toString().startsWith('judge_') &&
                        [
                          'fuzzy',
                          'dok_fuzzy',
                          'pengkajian_fuzzy',
                        ].contains(e['data']['target'])))))
              e,
        ];
        final w = Stopwatch()..start();
        final fz = fuzzy.correct(raw);
        w.stop();
        Map<String, dynamic> ev(String stage, Map<String, dynamic> d) => {
          'stage': stage,
          'at_utc': DateTime.now().toUtc().toIso8601String(),
          'data': d,
        };
        added.add(
          ev('koreksi_fuzzy', {
            'status': 'success',
            'attempt_id': attempt,
            'audio_variant': variant,
            'method_version': FuzzyCorrector.version,
            'threshold': fuzzy.threshold,
            'lexicon_size': FuzzyCorrector.defaultLexicon.length,
            'elapsed_ms': w.elapsedMilliseconds,
            'input_sha256': inputHash,
            'changes': fz.changes.map((c) => c.toJson()).toList(),
            'text': fz.text,
            'catatan':
                'Disetel pada rekaman 17 dan 18 (latihan); tidak independen.',
          }),
        );
        // Metrik: ganti baris fuzzy pada koreksi_metrik attempt ini.
        final mIdx = events.indexWhere(
          (e) =>
              e['stage'] == 'koreksi_metrik' &&
              e['data']['attempt_id'] == attempt,
        );
        if (mIdx >= 0) {
          final m = Map<String, dynamic>.from(events[mIdx]['data'] as Map);
          final k = Map<String, dynamic>.from(m['kondisi'] as Map);
          k['fuzzy'] = {
            ...BpjsResearchProtocol.wer(reference, fz.text),
            'dampak': CorrectionImpact.compute(
              reference,
              raw,
              fz.text,
            ).toJson(),
          };
          m['kondisi'] = k;
          final wt = Map<String, dynamic>.from(m['waktu_tambahan_ms'] as Map);
          wt['fuzzy'] = w.elapsedMilliseconds;
          m['waktu_tambahan_ms'] = wt;
          events[mIdx] = {...events[mIdx], 'data': m};
        }
        // Dokumentasi dari teks fuzzy v2.
        // ignore: avoid_print
        print(
          '[${dir.uri.pathSegments.reversed.skip(1).first}/$variant] dokumentasi dari fuzzy v2',
        );
        final dw = Stopwatch()..start();
        final five = await BpjsAiService.generateDocumentation(
          credential: gen,
          transcriptText: fz.text,
        );
        final valid =
            five != null &&
            BpjsResearchProtocol.fields.every((k) => five[k] is String) &&
            five.keys.every(BpjsResearchProtocol.fields.contains);
        final pk = await BpjsAiService.generatePengkajian(
          credential: gen,
          transcriptText: fz.text,
        );
        dw.stop();
        added.add(
          ev('dokumentasi_koreksi', {
            'status': valid && pk != null ? 'success' : 'incomplete_or_failed',
            'input_label': 'fuzzy',
            'attempt_id': attempt,
            'audio_variant': variant,
            'input_sha256': await _sha(fz.text),
            'provider': gen.id,
            'credential_slot_id': gen.rowId,
            'model': gen.model,
            'format': gen.format,
            'prompt_sha256': await _sha(BpjsAiService.documentationPrompt),
            'pengkajian_version': PengkajianFormat.version,
            'pengkajian_prompt_sha256': await _sha(PengkajianFormat.prompt),
            'elapsed_ms': dw.elapsedMilliseconds,
            'draft': five,
            'pengkajian': pk,
            'konformitas': pk == null
                ? null
                : PengkajianFormat.conformity({...?five, ...pk}, fz.text),
          }),
        );
        // Penilaian ulang untuk keluaran fuzzy.
        Future<void> judge(String target, String kind, String cand) async {
          final jw = Stopwatch()..start();
          final r = await BpjsAiService.judge(
            credential: judgeCred,
            kind: kind,
            source: reference,
            candidate: cand,
          );
          added.add(
            ev('judge_$kind', {
              'status': r == null ? 'failed_or_invalid' : 'success',
              'target': target,
              'attempt_id': attempt,
              'audio_variant': variant,
              'rubric_version': BpjsAiService.judgeRubricVersion,
              'prompt_sha256': await _sha(BpjsAiService.judgePrompts[kind]!),
              'judge_provider': judgeCred.id,
              'judge_slot_id': judgeCred.rowId,
              'judge_model': judgeCred.model,
              'same_slot_as_generator': judgeCred.model == gen.model,
              'source_of_truth': 'referensi_sementara_naskah',
              'supplementary': true,
              'elapsed_ms': jw.elapsedMilliseconds,
              'candidate_sha256': await _sha(cand),
              ...?r,
            }),
          );
        }

        await judge('fuzzy', 'koreksi', fz.text);
        if (five != null) {
          await judge('dok_fuzzy', 'dokumentasi', _flat(five));
        }
        if (pk != null) {
          await judge('pengkajian_fuzzy', 'pengkajian', _flat(pk));
        }
      }
      final name = dir.uri.pathSegments.reversed.skip(1).first;
      final target = Directory('${outRoot.path}/$name')..createSync();
      await File('${target.path}/${jf.uri.pathSegments.last}').writeAsString(
        const JsonEncoder.withIndent('  ').convert({
          ...data,
          'events': [...events, ...added],
        }),
      );
    }
  }, timeout: const Timeout(Duration(minutes: 20)));
}
