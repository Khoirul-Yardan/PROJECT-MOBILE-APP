// Praproses satu berkas WAV PCM16 dengan algoritma yang sama dengan aplikasi.
//   dart run tool/praproses_audio.dart masuk.wav keluar.wav
// (jalankan dari folder app: dart run tool/praproses_audio.dart ...)
import 'dart:convert';
import 'dart:io';

import 'package:ai_hub/services/audio_preprocess.dart';

Future<void> main(List<String> args) async {
  if (args.length < 2) {
    stderr.writeln(
      'Pemakaian: dart run tool/praproses_audio.dart masuk.wav keluar.wav',
    );
    exit(64);
  }
  final report = await AudioPreprocessor.processFile(
    File(args[0]),
    File(args[1]),
  );
  stdout.writeln(const JsonEncoder.withIndent('  ').convert(report));
}
