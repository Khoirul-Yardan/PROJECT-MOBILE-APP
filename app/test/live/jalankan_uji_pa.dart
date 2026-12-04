// Uji LANGSUNG (memakai API nyata) untuk rekaman 16, 17, dan 18. Bukan bagian dari
// `flutter test` biasa (nama berkas tidak berakhiran _test.dart).
//
//   cd app && flutter test test/live/jalankan_uji_pa.dart
//
// Membaca ASSEMBLYAI_API_KEY dari ../web/.env dan GOOGLE_API_KEY dari
// ../mastra-test/.env (keduanya di-gitignore; nilai tidak pernah dicetak atau
// diarsipkan). Hasil: arsip berformat sama dengan ekspor aplikasi di
// ../data-penelitian/uji-langsung-*/ (di-gitignore).
//
// Batas yang disengaja dan dicatat di arsip:
//  - Acuan WER SEMENTARA diambil dari naskah dialog, BUKAN transkrip manual
//    dua orang. WER tidak sah sebagai hasil utama PA.
//  - Orkestrasi mencerminkan bpjs_research_screen.dart; bukan layar aplikasi.
import 'dart:convert';
import 'dart:io';

import 'package:ai_hub/services/assemblyai_service.dart';
import 'package:ai_hub/services/audio_preprocess.dart';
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

String _reference(String naskahPath) =>
    File(naskahPath)
        .readAsLinesSync()
        .where((l) => l.startsWith('Perawat:') || l.startsWith('Pasien:'))
        .map((l) => l.substring(l.indexOf(':') + 1).trim())
        .join(' ');

Future<String> _sha(String text) =>
    BpjsResearchArchive.digest(utf8.encode(text));

