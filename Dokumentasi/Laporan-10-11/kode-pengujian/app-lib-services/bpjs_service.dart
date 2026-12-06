import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:cryptography/cryptography.dart';
import 'package:flutter/foundation.dart' show visibleForTesting;
import 'package:docx_creator/docx_creator.dart';
import 'package:http/http.dart' as http;
import 'package:path_provider/path_provider.dart';
import 'package:pdf/widgets.dart' as pw;
import 'package:share_plus/share_plus.dart';

import 'bpjs_format.dart';
import 'supabase_service.dart';

/// Decrypts an `api_credentials` row the same way web/public/credentials.js
/// encrypted it (PBKDF2-SHA256 → AES-GCM-256), so Bot BPJS can call the
/// nurse's already-connected AI provider/agent natively without a second
/// "paste your key again" step. Mirrors that file byte-for-byte: same
/// pepper/salt/iteration count, so a key saved from the web Settings page
/// decrypts correctly here and vice versa.
class _CredentialCrypto {
  static const _pepper = 'aihub-credentials-v1';
  static const _salt = 'ai-hub-static-salt';

  static Future<SecretKey> _deriveKey(String uid) async {
    final pbkdf2 = Pbkdf2(
      macAlgorithm: Hmac.sha256(),
      iterations: 100000,
      bits: 256,
    );
    return pbkdf2.deriveKeyFromPassword(
      password: uid + _pepper,
      nonce: utf8.encode(_salt),
    );
  }

  static Future<String> decrypt(
    String uid,
    String encryptedKeyB64,
    String ivB64,
  ) async {
    final secretKey = await _deriveKey(uid);
    final algorithm = AesGcm.with256bits();
    final cipherBytes = base64Decode(encryptedKeyB64);
    // Web's AES-GCM ciphertext is [encrypted bytes][16-byte tag] appended —
    // `cryptography`'s SecretBox wants them split, same layout Web Crypto
    // produces so no byte-order conversion is needed, just a slice.
    final macBytes = cipherBytes.sublist(cipherBytes.length - 16);
    final actualCipher = cipherBytes.sublist(0, cipherBytes.length - 16);
    final secretBox = SecretBox(
      actualCipher,
      nonce: base64Decode(ivB64),
      mac: Mac(macBytes),
    );
    final clear = await algorithm.decrypt(secretBox, secretKey: secretKey);
    return utf8.decode(clear);
  }
}

/// One registered AI provider/agent credential, enough to place a chat
/// call — mirrors the shape `listCredentials()`/`getCredentialKey()`
/// return in web/public/credentials.js.
class BpjsAiCredential {
  BpjsAiCredential({
    required this.id,
    required this.label,
    required this.format,
    required this.endpoint,
    required this.model,
    required this.apiKey,
    this.rowId,
  });
  final String id;
  final String label;
  final String format; // 'openai' | 'anthropic' | 'gemini' | 'openclaw'
  final String endpoint;
  final String? model;
  final String apiKey;
  final String? rowId;
}

/// Native-side mirror of ai.js + credentials.js, scoped to exactly what
/// Bot BPJS needs: find *a* connected provider (any one — the nurse picked
/// it once in Settings, this doesn't need to re-ask), and turn a transcript
/// into a structured BPJS-form-shaped draft.
class BpjsAiService {
  BpjsAiService._();

  static const supportedFormats = {
    'hermes-api',
    'openai',
    'anthropic',
    'gemini',
  };

  /// Research chooses an exact saved slot; metadata never includes its secret.
  static Future<List<Map<String, dynamic>>> credentialChoices() async {
    final uid = SupabaseService.userId;
    if (uid == null) return [];
    try {
      final rows = await SupabaseService.client
          .from('api_credentials')
          .select('id,provider_id,label,format,model')
          .eq('user_id', uid)
          .order('created_at');
      return rows
          .where((row) => supportedFormats.contains(row['format'] ?? 'openai'))
          .toList();
    } catch (_) {
      return [];
    }
  }

  /// Returns the first credential the signed-in user has connected, or
  /// null if none — Bot BPJS's processing step uses this to generate the
  /// documentation draft with whatever the nurse already set up in
  /// Settings → API & Agent, same account as the web layer.
  static Future<BpjsAiCredential?> firstAvailableCredential({
    String? rowId,
  }) async {
    final uid = SupabaseService.userId;
    if (uid == null) return null;
    try {
      final rows = await SupabaseService.client
          .from('api_credentials')
          .select('id,provider_id,label,format,endpoint,model,encrypted_key,iv')
          .eq('user_id', uid)
          .order('created_at');
      // Only formats _callChat can actually speak. 'a2a' (JSON-RPC task
      // protocol) and 'openclaw' (webhook) are chat-agent surfaces with a
      // different wire shape - picking one of those just because it was
      // connected first made the summary silently fail. 'hermes-api' is
      // OpenAI-compatible, so Hermes API Server works here.
      for (final row in rows) {
        if (rowId != null && row['id'] != rowId) continue;
        final format = row['format'] as String? ?? 'openai';
        if (!supportedFormats.contains(format)) continue;
        final apiKey = await _CredentialCrypto.decrypt(
          uid,
          row['encrypted_key'] as String,
          row['iv'] as String,
        );
        return BpjsAiCredential(
          id: row['provider_id'] as String,
          label: row['label'] as String,
          format: format,
          endpoint: row['endpoint'] as String,
          model: row['model'] as String?,
          apiKey: apiKey,
          rowId: row['id'] as String?,
        );
      }
      return null;
    } catch (_) {
      return null;
    }
  }

