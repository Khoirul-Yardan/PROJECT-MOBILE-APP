import 'package:flutter_test/flutter_test.dart';
import 'package:ai_hub/screens/bot_bpjs_screen.dart';

void main() {
  test('memilih rekaman terbaru milik akun yang sama saja', () {
    final paths = [
      '/tmp/bpjs_session_a1_100.m4a',
      '/tmp/bpjs_session_a1_300.m4a',
      '/tmp/bpjs_session_b2_900.m4a',
      '/tmp/bpjs_session_800.m4a',
      '/tmp/lain.m4a',
    ];
    expect(latestPendingRecording(paths, 'a1'), '/tmp/bpjs_session_a1_300.m4a');
    expect(latestPendingRecording(paths, 'c3'), isNull);
  });
}
