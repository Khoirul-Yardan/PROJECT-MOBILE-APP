import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:ai_hub/services/bpjs_rag.dart';

void main() {
  test('kueri nyeri menemukan panduan PQRST', () {
    final hits = BpjsRag.search('pasien mengeluh nyeri dada seperti tertusuk, skala nyeri 6');
    expect(hits, isNotEmpty);
    expect(hits.first.docId, 'seed-nyeri');
  });

  test('kueri tak relevan tidak menghasilkan kutipan', () {
    expect(BpjsRag.search('zzz qqq'), isEmpty);
    expect(BpjsRag.contextFor([]), '');
  });

  test('konteks memuat label sumber dan pagar isi dari transkrip', () {
    final ctx = BpjsRag.contextFor(BpjsRag.search('nyeri kepala sejak kemarin'));
    expect(ctx, contains('[S1]'));
    expect(ctx, contains('TETAP hanya dari transkrip'));
  });

  test('hasil pengambilan sama dengan versi web (acuan bersama)', () {
    final cases =
        jsonDecode(File('test/fixtures/rag_acuan.json').readAsStringSync())
            as List;
    for (final c in cases) {
      final query = (c as List)[0] as String;
      expect(
        BpjsRag.search(query).map((h) => h.docId).toList(),
        c[1],
        reason: query,
      );
    }
  });
}
