import 'dart:io';
import 'dart:isolate';
import 'dart:math';
import 'dart:typed_data';

/// Praproses audio untuk jalur penelitian Bot BPJS: filter rumble, penghilang
/// noise stasioner (kipas/AC) dan penyeimbang volume (pasien pelan/jauh).
///
/// Dart murni (tanpa Flutter) supaya bisa diuji unit dan dijalankan lewat
/// `tool/praproses_audio.dart`. Hanya menerima WAV PCM 16-bit; AAC/M4A harus
/// dikonversi lebih dulu karena Dart tidak punya dekoder AAC.
///
/// Yang TIDAK bisa dilakukan: menghilangkan suara orang lain atau musik di
/// latar. Spectral gating hanya efektif untuk noise yang relatif stabil.
class PreprocessParams {
  const PreprocessParams({
    this.highPassHz = 80,
    this.noiseReduction = true,
    this.overSubtraction = 1.6,
    this.gainFloor = 0.12,
    this.noiseQuantile = 0.10,
    this.normalize = true,
    this.targetRmsDbfs = -18,
    this.maxGainDb = 24,
    this.minGainDb = 0,
    this.peakCeilingDbfs = -1,
  });

  final double highPassHz;
  final bool noiseReduction;

  /// Pengali profil noise saat dikurangkan (>1 lebih agresif, lebih banyak artefak).
  final double overSubtraction;

  /// Gain minimum per bin (0.12 ≈ -18 dB) agar tidak muncul "musical noise".
  final double gainFloor;

  /// Porsi frame paling sepi yang dipakai membangun profil noise.
  final double noiseQuantile;
  final bool normalize;
  final double targetRmsDbfs;
  final double maxGainDb;
  final double minGainDb;
  final double peakCeilingDbfs;

  Map<String, dynamic> toJson() => {
    'metode': 'highpass+spectral_gating+agc_v1',
    'high_pass_hz': highPassHz,
    'noise_reduction': noiseReduction,
    'over_subtraction': overSubtraction,
    'gain_floor': gainFloor,
    'noise_quantile': noiseQuantile,
    'normalize': normalize,
    'target_rms_dbfs': targetRmsDbfs,
    'max_gain_db': maxGainDb,
    'min_gain_db': minGainDb,
    'peak_ceiling_dbfs': peakCeilingDbfs,
  };
}

class WavData {
  WavData(this.samples, this.sampleRate);
  final Float64List samples; // mono, -1..1
  final int sampleRate;
}

/// Ukuran sebelum/sesudah. SNR di sini ESTIMASI (RMS bagian aktif dibanding
/// RMS bagian sepi), bukan hasil pengukuran terkalibrasi.
class AudioLevels {
  AudioLevels({
    required this.activeRmsDbfs,
    required this.noiseFloorDbfs,
    required this.peakDbfs,
  });
  final double activeRmsDbfs;
  final double noiseFloorDbfs;
  final double peakDbfs;
  double get snrEstimateDb => activeRmsDbfs - noiseFloorDbfs;

  Map<String, dynamic> toJson() => {
    'active_rms_dbfs': _r(activeRmsDbfs),
    'noise_floor_dbfs': _r(noiseFloorDbfs),
    'peak_dbfs': _r(peakDbfs),
    'snr_estimate_db': _r(snrEstimateDb),
  };
  static double _r(double v) => (v * 10).roundToDouble() / 10;
}

class PreprocessResult {
  PreprocessResult(this.audio, this.before, this.after, this.params);
  final WavData audio;
  final AudioLevels before, after;
  final PreprocessParams params;

  Map<String, dynamic> toJson() => {
    'params': params.toJson(),
    'sample_rate': audio.sampleRate,
    'before': before.toJson(),
    'after': after.toJson(),
    'catatan':
        'SNR adalah estimasi dari rekaman, bukan pengukuran terkalibrasi.',
  };
}

class AudioPreprocessor {
  AudioPreprocessor._();

  static const _eps = 1e-9;
  static double _db(double x) => 20 * log(max(x, _eps)) / ln10;

  // ---------- WAV I/O ----------

