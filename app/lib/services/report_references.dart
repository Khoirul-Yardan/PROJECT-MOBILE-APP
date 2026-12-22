import 'bpjs_rag.dart';
import 'bpjs_rag_seed.dart';
import 'supabase_service.dart';

/// Satu hasil pencarian untuk seluruh percobaan pada sesi yang sama.
class ReportReferences {
  final String context;
  final Map<String, dynamic> audit;
  ReportReferences._(this.context, this.audit);

  static Future<ReportReferences> load(String transcript) async {
    try {
      final rows = await SupabaseService.client
          .from('rag_documents')
          .select('id,title,body,keywords,source')
          .eq('active', true)
          .eq('scope', 'perawat')
          .order('id')
          .limit(1000)
          .timeout(const Duration(seconds: 4));
      return build(transcript, rows);
    } catch (_) {
      return build(transcript, [], offline: true);
    }
  }

  static ReportReferences build(
    String transcript,
    List<Map<String, dynamic>> rows, {
    bool offline = false,
  }) {
    const allowed = {'seed-ds-do', 'seed-format-askep', 'seed-catat-fakta'};
    final docs = bpjsRagSeed.where((d) => allowed.contains(d['id'])).toList();
    final match = RegExp(
      'SDKI|ICD[- ]?10|pengkajian|anamnesis',
      caseSensitive: false,
    );
    for (final row in rows) {
      if (row['body'] is! String ||
          row['source'] is! String ||
          (row['source'] as String).trim().isEmpty ||
          !match.hasMatch("${row['title']} ${row['keywords']}")) {
        continue;
      }
      docs.add({
        'id': "admin:${row['id']}",
        'title': "${row['title']}",
        'keywords': "${row['keywords'] ?? ''}",
        'source': row['source'],
        'text': row['body'],
      });
    }
    final hits = BpjsRag.search(
      'pengkajian anamnesis SDKI ICD-10 data subjektif $transcript',
      docs: docs,
      k: 4,
      ratio: 0,
      minScore: 0.01,
    );
    final bounded = [
      for (final h in hits)
        RagHit(
          h.docId,
          h.title,
          h.text.length > 700 ? h.text.substring(0, 700) : h.text,
          h.score,
          h.source,
        ),
    ];
    final context = BpjsRag.contextFor(bounded, maxChars: 2800);
    if (context.isEmpty) return ReportReferences._('', {});
    return ReportReferences._(
      '$context\nJangan menetapkan diagnosis SDKI, kode ICD-10, pengobatan atau temuan pemeriksaan. Pertanyaan bukan temuan. Pertahankan penyangkalan dan ketidakpastian. Ringkas tanpa menyalin dialog.',
      {
        'rag_version': BpjsRag.version,
        'rag_bawaan_saja': offline,
        'rag_sources': [
          for (final h in bounded)
            {'id': h.docId, 'title': h.title, 'source': h.source},
        ],
      },
    );
  }
}
