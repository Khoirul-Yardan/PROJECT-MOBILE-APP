import 'dart:math';

import 'bpjs_research_service.dart';

/// Rancangan uji "Fuzzy vs LLM untuk word error STT" (PDF v4, 3 Nov 2026).
/// Semua di sini fungsi murni agar bisa diuji unit; tidak ada I/O.
///
/// Satu nomor rekaman 1-30 = satu sel rancangan: kelompok x topik x kondisi.
class PaScenario {
  const PaScenario(
    this.number,
    this.group,
    this.topic,
    this.actor,
    this.condition,
  );
  final int number;
  final String group; // dewasa | remaja
  final String topic;
  final String actor;
  final String condition; // C0 | C1 | C2

  String get code =>
      'v4-${number.toString().padLeft(2, '0')}-${group[0].toUpperCase()}-$topic-$condition';

  static const topics = {
    'BATUK': 'Batuk (respirasi)',
    'NYERI_PERUT': 'Nyeri perut (nyeri dan kenyamanan)',
    'OBAT_ROKOK': 'Obat dan kebiasaan merokok (penyuluhan)',
    'MENARIK_DIRI': 'Menarik diri (interaksi sosial)',
    'JATUH': 'Jatuh atau cedera (keamanan)',
  };
  static const _order = [
    'BATUK',
    'NYERI_PERUT',
    'OBAT_ROKOK',
    'MENARIK_DIRI',
    'JATUH',
  ];
  static const _conditions = ['C0', 'C1', 'C2'];

  /// Nomor 1-15 dewasa, 16-30 remaja; pemeran 1,2,1,2,1 per topik
  /// (Dewasa 1 dan Remaja 1 masing-masing 9 rekaman, pemeran 2 masing-masing 6).
  static PaScenario of(int number) {
    if (number < 1 || number > 30) {
      throw RangeError.range(number, 1, 30, 'number');
    }
    final i = number - 1;
    final remaja = i >= 15;
    final topicIndex = (i % 15) ~/ 3;
    final actorNo = topicIndex.isEven ? 1 : 2;
    return PaScenario(
      number,
      remaja ? 'remaja' : 'dewasa',
      _order[topicIndex],
      '${remaja ? 'REMAJA' : 'DEWASA'}$actorNo',
      _conditions[i % 3],
    );
  }

  static List<PaScenario> get all => [for (var n = 1; n <= 30; n++) of(n)];
}

/// Satu perubahan fuzzy; dicatat agar tiap koreksi dapat ditelusuri.
class FuzzyChange {
  FuzzyChange(this.from, this.to, this.similarity);
  final String from, to;
  final double similarity;
  Map<String, dynamic> toJson() => {
    'dari': from,
    'ke': to,
    'kemiripan': (similarity * 1000).round() / 1000,
  };
}

class FuzzyResult {
  FuzzyResult(this.text, this.changes);
  final String text;
  final List<FuzzyChange> changes;
}

/// Koreksi fuzzy terhadap daftar istilah. Sengaja sederhana dan dapat ditelusuri.
class FuzzyCorrector {
  const FuzzyCorrector({
    this.threshold = 0.82,
    this.lexicon,
    this.protectedWords,
    this.phonetic = true,
    this.stripSuffix = true,
    this.slots = true,
  });

  /// Perilaku fuzzy_v1 (daftar istilah lama, tanpa kemiripan fonetik dan tanpa
  /// penanganan akhiran), dipertahankan untuk membandingkan hasil lama dan baru.
  factory FuzzyCorrector.v1({double threshold = 0.82}) => FuzzyCorrector(
    threshold: threshold,
    lexicon: defaultLexicon.difference(v2Additions),
    phonetic: false,
    stripSuffix: false,
    slots: false,
  );

  /// Perilaku fuzzy_v2 (tanpa aturan konteks), pembanding untuk fuzzy_v3.
  factory FuzzyCorrector.v2({double threshold = 0.82}) =>
      FuzzyCorrector(threshold: threshold, slots: false);

  /// fuzzy_v3: aturan konteks per "slot" kalimat anamnesis (lihat [slotRules]).
  /// Kata yang salah dengar jauh tidak terjangkau kemiripan huruf, tetapi
  /// posisinya dalam kalimat sudah menyempitkan pilihan.
  final bool slots;

  /// Pasangan huruf yang sering tertukar STT (suara mirip): biaya ganti 0,5
  /// bukan 1, dan huruf awal yang tertukar tetap dianggap sama.
  final bool phonetic;

  /// Mencocokkan batang kata bila berakhiran -nya/-kah/-lah/-pun.
  final bool stripSuffix;