  static WavData decodeWav(Uint8List bytes) {
    if (bytes.length < 44 ||
        String.fromCharCodes(bytes.sublist(0, 4)) != 'RIFF' ||
        String.fromCharCodes(bytes.sublist(8, 12)) != 'WAVE') {
      throw const FormatException('Bukan berkas WAV.');
    }
    final data = ByteData.sublistView(bytes);
    var pos = 12;
    int? channels, rate, bits, format;
    int? dataStart, dataLen;
    while (pos + 8 <= bytes.length) {
      final id = String.fromCharCodes(bytes.sublist(pos, pos + 4));
      var size = data.getUint32(pos + 4, Endian.little);
      final body = pos + 8;
      if (id == 'fmt ') {
        format = data.getUint16(body, Endian.little);
        channels = data.getUint16(body + 2, Endian.little);
        rate = data.getUint32(body + 4, Endian.little);
        bits = data.getUint16(body + 14, Endian.little);
        if (format == 0xFFFE && size >= 26) {
          format = data.getUint16(body + 24, Endian.little);
        }
      } else if (id == 'data') {
        dataStart = body;
        // Perekam yang dihentikan paksa kadang meninggalkan ukuran 0/0xFFFFFFFF.
        if (size == 0 || body + size > bytes.length) {
          size = bytes.length - body;
        }
        dataLen = size;
        break;
      }
      pos = body + size + (size.isOdd ? 1 : 0);
    }
    if (format != 1 || bits != 16 || channels == null || rate == null) {
      throw const FormatException('Hanya WAV PCM 16-bit yang didukung.');
    }
    if (dataStart == null || dataLen == null) {
      throw const FormatException('Blok data WAV tidak ditemukan.');
    }
    final frames = dataLen ~/ (2 * channels);
    final out = Float64List(frames);
    for (var i = 0; i < frames; i++) {
      var sum = 0.0;
      for (var c = 0; c < channels; c++) {
        sum += data.getInt16(dataStart + (i * channels + c) * 2, Endian.little);
      }
      out[i] = sum / channels / 32768.0;
    }
    return WavData(out, rate);
  }

  static Uint8List encodeWav(WavData wav) {
    final n = wav.samples.length;
    final bytes = Uint8List(44 + n * 2);
    final d = ByteData.sublistView(bytes);
    void tag(int at, String s) {
      for (var i = 0; i < 4; i++) {
        bytes[at + i] = s.codeUnitAt(i);
      }
    }

    tag(0, 'RIFF');
    d.setUint32(4, 36 + n * 2, Endian.little);
    tag(8, 'WAVE');
    tag(12, 'fmt ');
    d.setUint32(16, 16, Endian.little);
    d.setUint16(20, 1, Endian.little);
    d.setUint16(22, 1, Endian.little);
    d.setUint32(24, wav.sampleRate, Endian.little);
    d.setUint32(28, wav.sampleRate * 2, Endian.little);
    d.setUint16(32, 2, Endian.little);
    d.setUint16(34, 16, Endian.little);
    tag(36, 'data');
    d.setUint32(40, n * 2, Endian.little);
    for (var i = 0; i < n; i++) {
      final v = (wav.samples[i] * 32767).round().clamp(-32768, 32767);
      d.setInt16(44 + i * 2, v, Endian.little);
    }
    return bytes;
  }

  // ---------- Pengukuran ----------

  /// Level per frame 20 ms; bagian aktif = frame di atas ambang
  /// (noise floor + 10 dB), noise floor = RMS frame ke-10 persentil terendah.
  static AudioLevels measure(Float64List x, int rate) {
    final frame = max(1, rate ~/ 50);
    final rms = <double>[];
    var peak = 0.0;
    for (var s = 0; s + frame <= x.length; s += frame) {
      var e = 0.0;
      for (var i = s; i < s + frame; i++) {
        final a = x[i].abs();
        if (a > peak) peak = a;
        e += x[i] * x[i];
      }
      rms.add(sqrt(e / frame));
    }
    if (rms.isEmpty) {
      return AudioLevels(
        activeRmsDbfs: -120,
        noiseFloorDbfs: -120,
        peakDbfs: -120,
      );
    }
    final sorted = [...rms]..sort();
    final floor = sorted[(sorted.length * 0.10).floor()];
    final threshold = max(floor * 3.16, 1e-5);
    var e = 0.0, k = 0;
    for (final r in rms) {
      if (r > threshold) {
        e += r * r;
        k++;
      }
    }
    final active = k == 0 ? sorted.last : sqrt(e / k);
    return AudioLevels(
      activeRmsDbfs: _db(active),
      noiseFloorDbfs: _db(floor),
      peakDbfs: _db(peak),
    );
  }

  // ---------- Tahap 1: high-pass (biquad Butterworth orde-2) ----------