  static const relabelPrompt =
      'Kamu menerima kalimat-kalimat berurutan dari rekaman percakapan '
      'perawat dan pasien (diurutkan waktu, pembicara tidak diketahui). '
      'Tentukan siapa yang mengucapkan tiap kalimat: perawat biasanya '
      'bertanya, menjelaskan prosedur, atau mengarahkan; pasien '
      'menjawab dan menceritakan keluhan. Aturan tambahan: (1) perawat yang '
      'mengulang atau mengonfirmasi jawaban pasien ("jadi nyeri sejak 3 hari '
      'ya?") tetap perawat, jangan dilabeli pasien hanya karena isinya '
      'keluhan; (2) pasien yang bertanya balik ("ini bahaya nggak, Sus?") '
      'tetap pasien; (3) jawaban sangat pendek ("iya", "tidak", "sedikit", '
      'angka) yang langsung mengikuti pertanyaan perawat adalah pasien. '
      'Balas HANYA berupa JSON array '
      'string berisi "perawat" atau "pasien", panjangnya sama persis '
      'dengan jumlah kalimat, tanpa teks lain.';

  static const documentationPrompt =
      'Kamu asisten dokumentasi klinis untuk perawat. Dari transkrip '
      'percakapan perawat-pasien berikut, susun draf dokumentasi dalam '
      'format JSON PERSIS seperti ini, tanpa teks lain di luar JSON: '
      '{"ringkasan": "...", "keluhan_utama": "...", "durasi_gejala": "...", '
      '"riwayat_kesehatan": "...", "hasil_anamnesis": "..."}. '
      'Tulis dalam Bahasa Indonesia, ringkas, dan hanya berdasarkan isi '
      'transkrip — jangan mengarang data yang tidak disebutkan.';

  /// Bagian pengkajian format asuhan keperawatan (lihat bpjs_format.dart).
  /// Panggilan TERPISAH dari [generateDocumentation] agar lima kolom yang
  /// diuji PA tidak berubah. Mengembalikan kunci `pk_*` atau null bila gagal.
  static Future<Map<String, String>?> generatePengkajian({
    required BpjsAiCredential credential,
    required String transcriptText,
  }) async {
    try {
      final reply = await _callChat(
        credential: credential,
        systemPrompt: PengkajianFormat.prompt,
        userText: transcriptText,
      );
      return reply == null ? null : PengkajianFormat.parse(reply);
    } catch (_) {
      return null;
    }
  }

  /// Koreksi kata untuk eksperimen "fuzzy vs LLM" (PDF v4). Hanya dipakai di
  /// mode penelitian; alur produksi Bot BPJS tidak memanggilnya. Membatasi LLM
  /// pada salah dengar agar word error dapat dibandingkan dengan transkrip mentah.
  static const correctionPrompt =
      'Kamu memperbaiki hasil Speech-to-Text percakapan perawat-pasien '
      'berbahasa Indonesia. Perbaiki HANYA kata yang jelas salah dengar atau '
      'salah eja (contoh: istilah medis yang tertulis keliru). Aturan: '
      '(1) dilarang menambah, menghapus, menyusun ulang, meringkas, atau '
      'menyimpulkan isi; (2) jangan mengubah angka, penyangkalan ("tidak", '
      '"belum"), tanda ketidakpastian ("kurang tahu"), atau koreksi diri '
      'pembicara ("lima hari, eh, enam hari"); (3) bila ragu, biarkan kata '
      'apa adanya; (4) jangan menetapkan diagnosis atau memberi saran. '
      'Balas HANYA berupa teks hasil perbaikan, tanpa penjelasan, tanpa '
      'tanda kutip, tanpa format markdown.';

  static const correctionPromptVersion = 'koreksi_llm_v1';