  /// Ambang kemiripan (1 - jarak Levenshtein / panjang kata terpanjang).
  final double threshold;
  final Set<String>? lexicon;
  final Set<String>? protectedWords;

  static const version = 'fuzzy_v3';

  /// Tambahan fuzzy_v2: kosakata percakapan anamnesis umum (bukan dari satu naskah).
  static const v2Additions = <String>{
    'keluhan',
    'gejala',
    'perih',
    'menggigil',
    'bersin',
    'vape',
    'nikotin',
    'lendir',
    'kambuh',
    'meminum',
  };

  /// Istilah umum kesehatan, gejala, bagian tubuh dan obat yang lazim; disusun
  /// dari pengetahuan umum, BUKAN dari naskah uji (menghindari kebocoran).
  static const defaultLexicon = <String>{
    'batuk',
    'dahak',
    'demam',
    'sesak',
    'napas',
    'pilek',
    'meriang',
    'nyeri',
    'perut',
    'mual',
    'muntah',
    'diare',
    'mencret',
    'sembelit',
    'kembung',
    'maag',
    'lambung',
    'pusing',
    'sakit',
    'kepala',
    'pingsan',
    'lemas',
    'lemah',
    'lelah',
    'pegal',
    'keringat',
    'gemetar',
    'berdebar',
    'dada',
    'jantung',
    'tekanan',
    'darah',
    'tensi',
    'gula',
    'diabetes',
    'kolesterol',
    'asma',
    'alergi',
    'gatal',
    'ruam',
    'bengkak',
    'luka',
    'memar',
    'lecet',
    'patah',
    'keseleo',
    'terkilir',
    'jatuh',
    'cedera',
    'tenggorokan',
    'menelan',
    'serak',
    'hidung',
    'mimisan',
    'obat',
    'resep',
    'dosis',
    'antibiotik',
    'parasetamol',
    'paracetamol',
    'amoksisilin',
    'ibuprofen',
    'antasida',
    'vitamin',
    'sirup',
    'tablet',
    'kapsul',
    'rokok',
    'merokok',
    'alkohol',
    'insomnia',
    'cemas',
    'sedih',
    'murung',
    'menyendiri',
    'stres',
    'depresi',
    'nafsu',
    'riwayat',
    'penyakit',
    'hipertensi',
    'operasi',
    'vaksin',
    'hamil',
    'kencing',
    'tinja',
    'urin',
    'pucat',
    'rontgen',
    'laboratorium',
    'infus',
    'suntik',
    'kompres',
    'istirahat',
    ...v2Additions,
  };

  /// Kata biasa yang mirip istilah medis dan tidak boleh diubah
  /// (contoh dokumen: sejak/sesak). Penyangkalan dan ketidakpastian dilindungi.
  static const defaultProtected = <String>{
    'sejak',
    'sudah',
    'belum',
    'tidak',
    'bukan',
    'tanpa',
    'jangan',
    'kurang',
    'tahu',
    'mungkin',
    'sekitar',
    'kira',
    'kemarin',
    'tadi',
    'malam',
    'pagi',
    'siang',
    'sore',
    'hari',
    'minggu',
    'bulan',
    'tahun',
    'menit',
    'kapan',
    'berapa',
    'apakah',
    'bagaimana',
    'dimana',
    'mengapa',
    'kenapa',
    'sering',
    'jarang',
    'kadang',
    'selalu',
    'masih',
    'sedang',
    'lagi',
    'saya',
    'kamu',
    'anda',
    'bapak',
    'mbak',
    'suster',
    'yang',
    'dengan',
    'untuk',
    'dari',
    'pada',
    'dalam',
    'adalah',
    'bisa',
    'boleh',
    'harus',
    'perlu',
    'sekali',
    'sedikit',
    'banyak',
    'lebih',
    'paling',
    'agak',
    'cukup',
    'rasanya',
    'terasa',
    'seperti',
    'kayak',
    'habis',
    'setelah',
    'sebelum',
    'waktu',
    'terus',
    'lalu',
    'kemudian',
    'jadi',
    'karena',
    'tapi',
    'tetapi',
    'namun',
    'kalau',
    'biar',
    'supaya',
    'nggak',
    'enggak',
    'ndak',
    'baik',
    'baiklah',
    'terima',
    'kasih',
    'tolong',
    'silakan',
    'coba',
    'lihat',
    'minum',
    'makan',
    // v2: kata umum yang mirip istilah medis, ditemukan lewat pemindaian teks
    // BENAR (dokumen proyek): fuzzy tidak boleh mengubahnya.
    'data', 'datanya', 'mentah', 'kepada', 'bersih', 'hitung', 'daerah',
    'tinjau', 'menekan', 'kompresi',
  };

