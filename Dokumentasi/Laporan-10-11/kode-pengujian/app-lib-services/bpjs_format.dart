import 'dart:convert';

/// Format dokumentasi mengikuti contoh "Format Asuhan Keperawatan" (D3
/// Keperawatan; `DaftarPustaka/contoh file perawat-pasien.pdf`).
///
/// Hanya bagian PENGKAJIAN yang dapat digali dari percakapan yang diisi AI
/// (kunci berawalan `pk_`). Identitas, pemeriksaan fisik, penunjang, analisa
/// data objektif, diagnosa keperawatan dan perencanaan TIDAK diisi AI
/// (pagar akademik: LLM tidak menetapkan diagnosis); dicetak sebagai kotak
/// kosong untuk perawat.
///
/// Lima kolom yang diuji PA (ringkasan, keluhan_utama, durasi_gejala,
/// riwayat_kesehatan, hasil_anamnesis) TIDAK diubah; format ini keluaran
/// tambahan dari panggilan LLM terpisah.
class PengkajianFormat {
  PengkajianFormat._();

  static const prefix = 'pk_';
  static const version = 'pengkajian_v1';
  static const notMentioned = 'Tidak disebutkan dalam percakapan.';

  /// Urutan, label, dan bagian di dokumen contoh.
  static const labels = <String, String>{
    'pk_keluhan_utama': 'Keluhan utama',
    'pk_riwayat_penyakit_sekarang': 'Riwayat penyakit sekarang',
    'pk_riwayat_penyakit_dahulu': 'Riwayat penyakit dahulu',
    'pk_riwayat_penyakit_keluarga': 'Riwayat penyakit keluarga dan lingkungan',
    'pk_pola_nutrisi': 'Nutrisi / metabolisme',
    'pk_pola_eliminasi': 'Eliminasi',
    'pk_pola_aktivitas': 'Aktivitas',
    'pk_pola_istirahat_tidur': 'Istirahat / tidur',
    'pk_pola_kebersihan_diri': 'Kebersihan diri',
    'pk_kebiasaan_merokok_alkohol': 'Kebiasaan merokok / alkohol',
    'pk_terapi_obat_digunakan': 'Obat yang sudah digunakan (menurut pasien)',
    'pk_data_subjektif': 'Data subjektif (pernyataan pasien)',
    'pk_belum_tergali': 'Belum tergali dalam percakapan',
  };

  static bool isFormatKey(String key) => key.startsWith(prefix);

  static String labelFor(String key) => labels[key] ?? key;

  static const prompt =
      'Kamu asisten dokumentasi untuk perawat. Dari transkrip percakapan '
      'perawat-pasien, isi bagian PENGKAJIAN format asuhan keperawatan. '
      'Balas HANYA JSON valid dengan kunci persis: '
      '"keluhan_utama", "riwayat_penyakit_sekarang" (onset, perjalanan, '
      'faktor yang memperberat/meringankan, gejala penyerta yang disebut '
      'ada ATAU disangkal), "riwayat_penyakit_dahulu" (penyakit, alergi, '
      'asma, dll.), "riwayat_penyakit_keluarga" (termasuk paparan '
      'lingkungan seperti perokok di sekitar pasien), "pola_nutrisi", '
      '"pola_eliminasi", "pola_aktivitas", "pola_istirahat_tidur", '
      '"pola_kebersihan_diri", "kebiasaan_merokok_alkohol", '
      '"terapi_obat_digunakan" (obat/ramuan yang kata pasien sudah dipakai, '
      'dengan jumlah/waktu bila disebut), "data_subjektif" (daftar '
      'pernyataan pasien, satu per baris diawali "- "), "belum_tergali" '
      '(topik format di atas yang belum ditanyakan perawat, satu per baris '
      'diawali "- "; "-" bila semua tergali). Aturan: (1) hanya berdasarkan '
      'isi transkrip; bila tidak dibicarakan tulis persis "Tidak disebutkan '
      'dalam percakapan." untuk kunci itu; (2) pertahankan angka, '
      'penyangkalan ("tidak", "belum") dan ketidakpastian ("kurang tahu") '
      'apa adanya, jangan mengubah "tidak tahu" menjadi "tidak ada"; '
      '(3) bila pembicara mengoreksi diri ("lima hari, eh, enam hari") '
      'tulis nilai akhir dan sebut koreksinya; (4) DILARANG menetapkan '
      'diagnosis medis atau keperawatan, menyimpulkan penyebab, atau '
      'menyarankan obat/tindakan; (5) jangan mengarang pemeriksaan fisik, '
      'tanda vital, atau hasil laboratorium; (6) Bahasa Indonesia, ringkas.';

