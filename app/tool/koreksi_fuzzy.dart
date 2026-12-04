// Koreksi fuzzy_v3 (kode yang sama dengan aplikasi) untuk uji offline.
//   dart run tool/koreksi_fuzzy.dart masuk.json keluar.json [config.json]
// config.json (opsional, untuk Fuzzy TERLATIH): {"threshold": 0.82, "lexicon_tambahan": ["kata", ...]}
// masuk.json: {"id": "teks STT", ...}  keluar.json: {"id": {"teks": ..., "ms": ..., "perubahan": [...]}}
import 'dart:convert';
import 'dart:io';

import 'package:ai_hub/services/bpjs_correction.dart';

void main(List<String> args) {
  if (args.length < 2) {
    stderr.writeln('Pemakaian: koreksi_fuzzy masuk.json keluar.json');
    exit(64);
  }
  final input = jsonDecode(File(args[0]).readAsStringSync()) as Map<String, dynamic>;
  var corrector = const FuzzyCorrector();
  if (args.length >= 3) {
    final cfg = jsonDecode(File(args[2]).readAsStringSync()) as Map<String, dynamic>;
    final extra = ((cfg['lexicon_tambahan'] ?? const []) as List).cast<String>();
    corrector = FuzzyCorrector(
      threshold: (cfg['threshold'] as num?)?.toDouble() ?? 0.82,
      lexicon: {...FuzzyCorrector.defaultLexicon, ...extra},
    );
  }
  final out = <String, dynamic>{};
  input.forEach((id, text) {
    final sw = Stopwatch()..start();
    final r = corrector.correct(text as String);
    sw.stop();
    out[id] = {
      'teks': r.text,
      'ms': sw.elapsedMicroseconds / 1000,
      'perubahan': r.changes.map((c) => c.toJson()).toList(),
    };
  });
  File(args[1]).writeAsStringSync(jsonEncode(out));
  stdout.writeln('${out.length} teks dikoreksi (${FuzzyCorrector.version})');
}