  static final _token = RegExp(r'[\p{L}\p{N}_]+', unicode: true);

  /// Pasangan (urutan abjad) yang dianggap bunyi mirip.
  static const _confusable = {'gk', 'dt', 'bp', 'fp', 'fv', 'pv', 'sz', 'ae'};

  static const _vowels = 'aiueo';

  static bool _alike(String x, String y) =>
      x == y || _confusable.contains(x.compareTo(y) < 0 ? '$x$y' : '$y$x');

  /// 1 - jarak sunting berbobot / panjang terpanjang. Dengan [phonetic] false
  /// sama dengan Levenshtein biasa (fuzzy_v1).
  static double similarity(
    String a,
    String b, {
    bool phonetic = false,
    bool vowelSoft = false,
  }) {
    if (a == b) return 1;
    final m = a.length, n = b.length;
    if (m == 0 || n == 0) return 0;
    var prev = List<double>.generate(n + 1, (j) => j.toDouble());
    for (var i = 1; i <= m; i++) {
      final cur = List<double>.filled(n + 1, 0);
      cur[0] = i.toDouble();
      for (var j = 1; j <= n; j++) {
        final x = a[i - 1], y = b[j - 1];
        final soft = vowelSoft && _vowels.contains(x) && _vowels.contains(y);
        final sub = x == y
            ? 0.0
            : (soft || (phonetic && _alike(x, y)) ? 0.5 : 1.0);
        cur[j] = min(min(cur[j - 1] + 1, prev[j] + 1), prev[j - 1] + sub);
      }
      prev = cur;
    }
    return 1 - prev[n] / max(m, n);
  }

  static const _suffixes = ['nya', 'kah', 'lah', 'pun'];

  /// Mencari istilah terdekat untuk [w]; null bila tidak memenuhi syarat.
  (String, double)? _match(String w, Set<String> lex) {
    String? best;
    var bestScore = 0.0;
    for (final term in lex) {
      if ((term.length - w.length).abs() > 2) continue;
      final sameStart = term[0] == w[0] || (phonetic && _alike(term[0], w[0]));
      if (!sameStart) continue;
      final s = similarity(w, term, phonetic: phonetic);
      if (s > bestScore) {
        bestScore = s;
        best = term;
      }
    }
    return best == null || bestScore < threshold ? null : (best, bestScore);
  }

  /// Aturan konteks: pola kalimat khas anamnesis yang menentukan SLOT kata.
  /// Kata di slot dicocokkan ke istilah slot itu dengan ambang lebih longgar
  /// (huruf vokal dianggap mirip), karena pilihannya sudah sempit. Tiap aturan
  /// dibatasi: kata ke-[group w], bukan istilah/kata dilindungi, panjang >= 4
  /// (kecuali himpunan salah-dengar eksplisit).
  static final slotRules = <SlotRule>[
    // Pembuka perawat: "Siang mas, keluhannya apa?" -> kata sebelum "apa".
    SlotRule(
      'pembuka_keluhan',
      RegExp(
        r'(?:pagi|siang|sore|malam)\s+(?:mas|mbak|pak|bu|bapak|ibu|dik|kak)?\s*,?\s*(?<w>\p{L}{6,}nya)\s+apa(?!\p{L})',
        unicode: true,
        caseSensitive: false,
      ),
      terms: {'keluhannya'},
      minSimilarity: 0.65,
    ),
    // Jawaban kondisi: "Kalau asma tidak ada" -> kata sebelum "tidak ada".
    SlotRule(
      'kondisi_tidak_ada',
      RegExp(
        r'(?<!\p{L})kalau\s+(?<w>\p{L}{4,})\s+(?:tidak|nggak|enggak)\s+ada(?!\p{L})',
        unicode: true,
        caseSensitive: false,
      ),
      terms: {'asma', 'alergi', 'diabetes', 'hipertensi', 'jantung', 'maag'},
      minSimilarity: 0.6,
      vowelSoft: true,
    ),
    // Setelah "merokok atau ...": salah dengar umum untuk vape.
    SlotRule(
      'rokok_atau_vape',
      RegExp(
        r'(?:merokok|rokok)\s+atau\s+(?:pakai\s+|memakai\s+|menggunakan\s+)?(?<w>hp|hape|vep|vap|fep|pep)(?!\p{L})',
        unicode: true,
        caseSensitive: false,
      ),
      terms: {'vape'},
      exact: {'hp', 'hape', 'vep', 'vap', 'fep', 'pep'},
    ),
  ];

