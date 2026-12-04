import 'dart:math';

/// Pengukur level suara untuk sesi Bot BPJS (data asli dari mikrofon HP).
///
/// Mengikuti definisi K-025 di mode penelitian: nilai dasar dBFS (skala
/// digital mikrofon), Leq = rata-rata ENERGI (bukan rata-rata dB), persentil
/// 10/90, dan dB SPL hanya ESTIMASI = dBFS + offset kalibrasi dari alat ukur
/// acuan. Hanya angka level yang disimpan; isi suara tidak diproses di sini.
/// Dart murni supaya bisa diuji unit.
class AudioLevelMeter {
  AudioLevelMeter({this.calibrationOffsetDb = defaultOffsetDb});

  /// Offset bawaan sistem dBFS → dB SPL: pendekatan kasar untuk mikrofon HP
  /// umum pada percakapan jarak dekat (penuh-skala ≈ 90 dB SPL). Setiap model
  /// HP berbeda (gain/AGC), jadi hasilnya perkiraan ±10 dB, bukan ukuran
  /// terkalibrasi; angka dBFS tetap data mentahnya.
  static const defaultOffsetDb = 90.0;

  /// Offset dBFS → dB SPL estimasi.
  final double calibrationOffsetDb;
  final List<double> _dbfs = [];

  /// Level terbaru (dBFS) untuk tampilan langsung; null bila belum ada sampel.
  double? get current => _dbfs.isEmpty ? null : _dbfs.last;
  int get sampleCount => _dbfs.length;

  /// Sampel -infinity/NaN (mikrofon diam total atau belum siap) diabaikan.
  void add(double dbfs) {
    if (dbfs.isFinite) _dbfs.add(dbfs.clamp(-120.0, 0.0).toDouble());
  }

  /// Memetakan dBFS (-60..0) ke 0..1 untuk batang level.
  static double fraction(double? dbfs) =>
      dbfs == null ? 0 : ((dbfs + 60) / 60).clamp(0.0, 1.0).toDouble();

  static double _r(double v) => (v * 10).roundToDouble() / 10;

  /// Ringkasan sesi; null bila tidak ada sampel sama sekali.
  Map<String, dynamic>? summary() {
    if (_dbfs.isEmpty) return null;
    final sorted = [..._dbfs]..sort();
    final meanEnergy =
        _dbfs.map((d) => pow(10, d / 10)).reduce((a, b) => a + b) / _dbfs.length;
    final leq = 10 * log(meanEnergy) / ln10;
    double pct(double p) => sorted[((sorted.length - 1) * p).floor()];
    final p10 = pct(0.10), p90 = pct(0.90);
    return {
      'sampel': _dbfs.length,
      'dbfs_leq': _r(leq),
      'dbfs_p10': _r(p10),
      'dbfs_p90': _r(p90),
      'dbfs_puncak': _r(sorted.last),
      // Selisih bagian keras vs sepi: gambaran kasar SNR, bukan SNR terkalibrasi.
      'snr_estimasi_db': _r(p90 - p10),
      'offset_kalibrasi_db': calibrationOffsetDb,
      'db_spl_estimasi': _r(leq + calibrationOffsetDb),
      'dikalibrasi': false, // offset bawaan sistem, bukan kalibrasi alat ukur
      'catatan':
          'dBFS dari mikrofon HP; dB SPL = perkiraan kasar (dBFS + offset bawaan sistem), bukan pengukuran terkalibrasi.',
    };
  }
}