  static Float64List highPass(Float64List x, int rate, double fc) {
    if (fc <= 0) return Float64List.fromList(x);
    final w0 = 2 * pi * fc / rate;
    final alpha = sin(w0) / (2 * sqrt1_2);
    final cosw = cos(w0);
    final b0 = (1 + cosw) / 2, b1 = -(1 + cosw), b2 = (1 + cosw) / 2;
    final a0 = 1 + alpha, a1 = -2 * cosw, a2 = 1 - alpha;
    final y = Float64List(x.length);
    var x1 = 0.0, x2 = 0.0, y1 = 0.0, y2 = 0.0;
    for (var i = 0; i < x.length; i++) {
      final v = (b0 * x[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2) / a0;
      x2 = x1;
      x1 = x[i];
      y2 = y1;
      y1 = v;
      y[i] = v;
    }
    return y;
  }

  // ---------- Tahap 2: spectral gating ----------

  static const _n = 512, _hop = 256;

  static void _fft(Float64List re, Float64List im, {bool inverse = false}) {
    final n = re.length;
    for (var i = 1, j = 0; i < n; i++) {
      var bit = n >> 1;
      for (; j & bit != 0; bit >>= 1) {
        j ^= bit;
      }
      j ^= bit;
      if (i < j) {
        final tr = re[i];
        re[i] = re[j];
        re[j] = tr;
        final ti = im[i];
        im[i] = im[j];
        im[j] = ti;
      }
    }
    for (var len = 2; len <= n; len <<= 1) {
      final ang = 2 * pi / len * (inverse ? 1 : -1);
      final wr = cos(ang), wi = sin(ang);
      for (var i = 0; i < n; i += len) {
        var cr = 1.0, ci = 0.0;
        for (var k = 0; k < len ~/ 2; k++) {
          final a = i + k, b = i + k + len ~/ 2;
          final xr = re[b] * cr - im[b] * ci;
          final xi = re[b] * ci + im[b] * cr;
          re[b] = re[a] - xr;
          im[b] = im[a] - xi;
          re[a] += xr;
          im[a] += xi;
          final nr = cr * wr - ci * wi;
          ci = cr * wi + ci * wr;
          cr = nr;
        }
      }
    }
    if (inverse) {
      for (var i = 0; i < n; i++) {
        re[i] /= n;
        im[i] /= n;
      }
    }
  }

  static Float64List spectralGate(
    Float64List x,
    int rate, {
    double overSubtraction = 1.6,
    double gainFloor = 0.12,
    double noiseQuantile = 0.10,
  }) {
    if (x.length < _n * 2) return Float64List.fromList(x);
    // sqrt-Hann di analisis dan sintesis + hop 50% = rekonstruksi sempurna.
    final win = Float64List.fromList([
      for (var i = 0; i < _n; i++) sqrt(0.5 - 0.5 * cos(2 * pi * i / _n)),
    ]);
    final frames = (x.length - _n) ~/ _hop + 1;
    const bins = _n ~/ 2 + 1;
    final re = Float64List(_n), im = Float64List(_n);

    void analyse(int f) {
      for (var i = 0; i < _n; i++) {
        re[i] = x[f * _hop + i] * win[i];
        im[i] = 0;
      }
      _fft(re, im);
    }

    // Lintasan 1: pilih frame paling sepi lewat energi domain waktu (hemat memori).
    final energy = Float64List(frames);
    for (var f = 0; f < frames; f++) {
      var e = 0.0;
      for (var i = 0; i < _n; i++) {
        final v = x[f * _hop + i] * win[i];
        e += v * v;
      }
      energy[f] = e;
    }
    final order = List<int>.generate(frames, (i) => i)
      ..sort((a, b) => energy[a].compareTo(energy[b]));
    final take = min(frames, max(3, (frames * noiseQuantile).floor()));
    final noise = Float64List(bins);
    for (var k = 0; k < take; k++) {
      analyse(order[k]);
      for (var b = 0; b < bins; b++) {
        noise[b] += sqrt(re[b] * re[b] + im[b] * im[b]);
      }
    }
    for (var b = 0; b < bins; b++) {
      noise[b] /= take;
    }

    // Lintasan 2: gating per frame, overlap-add.
    final out = Float64List(x.length);
    var prev = Float64List(bins)..fillRange(0, bins, 1.0);
    final gain = Float64List(bins);
    for (var f = 0; f < frames; f++) {
      analyse(f);
      final next = Float64List(bins);
      for (var b = 0; b < bins; b++) {
        final m = max(sqrt(re[b] * re[b] + im[b] * im[b]), _eps);
        final g = max(1 - overSubtraction * noise[b] / m, gainFloor);
        // Turun cepat, naik pelan antar-frame agar tidak berkedip.
        next[b] = g < prev[b] ? g : 0.6 * prev[b] + 0.4 * g;
      }
      for (var b = 0; b < bins; b++) {
        final lo = max(0, b - 1), hi = min(bins - 1, b + 1);
        gain[b] = (next[lo] + 2 * next[b] + next[hi]) / 4;
      }
      for (var b = 0; b < bins; b++) {
        re[b] *= gain[b];
        im[b] *= gain[b];
        if (b > 0 && b < bins - 1) {
          re[_n - b] = re[b];
          im[_n - b] = -im[b];
        }
      }
      _fft(re, im, inverse: true);
      for (var i = 0; i < _n; i++) {
        out[f * _hop + i] += re[i] * win[i];
      }
      prev = gain.sublist(0);
    }
    // Ekor yang tidak tercakup frame dipertahankan apa adanya.
    for (var i = (frames - 1) * _hop + _n; i < x.length; i++) {
      out[i] = x[i];
    }
    return out;
  }

  // ---------- Tahap 3: AGC lambat + limiter ----------

  static Float64List normalizeLoudness(
    Float64List x,
    int rate, {
    double targetRmsDbfs = -18,
    double maxGainDb = 24,
    double minGainDb = 0,
    double peakCeilingDbfs = -1,
  }) {
    final frame = max(1, rate ~/ 50); // 20 ms
    final count = x.length ~/ frame;
    if (count == 0) return Float64List.fromList(x);
    final rms = Float64List(count);
    for (var f = 0; f < count; f++) {
      var e = 0.0;
      for (var i = f * frame; i < (f + 1) * frame; i++) {
        e += x[i] * x[i];
      }
      rms[f] = sqrt(e / frame);
    }
    final sorted = [...rms]..sort();
    final floor = sorted[(count * 0.10).floor()];
    // Aktif = jelas di atas lantai noise; frame sepi TIDAK dikuatkan.
    final threshold = max(floor * 3.16, 1e-5);
    final target = pow(10, targetRmsDbfs / 20).toDouble();
    final gMax = pow(10, maxGainDb / 20).toDouble();
    final gMin = pow(10, minGainDb / 20).toDouble();
    // Konstanta waktu per frame 20 ms: turun cepat (~60 ms), naik pelan (~400 ms).
    const down = 0.28, up = 0.045;
    final gains = Float64List(count);
    var g = 1.0;
    // Gain awal dari median bagian aktif supaya kalimat pertama tidak "naik" lambat.
    final active = [
      for (final r in rms)
        if (r > threshold) r,
    ]..sort();
    if (active.isNotEmpty) {
      g = (target / active[active.length ~/ 2]).clamp(gMin, gMax).toDouble();
    }
    for (var f = 0; f < count; f++) {
      if (rms[f] > threshold) {
        final want = (target / rms[f]).clamp(gMin, gMax).toDouble();
        g += (want - g) * (want < g ? down : up);
      }
      gains[f] = g;
    }
    final ceiling = pow(10, peakCeilingDbfs / 20).toDouble();
    final y = Float64List(x.length);
    for (var i = 0; i < x.length; i++) {
      final pos = (i / frame - 0.5).clamp(0, count - 1).toDouble();
      final lo = pos.floor(), hi = min(count - 1, lo + 1);
      final gi = gains[lo] + (gains[hi] - gains[lo]) * (pos - lo);
      final v = x[i] * gi;
      // Soft limiter: linear sampai 70% langit-langit, lalu menekuk halus.
      final knee = ceiling * 0.7;
      final a = v.abs();
      final limited = a <= knee
          ? a
          : knee + (ceiling - knee) * tanh((a - knee) / (ceiling - knee));
      y[i] = v < 0 ? -limited : limited;
    }
    return y;
  }

  static double tanh(double v) {
    if (v > 20) return 1;
    if (v < -20) return -1;
    final e = exp(2 * v);
    return (e - 1) / (e + 1);
  }

  // ---------- Gabungan ----------

  static PreprocessResult process(
    WavData input, {
    PreprocessParams params = const PreprocessParams(),
  }) {
    final before = measure(input.samples, input.sampleRate);
    var x = highPass(input.samples, input.sampleRate, params.highPassHz);
    if (params.noiseReduction) {
      x = spectralGate(
        x,
        input.sampleRate,
        overSubtraction: params.overSubtraction,
        gainFloor: params.gainFloor,
        noiseQuantile: params.noiseQuantile,
      );
    }
    if (params.normalize) {
      x = normalizeLoudness(
        x,
        input.sampleRate,
        targetRmsDbfs: params.targetRmsDbfs,
        maxGainDb: params.maxGainDb,
        minGainDb: params.minGainDb,
        peakCeilingDbfs: params.peakCeilingDbfs,
      );
    }
    final out = WavData(x, input.sampleRate);
    return PreprocessResult(out, before, measure(x, input.sampleRate), params);
  }

  /// Membaca [source] (WAV PCM16), menulis hasil ke [target]; sumber tidak diubah.
  /// Berjalan di isolate agar UI tidak macet pada rekaman beberapa menit.
  static Future<Map<String, dynamic>> processFile(
    File source,
    File target, {
    PreprocessParams params = const PreprocessParams(),
  }) async {
    final bytes = await source.readAsBytes();
    final packed = await Isolate.run(() {
      final result = process(decodeWav(bytes), params: params);
      return (encodeWav(result.audio), result.toJson());
    });
    await target.writeAsBytes(packed.$1, flush: true);
    return packed.$2;
  }
}