void main() {
  test('uji langsung rekaman 16, 17, dan 18', () async {
    final assembly = _env('../web/.env')['ASSEMBLYAI_API_KEY']!;
    final googleEnv = _env('../mastra-test/.env');
    final google = googleEnv['GOOGLE_API_KEY']!;
    // Opsional: kunci API Anthropic (bukan langganan Claude Code) di baris
    // ANTHROPIC_API_KEY=... pada mastra-test/.env (di-gitignore).
    final anthropic = googleEnv['ANTHROPIC_API_KEY'];
    final useClaude = anthropic != null && anthropic.isNotEmpty;
    final claudeAsGenerator =
        useClaude && Platform.environment['PA_GENERATOR'] == 'claude';
    BpjsAiCredential cred(String model, String slot) => BpjsAiCredential(
      id: 'gemini',
      label: 'Gemini (uji skrip)',
      format: 'gemini',
      endpoint: 'https://generativelanguage.googleapis.com/v1beta/models',
      model: model,
      apiKey: google,
      rowId: slot,
    );
    BpjsAiCredential claude(String model, String slot) => BpjsAiCredential(
      id: 'anthropic',
      label: 'Claude (uji skrip)',
      format: 'anthropic',
      endpoint: 'https://api.anthropic.com/v1/messages',
      model: model,
      apiKey: anthropic!,
      rowId: slot,
    );
    // Opsional: OPENAI_API_KEY (kunci API platform.openai.com, bukan langganan
    // ChatGPT) dan OPENAI_MODEL pada berkas yang sama.
    final openaiKey = googleEnv['OPENAI_API_KEY'];
    final useOpenAi =
        !useClaude &&
        Platform.environment['PA_PROVIDER'] != 'gemini' &&
        openaiKey != null &&
        openaiKey.isNotEmpty;
    final openaiModel = googleEnv['OPENAI_MODEL'];
    if (useOpenAi && (openaiModel == null || openaiModel.isEmpty)) {
      throw StateError('Isi OPENAI_MODEL di mastra-test/.env.');
    }
    final judgeCred = useClaude
        ? claude('claude-sonnet-5-5', 'skrip-penilai')
        : useOpenAi
        ? BpjsAiCredential(
            id: 'openai',
            label: 'OpenAI (uji skrip)',
            format: 'openai',
            endpoint: 'https://api.openai.com/v1/chat/completions',
            model: openaiModel,
            apiKey: openaiKey,
            rowId: 'skrip-penilai',
          )
        : cred('gemini-3.5-flash', 'skrip-penilai');
    // Pembuat: OPENAI_GEN_MODEL (bila diisi dan memakai OpenAI), Claude Haiku
    // bila PA_GENERATOR=claude, selain itu Gemini flash-lite.
    final openaiGen = googleEnv['OPENAI_GEN_MODEL'];
    final gen = claudeAsGenerator
        ? claude('claude-haiku-5-5', 'skrip-pembuat')
        : (useOpenAi && openaiGen != null && openaiGen.isNotEmpty)
        ? BpjsAiCredential(
            id: 'openai',
            label: 'OpenAI (uji skrip)',
            format: 'openai',
            endpoint: 'https://api.openai.com/v1/chat/completions',
            model: openaiGen,
            apiKey: openaiKey,
            rowId: 'skrip-pembuat',
          )
        : cred(
            Platform.environment['PA_GEN_MODEL'] ?? 'gemini-3.1-flash-lite',
            'skrip-pembuat',
          );
    final suffix = useClaude
        ? '-claude'
        : useOpenAi
        ? '-openai'
        : '';

    final stamp = Platform.environment['PA_STAMP'] ?? '20261110';
    final outRoot = await Directory('../data-penelitian/uji-langsung-$stamp')
        .create(recursive: true);
    final archiveRoot = await Directory('${outRoot.path}/arsip').create();

    final recs = [
      (16, '16-remaja-batuk-tenang'),
      (17, '17-remaja-batuk-kipas-ac'),
      (18, '18-remaja-batuk-jauh-pelan-dialog2'),
    ];
    for (final (number, name) in recs) {
      final sc = PaScenario.of(number);
      final reference = _reference('../docs/PAKET-UJI-PA/naskah-v4/$name.txt');
      final src = File('../audio/wav16k/$name.wav');
      final archive = await BpjsResearchArchive.create(archiveRoot, {
        'recording_code': sc.code,
        'condition': sc.condition,
        'condition_label': BpjsResearchProtocol.conditions[sc.condition],
        'speaker_codes': 'PERAWAT1,${sc.actor}',
        'device': 'Rekaman pengguna (AAC) dikonversi ffmpeg ke WAV 16 kHz mono',
        'distance_cm_reported': null,
        'language_reported': 'Indonesia percakapan',
        'mode': 'koreksi',
        'study_phase': 'pilot',
        'material_id': sc.topic,
        'repetition': 1,
        'scenario_number': number,
        'patient_group': sc.group,
        'topic': sc.topic,
        'protocol_doc': 'Perbandingan-Metode-Word-Error-PA-v4',
        'preprocess_requested': true,
        'recorder_request': {'sumber': 'impor berkas WAV hasil konversi'},
        'notes':
            'Dijalankan skrip uji langsung (bukan layar aplikasi). ACUAN SEMENTARA '
            'DARI NASKAH, bukan transkrip manual dua orang. Kondisi dilaporkan '
            'pengguna, noise belum diukur. Penilai LLM = ${judgeCred.model}, pembuat = '
            '${gen.model}.',
      });
      await src.copy('${archive.directory.path}/audio.wav');
      await archive.append('reference_provisional', {
        'status': 'provisional',
        'sumber': 'naskah dialog fiktif',
        'text': reference,
      });

      // Praproses
      final pre = File('${archive.directory.path}/audio_praproses.wav');
      final watch = Stopwatch()..start();
      final report = await AudioPreprocessor.processFile(src, pre);
      await archive.append('praproses', {
        'status': 'success',
        'elapsed_ms': watch.elapsedMilliseconds,
        'input_file': 'audio.wav',
        'input_sha256': await BpjsResearchArchive.digest(
          await src.readAsBytes(),
        ),
        'output_file': 'audio_praproses.wav',
        'output_sha256': await BpjsResearchArchive.digest(
          await pre.readAsBytes(),
        ),
        'report': report,
      });

      var attemptNo = 0;
      for (final variant in ['raw', 'praproses']) {
        final attempt = 'A${++attemptNo}';
        final file = variant == 'raw'
            ? File('${archive.directory.path}/audio.wav')
            : pre;
        // ignore: avoid_print
        print('[$name/$variant] STT...');
        await archive.append('stt_start', {
          'attempt_id': attempt,
          'status': 'started',
          'audio_variant': variant,
          'request': AssemblyAiService.transcriptionOptions(),
        });
        final w = Stopwatch()..start();
        final stt = await AssemblyAiService.transcribeWithDiarization(
          file,
          apiKey: assembly,
        );
        final raw = stt.plainText;
        final shared = stt.segments
            .map((s) => '${s.speaker}: ${s.text}')
            .join('\n');
        await archive.append('t0_stt', {
          'attempt_id': attempt,
          'audio_variant': variant,
          'status': raw.trim().isEmpty ? 'empty' : 'success',
          'elapsed_ms': w.elapsedMilliseconds,
          'stt_processing_ms': stt.processingMs,
          'audio_duration_ms_provider': stt.audioDurationMs,
          'speakers_detected': stt.speakersDetected,
          'evidence': stt.evidence,
          'plain_text': raw,
          'segments': [
            for (final s in stt.segments)
              {'speaker': s.speaker, 'text': s.text, 'start_ms': s.offsetMs},
          ],
          'shared_input': shared,
          'input_sha256': await _sha(shared),
        });
        final inputHash = await _sha(raw);

        // WER mentah terhadap acuan sementara
        await archive.append('manual_reference_wer', {
          'status': 'scored_provisional',
          'reference': reference,
          'reference_source': 'naskah_sementara',
          'hypothesis_stage': 't0_stt',
          'attempt_id': attempt,
          'audio_variant': variant,
          'input_sha256': inputHash,
          'reviewer_id': 'NASKAH-SEMENTARA',
          ...BpjsResearchProtocol.wer(reference, raw),
        });

        // Fuzzy
        const corrector = FuzzyCorrector();
        final fw = Stopwatch()..start();
        final fuzzy = corrector.correct(raw);
        fw.stop();
        await archive.append('koreksi_fuzzy', {
          'status': 'success',
          'attempt_id': attempt,
          'audio_variant': variant,
          'method_version': FuzzyCorrector.version,
          'threshold': corrector.threshold,
          'lexicon_size': FuzzyCorrector.defaultLexicon.length,
          'elapsed_ms': fw.elapsedMilliseconds,
          'input_sha256': inputHash,
          'changes': fuzzy.changes.map((c) => c.toJson()).toList(),
          'text': fuzzy.text,
        });

        // LLM x3
        final llmTexts = <String>[];
        final llmMs = <int>[];
        final promptHash = await _sha(BpjsAiService.correctionPrompt);
        for (var run = 1; run <= 3; run++) {
          // Server model kadang menolak (HTTP 503 sibuk). Ulangi sampai 3 kali dan
          // catat jumlah percobaan agar tidak tersamar.
          final lw = Stopwatch()..start();
          var attempts = 0;
          String? text;
          while (attempts < 3 && text == null) {
            attempts++;
            text = await BpjsAiService.correctTranscript(
              credential: gen,
              transcriptText: raw,
            );
            if (text == null && attempts < 3) {
              await Future<void>.delayed(Duration(seconds: 6 * attempts));
            }
          }
          lw.stop();
          await archive.append('koreksi_llm', {
            'status': text == null ? 'failed_or_rejected' : 'success',
            'attempt_id': attempt,
            'audio_variant': variant,
            'run': run,
            'attempts': attempts,
            'provider': gen.id,
            'credential_slot_id': gen.rowId,
            'model': gen.model,
            'format': gen.format,
            'sampling': 'provider_default',
            'prompt_version': BpjsAiService.correctionPromptVersion,
            'prompt_sha256': promptHash,
            'input_sha256': inputHash,
            'elapsed_ms': lw.elapsedMilliseconds,
            'text': text,
          });
          if (text != null) {
            llmTexts.add(text);
            llmMs.add(lw.elapsedMilliseconds);
          }
        }

        // Metrik koreksi
        Map<String, dynamic> row(String t) => {
          ...BpjsResearchProtocol.wer(reference, t),
          'dampak': CorrectionImpact.compute(reference, raw, t).toJson(),
        };
        await archive.append('koreksi_metrik', {
          'status': 'scored_provisional',
          'attempt_id': attempt,
          'audio_variant': variant,
          'reviewer_id': 'NASKAH-SEMENTARA',
          'input_sha256': inputHash,
          'kondisi': {
            'mentah': BpjsResearchProtocol.wer(reference, raw),
            'fuzzy': row(fuzzy.text),
            if (llmTexts.isNotEmpty) 'llm': [for (final t in llmTexts) row(t)],
          },
          'llm_konsistensi_wer_antar_pemanggilan_persen':
              CorrectionImpact.consistencyWerPercent(llmTexts),
          'waktu_tambahan_ms': {'fuzzy': fw.elapsedMilliseconds, 'llm': llmMs},
          'catatan': 'Acuan sementara dari naskah; bukan transkrip manual.',
        });

        // Dokumentasi dari tiga masukan
        final inputs = <String, String>{
          'mentah': raw,
          'fuzzy': fuzzy.text,
          if (llmTexts.isNotEmpty) 'llm_1': llmTexts.first,
        };
        final docs = <String, Map<String, dynamic>>{};
        for (final e in inputs.entries) {
          // ignore: avoid_print
          print('[$name/$variant] dokumentasi dari ${e.key}...');
          final dw = Stopwatch()..start();
          bool okFive(Map<String, dynamic>? f) =>
              f != null &&
              BpjsResearchProtocol.fields.every((k) => f[k] is String) &&
              f.keys.every(BpjsResearchProtocol.fields.contains);
          var docTry = 0;
          Map<String, dynamic>? five;
          while (docTry < 3 && !okFive(five)) {
            docTry++;
            five = await BpjsAiService.generateDocumentation(
              credential: gen,
              transcriptText: e.value,
            );
            if (!okFive(five) && docTry < 3) {
              await Future<void>.delayed(Duration(seconds: 6 * docTry));
            }
          }
          final valid = okFive(five);
          var pkTry = 0;
          Map<String, dynamic>? pk;
          while (pkTry < 3 && pk == null) {
            pkTry++;
            pk = await BpjsAiService.generatePengkajian(
              credential: gen,
              transcriptText: e.value,
            );
            if (pk == null && pkTry < 3) {
              await Future<void>.delayed(Duration(seconds: 6 * pkTry));
            }
          }
          dw.stop();
          final conf = pk == null
              ? null
              : PengkajianFormat.conformity({...?five, ...pk}, e.value);
          docs[e.key] = {'lima': five, 'pk': pk};
          await archive.append('dokumentasi_koreksi', {
            'status': valid && pk != null ? 'success' : 'incomplete_or_failed',
            'input_label': e.key,
            'percobaan_lima_kolom': docTry,
            'percobaan_pengkajian': pkTry,
            'attempt_id': attempt,
            'audio_variant': variant,
            'input_sha256': await _sha(e.value),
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
            'konformitas': conf,
          });
        }

        // LLM-as-judge (pembuat flash, penilai pro)
        Future<void> judge(String target, String kind, String cand) async {
          if (Platform.environment['PA_SKIP_JUDGE'] == '1') return;
          // Batas tier gratis penilai: 5 permintaan/menit.
          if (judgeCred.format == 'gemini') {
            await Future<void>.delayed(const Duration(seconds: 13));
          }
          final jw = Stopwatch()..start();
          final r = await BpjsAiService.judge(
            credential: judgeCred,
            kind: kind,
            source: reference,
            candidate: cand,
          );
          await archive.append('judge_$kind', {
            'status': r == null ? 'failed_or_invalid' : 'success',
            'target': target,
            'attempt_id': attempt,
            'audio_variant': variant,
            'rubric_version': BpjsAiService.judgeRubricVersion,
            'prompt_sha256': await _sha(BpjsAiService.judgePrompts[kind]!),
            'judge_provider': judgeCred.id,
            'judge_slot_id': judgeCred.rowId,
            'judge_model': judgeCred.model,
            'same_slot_as_generator': judgeCred.rowId == gen.rowId,
            'source_of_truth': 'referensi_sementara_naskah',
            'supplementary': true,
            'elapsed_ms': jw.elapsedMilliseconds,
            'candidate_sha256': await _sha(cand),
            ...?r,
          });
        }

        // ignore: avoid_print
        print('[$name/$variant] judge...');
        await judge('fuzzy', 'koreksi', fuzzy.text);
        for (final (i, t) in llmTexts.indexed) {
          await judge('llm_${i + 1}', 'koreksi', t);
        }
        for (final e in docs.entries) {
          String flat(Map? m) =>
              (m ?? {}).entries.map((x) => '${x.key}: ${x.value}').join('\n');
          if (e.value['lima'] != null) {
            await judge(
              'dok_${e.key}',
              'dokumentasi',
              flat(e.value['lima'] as Map),
            );
          }
          if (e.value['pk'] != null) {
            await judge(
              'pengkajian_${e.key}',
              'pengkajian',
              flat(e.value['pk'] as Map),
            );
          }
        }
      }
      final files = await archive.export(
        Directory('${outRoot.path}/ekspor/${archive.id}'),
      );
      // ignore: avoid_print
      print('[$name] ekspor: ${files.map((f) => f.path).join(', ')}');
    }
  }, timeout: const Timeout(Duration(minutes: 45)));
}