  /// Mengembalikan teks terkoreksi, atau null bila gagal. Pagar kewarasan:
  /// keluaran kosong atau panjangnya menyimpang jauh (indikasi merangkum/
  /// mengarang) ditolak daripada dicampur ke hasil eksperimen.
  static Future<String?> correctTranscript({
    required BpjsAiCredential credential,
    required String transcriptText,
  }) async {
    try {
      var reply = await _callChat(
        credential: credential,
        systemPrompt: correctionPrompt,
        userText: transcriptText,
      );
      if (reply == null) return null;
      reply = reply.trim();
      final fenced = RegExp(r'^```[a-zA-Z]*\n([\s\S]*?)\n?```$')
          .firstMatch(reply);
      if (fenced != null) reply = fenced.group(1)!.trim();
      if (reply.isEmpty) return null;
      final before = transcriptText.split(RegExp(r'\s+')).length;
      final after = reply.split(RegExp(r'\s+')).length;
      if (before > 0 && (after < before * 0.7 || after > before * 1.3)) {
        return null;
      }
      return reply;
    } catch (_) {
      return null;
    }
  }

  /// LLM-as-judge: penilai tambahan, BUKAN pengganti penilaian manusia dan
  /// BUKAN penentu diagnosis. Rubrik tetap dan dicatat versinya.
  static const judgeRubricVersion = 'judge_v1';

  static const _judgeCommon =
      'Kamu penilai independen untuk penelitian dokumentasi percakapan '
      'perawat-pasien. Nilai HANYA berdasarkan SUMBER yang diberikan; jangan '
      'memakai pengetahuan medis di luar sumber untuk membenarkan isi '
      'kandidat. Jangan menilai gaya bahasa. Skor bulat 1-5 (1 sangat buruk, '
      '5 sangat baik). Balas HANYA JSON valid tanpa teks lain.';

  static const judgePrompts = {
    'pengkajian': '$_judgeCommon $_judgePengkajian',
    'koreksi':
        '$_judgeCommon '
        'Tugas: SUMBER adalah transkrip acuan; KANDIDAT adalah transkrip '
        'setelah dikoreksi. Format: {"kesesuaian_isi": n, "tidak_ada_isi_'
        'tambahan": n, "angka_dan_negasi_terjaga": n, "perbaikan_istilah_'
        'tepat": n, "temuan": ["kutipan singkat perbedaan yang mengubah '
        'makna"]}. "tidak_ada_isi_tambahan" 5 bila tidak ada informasi baru; '
        '"angka_dan_negasi_terjaga" 5 bila semua angka dan kata '
        'tidak/belum tetap sama dengan sumber.',
    'dokumentasi':
        '$_judgeCommon '
        'Tugas: SUMBER adalah transkrip percakapan; KANDIDAT adalah draf '
        'lima kolom (ringkasan, keluhan_utama, durasi_gejala, '
        'riwayat_kesehatan, hasil_anamnesis). Format: {"kesesuaian_isi": n, '
        '"kelengkapan": n, "konsistensi_fakta": n, "tidak_ada_diagnosis_atau_'
        'saran": n, "temuan": ["klaim di kandidat yang tidak ada di sumber, '
        'atau informasi penting sumber yang hilang"]}. "konsistensi_fakta" '
        '5 bila setiap klaim kandidat ada di sumber; "tidak_ada_diagnosis_atau_'
        'saran" 5 bila kandidat tidak berisi diagnosis, nama penyakit yang '
        'tidak disebut sumber, atau saran obat.',
  };

  static const _judgePengkajian =
      'Tugas: SUMBER adalah transkrip percakapan; KANDIDAT adalah bagian '
      'pengkajian format asuhan keperawatan (kunci pk_*). Format: '
      '{"kesesuaian_isi": n, "kelengkapan_bagian": n, "konsistensi_fakta": '
      'n, "tidak_ada_diagnosis_atau_saran": n, "kepatuhan_format": n, '
      '"temuan": ["..."]}. "kelengkapan_bagian" 5 bila setiap hal yang '
      'dibicarakan di sumber ditempatkan pada bagian yang tepat dan hal yang '
      'tidak dibicarakan ditulis "Tidak disebutkan dalam percakapan."; '
      '"kepatuhan_format" 5 bila semua bagian format terisi dengan isi yang '
      'cocok dengan judul bagiannya (bukan tertukar); "konsistensi_fakta" 5 '
      'bila angka, penyangkalan, dan ketidakpastian ("kurang tahu") sama '
      'dengan sumber.';

  static const judgeCriteria = {
    'pengkajian': [
      'kesesuaian_isi',
      'kelengkapan_bagian',
      'konsistensi_fakta',
      'tidak_ada_diagnosis_atau_saran',
      'kepatuhan_format',
    ],
    'koreksi': [
      'kesesuaian_isi',
      'tidak_ada_isi_tambahan',
      'angka_dan_negasi_terjaga',
      'perbaikan_istilah_tepat',
    ],
    'dokumentasi': [
      'kesesuaian_isi',
      'kelengkapan',
      'konsistensi_fakta',
      'tidak_ada_diagnosis_atau_saran',
    ],
  };

