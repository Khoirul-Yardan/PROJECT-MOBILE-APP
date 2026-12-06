import 'dart:convert';

import 'package:ai_hub/services/bpjs_service.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

void main() {
  for (final endpoint in [
    'https://generativelanguage.googleapis.com/v1beta/models',
    'https://generativelanguage.googleapis.com/v1beta/models/',
    'https://generativelanguage.googleapis.com/v1beta/models/gemini-test:generateContent',
  ]) {
    test('Gemini native handles stored endpoint $endpoint', () async {
      final draft = {
        'ringkasan': 'Contoh fiktif',
        'keluhan_utama': 'Batuk',
        'durasi_gejala': 'Dua hari',
        'riwayat_kesehatan': 'Tidak disebutkan',
        'hasil_anamnesis': 'Belum lengkap',
      };
      final client = MockClient((request) async {
        expect(request.url.path, '/v1beta/models/gemini-test:generateContent');
        expect(request.url.queryParameters.containsKey('key'), isFalse);
        expect(request.headers['x-goog-api-key'], 'synthetic-test-key');
        final payload = jsonDecode(request.body) as Map;
        expect(
          payload['systemInstruction']['parts'][0]['text'],
          BpjsAiService.documentationPrompt,
        );
        expect(payload['contents'][0]['parts'][0]['text'], 'Contoh fiktif');
        return http.Response(
          jsonEncode({
            'candidates': [
              {
                'content': {
                  'parts': [
                    {'text': jsonEncode(draft)},
                  ],
                },
              },
            ],
          }),
          200,
        );
      });
      final result = await http.runWithClient(
        () => BpjsAiService.generateDocumentation(
          credential: BpjsAiCredential(
            id: 'gemini',
            label: 'Gemini',
            format: 'gemini',
            endpoint: endpoint,
            model: 'gemini-test',
            apiKey: 'synthetic-test-key',
          ),
          transcriptText: 'Contoh fiktif',
        ),
        () => client,
      );
      expect(result, draft);
    });
  }

  test(
    'Gemini: jawaban terbelah dua bagian digabung, bagian thought dilewati',
    () {
      final text = BpjsAiService.geminiText({
        'candidates': [
          {
            'content': {
              'parts': [
                {'text': '{"keluhan_utama": "Batu'},
                {'text': 'k", "durasi": "6 hari"}', 'thoughtSignature': 'x'},
                {'text': 'ringkasan pikiran', 'thought': true},
              ],
            },
          },
        ],
      });
      expect(text, '{"keluhan_utama": "Batuk", "durasi": "6 hari"}');
      expect(BpjsAiService.geminiText({'candidates': []}), isNull);
    },
  );
}
