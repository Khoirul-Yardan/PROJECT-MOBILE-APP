import 'package:flutter_test/flutter_test.dart';
import 'package:ai_hub/services/audio_level_meter.dart';

void main() {
  test('summary null tanpa sampel; nilai non-finite diabaikan', () {
    final m = AudioLevelMeter()..add(double.negativeInfinity)..add(double.nan);
    expect(m.summary(), isNull);
    expect(m.current, isNull);
  });

  test('Leq memakai rata-rata energi, bukan rata-rata dB', () {
    final m = AudioLevelMeter()..add(-40)..add(-20);
    final s = m.summary()!;
    // rata-rata dB = -30; rata-rata energi ~ -23.0
    expect(s['dbfs_leq'], closeTo(-23.0, 0.1));
    expect(s['dikalibrasi'], false);
    expect(s['offset_kalibrasi_db'], AudioLevelMeter.defaultOffsetDb);
    expect(s['dbfs_puncak'], -20.0);
  });

  test('offset kalibrasi menggeser estimasi dB SPL', () {
    final m = AudioLevelMeter(calibrationOffsetDb: 94)..add(-30)..add(-30);
    final s = m.summary()!;
    expect(s['db_spl_estimasi'], closeTo(64.0, 0.1));
  });

  test('fraction memetakan -60..0 dBFS ke 0..1', () {
    expect(AudioLevelMeter.fraction(null), 0);
    expect(AudioLevelMeter.fraction(-60), 0);
    expect(AudioLevelMeter.fraction(-30), closeTo(0.5, 1e-9));
    expect(AudioLevelMeter.fraction(5), 1);
  });
}