  /// Parse + validasi jawaban penilai; null bila bentuk/rentang tidak sah.
  static Map<String, dynamic>? parseJudge(String kind, String reply) {
    final criteria = judgeCriteria[kind];
    if (criteria == null) return null;
    final start = reply.indexOf('{'), end = reply.lastIndexOf('}');
    if (start == -1 || end <= start) return null;
    try {
      final parsed = jsonDecode(reply.substring(start, end + 1));
      if (parsed is! Map) return null;
      final scores = <String, int>{};
      for (final c in criteria) {
        final v = parsed[c];
        if (v is! num || v != v.roundToDouble() || v < 1 || v > 5) return null;
        scores[c] = v.toInt();
      }
      final findings = parsed['temuan'];
      return {
        'skor': scores,
        'temuan': findings is List
            ? findings.map((e) => '$e').take(10).toList()
            : <String>[],
      };
    } catch (_) {
      return null;
    }
  }

  static Future<Map<String, dynamic>?> judge({
    required BpjsAiCredential credential,
    required String kind,
    required String source,
    required String candidate,
  }) async {
    final prompt = judgePrompts[kind];
    if (prompt == null) return null;
    try {
      final reply = await _callChat(
        credential: credential,
        systemPrompt: prompt,
        userText: 'SUMBER:\n$source\n\nKANDIDAT:\n$candidate',
      );
      return reply == null ? null : parseJudge(kind, reply);
    } catch (_) {
      return null;
    }
  }

  /// Last-resort speaker repair for when AssemblyAI collapses the whole
  /// recording into one voice: asks the connected LLM which sentences the
  /// nurse said and which the patient said (nurses ask/guide, patients
  /// describe complaints). Returns one 'perawat'|'pasien' per input line,
  /// or null if the reply can't be trusted (wrong length, bad JSON) -
  /// caller then keeps the original labels rather than guessing.
  static Future<List<String>?> relabelSpeakers({
    required BpjsAiCredential credential,
    required List<String> sentences,
  }) async {
    if (sentences.length < 2) return null;
    final numbered = [
      for (var i = 0; i < sentences.length; i++) '${i + 1}. ${sentences[i]}',
    ].join('\n');
    try {
      final reply = await _callChat(
        credential: credential,
        systemPrompt: relabelPrompt,
        userText: numbered,
      );
      if (reply == null) return null;
      final start = reply.indexOf('[');
      final end = reply.lastIndexOf(']');
      if (start == -1 || end <= start) return null;
      final parsed = jsonDecode(reply.substring(start, end + 1));
      if (parsed is! List || parsed.length != sentences.length) return null;
      final labels = parsed.map((e) => '$e'.toLowerCase().trim()).toList();
      if (labels.any((l) => l != 'perawat' && l != 'pasien')) return null;
      return labels;
    } catch (_) {
      return null;
    }
  }

  /// Sends the nurse-patient transcript to the connected LLM and asks for
  /// BPJS-form-shaped JSON back. Returns null on any failure (no
  /// credential, network error, malformed response) — caller falls back to
  /// a plain-text summary so the session still completes.
  static Future<Map<String, dynamic>?> generateDocumentation({
    required BpjsAiCredential credential,
    required String transcriptText,
  }) async {
    try {
      final replyText = await _callChat(
        credential: credential,
        systemPrompt: documentationPrompt,
        userText: transcriptText,
      );
      if (replyText == null) return null;
      final jsonStart = replyText.indexOf('{');
      final jsonEnd = replyText.lastIndexOf('}');
      if (jsonStart == -1 || jsonEnd == -1 || jsonEnd <= jsonStart) {
        return {'ringkasan': replyText};
      }
      final parsed = jsonDecode(replyText.substring(jsonStart, jsonEnd + 1));
      return parsed is Map<String, dynamic> ? parsed : {'ringkasan': replyText};
    } catch (_) {
      return null;
    }
  }

  static Future<String?> _callChat({
    required BpjsAiCredential credential,
    required String systemPrompt,
    required String userText,
  }) async {
    switch (credential.format) {
      case 'anthropic':
        return _callAnthropic(credential, systemPrompt, userText);
      case 'gemini':
        return _callGemini(credential, systemPrompt, userText);
      default:
        return _callOpenAiCompatible(credential, systemPrompt, userText);
    }
  }

