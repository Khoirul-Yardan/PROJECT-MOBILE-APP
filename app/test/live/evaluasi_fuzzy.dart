// Evaluasi OFFLINE fuzzy v1 vs v2 (tanpa API) pada transkrip STT yang sudah
// tersimpan, plus dua pagar salah-ganti pada teks yang BENAR.
//
//   cd app && flutter test test/live/evaluasi_fuzzy.dart
//
// Rekaman 17 dan 18 dipakai sebagai set LATIHAN untuk menyetel v2; hasil di
// sini TIDAK sah sebagai pengujian fuzzy v2 (tidak independen).
import 'dart:convert';
import 'dart:io';

import 'package:ai_hub/services/bpjs_correction.dart';
import 'package:ai_hub/services/bpjs_research_service.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('evaluasi fuzzy v1 vs v2', () async {
    final v1 = FuzzyCorrector.v1();
    const v2 = FuzzyCorrector();
    final out = StringBuffer();

    final dirs = Directory('../data-penelitian/uji-langsung-20261105/ekspor')
        .listSync()
        .whereType<Directory>();
    for (final dir in dirs) {
      final f = dir.listSync().whereType<File>().firstWhere(
        (x) => x.path.endsWith('-data.json'),
      );
      final events =
          (jsonDecode(f.readAsStringSync()) as Map)['events'] as List;
      final meta = events.firstWhere((e) => e['stage'] == 'session')['data'];
      final ref =
          events.firstWhere(
                (e) => e['stage'] == 'reference_provisional',
              )['data']['text']
              as String;
      for (final e in events.where((e) => e['stage'] == 't0_stt')) {
        final raw = e['data']['plain_text'] as String;
        final r1 = v1.correct(raw), r2 = v2.correct(raw);
        final w0 = BpjsResearchProtocol.wer(ref, raw)['WER_persen'] as num;
        final w1 = BpjsResearchProtocol.wer(ref, r1.text)['WER_persen'] as num;
        final w2 = BpjsResearchProtocol.wer(ref, r2.text)['WER_persen'] as num;
        final i2 = CorrectionImpact.compute(ref, raw, r2.text);
        out.writeln(
          'REK ${meta['scenario_number']} ${e['data']['audio_variant']}: '
          'mentah ${w0.toStringAsFixed(2)}% | v1 ${w1.toStringAsFixed(2)}% '
          '(${r1.changes.length} ubah) | v2 ${w2.toStringAsFixed(2)}% '
          '(${r2.changes.length} ubah; benar>salah ${i2.correctToWrong}, '
          'salah>benar ${i2.wrongToCorrect})',
        );
        for (final c in r2.changes) {
          out.writeln(
            '    v2: ${c.from} -> ${c.to} (${c.similarity.toStringAsFixed(2)})',
          );
        }
      }
      // Pagar 1: teks acuan (benar) tidak boleh berubah.
      final fp = v2.correct(ref);
      out.writeln(
        'PAGAR1 teks benar rek ${meta['scenario_number']}: v2 mengubah '
        '${fp.changes.length} kata ${fp.changes.map((c) => '${c.from}->${c.to}').toList()}',
      );
    }

    // Pagar 2: teks Indonesia lain di repo (dokumen), hitung salah-ganti.
    final corpusFiles = [
      ...Directory('../docs').listSync(recursive: false).whereType<File>(),
      ...Directory('../PRD').listSync().whereType<File>(),
    ].where((f) => f.path.endsWith('.md'));
    var words = 0;
    var v1Total = 0;
    final changed = <String, int>{};
    for (final f in corpusFiles) {
      final text = f
          .readAsStringSync()
          .replaceAll(RegExp(r'```[\s\S]*?```'), ' ')
          .replaceAll(RegExp(r'https?://\S+'), ' ');
      words += BpjsResearchProtocol.words(text).length;
      v1Total += v1.correct(text).changes.length;
      for (final c in v2.correct(text).changes) {
        changed['${c.from}->${c.to}'] =
            (changed['${c.from}->${c.to}'] ?? 0) + 1;
      }
    }
    out.writeln('PAGAR2 pembanding v1: mengubah $v1Total kata');
    final total = changed.values.fold<int>(0, (a, b) => a + b);
    out.writeln(
      'PAGAR2 korpus dokumen: $words kata, v2 mengubah $total '
      '(${(1000 * total / words).toStringAsFixed(2)} per 1000 kata)',
    );
    final top = changed.entries.toList()
      ..sort((a, b) => b.value.compareTo(a.value));
    for (final e in top.take(40)) {
      out.writeln('    ${e.key} x${e.value}');
    }
    // Pagar 3: korpus TERPISAH yang tidak dipakai menyetel (dokumen pengkajian).
    final held = Directory('../Dokumentasi')
        .listSync(recursive: true)
        .whereType<File>()
        .where((f) => f.path.endsWith('.md') && !f.path.contains('arsip'));
    var hw = 0, h1 = 0;
    final hc = <String, int>{};
    for (final f in held) {
      final text = f
          .readAsStringSync()
          .replaceAll(RegExp(r'```[\s\S]*?```'), ' ')
          .replaceAll(RegExp(r'https?://\S+'), ' ');
      hw += BpjsResearchProtocol.words(text).length;
      h1 += v1.correct(text).changes.length;
      for (final c in v2.correct(text).changes) {
        hc['${c.from}->${c.to}'] = (hc['${c.from}->${c.to}'] ?? 0) + 1;
      }
    }
    final ht = hc.values.fold<int>(0, (a, b) => a + b);
    out.writeln(
      'PAGAR3 korpus terpisah: $hw kata, v1 mengubah $h1, v2 mengubah $ht',
    );
    final htop = hc.entries.toList()
      ..sort((a, b) => b.value.compareTo(a.value));
    for (final e in htop.take(40)) {
      out.writeln('    H ${e.key} x${e.value}');
    }
    // ignore: avoid_print
    print(out);
  }, timeout: const Timeout(Duration(minutes: 5)));
}