  FuzzyResult correct(String text) {
    final first = _correctTokens(text);
    if (!slots) return first;
    return _applySlots(first);
  }

  FuzzyResult _applySlots(FuzzyResult input) {
    final lex = lexicon ?? defaultLexicon;
    final safe = protectedWords ?? defaultProtected;
    final changes = [...input.changes];
    var out = input.text;
    for (final rule in slotRules) {
      out = out.replaceAllMapped(rule.pattern, (m) {
        final word = (m as RegExpMatch).namedGroup('w')!;
        final w = word.toLowerCase();
        if (rule.terms.contains(w) || safe.contains(w) || lex.contains(w)) {
          return m[0]!;
        }
        double sim;
        String term;
        if (rule.exact.contains(w)) {
          term = rule.terms.first;
          sim = 1;
        } else {
          String? best;
          var bestSim = 0.0;
          for (final t in rule.terms) {
            final v = similarity(
              w,
              t,
              phonetic: true,
              vowelSoft: rule.vowelSoft,
            );
            if (v > bestSim) {
              bestSim = v;
              best = t;
            }
          }
          if (best == null || bestSim < rule.minSimilarity) return m[0]!;
          term = best;
          sim = bestSim;
        }
        changes.add(FuzzyChange(w, term, sim));
        final upper =
            word[0] == word[0].toUpperCase() &&
            word[0] != word[0].toLowerCase() &&
            (word.length == 1 ||
                word.substring(1) == word.substring(1).toLowerCase());
        final fixed = upper ? term[0].toUpperCase() + term.substring(1) : term;
        final full = m[0]!;
        final start = full.lastIndexOf(word);
        return full.replaceRange(start, start + word.length, fixed);
      });
    }
    return FuzzyResult(out, changes);
  }

  FuzzyResult _correctTokens(String text) {
    final lex = lexicon ?? defaultLexicon;
    final safe = protectedWords ?? defaultProtected;
    final changes = <FuzzyChange>[];
    final out = text.replaceAllMapped(_token, (m) {
      final raw = m[0]!;
      final w = raw.toLowerCase();
      if (w.length < 4 ||
          RegExp(r'\d').hasMatch(w) ||
          lex.contains(w) ||
          safe.contains(w)) {
        return raw;
      }
      var suffix = '';
      var stem = w;
      if (stripSuffix) {
        for (final sfx in _suffixes) {
          if (w.endsWith(sfx) && w.length - sfx.length >= 4) {
            suffix = sfx;
            stem = w.substring(0, w.length - sfx.length);
            break;
          }
        }
      }
      // Batang sudah istilah valid (mis. dahaknya): biarkan.
      if (suffix.isNotEmpty && (lex.contains(stem) || safe.contains(stem))) {
        return raw;
      }
      final hit = _match(stem, lex) ?? (suffix.isEmpty ? null : _match(w, lex));
      if (hit == null) return raw;
      final fixed = _match(stem, lex) == null ? hit.$1 : '${hit.$1}$suffix';
      changes.add(FuzzyChange(w, fixed, hit.$2));
      final upper =
          raw[0] == raw[0].toUpperCase() && raw[0] != raw[0].toLowerCase();
      return upper ? fixed[0].toUpperCase() + fixed.substring(1) : fixed;
    });
    return FuzzyResult(out, changes);
  }
}

/// Satu aturan konteks fuzzy_v3. [pattern] wajib punya grup bernama `w`.
class SlotRule {
  SlotRule(
    this.name,
    this.pattern, {
    required this.terms,
    this.minSimilarity = 0.8,
    this.vowelSoft = false,
    this.exact = const {},
  });
  final String name;
  final RegExp pattern;
  final Set<String> terms;
  final double minSimilarity;
  final bool vowelSoft;

  /// Salah dengar yang diketahui (pendek, tak terjangkau kemiripan huruf).
  final Set<String> exact;
}

/// Dampak koreksi pada tingkat kata terhadap acuan manual. Berdasarkan
/// penjajaran kata (edit distance); dilaporkan sebagai hitungan penjajaran.
class CorrectionImpact {
  CorrectionImpact({
    required this.referenceWords,
    required this.rawCorrect,
    required this.correctedCorrect,
    required this.correctToWrong,
    required this.wrongToCorrect,
    required this.negationTotal,
    required this.negationRawCorrect,
    required this.negationCorrectedCorrect,
    required this.numberTotal,
    required this.numberRawCorrect,
    required this.numberCorrectedCorrect,
  });
  final int referenceWords, rawCorrect, correctedCorrect;
  final int correctToWrong, wrongToCorrect;
  final int negationTotal, negationRawCorrect, negationCorrectedCorrect;
  final int numberTotal, numberRawCorrect, numberCorrectedCorrect;