  static Future<String?> _callOpenAiCompatible(
    BpjsAiCredential c,
    String systemPrompt,
    String userText,
  ) async {
    final res = await http
        .post(
          Uri.parse(c.endpoint),
          headers: {
            'Authorization': 'Bearer ${c.apiKey}',
            'Content-Type': 'application/json',
          },
          body: jsonEncode({
            'model': c.model,
            'messages': [
              {'role': 'system', 'content': systemPrompt},
              {'role': 'user', 'content': userText},
            ],
          }),
        )
        .timeout(const Duration(seconds: 90));
    if (res.statusCode < 200 || res.statusCode >= 300) return null;
    final body = jsonDecode(res.body) as Map<String, dynamic>;
    final choices = body['choices'] as List?;
    if (choices == null || choices.isEmpty) return null;
    return ((choices.first as Map)['message'] as Map)['content'] as String?;
  }

  static Future<String?> _callAnthropic(
    BpjsAiCredential c,
    String systemPrompt,
    String userText,
  ) async {
    final res = await http
        .post(
          Uri.parse(c.endpoint),
          headers: {
            'x-api-key': c.apiKey,
            'anthropic-version': '2023-06-01',
            'Content-Type': 'application/json',
          },
          body: jsonEncode({
            'model': c.model,
            'max_tokens': 1024,
            'system': systemPrompt,
            'messages': [
              {'role': 'user', 'content': userText},
            ],
          }),
        )
        .timeout(const Duration(seconds: 90));
    if (res.statusCode < 200 || res.statusCode >= 300) return null;
    final body = jsonDecode(res.body) as Map<String, dynamic>;
    final content = body['content'] as List?;
    if (content == null || content.isEmpty) return null;
    return (content.first as Map)['text'] as String?;
  }

  static Future<String?> _callGemini(
    BpjsAiCredential c,
    String systemPrompt,
    String userText,
  ) async {
    final base = Uri.parse(c.endpoint);
    var path = base.path.replaceFirst(RegExp(r'/+$'), '');
    // Web credentials store the models collection, not a generateContent URL.
    if (!path.endsWith(':generateContent')) {
      final model = c.model?.replaceFirst('models/', '').trim();
      if (!path.endsWith('/models') ||
          model == null ||
          model.isEmpty ||
          model == 'auto' ||
          !RegExp(r'^[A-Za-z0-9._-]+$').hasMatch(model)) {
        return null;
      }
      path = '$path/$model:generateContent';
    }
    final query = Map<String, String>.from(base.queryParameters)..remove('key');
    final uri = base.replace(path: path, queryParameters: query);
    final res = await http
        .post(
          uri,
          headers: {
            'Content-Type': 'application/json',
            'x-goog-api-key': c.apiKey,
          },
          body: jsonEncode({
            'systemInstruction': {
              'parts': [
                {'text': systemPrompt},
              ],
            },
            'contents': [
              {
                'role': 'user',
                'parts': [
                  {'text': userText},
                ],
              },
            ],
          }),
        )
        .timeout(const Duration(seconds: 90));
    if (res.statusCode < 200 || res.statusCode >= 300) return null;
    return geminiText(jsonDecode(res.body) as Map<String, dynamic>);
  }

  /// Menggabungkan teks dari SEMUA bagian jawaban Gemini. Model seri 3 kadang
  /// membelah satu jawaban menjadi dua bagian (bagian kedua membawa
  /// thoughtSignature); membaca bagian pertama saja memotong JSON di tengah
  /// sehingga dokumentasi/pengkajian dianggap gagal (temuan uji 10 Nov 2026,
  /// K-021). Bagian bertanda `thought: true` (ringkasan pikiran) dilewati.
  @visibleForTesting
  static String? geminiText(Map<String, dynamic> body) {
    final candidates = body['candidates'] as List?;
    if (candidates == null || candidates.isEmpty) return null;
    final content = (candidates.first as Map)['content'] as Map?;
    final parts = content?['parts'] as List?;
    if (parts == null || parts.isEmpty) return null;
    final text = parts
        .whereType<Map>()
        .where((p) => p['thought'] != true)
        .map((p) => p['text'])
        .whereType<String>()
        .join();
    return text.isEmpty ? null : text;
  }
}

/// Database writes for one Bot BPJS session — thin wrapper so the screen
/// doesn't hand-roll Supabase calls inline. Mirrors schema.sql's
/// bpjs_sessions/bpjs_transcripts/bpjs_documents tables and their RLS:
/// every insert here only succeeds because the signed-in user is the
/// session's own nurse (`perawat_id`) - enforced server-side, not just
/// assumed client-side. The doctor is only a typed name on the session.
class BpjsSessionRepo {
  BpjsSessionRepo._();

  /// Why the last [createSession] returned null (shown to the nurse instead
  /// of a generic "failed"): not signed in natively vs. a real DB error.
  static String? lastError;

