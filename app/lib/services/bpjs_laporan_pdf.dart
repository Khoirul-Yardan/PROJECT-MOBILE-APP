import 'dart:typed_data';

import 'package:pdf/pdf.dart';
import 'package:pdf/widgets.dart' as pw;

import 'bpjs_document.dart';
import 'bpjs_format.dart';

/// PDF "laporan perawat": lembar formulir mengikuti
/// `DaftarPustaka/contoh file perawat-pasien.pdf` (Format Asuhan Keperawatan).
/// Kembaran pratinjau web: `web/public/laporan-perawat.js`; ubah bersama.
/// Hanya isian dari percakapan (`pk_*`) yang terisi; sisanya garis untuk
/// perawat (AI tidak mengisi diagnosa, pemeriksaan, atau perencanaan).
class BpjsLaporanPdf {
  BpjsLaporanPdf._();

  static Future<Uint8List> build({
    required String pasienNama,
    required Map<String, dynamic> structured,
    required List<Map<String, String>> transcript,
  }) async {
    final filled = structured.keys.any(PengkajianFormat.isFormatKey);
    // Tanpa format pengkajian, kolom percakapan kosong, bukan diisi tebakan.
    String v(String key) {
      if (!filled) return '';
      final t = '${structured[key] ?? ''}'.trim();
      return t.isEmpty ? PengkajianFormat.notMentioned : t;
    }

    const talkColor = PdfColor.fromInt(0xFFFDEBDD);
    pw.TextStyle style(double size, {bool bold = false}) => pw.TextStyle(
      fontSize: size,
      fontWeight: bold ? pw.FontWeight.bold : pw.FontWeight.normal,
    );
    pw.Widget head(String t) => pw.Padding(
      padding: const pw.EdgeInsets.only(top: 9, bottom: 2),
      child: pw.Text(t, style: style(10.5, bold: true)),
    );
    // Isian panjang boleh berlanjut ke halaman berikutnya.
    pw.Widget field(String label, [String value = '', bool talk = false]) =>
        pw.Container(
          padding: const pw.EdgeInsets.only(top: 4, bottom: 1),
          decoration: const pw.BoxDecoration(
            border: pw.Border(
              bottom: pw.BorderSide(width: .4, style: pw.BorderStyle.dotted),
            ),
          ),
          child: pw.Row(
            crossAxisAlignment: pw.CrossAxisAlignment.start,
            children: [
              pw.SizedBox(width: 150, child: pw.Text(label, style: style(9.5))),
              pw.Text(': ', style: style(9.5)),
              pw.Expanded(
                child: pw.Container(
                  color: talk && value.isNotEmpty ? talkColor : null,
                  child: pw.Text(value, style: style(9.5)),
                ),
              ),
            ],
          ),
        );
    pw.Widget table(
      List<String> headers,
      List<List<String>> rows, {
      int minRows = 0,
      Map<int, double> widths = const {},
    }) => pw.Padding(
      padding: const pw.EdgeInsets.only(top: 4),
      child: pw.TableHelper.fromTextArray(
        headers: headers,
        data: [
          ...splitRows(rows),
          for (var i = rows.length; i < minRows; i++)
            List<String>.filled(headers.length, ''),
        ],
        headerStyle: style(8.5, bold: true),
        cellStyle: style(8.5),
        cellAlignment: pw.Alignment.topLeft,
        cellHeight: 30,
        columnWidths: {
          for (var i = 0; i < headers.length; i++)
            i: widths.containsKey(i)
                ? pw.FlexColumnWidth(widths[i]!)
                : const pw.FlexColumnWidth(2),
        },
      ),
    );
    pw.Widget title(String t) => pw.Center(
      child: pw.Padding(
        padding: const pw.EdgeInsets.only(bottom: 8),
        child: pw.Text(t, style: style(13, bold: true)),
      ),
    );
    final identity = [
      field('Nama', pasienNama),
      field('Umur'),
      field('Ruangan'),
      field('No. Registrasi'),
    ];

    final doc = pw.Document();
    void sheet(List<pw.Widget> children) => doc.addPage(
      pw.MultiPage(
        pageFormat: PdfPageFormat.a4,
        maxPages: 40,
        build: (_) => children,
      ),
    );

    sheet([
      title('FORMAT ASUHAN KEPERAWATAN'),
      for (final l in [
        'No. RM',
        'MRS',
        'Ruang',
        'Tgl. Pengkajian',
        'Diagnosa Medis',
      ])
        field(l),
      head('1). Identitas'),
      head('a. Biodata Pasien'),
      field('Nama', pasienNama),
      for (final l in [
        'Jenis Kelamin',
        'Tanggal Lahir',
        'Umur',
        'Agama',
        'Suku/Bangsa',
        'Alamat',
      ])
        field(l),
      head('b. Penanggung Jawab'),
      for (final l in [
        'Nama',
        'Jenis Kelamin',
        'Umur',
        'Agama',
        'Suku/Bangsa',
        'Alamat',
        'Hubungan dengan pasien',
      ])
        field(l),
      head('2). Riwayat Kesehatan'),
      field('a. Keluhan Utama', v('pk_keluhan_utama'), true),
      field(
        'b. Riwayat Penyakit Sekarang',
        v('pk_riwayat_penyakit_sekarang'),
        true,
      ),
      field(
        'c. Riwayat Penyakit Dahulu',
        v('pk_riwayat_penyakit_dahulu'),
        true,
      ),
      field(
        'd. Riwayat Penyakit Keluarga',
        v('pk_riwayat_penyakit_keluarga'),
        true,
      ),
    ]);

    final patterns = [
      ['Personal Hygiene', 'pk_pola_kebersihan_diri'],
      ['Aktivitas / Ketergantungan', 'pk_pola_aktivitas'],
      ['Pola Nutrisi / Metabolisme', 'pk_pola_nutrisi'],
      ['Eliminasi', 'pk_pola_eliminasi'],
      ['Istirahat - Tidur', 'pk_pola_istirahat_tidur'],
      ['Merokok / Alkohol', 'pk_kebiasaan_merokok_alkohol'],
    ];
    sheet([
      head('3). Pola Kebiasaan Sehari-hari'),
      table(
        const ['No', 'Pola', 'Dari percakapan', 'Sebelum MRS', 'Saat MRS'],
        [
          for (var i = 0; i < patterns.length; i++)
            ['${i + 1}', patterns[i][0], v(patterns[i][1]), '', ''],
        ],
        widths: const {0: .6, 1: 2, 2: 3.4, 3: 2, 4: 2},
      ),
      head('4). Pemeriksaan Fisik'),
      for (final l in [
        'a. Keadaan Umum',
        'b. Tekanan Darah',
        'c. Frekuensi Nadi',
        'd. Frekuensi Napas',
        'e. Suhu Tubuh',
        'f. Kesadaran & GCS',
      ])
        field(l),
      head('5). Pemeriksaan Head to Toe'),
      for (final l in [
        'a. Kepala: rambut',
        'Wajah',
        'Hidung',
        'Telinga',
        'Gigi & mulut',
        'b. Leher',
        'c. Dada: jantung',
        'Paru-paru',
        'd. Abdomen',
        'e. Genetalia & Rektum',
        'f. Ekstremitas',
      ])
        field(l),
    ]);

    sheet([
      head('6). Terapi Obat'),
      field(
        'Sudah digunakan (menurut pasien)',
        v('pk_terapi_obat_digunakan'),
        true,
      ),
      field('Terapi ruangan / dokter'),
      field(''),
      field(''),
      head('7). Pemeriksaan Penunjang'),
      table(
        const ['No', 'Pemeriksaan', 'Hasil', 'Nilai Rujukan', 'Satuan'],
        const [],
        minRows: 12,
        widths: const {0: .6},
      ),
    ]);

    sheet([
      title('ANALISA DATA'),
      ...identity,
      table(
        const ['No', 'Data', 'Etiologi', 'Masalah'],
        [
          ['1', 'DS:\n${v('pk_data_subjektif')}\n\nDO:', '', ''],
        ],
        minRows: 3,
        widths: const {0: .5, 1: 4},
      ),
    ]);
    for (final (name, headers, rows) in const [
      ('DIAGNOSA KEPERAWATAN', ['No', 'Tanggal', 'Diagnosa Keperawatan'], 8),
      (
        'PERENCANAAN KEPERAWATAN',
        [
          'No',
          'Diagnosis Keperawatan',
          'Tujuan dan Hasil Kriteria',
          'Intervensi (Tindakan)',
          'Rasional',
        ],
        6,
      ),
      (
        'TINDAKAN KEPERAWATAN',
        ['No', 'No. Dx', 'Tgl/Jam', 'Implementasi', 'Respon', 'Nama + Paraf'],
        10,
      ),
      (
        'EVALUASI KEPERAWATAN',
        ['No', 'No. Dx', 'Tgl/Jam', 'Evaluasi (S, O, A, P)', 'Nama + Paraf'],
        8,
      ),
    ]) {
      sheet([
        title(name),
        ...identity,
        table(headers, const [], minRows: rows, widths: const {0: .6}),
      ]);
    }

    if (filled || transcript.isNotEmpty) {
      sheet([
        title('LAMPIRAN (di luar formulir)'),
        if (filled) ...[
          head('Belum tergali dalam wawancara'),
          field('Topik', v('pk_belum_tergali'), true),
        ],
        if (transcript.isNotEmpty)
          head('Transkrip asli (hasil STT per pembicara)'),
        for (final s in transcript)
          pw.Padding(
            padding: const pw.EdgeInsets.only(top: 2),
            child: pw.Text(
              '${BpjsDocument.speakerLabel(s['speaker'])}: ${s['text']}',
              style: style(9.5),
            ),
          ),
      ]);
    }
    return doc.save();
  }

  /// Satu baris tabel tidak boleh lebih tinggi dari halaman.
  static List<List<String>> splitRows(
    List<List<String>> rows, {
    int maxLines = 25,
  }) {
    final out = <List<String>>[];
    for (final row in rows) {
      final cells = [for (final c in row) c.split('\n')];
      final tallest = cells.fold<int>(1, (m, c) => c.length > m ? c.length : m);
      for (var from = 0; from < tallest; from += maxLines) {
        out.add([
          for (final c in cells) c.skip(from).take(maxLines).join('\n'),
        ]);
      }
    }
    return out;
  }
}
