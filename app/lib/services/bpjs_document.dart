import 'bpjs_format.dart';

/// Satu susunan dokumen untuk layar pratinjau, salin teks, PDF, dan DOCX,
/// supaya yang dilihat perawat sama persis dengan yang dibagikan.
///
/// Kembaran web: `web/public/dokumen-format.js`. Keduanya diuji terhadap
/// berkas yang sama (`app/test/fixtures/dokumen_*`); ubah bersama.
enum DocKind { title, meta, part, section, note, field, text, table }

class DocBlock {
  const DocBlock(
    this.kind, {
    this.text = '',
    this.label = '',
    this.headers = const [],
    this.rows = const [],
    this.fromConversation = false,
  });
  final DocKind kind;
  final String text, label;
  final List<String> headers;
  final List<List<String>> rows;
  final bool fromConversation;
}

class BpjsDocument {
  BpjsDocument._();

  static const blankMark = '________';
  static const sourceMark = ' (dari percakapan)';

  /// Urutan tetap: jsonb di database tidak menyimpan urutan kunci.
  static const coreOrder = [
    'ringkasan',
    'keluhan_utama',
    'durasi_gejala',
    'riwayat_kesehatan',
    'hasil_anamnesis',
  ];

  static String humanize(String key) {
    final t = key.replaceAll('_', ' ').trim();
    return t.isEmpty ? key : t[0].toUpperCase() + t.substring(1);
  }

  static List<String> coreKeys(Map<String, dynamic> structured) {
    final others =
        structured.keys
            .where(
              (k) =>
                  !PengkajianFormat.isFormatKey(k) &&
                  !coreOrder.contains(k) &&
                  k != 'catatan',
            )
            .toList()
          ..sort();
    return [
      for (final k in coreOrder)
        if (structured.containsKey(k)) k,
      ...others,
      if (structured.containsKey('catatan')) 'catatan',
    ];
  }

  static String _two(int n) => n.toString().padLeft(2, '0');

  static String formatDate(DateTime d) {
    final l = d.toLocal();
    return '${_two(l.day)}/${_two(l.month)}/${l.year} ${_two(l.hour)}:${_two(l.minute)}';
  }

  static String speakerLabel(String? s) => switch (s) {
    'perawat' => 'Perawat',
    'pasien' => 'Pasien',
    _ => s ?? '-',
  };