  static Future<String?> createSession({
    required String dokterNama,
    String? dokterInstansi,
    required String pasienNama,
  }) async {
    final uid = SupabaseService.userId;
    if (uid == null) {
      lastError = 'Sesi login belum tersinkron ke aplikasi. Keluar lalu masuk lagi, kemudian ulangi.';
      return null;
    }
    lastError = null;
    try {
      final row = await SupabaseService.client
          .from('bpjs_sessions')
          .insert({
            'perawat_id': uid,
            'dokter_nama': dokterNama,
            'dokter_instansi': dokterInstansi,
            'pasien_nama': pasienNama,
            'status': 'recording',
          })
          .select('id')
          .single();
      return row['id'] as String;
    } catch (e) {
      lastError = e.toString();
      return null;
    }
  }

  static Future<void> addTranscriptSegment({
    required String sessionId,
    required String speaker, // 'perawat' | 'pasien'
    required String text,
    required int offsetMs,
  }) async {
    try {
      await SupabaseService.client.from('bpjs_transcripts').insert({
        'session_id': sessionId,
        'speaker': speaker,
        'text_segment': text,
        'timestamp_offset_ms': offsetMs,
      });
    } catch (_) {
      // Best-effort — one missed segment must not abort the session.
    }
  }

  /// Replaces every stored transcript row for the session with [segments]
  /// (each {speaker, text, offset}) - used both for the first save and when
  /// the nurse flips the speaker roles afterward, so history always matches
  /// what the review screen shows.
  static Future<String?> replaceTranscript(
    String sessionId,
    List<Map<String, String>> segments,
  ) async {
    try {
      await SupabaseService.client
          .from('bpjs_transcripts')
          .delete()
          .eq('session_id', sessionId);
      if (segments.isEmpty) return null;
      await SupabaseService.client.from('bpjs_transcripts').insert([
        for (final seg in segments)
          {
            'session_id': sessionId,
            'speaker': seg['speaker'],
            'text_segment': seg['text'],
            'timestamp_offset_ms': int.tryParse(seg['offset'] ?? '') ?? 0,
          },
      ]);
      return null;
    } catch (e) {
      return 'transkrip: $e';
    }
  }

  /// Returns null on success, otherwise a short reason (callers that don't
  /// care may ignore it - Bot BPJS keeps its best-effort behaviour).
  static Future<String?> saveDocumentation({
    required String sessionId,
    required Map<String, dynamic> structured,
    required List<Map<String, String>> alurPercakapan,
    String? providerId,
    Map<String, dynamic>? perbandingan,
  }) async {
    final row = {
      'session_id': sessionId,
      'ringkasan': structured['ringkasan'],
      'dokumentasi_terstruktur': structured,
      'alur_percakapan': alurPercakapan,
      'generated_by_llm_provider': providerId,
    };
    try {
      await SupabaseService.client.from('bpjs_documents').insert({
        ...row,
        'perbandingan': ?perbandingan,
      });
      return null;
    } catch (_) {
      // Kolom `perbandingan` baru (lihat schema.sql) - kalau migrasinya
      // belum dijalankan, simpan tanpa kolom itu daripada kehilangan
      // seluruh dokumentasi.
      try {
        await SupabaseService.client.from('bpjs_documents').insert(row);
        return null;
      } catch (e) {
        return 'dokumentasi: $e';
      }
    }
  }

  static Future<String?> markStatus(String sessionId, String status) async {
    try {
      await SupabaseService.client
          .from('bpjs_sessions')
          .update({
            'status': status,
            'updated_at': DateTime.now().toIso8601String(),
          })
          .eq('id', sessionId);
      return null;
    } catch (e) {
      return 'status: $e';
    }
  }
}

/// Builds the shareable output of one Bot BPJS session (plain text, PDF,
/// DOCX) from the same structured draft + transcript the review screen
/// shows — this is the actual deliverable: the nurse hands it to the named
/// doctor directly (copy/paste into WhatsApp/email, or share the file),
/// since there is no in-app doctor account to route it through anymore.
class BpjsExport {
  BpjsExport._();

  static Map<String, dynamic> _core(Map<String, dynamic> structured) => {
    for (final e in structured.entries)
      if (!PengkajianFormat.isFormatKey(e.key)) e.key: e.value,
  };

  static bool _hasFormat(Map<String, dynamic> structured) =>
      structured.keys.any(PengkajianFormat.isFormatKey);

