import 'dart:math';
import 'dart:typed_data';

import 'package:ai_hub/services/audio_preprocess.dart';
import 'package:ai_hub/services/bpjs_correction.dart';
import 'package:ai_hub/services/bpjs_format.dart';
import 'package:ai_hub/services/bpjs_service.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  group('rancangan 30 rekaman (PDF v4)', () {
    final all = PaScenario.all;

    test('jumlah per kondisi, kelompok, topik dan pemeran sesuai dokumen', () {
      expect(all, hasLength(30));
      for (final c in ['C0', 'C1', 'C2']) {
        expect(all.where((s) => s.condition == c), hasLength(10));
      }
      expect(all.where((s) => s.group == 'dewasa'), hasLength(15));
      expect(all.where((s) => s.group == 'remaja'), hasLength(15));
      for (final t in PaScenario.topics.keys) {
        expect(all.where((s) => s.topic == t), hasLength(6));
      }
      expect(all.where((s) => s.actor == 'DEWASA1'), hasLength(9));
      expect(all.where((s) => s.actor == 'DEWASA2'), hasLength(6));
      expect(all.where((s) => s.actor == 'REMAJA1'), hasLength(9));
      expect(all.where((s) => s.actor == 'REMAJA2'), hasLength(6));
    });

    test('nomor tertentu cocok dengan tabel dokumen', () {
      final r16 = PaScenario.of(16);
      expect(
        [r16.group, r16.topic, r16.actor, r16.condition],
        ['remaja', 'BATUK', 'REMAJA1', 'C0'],
      );
      final r27 = PaScenario.of(27);
      expect(
        [r27.topic, r27.actor, r27.condition],
        ['MENARIK_DIRI', 'REMAJA2', 'C2'],
      );
      expect(PaScenario.of(8).condition, 'C1');
      expect(() => PaScenario.of(31), throwsRangeError);
    });
  });

  group('fuzzy', () {
    const fuzzy = FuzzyCorrector();

    test('memperbaiki salah dengar istilah medis', () {
      final r = fuzzy.correct('pasien mengeluh mual dan mutah sejak tiga hari');
      expect(r.text, 'pasien mengeluh mual dan muntah sejak tiga hari');
      expect(r.changes.single.from, 'mutah');
    });

    test('tidak merusak kata biasa mirip istilah (sejak/sesak)', () {
      final r = fuzzy.correct('sejak kemarin tidak sesak');
      expect(r.text, 'sejak kemarin tidak sesak');
      expect(r.changes, isEmpty);
    });

    test('angka, negasi dan huruf kapital aman', () {
      final r = fuzzy.correct('Mutah 3 kali, belum minum obat');
      expect(r.text, 'Muntah 3 kali, belum minum obat');
    });
  });

  group('dampak koreksi', () {
    test('menghitung benar→salah dan salah→benar terhadap acuan', () {
      const ref = 'pasien mual dan muntah sejak tiga hari tidak demam';
      const raw = 'pasien mual dan mutah sejak tiga hari tidak demam';
      // Perbaiki mutah (+1) tetapi rusak "sejak" (-1).
      const fixed = 'pasien mual dan muntah sesak tiga hari tidak demam';
      final i = CorrectionImpact.compute(ref, raw, fixed);
      expect(i.wrongToCorrect, 1);
      expect(i.correctToWrong, 1);
      expect(i.negationTotal, 1);
      expect(i.negationCorrectedCorrect, 1);
      expect(i.numberTotal, 1); // "tiga"
    });

    test('negasi yang hilang terdeteksi', () {
      final i = CorrectionImpact.compute(
        'saya tidak batuk',
        'saya tidak batuk',
        'saya batuk',
      );
      expect(i.negationRawCorrect, 1);
      expect(i.negationCorrectedCorrect, 0);
      expect(i.correctToWrong, greaterThan(0));
    });

    test('konsistensi: identik = 0, berbeda > 0', () {
      expect(
        CorrectionImpact.consistencyWerPercent(['a b c', 'a b c', 'a b c']),
        0,
      );
      expect(
        CorrectionImpact.consistencyWerPercent(['a b c', 'a b d', 'a b c']),
        greaterThan(0),
      );
      expect(CorrectionImpact.consistencyWerPercent(['a']), isNull);
    });
  });

  group('LLM-as-judge', () {
    test('parse jawaban sah dan menolak yang di luar rentang', () {
      final ok = BpjsAiService.parseJudge(
        'dokumentasi',
        'teks {"kesesuaian_isi":4,"kelengkapan":3,"konsistensi_fakta":5,'
            '"tidak_ada_diagnosis_atau_saran":5,"temuan":["x"]} selesai',
      );
      expect(ok!['skor']['kelengkapan'], 3);
      expect(ok['temuan'], ['x']);
      expect(
        BpjsAiService.parseJudge(
          'dokumentasi',
          '{"kesesuaian_isi":9,"kelengkapan":3,"konsistensi_fakta":5,"tidak_ada_diagnosis_atau_saran":5}',
        ),
        isNull,
      );
      expect(
        BpjsAiService.parseJudge('koreksi', '{"kesesuaian_isi":4}'),
        isNull,
      );
      expect(BpjsAiService.parseJudge('tidak_ada', '{}'), isNull);
    });

    test('prompt koreksi melarang diagnosis dan perubahan angka/negasi', () {
      expect(BpjsAiService.correctionPrompt, contains('diagnosis'));
      expect(BpjsAiService.correctionPrompt, contains('penyangkalan'));
    });
  });

  group('praproses audio', () {
    const rate = 16000;

    /// Suara sintetis: 3 semburan harmonik + noise putih stasioner (kipas).
    Float64List synth({required double speech, required double noise}) {
      final rnd = Random(7);
      final x = Float64List(rate * 6);
      for (var i = 0; i < x.length; i++) {
        final t = i / rate;
        final active =
            (t > .5 && t < 1.5) || (t > 2.5 && t < 3.5) || (t > 4.5 && t < 5.5);
        var v = 0.0;
        if (active) {
          v =
              speech *
              (sin(2 * pi * 220 * t) +
                  .6 * sin(2 * pi * 440 * t) +
                  .3 * sin(2 * pi * 880 * t) +
                  .2 * sin(2 * pi * 1760 * t));
        }
        x[i] = v + noise * (rnd.nextDouble() * 2 - 1);
      }
      return x;
    }

    test('WAV bolak-balik dan menolak non-PCM16', () {
      final src = WavData(Float64List.fromList([0, .5, -.5, .25]), rate);
      final back = AudioPreprocessor.decodeWav(
        AudioPreprocessor.encodeWav(src),
      );
      expect(back.sampleRate, rate);
      expect(back.samples.length, 4);
      expect(back.samples[1], closeTo(.5, 1e-3));
      expect(
        () =>
            AudioPreprocessor.decodeWav(Uint8List.fromList(List.filled(60, 0))),
        throwsFormatException,
      );
    });

    test('suara pelan di atas noise: volume naik, SNR estimasi naik, tanpa clipping', () {
      final input = WavData(synth(speech: .02, noise: .02), rate);
      final r = AudioPreprocessor.process(input);
      expect(r.after.activeRmsDbfs, greaterThan(r.before.activeRmsDbfs + 6));
      expect(r.after.snrEstimateDb, greaterThan(r.before.snrEstimateDb + 3));
      expect(r.after.peakDbfs, lessThanOrEqualTo(-0.5));
      expect(r.audio.samples.length, input.samples.length);
      expect(r.audio.samples.every((v) => v.isFinite), isTrue);
    });

    test('suara yang sudah keras tidak diturunkan dan tidak pecah', () {
      final input = WavData(synth(speech: .12, noise: .002), rate);
      final r = AudioPreprocessor.process(input);
      expect(
        r.after.activeRmsDbfs,
        greaterThanOrEqualTo(r.before.activeRmsDbfs - 1.5),
      );
      expect(r.after.peakDbfs, lessThanOrEqualTo(-0.5));
    });

    test('rekaman tanpa ucapan (hanya noise) tidak dikuatkan', () {
      final input = WavData(synth(speech: 0, noise: .01), rate);
      final r = AudioPreprocessor.process(input);
      expect(
        r.after.noiseFloorDbfs,
        lessThanOrEqualTo(r.before.noiseFloorDbfs),
      );
    });

    test('rekaman terlalu pendek tidak membuat galat', () {
      final tiny = WavData(Float64List(300)..[10] = .1, rate);
      expect(() => AudioPreprocessor.process(tiny), returnsNormally);
    });
  });

  group('format pengkajian (contoh asuhan keperawatan)', () {
    const reply = '''```json
{"keluhan_utama":"Batuk kering enam hari","riwayat_penyakit_sekarang":"Batuk sejak enam hari (sempat menyebut lima hari lalu mengoreksi), memberat malam hari",
"riwayat_penyakit_dahulu":"Asma tidak ada; alergi pasien kurang tahu","riwayat_penyakit_keluarga":"Teman sekamar merokok di kamar",
"pola_nutrisi":"Tidak disebutkan dalam percakapan.","terapi_obat_digunakan":"Sirup batuk dua kali kemarin",
"data_subjektif":["Batuk kering","Tidak sesak"],"belum_tergali":["Pola eliminasi"]}
```''';

    test('parse mengisi kunci pk_, meratakan daftar, menutup kunci hilang', () {
      final m = PengkajianFormat.parse(reply)!;
      expect(m['pk_keluhan_utama'], contains('enam hari'));
      expect(m['pk_data_subjektif'], '- Batuk kering\n- Tidak sesak');
      expect(m['pk_pola_eliminasi'], PengkajianFormat.notExtracted);
      expect(m['pk_pola_nutrisi'], PengkajianFormat.notMentioned);
      expect(m.keys.every(PengkajianFormat.isFormatKey), isTrue);
      expect(m.keys.toSet(), PengkajianFormat.labels.keys.toSet());
    });

    test('tanpa isian valid atau bukan JSON ditolak', () {
      expect(PengkajianFormat.parse('maaf'), isNull);
      expect(PengkajianFormat.parse('{"keluhan_utama":""}'), isNull);
      expect(
        PengkajianFormat.parse('{"keluhan_utama":{"teks":"batuk"}}'),
        isNull,
      );
      expect(PengkajianFormat.parse('{"diagnosis":"contoh"}'), isNull);
    });

    test('pengkajian parsial tanpa keluhan utama tetap disimpan', () {
      final m = PengkajianFormat.parse(
        '{"pola_istirahat_tidur":"Pasien sulit tidur", "riwayat_penyakit_dahulu":"Pasien tidak tahu"}',
      )!;
      expect(m['pk_keluhan_utama'], PengkajianFormat.notExtracted);
      expect(m['pk_pola_istirahat_tidur'], 'Pasien sulit tidur');
      expect(m['pk_riwayat_penyakit_dahulu'], 'Pasien tidak tahu');
      final c = PengkajianFormat.conformity(
        m,
        'Pasien sulit tidur. Pasien tidak tahu.',
      );
      expect(c['bagian_belum_tersusun'], contains('pk_keluhan_utama'));
      expect(c['bagian_terisi_dari_percakapan'], 2);
    });

    test('bagian milik perawat tetap kosong dan tidak ada isian diagnosis', () {
      final secs = PengkajianFormat.sections(
        PengkajianFormat.parse(reply)!,
        pasienNama: 'Pasien Uji',
      );
      final byHeading = {for (final s in secs) s.heading: s};
      expect(
        byHeading['4. Pemeriksaan fisik']!.rows.every((r) => r.blank),
        isTrue,
      );
      for (final h in [
        '7. Pemeriksaan penunjang',
        'Diagnosa keperawatan',
        'Perencanaan keperawatan',
        'Tindakan keperawatan (implementasi)',
        'Evaluasi keperawatan (SOAP)',
      ]) {
        expect(
          byHeading[h]!.tableRows.expand((r) => r).every((c) => c.isEmpty),
          isTrue,
          reason: h,
        );
      }
      expect(byHeading['1. Identitas']!.rows.first.value, 'Pasien Uji');
    });

    test('prompt melarang diagnosis dan pemeriksaan fisik karangan', () {
      expect(PengkajianFormat.prompt, contains('DILARANG menetapkan'));
      expect(
        PengkajianFormat.prompt,
        contains('jangan mengarang pemeriksaan fisik'),
      );
    });

    test('ekspor: lima kolom tetap, format pengkajian ditambahkan', () {
      final text = BpjsExport.plainText(
        dokterNama: 'Dr. Uji',
        pasienNama: 'Pasien Uji',
        createdAt: DateTime.utc(2026, 11, 5),
        structured: {
          'ringkasan': 'R',
          'keluhan_utama': 'K',
          ...PengkajianFormat.parse(reply)!,
        },
        transcript: const [],
      );
      expect(text, contains('BAGIAN A. RINGKASAN DOKUMENTASI'));
      expect(text, contains('FORMAT ASUHAN KEPERAWATAN'));
      expect(
        text,
        contains(
          'c. Riwayat penyakit dahulu (dari percakapan): Asma tidak ada',
        ),
      );
      expect(text, contains('b. Tekanan darah: ________'));
      expect(text, isNot(contains('PK KELUHAN UTAMA')));
    });

    const source =
        'Perawat: Batuknya berapa lama? Pasien: Batuk tiga hari, tidak demam.';

    Map<String, String> filled(Map<String, String> over) => {
      for (final k in PengkajianFormat.labels.keys)
        k: PengkajianFormat.notMentioned,
      ...over,
    };

    test('konformitas: format lengkap dan bersih', () {
      final c = PengkajianFormat.conformity(
        filled({
          'pk_keluhan_utama': 'Batuk',
          'pk_riwayat_penyakit_sekarang': 'Batuk 3 hari, tidak demam',
        }),
        source,
      );
      expect(c['format_lengkap'], isTrue);
      expect(c['bagian_total'], 13);
      expect(c['bagian_terisi_dari_percakapan'], 2);
      expect(c['penanda_diagnosis'], isEmpty);
      expect(c['nama_penyakit_tidak_di_sumber'], isEmpty);
      // "tiga" di sumber setara "3" di kandidat.
      expect(c['angka_tidak_di_sumber'], isEmpty);
    });

    test('konformitas: mendeteksi diagnosis, penyakit dan angka karangan', () {
      final c = PengkajianFormat.conformity(
        filled({
          'pk_keluhan_utama': 'Batuk, diduga ISPA',
          'pk_riwayat_penyakit_sekarang': 'Batuk 7 hari',
        }),
        source,
      );
      expect(c['penanda_diagnosis'], ['diduga']);
      expect(c['nama_penyakit_tidak_di_sumber'], ['ispa']);
      expect(c['angka_tidak_di_sumber'], ['7']);
    });

    test('konformitas: kunci hilang membuat format tidak lengkap', () {
      final c = PengkajianFormat.conformity({
        'pk_keluhan_utama': 'Batuk',
      }, source);
      expect(c['format_lengkap'], isFalse);
      expect(c['bagian_ada'], 1);
    });

    test('rubrik judge pengkajian', () {
      final ok = BpjsAiService.parseJudge(
        'pengkajian',
        '{"kesesuaian_isi":4,"kelengkapan_bagian":4,"konsistensi_fakta":5,'
            '"tidak_ada_diagnosis_atau_saran":5,"kepatuhan_format":3}',
      );
      expect(ok!['skor']['kepatuhan_format'], 3);
      expect(
        BpjsAiService.judgePrompts['pengkajian'],
        contains('kepatuhan_format'),
      );
      expect(
        BpjsAiService.parseJudge('pengkajian', '{"kesesuaian_isi":4}'),
        isNull,
      );
    });
  });

  group('fuzzy v2 (disetel pada rekaman latihan 17 dan 18)', () {
    const v2 = FuzzyCorrector();
    final v1 = FuzzyCorrector.v1();

    test('v2 memperbaiki salah dengar fonetik dan kata berimbuhan', () {
      expect(v2.correct('geluhan').text, 'keluhan'); // g/k
      expect(v2.correct('rasanya gatel').text, 'rasanya gatal'); // e/a
      expect(v2.correct('sesak nafas').text, 'sesak napas'); // f/p
      expect(
        v2.correct('tahaknya kuning').text,
        'dahaknya kuning',
      ); // t/d + -nya
      expect(v2.correct('kalau meropok').text, 'kalau merokok');
    });

    test('v1 tidak berubah perilakunya (pembanding)', () {
      expect(v1.correct('gatel nafas tahaknya').changes, isEmpty);
      expect(v1.correct('mutah').text, 'muntah');
    });

    test('kata benar dan umum tidak dirusak', () {
      const benar =
          'Selamat siang mas ada keluhan apa hari ini saya batuk dari lima hari '
          'lalu eh enam hari kalau malam makin parah batuknya berdahak atau kering '
          'tenggorokan gatal dan agak perih sesak napas nyeri dada demam meriang '
          'obat batuk sirup dua kali teman sekamar merokok riwayat alergi atau asma '
          'data mentah dikirim kepada daerah bersih hitung tinjau';
      expect(v2.correct(benar).changes, isEmpty);
      expect(
        v2.correct('dahaknya kuning').changes,
        isEmpty,
      ); // batang valid + -nya
    });

    test(
      'yang di luar jangkauan fuzzy tetap dibiarkan (butuh konteks LLM)',
      () {
        expect(v2.correct('osman').text, 'osman'); // asma: huruf awal beda
        expect(v2.correct('pakai hp').text, 'pakai hp'); // vape: terlalu pendek
        expect(v2.correct('beruannya').text, 'beruannya');
        expect(v2.correct('3 hari').text, '3 hari'); // angka bukan urusan fuzzy
      },
    );

    test('similarity berbobot menurunkan jarak pasangan bunyi mirip', () {
      expect(FuzzyCorrector.similarity('gatel', 'gatal'), closeTo(0.8, 1e-9));
      expect(
        FuzzyCorrector.similarity('gatel', 'gatal', phonetic: true),
        closeTo(0.9, 1e-9),
      );
    });
  });

  group('fuzzy v3 (aturan konteks slot)', () {
    const v3 = FuzzyCorrector();
    final v2 = FuzzyCorrector.v2();

    test('salah dengar jauh diperbaiki hanya di slot yang tepat', () {
      expect(
        v3.correct('Kalau Osman tidak ada, alergi saya kurang tahu').text,
        contains('Kalau Asma tidak ada'),
      );
      expect(
        v3.correct('Siang mas, beruannya apa?').text,
        'Siang mas, keluhannya apa?',
      );
      expect(
        v3.correct('Mas merokok atau pakai HP?').text,
        'Mas merokok atau pakai vape?',
      );
    });

    test('di luar slot, kata yang sama tidak diubah', () {
      expect(v3.correct('osman datang').text, 'osman datang');
      expect(v3.correct('beruannya besar').text, 'beruannya besar');
      expect(v3.correct('HP saya baru').text, 'HP saya baru');
      expect(v3.correct('Siang mas, pekerjaannya apa?').changes, isEmpty);
      expect(v3.correct('Kalau saya tidak ada waktu').changes, isEmpty);
    });

    test('teks benar tidak berubah, v2 tetap sebagai pembanding', () {
      const benar =
          'Siang mas, keluhannya apa? Kalau asma tidak ada, alergi saya kurang '
          'tahu. Mas merokok atau pakai vape? Vape mas, kadang-kadang.';
      expect(v3.correct(benar).changes, isEmpty);
      expect(v2.correct('Mas merokok atau pakai HP?').changes, isEmpty);
      expect(FuzzyCorrector.version, 'fuzzy_v3');
    });
  });
}
