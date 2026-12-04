import 'dart:convert';
import 'dart:io';

import 'package:ai_hub/services/bpjs_document.dart';
import 'package:ai_hub/services/bpjs_laporan_pdf.dart';
import 'package:ai_hub/services/bpjs_service.dart';
import 'package:ai_hub/services/serial_queue.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  final input = jsonDecode(
    File('test/fixtures/dokumen_masukan.json').readAsStringSync(),
  ) as Map<String, dynamic>;
  List<DocBlock> blocks() => BpjsDocument.build(
    dokterNama: input['dokterNama'] as String,
    dokterInstansi: input['dokterInstansi'] as String,
    pasienNama: input['pasienNama'] as String,
    tanggal: input['tanggal'] as String,
    structured: input['structured'] as Map<String, dynamic>,
    transcript: [
      for (final t in input['transcript'] as List)
        Map<String, String>.from(t as Map),
    ],
    processLines: BpjsExport.comparisonLines(
      input['comparison'] as Map<String, dynamic>,
    ),
  );

  test('teks dokumen sama persis dengan versi web (berkas acuan bersama)', () {
    final expected = File('test/fixtures/dokumen_acuan.txt')
        .readAsStringSync()
        .replaceAll('\r\n', '\n');
    expect(
      BpjsDocument.toPlainText(blocks()).replaceAll('\r\n', '\n'),
      expected,
    );
  });

  test('PDF dan DOCX terbentuk dari susunan yang sama', () async {
    Future<int> size(
      Future<List<int>> Function({
        required String dokterNama,
        String? dokterInstansi,
        required String pasienNama,
        required DateTime createdAt,
        required Map<String, dynamic> structured,
        required List<Map<String, String>> transcript,
        Map<String, dynamic>? comparison,
      })
      build,
    ) async => (await build(
      dokterNama: 'dr. Contoh',
      pasienNama: 'Pasien Uji',
      createdAt: DateTime.utc(2026, 11, 29),
      structured: input['structured'] as Map<String, dynamic>,
      transcript: [
        // Percakapan panjang harus terpotong ke beberapa halaman tanpa galat.
        for (var i = 0; i < 150; i++)
          {'speaker': 'pasien', 'text': 'Baris percakapan nomor $i.'},
      ],
    )).length;
    expect(await size(BpjsExport.buildPdf), greaterThan(1000));
    expect(await size(BpjsExport.buildDocx), greaterThan(1000));
  });

  test('penyedia pertama gagal, penyedia berikutnya dipakai', () async {
    BpjsAiCredential cred(String id) => BpjsAiCredential(
      id: id,
      label: id,
      format: 'openai',
      endpoint: 'https://contoh.test',
      model: null,
      apiKey: 'kunci-uji',
    );
    final tried = <String>[];
    final out = await BpjsAiService.generateWithFallback(
      [cred('a'), cred('b'), cred('c')],
      'transkrip',
      generate: (c) async {
        tried.add(c.id);
        return c.id == 'a' ? null : {'ringkasan': 'R'};
      },
    );
    expect(out!.$1.id, 'b');
    expect(tried, ['a', 'b']);
    expect(
      await BpjsAiService.generateWithFallback(const [], 'transkrip'),
      isNull,
    );
  });

  test(
    'daftar data subjektif yang sangat panjang tetap bisa dijadikan PDF',
    () async {
      final bytes = await BpjsExport.buildPdf(
        dokterNama: 'dr. Contoh',
        pasienNama: 'Pasien Uji',
        createdAt: DateTime.utc(2026, 11, 29),
        structured: {
          'pk_data_subjektif': [
            for (var i = 0; i < 150; i++) '- Pernyataan fiktif nomor $i',
          ].join('\n'),
        },
        transcript: const [],
      );
      expect(bytes.length, greaterThan(1000));
    },
  );

  test(
    'laporan perawat: PDF formulir terisi, kosong, dan daftar panjang',
    () async {
      Future<int> size(Map<String, dynamic> structured) async =>
          (await BpjsLaporanPdf.build(
            pasienNama: 'Pasien Uji',
            structured: structured,
            transcript: [
              for (var i = 0; i < 120; i++)
                {'speaker': 'pasien', 'text': 'Baris fiktif $i.'},
            ],
          )).length;
      expect(
        await size(input['structured'] as Map<String, dynamic>),
        greaterThan(1000),
      );
      expect(await size({'ringkasan': 'R'}), greaterThan(1000));
      final many = List.generate(
        150,
        (i) => '- Pernyataan $i',
      ).join(String.fromCharCode(10));
      expect(await size({'pk_data_subjektif': many}), greaterThan(1000));
    },
  );

  group('antrean penyimpanan', () {
    test('kunci sama berjalan berurutan, tidak saling menyela', () async {
      final queue = SerialQueue();
      final log = <String>[];
      Future<void> write(String name) => queue.run('sesi', () async {
        log.add('hapus $name');
        await Future<void>.delayed(const Duration(milliseconds: 5));
        log.add('tulis $name');
      });
      await Future.wait([write('A'), write('B')]);
      expect(log, ['hapus A', 'tulis A', 'hapus B', 'tulis B']);
    });

    test('kegagalan tidak memacetkan antrean', () async {
      final queue = SerialQueue();
      final first = queue.run<void>('s', () async => throw StateError('gagal'));
      final second = queue.run('s', () async => 2);
      await expectLater(first, throwsStateError);
      expect(await second, 2);
    });
  });
}