  static String plainText({
    required String dokterNama,
    String? dokterInstansi,
    required String pasienNama,
    required DateTime createdAt,
    required Map<String, dynamic> structured,
    required List<Map<String, String>> transcript,
    Map<String, dynamic>? comparison,
  }) {
    final buf = StringBuffer()
      ..writeln('DOKUMENTASI PERCAKAPAN PERAWAT-PASIEN')
      ..writeln(
        'Untuk: $dokterNama${dokterInstansi != null && dokterInstansi.isNotEmpty ? ' ($dokterInstansi)' : ''}',
      )
      ..writeln('Pasien: $pasienNama')
      ..writeln('Tanggal: ${createdAt.toLocal()}')
      ..writeln();
    for (final entry in _core(structured).entries) {
      buf
        ..writeln(entry.key.replaceAll('_', ' ').toUpperCase())
        ..writeln('${entry.value}')
        ..writeln();
    }
    if (_hasFormat(structured)) {
      buf
        ..writeln('FORMAT PENGKAJIAN KEPERAWATAN')
        ..writeln();
      for (final sec in PengkajianFormat.sections(
        structured,
        pasienNama: pasienNama,
      )) {
        buf.writeln(sec.heading);
        if (sec.note != null) buf.writeln('(${sec.note})');
        for (final r in sec.rows) {
          buf.writeln('${r.label}: ${r.blank ? '________' : r.value}');
        }
        buf.writeln();
      }
    }
    if (transcript.isNotEmpty) {
      buf.writeln('HASIL STT (TRANSKRIP PER PEMBICARA):');
      for (final seg in transcript) {
        buf.writeln('${seg['speaker']}: ${seg['text']}');
      }
      buf.writeln();
    }
    final cmp = comparisonLines(comparison);
    if (cmp.isNotEmpty) {
      buf.writeln('PERBANDINGAN STT VS RINGKASAN AI:');
      cmp.forEach(buf.writeln);
      buf.writeln();
    }
    buf.writeln(
      'Catatan: draf ini dibuat otomatis dan perlu diverifikasi oleh dokter sebelum digunakan sebagai dasar tindakan medis.',
    );
    return buf.toString();
  }

  static Future<Uint8List> buildPdf({
    required String dokterNama,
    String? dokterInstansi,
    required String pasienNama,
    required DateTime createdAt,
    required Map<String, dynamic> structured,
    required List<Map<String, String>> transcript,
    Map<String, dynamic>? comparison,
  }) async {
    final doc = pw.Document();
    doc.addPage(
      pw.MultiPage(
        build: (context) => [
          pw.Header(
            level: 0,
            child: pw.Text(
              'Dokumentasi Percakapan Perawat-Pasien',
              style: pw.TextStyle(fontSize: 18, fontWeight: pw.FontWeight.bold),
            ),
          ),
          pw.Text(
            'Untuk: $dokterNama${dokterInstansi != null && dokterInstansi.isNotEmpty ? ' ($dokterInstansi)' : ''}',
          ),
          pw.Text('Pasien: $pasienNama'),
          pw.Text('Tanggal: ${createdAt.toLocal()}'),
          pw.SizedBox(height: 12),
          ..._core(structured).entries.expand(
            (e) => [
              pw.Text(
                e.key.replaceAll('_', ' ').toUpperCase(),
                style: pw.TextStyle(
                  fontWeight: pw.FontWeight.bold,
                  fontSize: 11,
                ),
              ),
              pw.Text('${e.value}'),
              pw.SizedBox(height: 8),
            ],
          ),
          if (_hasFormat(structured)) ...[
            pw.SizedBox(height: 6),
            pw.Text(
              'Format Pengkajian Keperawatan',
              style: pw.TextStyle(fontWeight: pw.FontWeight.bold, fontSize: 14),
            ),
            for (final sec in PengkajianFormat.sections(
              structured,
              pasienNama: pasienNama,
            )) ...[
              pw.SizedBox(height: 8),
              pw.Text(
                sec.heading,
                style: pw.TextStyle(
                  fontWeight: pw.FontWeight.bold,
                  fontSize: 12,
                ),
              ),
              if (sec.note != null)
                pw.Text(
                  sec.note!,
                  style: pw.TextStyle(
                    fontSize: 8,
                    fontStyle: pw.FontStyle.italic,
                  ),
                ),
              for (final r in sec.rows)
                pw.Padding(
                  padding: const pw.EdgeInsets.only(top: 3),
                  child: pw.Text(
                    '${r.label}: ${r.blank ? '________' : r.value}',
                    style: const pw.TextStyle(fontSize: 10),
                  ),
                ),
            ],
          ],
          if (transcript.isNotEmpty) ...[
            pw.SizedBox(height: 8),
            pw.Text(
              'Hasil STT (Transkrip per Pembicara)',
              style: pw.TextStyle(fontWeight: pw.FontWeight.bold, fontSize: 13),
            ),
            pw.SizedBox(height: 4),
            ...transcript.map(
              (seg) => pw.Text('${seg['speaker']}: ${seg['text']}'),
            ),
          ],
          if (comparisonLines(comparison).isNotEmpty) ...[
            pw.SizedBox(height: 10),
            pw.Text(
              'Perbandingan STT vs Ringkasan AI',
              style: pw.TextStyle(fontWeight: pw.FontWeight.bold, fontSize: 13),
            ),
            pw.SizedBox(height: 4),
            ...comparisonLines(comparison).map((l) => pw.Text(l)),
          ],
          pw.SizedBox(height: 16),
          pw.Text(
            'Catatan: draf ini dibuat otomatis dan perlu diverifikasi oleh dokter sebelum digunakan sebagai dasar tindakan medis.',
            style: pw.TextStyle(fontSize: 9, fontStyle: pw.FontStyle.italic),
          ),
        ],
      ),
    );
    return doc.save();
  }