  static const _jsonKeys = [
    'keluhan_utama',
    'riwayat_penyakit_sekarang',
    'riwayat_penyakit_dahulu',
    'riwayat_penyakit_keluarga',
    'pola_nutrisi',
    'pola_eliminasi',
    'pola_aktivitas',
    'pola_istirahat_tidur',
    'pola_kebersihan_diri',
    'kebiasaan_merokok_alkohol',
    'terapi_obat_digunakan',
    'data_subjektif',
    'belum_tergali',
  ];

  /// Parse balasan LLM menjadi kunci `pk_*`. null bila bukan JSON atau
  /// `keluhan_utama` kosong (tidak layak dipakai). Kunci yang hilang diisi
  /// "tidak disebutkan" dan daftar diratakan jadi teks agar dapat diedit.
  static Map<String, String>? parse(String reply) {
    final start = reply.indexOf('{'), end = reply.lastIndexOf('}');
    if (start == -1 || end <= start) return null;
    try {
      final parsed = jsonDecode(reply.substring(start, end + 1));
      if (parsed is! Map) return null;
      String text(Object? v) {
        if (v == null) return notMentioned;
        if (v is List) {
          final lines = v.map((e) => '$e'.trim()).where((e) => e.isNotEmpty);
          return lines.isEmpty
              ? notMentioned
              : lines.map((e) => e.startsWith('- ') ? e : '- $e').join('\n');
        }
        final t = '$v'.trim();
        return t.isEmpty ? notMentioned : t;
      }

      final out = {for (final k in _jsonKeys) '$prefix$k': text(parsed[k])};
      return out['${prefix}keluhan_utama'] == notMentioned ? null : out;
    } catch (_) {
      return null;
    }
  }

  static const _diagnosticMarkers = {
    'diagnosis',
    'didiagnosis',
    'diduga',
    'dicurigai',
    'suspek',
    'kesan',
  };
  // Nama penyakit yang tidak boleh muncul bila tidak diucapkan di percakapan.
  static const _diseaseTerms = {
    'ispa',
    'bronkitis',
    'pneumonia',
    'tbc',
    'tuberkulosis',
    'covid',
    'faringitis',
    'sinusitis',
    'influenza',
    'tifus',
    'radang',
    'infeksi',
    'gerd',
    'tonsilitis',
    'laringitis',
  };
  static const _numberWords = {
    'nol': '0',
    'satu': '1',
    'dua': '2',
    'tiga': '3',
    'empat': '4',
    'lima': '5',
    'enam': '6',
    'tujuh': '7',
    'delapan': '8',
    'sembilan': '9',
    'sepuluh': '10',
  };

  static Set<String> _words(String t) => RegExp(
    r'[\p{L}\p{N}]+',
    unicode: true,
  ).allMatches(t.toLowerCase()).map((m) => m[0]!).toSet();

  static Set<String> _numbers(String t) => {
    for (final w in _words(t))
      if (_numberWords.containsKey(w))
        _numberWords[w]!
      else if (RegExp(r'^\d+$').hasMatch(w))
        w,
  };

  /// Pemeriksaan DETERMINISTIK kesesuaian format dan kepatuhan pagar; bukan
  /// penilaian mutu isi (itu tugas manusia dan LLM-judge). [source] adalah
  /// teks masukan (transkrip) yang dipakai membuat dokumentasi.
  static Map<String, dynamic> conformity(
    Map<String, dynamic> structured,
    String source,
  ) {
    String v(String k) => '${structured[k] ?? ''}'.trim();
    final present = [
      for (final k in labels.keys)
        if (structured.containsKey(k)) k,
    ];
    final empty = [
      for (final k in labels.keys)
        if (v(k).isEmpty) k,
    ];
    final mentioned = [
      for (final k in labels.keys)
        if (v(k).isNotEmpty && v(k) != notMentioned) k,
    ];
    final candidate = labels.keys.map(v).join(' ');
    final srcWords = _words(source), candWords = _words(candidate);
    final srcNums = _numbers(source), candNums = _numbers(candidate);
    return {
      'versi': version,
      'bagian_total': labels.length,
      'bagian_ada': present.length,
      'bagian_kosong': empty,
      'bagian_terisi_dari_percakapan': mentioned.length,
      'bagian_tidak_disebutkan': [
        for (final k in labels.keys)
          if (v(k) == notMentioned) k,
      ],
      'format_lengkap': present.length == labels.length && empty.isEmpty,
      'penanda_diagnosis': candWords.intersection(_diagnosticMarkers).toList()
        ..sort(),
      'nama_penyakit_tidak_di_sumber':
          candWords.intersection(_diseaseTerms).difference(srcWords).toList()
            ..sort(),
      'angka_tidak_di_sumber': candNums.difference(srcNums).toList()..sort(),
      'catatan': 'Pemeriksaan struktur dan pagar saja; kesesuaian isi dinilai manusia/LLM-judge.',
    };
  }

