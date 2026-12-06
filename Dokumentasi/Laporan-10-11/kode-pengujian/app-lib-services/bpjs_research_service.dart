import 'dart:convert';
import 'dart:io';
import 'dart:math';

import 'package:cryptography/cryptography.dart';

/// Private, append-only evidence. One directory per recording, including failures.
/// The screen passes an account-scoped application-support directory.
class BpjsResearchArchive {
  BpjsResearchArchive(this.directory);
  final Directory directory;
  int _sequence = 0;

  static Future<String> digest(List<int> bytes) async =>
      (await Sha256().hash(bytes)).bytes
          .map((b) => b.toRadixString(16).padLeft(2, '0'))
          .join();

  static Future<Directory> ownerRoot(Directory support, String userId) async {
    final owner = await digest(utf8.encode(userId));
    return Directory('${support.path}/bpjs_research/$owner')
        .create(recursive: true);
  }

  static Future<BpjsResearchArchive> create(
    Directory root,
    Map<String, dynamic> metadata,
  ) async {
    final nonce = Random.secure().nextInt(0x7fffffff).toRadixString(16);
    final dir = await Directory(
      '${root.path}/${DateTime.now().toUtc().microsecondsSinceEpoch}_$nonce',
    ).create();
    final archive = BpjsResearchArchive(dir);
    await archive.append('session', {
      'schema_version': 1,
      'protocol': 'PA-BPJS-2026-10-22-v2',
      'source_revision': const String.fromEnvironment(
        'PA_SOURCE_REVISION',
        defaultValue: 'tidak_disematkan',
      ),
      'platform': Platform.operatingSystem,
      'os_version': Platform.operatingSystemVersion,
      ...metadata,
    });
    return archive;
  }

  String get audioPath => '${directory.path}/audio.m4a';
  String get id => directory.uri.pathSegments.where((s) => s.isNotEmpty).last;

  Future<void> append(String stage, Map<String, dynamic> data) async {
    if (!RegExp(r'^[a-z0-9_]+$').hasMatch(stage)) {
      throw ArgumentError('Tahap tidak valid');
    }
    // Unique timestamp/nonce avoids replacing evidence, even after reopening.
    final name =
        '${DateTime.now().toUtc().microsecondsSinceEpoch}_${_sequence++}_$stage.json';
    final file = File('${directory.path}/$name.pending');
    await file.writeAsString(
      jsonEncode({
        'stage': stage,
        'at_utc': DateTime.now().toUtc().toIso8601String(),
        'data': data,
      }),
      flush: true,
    );
    await file.rename('${directory.path}/$name');
  }

  Future<List<Map<String, dynamic>>> events() async {
    final files = await directory
        .list()
        .where((f) => f is File && f.path.endsWith('.json'))
        .cast<File>()
        .toList();
    files.sort((a, b) => a.path.compareTo(b.path));
    final result = <Map<String, dynamic>>[];
    for (final file in files) {
      result.add(jsonDecode(await file.readAsString()) as Map<String, dynamic>);
    }
    return result;
  }

  /// Exports copies to a caller-provided temporary directory. Source stays intact.
  Future<List<File>> export(Directory destination) async {
    await destination.create(recursive: true);
    final history = await events();
    final json = File('${destination.path}/$id-data.json');
    await json.writeAsString(
      const JsonEncoder.withIndent('  ')
          .convert({'archive_id': id, 'events': history}),
      flush: true,
    );
    final csv = File('${destination.path}/$id-tahapan.csv');
    await csv.writeAsString(stageCsv(history), flush: true);
    final files = [json, csv];
    await for (final item in directory.list()) {
      if (item is File && item.uri.pathSegments.last.startsWith('audio')) {
        // audio.<ext> tetap bernama $id-audio.<ext>; audio_praproses.wav
        // diberi nama sendiri supaya tidak menimpa audio asli.
        files.add(
          await item.copy(
            '${destination.path}/$id-${item.uri.pathSegments.last}',
          ),
        );
      }
    }
    return files;
  }

