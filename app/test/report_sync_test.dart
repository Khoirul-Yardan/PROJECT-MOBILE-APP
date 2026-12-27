import 'dart:io';
import 'dart:convert';

import 'package:ai_hub/screens/anamnesis_terpandu_screen.dart';
import 'package:ai_hub/services/bpjs_service.dart';
import 'package:ai_hub/services/report_references.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('AI melengkapi JSON parsial tanpa menimpa jawaban awal', () async {
    var calls = 0;
    final result = await BpjsAiService.productionAssessment(
      'perawat: Keluhan?\npasien: Mual, sulit tidur.',
      (prompt) async {
        if (++calls == 1) {
          return '{"pk_keluhan_utama":"Mual","pola_nutrisi":"Perawat: Makan?"}';
        }
        expect(prompt, contains('pola_nutrisi'));
        return '{"keluhan_utama":"Lain","pola_istirahat_tidur":"Sulit tidur"}';
      },
    );
    expect(calls, 2);
    expect(result?['pk_keluhan_utama'], 'Mual');
    expect(result?['pk_pola_istirahat_tidur'], 'Sulit tidur');
    expect(result?['pk_pola_nutrisi'], startsWith('Belum tersusun'));
  });

  test('Pengkajian AI melengkapi draf tanpa mengganti jawaban atau menambah diagnosis', () {
    final draft = guidedReport(
      {'pk_pola_nutrisi': 'Porsi berkurang'},
      null,
      assessment: {
        'pk_pola_nutrisi': 'Normal',
        'pk_data_subjektif': 'Porsi berkurang',
        'diagnosis': 'contoh',
      },
    );
    expect(draft['pk_pola_nutrisi'], 'Porsi berkurang');
    expect(draft['pk_data_subjektif'], 'Porsi berkurang');
    expect(draft.containsKey('diagnosis'), isFalse);
  });

  test(
    'Kuota habis, ringkasan dan pengkajian menggunakan rujukan identik',
    () async {
      final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
      addTearDown(() => server.close(force: true));
      final prompts = <String>[];
      server.listen((request) async {
        final data = jsonDecode(await utf8.decoder.bind(request).join());
        prompts.add(data['messages'][0]['content'] as String);
        if (request.uri.path == '/utama') {
          request.response.statusCode = 429;
        } else {
          request.response.write(
            jsonEncode({
              'choices': [
                {
                  'message': {
                    'content': jsonEncode({
                      'ringkasan': 'Contoh',
                      'keluhan_utama': 'A',
                      'durasi_gejala': 'B',
                      'riwayat_kesehatan': 'C',
                      'hasil_anamnesis': 'D',
                    }),
                  },
                },
              ],
            }),
          );
        }
        await request.response.close();
      });
      final credentials = [
        for (final id in ['utama', 'cadangan'])
          BpjsAiCredential(
            id: id,
            label: id,
            format: 'openai',
            endpoint: 'http://127.0.0.1:${server.port}/$id',
            model: id,
            apiKey: 'simulasi',
          ),
      ];
      final refs = ReportReferences.build('simulasi', []);
      final five = await BpjsAiService.generateWithFallback(
        credentials,
        'simulasi',
        references: refs,
      );
      final assessment = await BpjsAiService.assessmentWithFallback(
        credentials,
        'simulasi',
        refs,
      );
      expect(five?.$1.id, 'cadangan');
      expect(assessment?.$1.id, 'cadangan');
      expect(prompts.length, 5);
      expect(prompts.last, contains('pola_nutrisi'));
      expect(prompts.every((p) => p.endsWith(refs.context)), true);
    },
  );
  test('Jawaban akhir masuk ke pengkajian tanpa AI', () {
    final draft = guidedReport({
      'keluhan_utama': 'Contoh',
      'alergi': 'Tidak tahu',
      'pk_pola_nutrisi': 'Dua kali',
      'pk_pola_aktivitas': '',
    }, null);
    expect(draft['pk_pola_nutrisi'], 'Dua kali');
    expect(draft['pk_keluhan_utama'], 'Contoh');
    expect(draft['pk_data_subjektif'], contains('Dua kali'));
    expect(draft['pk_belum_tergali'], contains('ALERGI'));
    expect(draft['pk_pola_aktivitas'], isEmpty);
  });
  test('Balasan mentah tidak masuk ringkasan produksi', () {
    expect(BpjsAiService.parseReport('dialog', 'dialog'), isNull);
    expect(BpjsAiService.parseReport('{"ringkasan":"tes"}', 'dialog'), isNull);
    final parsed = BpjsAiService.parseReport(
      '{"ringkasan":"Contoh","keluhan_utama":"A","durasi_gejala":"B","riwayat_kesehatan":"C","hasil_anamnesis":"D","diagnosis":"X"}',
      'dialog',
    );
    expect(parsed?.length, 5);
    expect(parsed?.containsKey('diagnosis'), false);
  });
  test(
    'RAG bawaan tersedia saat gagal terhubung, tanpa data pasien dalam audit',
    () {
      final refs = ReportReferences.build('TOKEN_SIMULASI', [], offline: true);
      expect(refs.context, contains('ICD-10'));
      expect(refs.audit['rag_sources'], isNotEmpty);
      expect(refs.audit.toString(), isNot(contains('TOKEN_SIMULASI')));
    },
  );
}