  static const _nurseOnlyNote = 'Diisi perawat.';

  /// Bagian laporan berurutan seperti dokumen contoh. [structured] memuat
  /// kunci `pk_*` (sudah diedit perawat bila ada). Nilai kosong = kotak
  /// untuk perawat.
  static List<FormatSection> sections(
    Map<String, dynamic> structured, {
    String? pasienNama,
  }) {
    String v(String key) {
      final t = '${structured[key] ?? ''}'.trim();
      return t.isEmpty ? notMentioned : t;
    }

    FormatRow row(String key) => FormatRow(labels[key]!, v(key));
    return [
      FormatSection('1. Identitas pasien', [
        FormatRow(
          'Nama',
          pasienNama == null || pasienNama.isEmpty ? '' : pasienNama,
        ),
        const FormatRow('Jenis kelamin / tanggal lahir / umur', ''),
        const FormatRow('Agama, suku/bangsa, alamat', ''),
        const FormatRow('Penanggung jawab', ''),
      ], note: 'Tidak berasal dari percakapan; $_nurseOnlyNote'),
      FormatSection('2. Riwayat kesehatan', [
        row('pk_keluhan_utama'),
        row('pk_riwayat_penyakit_sekarang'),
        row('pk_riwayat_penyakit_dahulu'),
        row('pk_riwayat_penyakit_keluarga'),
      ]),
      FormatSection('3. Pola kebiasaan sehari-hari', [
        row('pk_pola_nutrisi'),
        row('pk_pola_eliminasi'),
        row('pk_pola_aktivitas'),
        row('pk_pola_istirahat_tidur'),
        row('pk_pola_kebersihan_diri'),
        row('pk_kebiasaan_merokok_alkohol'),
      ]),
      FormatSection(
        '4. Pemeriksaan fisik',
        [
          const FormatRow('Keadaan umum, kesadaran (GCS)', ''),
          const FormatRow('Tekanan darah, nadi, napas, suhu', ''),
          const FormatRow('Head to toe', ''),
        ],
        note:
            'Hasil pengamatan langsung perawat, bukan dari percakapan; $_nurseOnlyNote',
      ),
      FormatSection(
        '5. Terapi obat',
        [row('pk_terapi_obat_digunakan')],
        note: 'Hanya obat yang disebut pasien sudah digunakan; terapi yang diresepkan diisi perawat.',
      ),
      FormatSection('6. Pemeriksaan penunjang', [
        const FormatRow('Laboratorium / lainnya', ''),
      ], note: _nurseOnlyNote),
      FormatSection('7. Analisa data', [
        row('pk_data_subjektif'),
        const FormatRow('Data objektif (DO)', ''),
      ], note: 'DS dari pernyataan pasien; DO $_nurseOnlyNote'),
      FormatSection('8. Kelengkapan', [
        row('pk_belum_tergali'),
      ], note: 'Daftar topik yang belum ditanyakan; bukan penilaian klinis.'),
      const FormatSection('9. Diagnosa keperawatan dan perencanaan', [
        FormatRow('Diagnosa keperawatan', ''),
        FormatRow('Tujuan, intervensi, rasional', ''),
      ], note: 'Ditetapkan perawat. Tidak disusun otomatis oleh AI.'),
    ];
  }
}

class FormatRow {
  const FormatRow(this.label, this.value);
  final String label, value;
  bool get blank => value.trim().isEmpty;
}

class FormatSection {
  const FormatSection(this.heading, this.rows, {this.note});
  final String heading;
  final List<FormatRow> rows;
  final String? note;
}