  static String stageCsv(List<Map<String, dynamic>> events) {
    String cell(Object? value) {
      var s = value?.toString() ?? '';
      if (RegExp(r'^[=+\-@\t\r]').hasMatch(s)) s = "'$s";
      return '"${s.replaceAll('"', '""')}"';
    }

    final rows = <List<Object?>>[
      [
        'stage',
        'at_utc',
        'status',
        'attempt_id',
        'elapsed_ms',
        'reviewer_id',
        'input_sha256',
      ],
      for (final e in events)
        [
          e['stage'],
          e['at_utc'],
          e['data']['status'],
          e['data']['attempt_id'],
          e['data']['elapsed_ms'],
          e['data']['reviewer_id'],
          e['data']['input_sha256'],
        ],
    ];
    return '${rows.map((row) => row.map(cell).join(',')).join('\r\n')}\r\n';
  }
}

class BpjsResearchProtocol {
  static const fields = [
    'ringkasan',
    'keluhan_utama',
    'durasi_gejala',
    'riwayat_kesehatan',
    'hasil_anamnesis',
  ];
  static const conditions = {
    'C0': 'Tenang, 50 cm, suara biasa',
    'C1': 'Kipas/AC, posisi sama dengan C0',
    'C2': 'Jauh 100 cm + suara pelan (gabungan)',
    'B0': 'Acuan kalimat normal',
    'TL': 'Tempo lambat',
    'TC': 'Tempo cepat',
    'VL': 'Volume pelan, jarak tetap',
    'PE': 'Penekanan/intonasi',
    'BI': 'Indonesia percakapan',
    'JI': 'Campur Jawa–Indonesia',
    'J100': 'Jarak 100 cm, suara biasa',
    'D1': 'Percakapan sekitar 1 menit',
    'D3': 'Percakapan sekitar 3 menit',
    'D5': 'Percakapan sekitar 5 menit',
    'OV': 'Tumpang tindih',
    'PA': 'Jeda/pengulangan',
    'N15': 'Noise sintetis SNR 15 dB (berkas disiapkan)',
    'N10': 'Noise sintetis SNR 10 dB (berkas disiapkan)',
  };

  static List<String> words(String text) => text
      .toLowerCase()
      .split(RegExp(r'[^\p{L}\p{N}_]+', unicode: true))
      .where((w) => w.isNotEmpty)
      .toList();

  /// Lexical WER only. No synonym, number or language translation normalization.
  static Map<String, dynamic> wer(String reference, String hypothesis) {
    final ref = words(reference), hyp = words(hypothesis);
    if (ref.isEmpty) {
      return {
        'N': 0,
        'S': null,
        'D': null,
        'I': hyp.length,
        'WER_persen': null,
      };
    }
    var prev = [
      for (var j = 0; j <= hyp.length; j++) (cost: j, s: 0, d: 0, i: j),
    ];
    for (var n = 1; n <= ref.length; n++) {
      final next = [(cost: n, s: 0, d: n, i: 0)];
      for (var j = 1; j <= hyp.length; j++) {
        if (ref[n - 1] == hyp[j - 1]) {
          next.add(prev[j - 1]);
          continue;
        }
        final a = prev[j - 1], b = prev[j], c = next[j - 1];
        var best = (cost: a.cost + 1, s: a.s + 1, d: a.d, i: a.i);
        if (b.cost + 1 < best.cost) {
          best = (cost: b.cost + 1, s: b.s, d: b.d + 1, i: b.i);
        }
        if (c.cost + 1 < best.cost) {
          best = (cost: c.cost + 1, s: c.s, d: c.d, i: c.i + 1);
        }
        next.add(best);
      }
      prev = next;
    }
    final result = prev.last;
    return {
      'N': ref.length,
      'S': result.s,
      'D': result.d,
      'I': result.i,
      'WER_persen': 100 * result.cost / ref.length,
      'normalisasi': 'lowercase_unicode_words_v1',
    };
  }
}