  static List<DocBlock> build({
    required String dokterNama,
    String? dokterInstansi,
    required String pasienNama,
    required String tanggal,
    required Map<String, dynamic> structured,
    required List<Map<String, String>> transcript,
    List<String> processLines = const [],
    bool anamnesis = false,
    bool edited = false,
  }) {
    final hasFormat = structured.keys.any(PengkajianFormat.isFormatKey);
    final instansi = dokterInstansi != null && dokterInstansi.isNotEmpty
        ? ' ($dokterInstansi)'
        : '';
    final out = <DocBlock>[
      DocBlock(
        DocKind.title,
        text: anamnesis
            ? 'ANAMNESIS TERPANDU (DRAF)'
            : 'DOKUMENTASI PERCAKAPAN PERAWAT-PASIEN',
      ),
      DocBlock(DocKind.meta, label: 'Untuk', text: '$dokterNama$instansi'),
      DocBlock(DocKind.meta, label: 'Pasien', text: pasienNama),
      DocBlock(DocKind.meta, label: 'Tanggal', text: tanggal),
      DocBlock(
        DocKind.meta,
        label: 'Status isi',
        text: edited
            ? 'sudah disunting perawat'
            : 'draf otomatis, belum disunting perawat',
      ),
      const DocBlock(DocKind.part, text: 'BAGIAN A. RINGKASAN DOKUMENTASI'),
      const DocBlock(
        DocKind.note,
        text: 'Disusun otomatis dari percakapan; diperiksa dan dapat disunting perawat.',
      ),
    ];
    final keys = coreKeys(structured);
    if (keys.isEmpty) {
      out.add(
        const DocBlock(DocKind.text, text: 'Belum ada draf dokumentasi.'),
      );
    }
    for (final k in keys) {
      out.add(
        DocBlock(DocKind.field, label: humanize(k), text: '${structured[k]}'),
      );
    }
    if (hasFormat) {
      out.add(
        const DocBlock(
          DocKind.part,
          text: 'BAGIAN B. FORMAT ASUHAN KEPERAWATAN',
        ),
      );
      out.add(
        const DocBlock(
          DocKind.note,
          text:
              'Isian bertanda "(dari percakapan)" berasal dari ucapan di rekaman. '
              'Garis kosong diisi perawat; AI tidak mengisinya.',
        ),
      );
      for (final sec in PengkajianFormat.sections(
        structured,
        pasienNama: pasienNama,
      )) {
        out.add(DocBlock(DocKind.section, text: sec.heading));
        if (sec.note != null) {
          out.add(DocBlock(DocKind.note, text: sec.note!));
        }
        for (final r in sec.rows) {
          out.add(
            DocBlock(
              DocKind.field,
              label: r.label,
              text: r.blank ? blankMark : r.value,
              fromConversation: r.fromConversation,
            ),
          );
        }
        if (sec.headers.isNotEmpty) {
          out.add(
            DocBlock(DocKind.table, headers: sec.headers, rows: sec.tableRows),
          );
        }
      }
    }
    if (transcript.isNotEmpty) {
      out.add(
        DocBlock(
          DocKind.part,
          text: anamnesis
              ? '${hasFormat ? 'BAGIAN C' : 'BAGIAN B'}. TANYA-JAWAB ASLI'
              : '${hasFormat ? 'BAGIAN C' : 'BAGIAN B'}. TRANSKRIP ASLI (HASIL STT PER PEMBICARA)',
        ),
      );
      out.add(
        const DocBlock(
          DocKind.note,
          text: 'Tidak diringkas dan tidak diperbaiki AI; menjadi acuan bila berbeda dengan bagian di atas.',
        ),
      );
      for (final s in transcript) {
        out.add(
          DocBlock(
            DocKind.text,
            text: '${speakerLabel(s['speaker'])}: ${s['text']}',
          ),
        );
      }
    }
    if (processLines.isNotEmpty) {
      out.add(const DocBlock(DocKind.part, text: 'LAMPIRAN. DATA PROSES'));
      for (final l in processLines) {
        out.add(DocBlock(DocKind.text, text: l));
      }
    }
    out.add(
      const DocBlock(
        DocKind.note,
        text: 'Catatan: draf ini dibuat otomatis dan perlu diverifikasi oleh dokter sebelum digunakan sebagai dasar tindakan medis.',
      ),
    );
    return out;
  }

  static String toPlainText(List<DocBlock> blocks) {
    final b = StringBuffer();
    for (final x in blocks) {
      switch (x.kind) {
        case DocKind.title:
          b.writeln(x.text);
        case DocKind.meta:
          b.writeln('${x.label}: ${x.text}');
        case DocKind.part:
          b
            ..writeln()
            ..writeln('=== ${x.text} ===');
        case DocKind.section:
          b
            ..writeln()
            ..writeln(x.text);
        case DocKind.note:
          b.writeln('(${x.text})');
        case DocKind.field:
          final label = '${x.label}${x.fromConversation ? sourceMark : ''}';
          if (x.text.contains('\n')) {
            b
              ..writeln('$label:')
              ..writeln(x.text);
          } else {
            b.writeln('$label: ${x.text}');
          }
        case DocKind.text:
          b.writeln(x.text);
        case DocKind.table:
          b.writeln('Kolom: ${x.headers.join(' | ')}');
          for (var i = 0; i < x.rows.length; i++) {
            b.writeln('Baris ${i + 1}');
            for (var c = 0; c < x.headers.length; c++) {
              final cell = c < x.rows[i].length ? x.rows[i][c] : '';
              b.writeln(
                '  ${x.headers[c]}: ${cell.isEmpty ? blankMark : cell}',
              );
            }
          }
      }
    }
    return b.toString();
  }
}