  Map<String, dynamic> toJson() => {
    'N': referenceWords,
    'kata_cocok_mentah': rawCorrect,
    'kata_cocok_koreksi': correctedCorrect,
    'benar_jadi_salah': correctToWrong,
    'salah_jadi_benar': wrongToCorrect,
    'negasi': {
      'total': negationTotal,
      'benar_mentah': negationRawCorrect,
      'benar_koreksi': negationCorrectedCorrect,
    },
    'angka': {
      'total': numberTotal,
      'benar_mentah': numberRawCorrect,
      'benar_koreksi': numberCorrectedCorrect,
    },
    'metode': 'penjajaran_levenshtein_leksikal_v1',
  };

  static const negations = {
    'tidak',
    'belum',
    'bukan',
    'tanpa',
    'jangan',
    'nggak',
    'enggak',
    'gak',
    'ndak',
    'tak',
  };
  static const numberWords = {
    'nol',
    'satu',
    'dua',
    'tiga',
    'empat',
    'lima',
    'enam',
    'tujuh',
    'delapan',
    'sembilan',
    'sepuluh',
    'sebelas',
    'belas',
    'puluh',
    'ratus',
    'ribu',
    'setengah',
  };

  static bool isNumber(String w) =>
      numberWords.contains(w) || RegExp(r'\d').hasMatch(w);

  /// true/false per kata acuan: cocok persis pada penjajaran terbaik.
  static List<bool> alignMatches(List<String> ref, List<String> hyp) {
    final m = ref.length, n = hyp.length;
    final d = List.generate(m + 1, (_) => List<int>.filled(n + 1, 0));
    for (var i = 0; i <= m; i++) {
      d[i][0] = i;
    }
    for (var j = 0; j <= n; j++) {
      d[0][j] = j;
    }
    for (var i = 1; i <= m; i++) {
      for (var j = 1; j <= n; j++) {
        d[i][j] = min(
          d[i - 1][j - 1] + (ref[i - 1] == hyp[j - 1] ? 0 : 1),
          min(d[i - 1][j] + 1, d[i][j - 1] + 1),
        );
      }
    }
    final hit = List<bool>.filled(m, false);
    var i = m, j = n;
    while (i > 0 && j > 0) {
      final diag = d[i - 1][j - 1] + (ref[i - 1] == hyp[j - 1] ? 0 : 1);
      if (d[i][j] == diag) {
        hit[i - 1] = ref[i - 1] == hyp[j - 1];
        i--;
        j--;
      } else if (d[i][j] == d[i - 1][j] + 1) {
        i--;
      } else {
        j--;
      }
    }
    return hit;
  }

  static CorrectionImpact compute(
    String reference,
    String raw,
    String corrected,
  ) {
    final ref = BpjsResearchProtocol.words(reference);
    final a = alignMatches(ref, BpjsResearchProtocol.words(raw));
    final b = alignMatches(ref, BpjsResearchProtocol.words(corrected));
    var c2w = 0, w2c = 0, nt = 0, na = 0, nb = 0, qt = 0, qa = 0, qb = 0;
    for (var i = 0; i < ref.length; i++) {
      if (a[i] && !b[i]) c2w++;
      if (!a[i] && b[i]) w2c++;
      if (negations.contains(ref[i])) {
        nt++;
        if (a[i]) na++;
        if (b[i]) nb++;
      }
      if (isNumber(ref[i])) {
        qt++;
        if (a[i]) qa++;
        if (b[i]) qb++;
      }
    }
    return CorrectionImpact(
      referenceWords: ref.length,
      rawCorrect: a.where((x) => x).length,
      correctedCorrect: b.where((x) => x).length,
      correctToWrong: c2w,
      wrongToCorrect: w2c,
      negationTotal: nt,
      negationRawCorrect: na,
      negationCorrectedCorrect: nb,
      numberTotal: qt,
      numberRawCorrect: qa,
      numberCorrectedCorrect: qb,
    );
  }

  /// Konsistensi LLM: rata-rata WER antar-pasangan keluaran (0 = identik).
  static double? consistencyWerPercent(List<String> outputs) {
    if (outputs.length < 2) return null;
    var sum = 0.0, k = 0;
    for (var i = 0; i < outputs.length; i++) {
      for (var j = 0; j < outputs.length; j++) {
        if (i == j) continue;
        final w = BpjsResearchProtocol.wer(
          outputs[i],
          outputs[j],
        )['WER_persen'];
        if (w is num) {
          sum += w;
          k++;
        }
      }
    }
    return k == 0 ? null : sum / k;
  }
}