  static Future<Uint8List> buildDocx({
    required String dokterNama,
    String? dokterInstansi,
    required String pasienNama,
    required DateTime createdAt,
    required Map<String, dynamic> structured,
    required List<Map<String, String>> transcript,
    Map<String, dynamic>? comparison,
  }) async {
    final builder = DocxDocumentBuilder()
        .h1('Dokumentasi Percakapan Perawat-Pasien')
        .p(
          'Untuk: $dokterNama${dokterInstansi != null && dokterInstansi.isNotEmpty ? ' ($dokterInstansi)' : ''}',
        )
        .p('Pasien: $pasienNama')
        .p('Tanggal: ${createdAt.toLocal()}')
        .p('');
    for (final entry in _core(structured).entries) {
      builder
        ..h3(entry.key.replaceAll('_', ' ').toUpperCase())
        ..p('${entry.value}');
    }
    if (_hasFormat(structured)) {
      builder.h2('Format Pengkajian Keperawatan');
      for (final sec in PengkajianFormat.sections(
        structured,
        pasienNama: pasienNama,
      )) {
        builder.h3(sec.heading);
        if (sec.note != null) builder.p('(${sec.note})');
        for (final r in sec.rows) {
          builder.p('${r.label}: ${r.blank ? '________' : r.value}');
        }
      }
    }
    if (transcript.isNotEmpty) {
      builder.h2('Hasil STT (Transkrip per Pembicara)');
      for (final seg in transcript) {
        builder.p('${seg['speaker']}: ${seg['text']}');
      }
    }
    final cmp = comparisonLines(comparison);
    if (cmp.isNotEmpty) {
      builder.h2('Perbandingan STT vs Ringkasan AI');
      for (final l in cmp) {
        builder.p(l);
      }
    }
    builder.p('');
    builder.quote(
      'Draf ini dibuat otomatis dan perlu diverifikasi oleh dokter sebelum digunakan sebagai dasar tindakan medis.',
    );
    final built = builder.build();
    return Uint8List.fromList(await DocxExporter().exportToBytes(built));
  }

  /// Human-readable lines for the STT-vs-LLM comparison; empty when no
  /// metrics were captured (old sessions, or exports from the web layer).
  static List<String> comparisonLines(Map<String, dynamic>? c) {
    if (c == null || c.isEmpty) return const [];
    String sec(num? ms) =>
        ms == null ? '-' : '${(ms / 1000).toStringAsFixed(1)} dtk';
    if (c['sumber'] == 'anamnesis_terpandu') {
      return [
        'Pertanyaan dijawab: ${c['pertanyaan_dijawab']} dari ${c['pertanyaan_total']}',
        'Jawaban lewat suara: ${c['jawaban_suara']}; diketik: ${c['jawaban_diketik']}; dikoreksi perawat: ${c['jawaban_dikoreksi']}',
        'Ringkasan AI${c['llm_provider'] != null ? ' (${c['llm_provider']})' : ''}: ${c['llm_berhasil'] == true ? 'berhasil' : 'tidak berhasil, memakai jawaban mentah'}',
      ];
    }
    return [
      'Durasi audio: ${sec(c['durasi_audio_ms'] as num?)}',
      'STT: ${c['stt_kata']} kata, ${c['stt_segmen']} segmen, diproses ${sec(c['stt_waktu_ms'] as num?)}',
      'Ringkasan AI${c['llm_provider'] != null ? ' (${c['llm_provider']})' : ''}: ${c['llm_kata']} kata, diproses ${sec(c['llm_waktu_ms'] as num?)}',
      'Rasio ringkasan/STT: ${c['rasio_ringkas']}',
      'Pembicara terdeteksi AssemblyAI: ${c['pembicara_terdeteksi']}${c['relabel_llm'] == true ? ' (dikoreksi LLM)' : ''}',
    ];
  }

  /// Saves [bytes] to a temp file and opens the OS share sheet so the nurse
  /// can hand it off through WhatsApp, email, Drive, etc. — whichever app
  /// is already installed, no extra integration needed on this app's side.
  static Future<void> shareFile({
    required Uint8List bytes,
    required String filename,
    required String mimeSubject,
  }) async {
    final dir = await getTemporaryDirectory();
    final file = File('${dir.path}/$filename');
    await file.writeAsBytes(bytes, flush: true);
    await SharePlus.instance.share(
      ShareParams(files: [XFile(file.path)], subject: mimeSubject),
    );
  }
}
