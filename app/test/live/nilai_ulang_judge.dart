// Menilai ULANG keluaran yang sudah ada dengan LLM-judge, tanpa mengulang STT
// atau pembuatan. Memakai ekspor dari jalankan_uji_pa.dart.
//
//   cd app && flutter test test/live/nilai_ulang_judge.dart
//
// Penilai dipilih dari PA_JUDGE (claude | openai | gemini-lite); bila tidak
// diisi: claude bila ANTHROPIC_API_KEY ada, lalu openai bila OPENAI_API_KEY ada,
// selain itu gemini-lite. Kunci dibaca dari ../mastra-test/.env (gitignored) dan
// tidak pernah dicetak atau diarsipkan.
//
// Keluaran: ../data-penelitian/uji-langsung-20261105-judge-<penilai>/ekspor/...
// (event judge_* lama dibuang, yang baru ditambahkan; sisanya disalin utuh).
import 'dart:convert';
import 'dart:io';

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
  test('nilai ulang judge', () async {
    final env = _env('../mastra-test/.env');
    final which =
        Platform.environment['PA_JUDGE'] ??
        ((env['ANTHROPIC_API_KEY'] ?? '').isNotEmpty
            ? 'claude'
            : (env['OPENAI_API_KEY'] ?? '').isNotEmpty
            ? 'openai'
            : 'gemini-lite');
    final BpjsAiCredential judgeCred;
    switch (which) {
      case 'claude':
        judgeCred = BpjsAiCredential(
          id: 'anthropic',
          label: 'Claude (nilai ulang)',
          format: 'anthropic',
          endpoint: 'https://api.anthropic.com/v1/messages',
          model: 'claude-sonnet-5-5',
          apiKey: env['ANTHROPIC_API_KEY']!,
          rowId: 'skrip-penilai',
        );
      case 'openai':
        judgeCred = BpjsAiCredential(
          id: 'openai',
          label: 'OpenAI (nilai ulang)',
          format: 'openai',
          endpoint: 'https://api.openai.com/v1/chat/completions',
          model: env['OPENAI_MODEL'] ?? 'gpt-5.5-2026-04-23',
          apiKey: env['OPENAI_API_KEY']!,
          rowId: 'skrip-penilai',
        );
      default:
        judgeCred = BpjsAiCredential(
          id: 'gemini',
          label: 'Gemini (nilai ulang)',
          format: 'gemini',
          endpoint: 'https://generativelanguage.googleapis.com/v1beta/models',
          model:
              Platform.environment['PA_JUDGE_MODEL'] ?? 'gemini-3.1-flash-lite',
          apiKey: env['GOOGLE_API_KEY']!,
          rowId: 'skrip-penilai',
        );
    }
    final src = Directory(
      '../data-penelitian/${Platform.environment['PA_SRC'] ?? 'uji-langsung-20261105'}/ekspor',
    );
    final outRoot = Directory(
      '../data-penelitian/${Platform.environment['PA_SRC'] ?? 'uji-langsung-20261105'}-judge-$which/ekspor',
    )..createSync(recursive: true);

    for (final dir in src.listSync().whereType<Directory>()) {
      final jsonFile = dir.listSync().whereType<File>().firstWhere(
        (f) => f.path.endsWith('-data.json'),
      );
      final data = jsonDecode(await jsonFile.readAsString()) as Map;
      final events = [
        for (final e in data['events'] as List)
          if (!(e['stage'] as String).startsWith('judge_'))
            Map<String, dynamic>.from(e as Map),
      ];
      final reference =
          events.firstWhere(
                (e) => e['stage'] == 'reference_provisional',
              )['data']['text']
              as String;
      final attempts = [
        for (final e in events)
          if (e['stage'] == 't0_stt')
            (e['data']['attempt_id'] as String, e['data']['audio_variant']),
      ];
      final judged = <Map<String, dynamic>>[];
      for (final (attempt, variant) in attempts) {
        final only = Platform.environment['PA_VARIANT'];
        if (only != null && only != variant) continue;
        final lean = Platform.environment['PA_LEAN'] == '1';
        var llmTaken = false;
        Iterable<Map> of(String stage) => events
            .where(
              (e) => e['stage'] == stage && e['data']['attempt_id'] == attempt,
            )
            .map((e) => e['data'] as Map);
        final cands = <(String, String, String, String?)>[];
        for (final f in of('koreksi_fuzzy')) {
          if (f['status'] == 'success') {
            cands.add(('fuzzy', 'koreksi', f['text'] as String, null));
          }
        }
        for (final l in of('koreksi_llm')) {
          if (l['status'] == 'success' && !(lean && llmTaken)) {
            llmTaken = true;
            cands.add((
              'llm_${l['run']}',
              'koreksi',
              l['text'] as String,
              l['model'] as String?,
            ));
          }
        }
        for (final d in of('dokumentasi_koreksi')) {
          final label = d['input_label'];
          if (d['draft'] is Map) {
            cands.add((
              'dok_$label',
              'dokumentasi',
              _flat(d['draft'] as Map),
              d['model'] as String?,
            ));
          }
          if (d['pengkajian'] is Map) {
            cands.add((
              'pengkajian_$label',
              'pengkajian',
              _flat(d['pengkajian'] as Map),
              d['model'] as String?,
            ));
          }
        }
        for (final (target, kind, text, genModel) in cands) {
          if (judgeCred.format == 'gemini' &&
              judgeCred.model != 'gemini-3.1-flash-lite') {
            await Future<void>.delayed(const Duration(seconds: 13));
          }
          final w = Stopwatch()..start();
          final r = await BpjsAiService.judge(
            credential: judgeCred,
            kind: kind,
            source: reference,
            candidate: text,
          );
          judged.add({
            'stage': 'judge_$kind',
            'at_utc': DateTime.now().toUtc().toIso8601String(),
            'data': {
              'status': r == null ? 'failed_or_invalid' : 'success',
              'target': target,
              'attempt_id': attempt,
              'audio_variant': variant,
              'rubric_version': BpjsAiService.judgeRubricVersion,
              'prompt_sha256': await _sha(BpjsAiService.judgePrompts[kind]!),
              'judge_provider': judgeCred.id,
              'judge_slot_id': judgeCred.rowId,
              'judge_model': judgeCred.model,
              // Bandingkan NAMA model, bukan slot: slot skrip selalu berbeda.
              'same_slot_as_generator': genModel == judgeCred.model,
              'source_of_truth': 'referensi_sementara_naskah',
              'supplementary': true,
              'elapsed_ms': w.elapsedMilliseconds,
              'candidate_sha256': await _sha(text),
              ...?r,
            },
          });
        }
        // ignore: avoid_print
        print(
          '[${dir.uri.pathSegments.reversed.skip(1).first}/$variant] '
          'dinilai: ${judged.where((j) => j['data']['attempt_id'] == attempt && j['data']['status'] == 'success').length}'
          '/${cands.length}',
        );
      }
      final target = Directory(
        '${outRoot.path}/${dir.uri.pathSegments.reversed.skip(1).first}',
      )..createSync();
      await File('${target.path}/${jsonFile.uri.pathSegments.last}')
          .writeAsString(
            const JsonEncoder.withIndent('  ').convert({
              ...data,
              'events': [...events, ...judged],
            }),
          );
    }
  }, timeout: const Timeout(Duration(minutes: 30)));
}
