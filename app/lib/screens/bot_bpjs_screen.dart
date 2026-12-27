import 'dart:async';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:path_provider/path_provider.dart';
import 'package:record/record.dart';

import '../theme.dart';
import '../services/report_references.dart';
import '../widgets/hub_ui.dart';
import '../services/audio_level_meter.dart';
import '../services/bpjs_document.dart';
import '../services/bpjs_format.dart';
import '../services/bpjs_laporan_pdf.dart';
import '../services/supabase_service.dart';
import '../services/bpjs_service.dart';
import '../services/assemblyai_service.dart';
import '../services/web_hub_config.dart';
import 'bpjs_research_screen.dart';

enum _Stage { idle, listening, recording, processing, review, denied }

/// The nurse backed out of the personal-key dialog (only reachable when
/// this deployment has no shared relay key) — not a real failure, just
/// "stop and let the idle-state UI explain why."
class _CancelledException implements Exception {}

class BotBpjsScreen extends StatefulWidget {
  const BotBpjsScreen({super.key});
  @override
  State<BotBpjsScreen> createState() => _BotBpjsScreenState();
}

/// Rekaman terbaru milik [uid] di antara [paths]; milik akun lain diabaikan.
@visibleForTesting
String? latestPendingRecording(Iterable<String> paths, String uid) {
  final pattern = RegExp(
    '(^|[/\\\\])bpjs_session_${RegExp.escape(uid)}_(\\d+)\\.m4a\$',
  );
  String? best;
  var bestTime = -1;
  for (final path in paths) {
    final time = int.tryParse(pattern.firstMatch(path)?.group(2) ?? '');
    if (time != null && time > bestTime) {
      best = path;
      bestTime = time;
    }
  }
  return best;
}

class _BotBpjsScreenState extends State<BotBpjsScreen> {
  _Stage _stage = _Stage.idle;
  final AudioRecorder _recorder = AudioRecorder();
  String? _recordingPath;
  // Audio disimpan di perangkat (temp dir) sampai transkripnya benar-benar
  // tersimpan di database, supaya perawat tidak perlu anamnesis ulang. Dihapus
  // setelah tersimpan, saat perawat memilih membuangnya, atau setelah 24 jam.
  String? _pendingAudioPath;
  Timer? _elapsedTimer;
  Duration _elapsed = Duration.zero;

  String? _doctorName;
  String? _doctorInstansi;
  String? _patientName;
  DateTime? _sessionCreatedAt;
  String? _sessionId;
  final List<Map<String, String>> _segments = []; // {speaker, text}
  String? _providerLabel;
  Map<String, dynamic>? _metrics;
  bool _relabeledByLlm = false;
  int _view = 0; // 0 = transkrip, 1 = ringkasan AI, 2 = dokumen, 3 = banding
  bool _swapping = false;
  bool _swappedAfterDraft = false;
  bool _aiBusy = false;
  // Isi yang terakhir tersimpan di database, untuk mengenali suntingan perawat.
  Map<String, dynamic> _savedDraft = {};
  bool _documentSaved = false;
  ReportReferences? _references;
  Timer? _autosave;
  bool _savingEdits = false;
  BpjsAiCredential? _credential;
  String? _errorMessage;
  String? _processingNote;
  bool _exporting = false;
  final _editedKeys = <String>{};
  final Map<String, TextEditingController> _draftControllers = {};
  // Pengukuran level suara nyata (K-025): dBFS dari mikrofon HP.
  AudioLevelMeter _meter = AudioLevelMeter();
  Timer? _meterTimer;
  double? _level;
  Map<String, dynamic>? _levelSummary;
  bool _deviceNs = false;

  /// The draft as currently edited in the review screen — export/copy reads
  /// this instead of `_draft` directly, so a nurse's corrections are what
  /// actually gets sent, not the AI's first pass.
  Map<String, dynamic> get _editedDraft => {
    for (final entry in _draftControllers.entries) entry.key: entry.value.text,
  };

  @override
  void initState() {
    super.initState();
    _restorePendingAudio();
  }

  /// Rekaman yang belum diproses (layar ditutup / aplikasi mati) ditawarkan lagi.
  Future<void> _restorePendingAudio() async {
    try {
      final uid = SupabaseService.userId;
      if (uid == null) return;
      final dir = await getTemporaryDirectory();
      await _cleanupStaleAudio(dir);
      final files = await dir.list().where((f) => f is File).toList();
      final path = latestPendingRecording(files.map((f) => f.path), uid);
      if (path == null || !mounted || _stage != _Stage.idle) return;
      setState(() => _pendingAudioPath = path);
    } catch (_) {
      // Tanpa pemulihan pun layar tetap bisa dipakai.
    }
  }

  Future<bool> _confirmDiscardPending() async =>
      await showDialog<bool>(
        context: context,
        builder: (context) => AlertDialog(
          title: const Text('Rekaman belum diproses'),
          content: const Text(
            'Merekam baru akan menghapus rekaman sebelumnya. '
            'Untuk memakainya, pilih Batal lalu "Proses ulang rekaman".',
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context, false),
              child: const Text('Batal'),
            ),
            FilledButton(
              onPressed: () => Navigator.pop(context, true),
              child: const Text('Hapus dan rekam baru'),
            ),
          ],
        ),
      ) ??
      false;

  @override
  void dispose() {
    if (_autosave?.isActive == true) {
      _autosave?.cancel();
      unawaited(_saveEdits(leaving: true));
    }
    _elapsedTimer?.cancel();
    _meterTimer?.cancel();
    _recorder.dispose();
    for (final c in _draftControllers.values) {
      c.dispose();
    }
    super.dispose();
  }

  /// Mikrofon menyala begitu tombol ditekan. Nama pasien/dokter ditanyakan
  /// SETELAH rekaman berhenti (lihat [_ensureSessionInfo]) supaya tidak ada
  /// detik percakapan yang hilang selagi mengisi formulir.
  Future<void> _startSession() async {
    if (_pendingAudioPath != null && !await _confirmDiscardPending()) return;
    if (!mounted) return;
    // Rekaman baru = sesi baru; nama pasien sebelumnya tidak boleh terbawa.
    _patientName = null;
    _doctorName = null;
    _doctorInstansi = null;
    _sessionId = null;
    _sessionCreatedAt = null;
    setState(() {
      _stage = _Stage.listening;
      _errorMessage = null;
    });
    final hasPermission = await _recorder.hasPermission();
    if (!mounted) return;
    if (!hasPermission) {
      setState(() {
        _stage = _Stage.denied;
        _errorMessage = 'Izin mikrofon ditolak — aktifkan di pengaturan aplikasi lalu coba lagi.';
      });
      return;
    }

    final dir = await getTemporaryDirectory();
    await _discardPendingAudio();
    await _cleanupStaleAudio(dir);
    final path =
        '${dir.path}/bpjs_session_${SupabaseService.userId}_'
        '${DateTime.now().millisecondsSinceEpoch}.m4a';
    try {
      // AAC/m4a: good enough quality for speech, far smaller upload than
      // raw WAV — AssemblyAI accepts it directly, no transcoding needed.
      // Peredam noise/gema bawaan Android hanya bila dipilih (K-025);
      // bawaan mati supaya hasil sebanding dengan data sebelumnya.
      await _recorder.start(
        RecordConfig(
          encoder: AudioEncoder.aacLc,
          noiseSuppress: _deviceNs,
          echoCancel: _deviceNs,
        ),
        path: path,
      );
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _stage = _Stage.denied;
        _errorMessage = 'Gagal menyalakan perekam: $e';
      });
      return;
    }
    if (!mounted) return;
    _recordingPath = path;
    _segments.clear();
    _elapsed = Duration.zero;
    _elapsedTimer?.cancel();
    _elapsedTimer = Timer.periodic(const Duration(seconds: 1), (_) {
      if (!mounted) return;
      setState(() => _elapsed += const Duration(seconds: 1));
    });
    // Level suara ASLI dari mikrofon (bukan animasi): dibaca tiap 200 ms,
    // dipakai untuk batang level langsung dan ringkasan dBFS/Leq sesi.
    _meter = AudioLevelMeter();
    _level = null;
    _meterTimer?.cancel();
    _meterTimer = Timer.periodic(const Duration(milliseconds: 200), (_) async {
      try {
        final a = await _recorder.getAmplitude();
        _meter.add(a.current);
        if (mounted) setState(() => _level = _meter.current);
      } catch (_) {
        // Pembacaan level hanya tampilan; kegagalan tidak boleh menghentikan rekaman.
      }
    });
    setState(() => _stage = _Stage.recording);
  }

  /// Menanyakan nama pasien dan dokter tujuan bila belum terisi. false = batal.
  Future<bool> _ensureSessionInfo() async {
    if ((_patientName ?? '').isNotEmpty && (_doctorName ?? '').isNotEmpty) {
      return true;
    }
    if (!mounted) return false;
    final patientName = await _askPatientName();
    if (!mounted || patientName == null || patientName.trim().isEmpty) {
      return false;
    }
    final doctorInfo = await _askDoctorInfo();
    if (!mounted ||
        doctorInfo == null ||
        (doctorInfo['nama'] ?? '').trim().isEmpty) {
      return false;
    }
    _patientName = patientName.trim();
    _doctorName = doctorInfo['nama']!.trim();
    _doctorInstansi = doctorInfo['instansi']?.trim();
    return true;
  }

  Future<String?> _askPatientName() {
    final controller = TextEditingController();
    return showDialog<String>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Nama pasien'),
        content: TextField(
          controller: controller,
          autofocus: true,
          decoration: const InputDecoration(hintText: 'mis. Budi Santoso'),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, null),
            child: const Text('Batal'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, controller.text),
            child: const Text('Lanjut'),
          ),
        ],
      ),
    );
  }

  Future<Map<String, String>?> _askDoctorInfo() {
    final namaController = TextEditingController();
    final instansiController = TextEditingController();
    return showDialog<Map<String, String>>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Dokumentasi untuk dokter siapa?'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            TextField(
              controller: namaController,
              autofocus: true,
              decoration: const InputDecoration(
                labelText: 'Nama dokter',
                hintText: 'mis. dr. Budi Hartono',
              ),
            ),
            const SizedBox(height: 10),
            TextField(
              controller: instansiController,
              decoration: const InputDecoration(
                labelText: 'Instansi / RS (opsional)',
                hintText: 'mis. RS Ahmad Yani Surabaya',
              ),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, null),
            child: const Text('Batal'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, {
              'nama': namaController.text,
              'instansi': instansiController.text,
            }),
            child: const Text('Proses'),
          ),
        ],
      ),
    );
  }

  /// Fallback only — only shown when this deployment has no shared relay
  /// key (see _transcribeWithFallback). AssemblyAI does the actual speaker
  /// diarization (see assemblyai_service.dart for why on-device STT alone
  /// can't). Stored in Keystore/Keychain so it only needs to be entered
  /// once per device.
  Future<String?> _askAssemblyAiKey() {
    final controller = TextEditingController();
    return showDialog<String>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Kunci API AssemblyAI'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Dipakai untuk memisahkan suara perawat dan pasien secara akurat. '
              'Daftar gratis di assemblyai.com, salin API key dari dashboard.',
              style: TextStyle(fontSize: 12, color: AppColors.textMuted),
            ),
            const SizedBox(height: 10),
            TextField(
              controller: controller,
              autofocus: true,
              obscureText: true,
              decoration: const InputDecoration(
                hintText: 'Tempel API key di sini',
              ),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, null),
            child: const Text('Batal'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(context, controller.text.trim()),
            child: const Text('Simpan'),
          ),
        ],
      ),
    );
  }

  /// Tries the shared relay key first (see web/relay/server.js +
  /// docs/ASSEMBLYAI-DIARIZATION.md) — most deployments configure this, so
  /// most nurses never see a key prompt at all. Only falls back to asking
  /// for (and remembering) a personal AssemblyAI key when this specific
  /// deployment hasn't set a shared one.
  Future<SttResult> _transcribeWithFallback(File audioFile) async {
    try {
      return await AssemblyAiService.transcribeWithDiarization(
        audioFile,
        relayBaseUrl: WebHubConfig.baseUrl,
      );
    } on AssemblyAiRelayNotConfiguredException {
      var apiKey = await AssemblyAiConfigService.load();
      if (apiKey == null || apiKey.isEmpty) {
        if (!mounted) throw _CancelledException();
        apiKey = await _askAssemblyAiKey();
        if (apiKey == null || apiKey.isEmpty) throw _CancelledException();
        await AssemblyAiConfigService.save(apiKey);
      }
      return AssemblyAiService.transcribeWithDiarization(
        audioFile,
        apiKey: apiKey,
      );
    }
  }

  Future<void> _deleteAudioFile(String? path) async {
    if (path == null) return;
    try {
      await File(path).delete();
    } catch (_) {
      // Best-effort cleanup — a leftover temp file isn't worth failing over.
    }
  }

  Future<void> _discardPendingAudio() async {
    final p = _pendingAudioPath;
    _pendingAudioPath = null;
    await _deleteAudioFile(p);
  }

  /// Recordings abandoned by a crash/kill (never reached success or reset)
  /// must not linger in the temp dir: remove old session audio.
  Future<void> _cleanupStaleAudio(Directory dir) async {
    try {
      final cutoff = DateTime.now().subtract(const Duration(hours: 24));
      await for (final f in dir.list()) {
        if (f is! File) continue;
        final name = f.uri.pathSegments.last;
        if (!name.startsWith('bpjs_session_') || !name.endsWith('.m4a')) {
          continue;
        }
        if ((await f.lastModified()).isBefore(cutoff)) await f.delete();
      }
    } catch (_) {
      // Housekeeping only.
    }
  }

  Future<void> _stopAndProcess() async {
    _elapsedTimer?.cancel();
    _meterTimer?.cancel();
    final path = await _recorder.stop();
    _levelSummary = _meter.summary();
    await _processAudio(path ?? _recordingPath);
  }

  /// Re-run STT + documentation for a recording kept after a failed attempt.
  Future<void> _retryPending() => _processAudio(_pendingAudioPath);

  Future<void> _processAudio(String? audioPath) async {
    if (!mounted) return;
    if (!await _ensureSessionInfo()) {
      // Rekaman tidak hilang: disimpan sementara, bisa diproses ulang.
      _pendingAudioPath = audioPath;
      if (!mounted) return;
      setState(() {
        _stage = _Stage.idle;
        _errorMessage =
            'Nama pasien/dokter belum diisi.'
            '${audioPath != null ? ' Rekaman disimpan sementara di perangkat; tekan "Proses ulang rekaman" untuk melanjutkan.' : ''}';
      });
      return;
    }
    setState(() {
      _stage = _Stage.processing;
      _errorMessage = null;
      _processingNote = 'Memisahkan suara perawat dan pasien...';
    });

    if (audioPath == null || !await File(audioPath).exists()) {
      if (!mounted) return;
      _pendingAudioPath = null;
      setState(() {
        _errorMessage = 'Rekaman tidak ditemukan. Coba lagi.';
        _stage = _Stage.idle;
      });
      return;
    }

    const keptNote =
        ' Rekaman disimpan sementara di perangkat; tekan "Proses ulang rekaman" setelah koneksi pulih.';
    // Ambil daftar kredensial AI paralel dengan proses STT agar tidak menunggu berurutan.
    final credentialsFuture = BpjsAiService.availableCredentials()
        .timeout(const Duration(seconds: 20))
        .catchError((_) => const <BpjsAiCredential>[]);
    SttResult stt;
    try {
      stt = await _transcribeWithFallback(File(audioPath));
    } on _CancelledException {
      _pendingAudioPath = audioPath;
      if (!mounted) return;
      setState(() {
        _errorMessage =
            'Butuh kunci API AssemblyAI untuk memproses rekaman.$keptNote';
        _stage = _Stage.idle;
      });
      return;
    } catch (e) {
      _pendingAudioPath = audioPath;
      if (!mounted) return;
      setState(() {
        _errorMessage = 'Diarization gagal: $e.$keptNote';
        _stage = _Stage.idle;
      });
      return;
    }
    // STT berhasil, tetapi audio baru dihapus setelah sesi tersimpan di database
    // (lihat di bawah): jaringan lambat tidak boleh membuat rekaman hilang.
    _pendingAudioPath = audioPath;
    _relabeledByLlm = false;
    _segments
      ..clear()
      ..addAll(
        stt.segments.map(
          (d) => {
            'speaker': d.speaker,
            'text': d.text,
            'offset': '${d.offsetMs}',
          },
        ),
      );

    if (_segments.isEmpty) {
      if (!mounted) return;
      setState(() {
        _errorMessage = 'Tidak ada ucapan yang terekam. Coba lagi.';
        _stage = _Stage.idle;
      });
      return;
    }

    if (mounted) {
      setState(() => _processingNote = 'Menyimpan sesi ke database...');
    }

    // Log aktivitas hanya pelengkap: kirim di latar agar tidak menahan penyimpanan sesi.
    unawaited(
      SupabaseService.logActivity(
        category: 'Bots',
        title: 'Bot BPJS — sesi direkam',
        subtitle: 'Menyusun dokumentasi sesuai form BPJS',
        badge: 'Info',
      ).timeout(const Duration(seconds: 10)).catchError((_) {}),
    );

    final createdAt = _sessionCreatedAt ?? DateTime.now();
    // Proses ulang memakai sesi yang sudah terbuat, bukan membuat sesi kedua.
    var sessionId = _sessionId;
    try {
      sessionId ??= await BpjsSessionRepo.createSession(
        dokterNama: _doctorName ?? 'Dokter',
        dokterInstansi: _doctorInstansi,
        pasienNama: _patientName ?? 'Pasien',
      ).timeout(const Duration(seconds: 30));
    } catch (_) {
      sessionId = null;
    }
    if (!mounted) return;
    if (sessionId == null) {
      // Rekaman masih tersimpan (_pendingAudioPath): bisa diproses ulang.
      setState(() {
        _errorMessage = 'Gagal membuat sesi (koneksi ke database lambat/terputus). Rekaman disimpan sementara; tekan "Proses ulang rekaman" setelah koneksi membaik.';
        _stage = _Stage.idle;
      });
      return;
    }
    _sessionId = sessionId;
    _sessionCreatedAt = createdAt;
    // Transkrip asli disimpan dulu (NFR-06); audio baru dihapus bila berhasil.
    final saveError = await BpjsSessionRepo.replaceTranscript(
      sessionId,
      _segments,
    );
    if (saveError != null) {
      if (!mounted) return;
      setState(() {
        _errorMessage = 'Transkrip belum tersimpan.$keptNote';
        _stage = _Stage.idle;
      });
      return;
    }
    _pendingAudioPath = null;
    await _deleteAudioFile(audioPath);

    final credentials = await credentialsFuture;
    var credential = credentials.firstOrNull;
    if (mounted) {
      setState(() => _processingNote = 'Menyusun draf dokumentasi...');
    }

    // AssemblyAI sometimes hears one voice on a single phone mic, which
    // used to leave every line tagged 'perawat'. Repair that case with the
    // connected LLM (it only sees text, so it judges by who asks vs
    // answers) — and say so in the metrics so the comparison stays honest.
    if (stt.speakersDetected < 2 && credential != null) {
      if (mounted) {
        setState(
          () => _processingNote =
              'Suara terdeteksi satu orang — memisahkan peran dengan AI...',
        );
      }
      final pieces = AssemblyAiService.splitIntoSentences(stt.segments);
      final labels = await BpjsAiService.relabelSpeakers(
        credential: credential,
        sentences: pieces.map((p) => p.text).toList(),
      );
      if (labels != null) {
        _segments
          ..clear()
          ..addAll([
            for (var i = 0; i < pieces.length; i++)
              {
                'speaker': labels[i],
                'text': pieces[i].text,
                'offset': '${pieces[i].offsetMs}',
              },
          ]);
        _relabeledByLlm = true;
      }
    }
    String? transcriptError;
    if (mounted) {
      setState(() => _processingNote = 'Menyusun draf dokumentasi...');
    }

    if (_relabeledByLlm) {
      transcriptError = await BpjsSessionRepo.replaceTranscript(
        sessionId,
        _segments,
      );
    }

    final transcriptText = _segments
        .map((s) => '${s['speaker']}: ${s['text']}')
        .join('\n');
    final llmWatch = Stopwatch()..start();
    final refs = _references = await ReportReferences.load(transcriptText);
    final (generated, assessment) = await (
      BpjsAiService.generateWithFallback(
        credentials,
        transcriptText,
        references: refs,
      ),
      BpjsAiService.assessmentWithFallback(credentials, transcriptText, refs),
    ).wait;
    final pengkajianRaw = assessment?.$2;
    Map<String, dynamic> draft;
    if (generated != null) {
      credential = generated.$1;
      draft = generated.$2;
    } else {
      // Ringkasan tidak diisi transkrip mentah: transkrip sudah ada di bagian
      // tersendiri, dan menyalinnya ke sini membuat hasil tampak sudah diringkas.
      draft = {
        'ringkasan': 'Belum tersusun otomatis. Lihat transkrip asli.',
        'catatan': credential == null
            ? 'Belum ada provider/agent AI terhubung (Pengaturan → API & Agent). Susun manual oleh perawat.'
            : 'AI tidak merespons. Susun manual oleh perawat atau tekan "Susun ulang dengan AI".',
      };
    }
    _providerLabel = generated == null ? null : credential?.label;
    // Format asuhan keperawatan (lima kolom di atas tidak berubah dan metrik
    // hanya menghitung lima kolom itu).
    // Kedua panggilan independen: hasil pengkajian tetap berguna saat ringkasan gagal.
    final Map<String, String>? pengkajian = pengkajianRaw;
    llmWatch.stop();
    _metrics = _buildMetrics(
      stt,
      draft,
      llmWatch.elapsedMilliseconds,
      aiUsed: credential != null && !draft.containsKey('catatan'),
    );
    _metrics = {
      ...?_metrics,
      'pengkajian_versi': 'pengkajian_v2_produksi_3',
      'dokumentasi_versi': 'produksi_3',
      'pengkajian_berhasil': pengkajian != null,
      if (generated != null || assessment != null) ...refs.audit,
      'pengkajian_provider': assessment?.$1.label,
    };
    for (final c in _draftControllers.values) {
      c.dispose();
    }
    if (pengkajian != null) draft = {...draft, ...pengkajian};
    _draftControllers
      ..clear()
      ..addEntries(
        draft.entries.map(
          (e) => MapEntry(e.key, TextEditingController(text: '${e.value}')),
        ),
      );

    _credential = generated?.$1 ?? assessment?.$1;
    _savedDraft = {for (final e in draft.entries) e.key: '${e.value}'};
    final documentError = await BpjsSessionRepo.saveDocumentation(
      sessionId: sessionId,
      structured: draft,
      alurPercakapan: _segments,
      providerId: _credential?.id,
      perbandingan: _metrics,
    );
    _documentSaved = documentError == null;
    final failed = transcriptError ?? documentError;
    if (failed == null) {
      await BpjsSessionRepo.markStatus(sessionId, 'siap_dikirim');
    }

    if (!mounted) return;
    setState(() {
      _stage = _Stage.review;
      if (failed != null) {
        _errorMessage =
            'Hasil tampil di layar tetapi belum tersimpan ($failed). '
            'Salin atau ekspor sebelum keluar.';
      }
    });
    await SupabaseService.logActivity(
      category: 'Bots',
      title: 'Draf dokumentasi siap untuk $_doctorName',
      subtitle: 'Siap disalin atau diekspor PDF/DOCX',
      badge: 'Success',
    );
  }

  static int _wordCount(String t) =>
      t.trim().isEmpty ? 0 : t.trim().split(RegExp(r'\s+')).length;

  /// Numbers for the "STT mentah vs ringkasan LLM" comparison. The STT side
  /// counts what the nurse would otherwise have to read; the LLM side only
  /// counts the AI's own fields (not the fallback note), so the ratio is a
  /// fair "how much shorter is the summary" figure.
  Map<String, dynamic> _buildMetrics(
    SttResult stt,
    Map<String, dynamic> draft,
    int llmMs, {
    required bool aiUsed,
  }) {
    final sttWords = _wordCount(_segments.map((s) => s['text']).join(' '));
    final llmWords = _wordCount(
      draft.entries
          .where((e) => e.key != 'catatan')
          .map((e) => '${e.value}')
          .join(' '),
    );
    return {
      if (_levelSummary != null) 'level_suara': _levelSummary,
      'noise_cancel_perangkat': _deviceNs,
      'durasi_audio_ms': stt.audioDurationMs,
      'stt_waktu_ms': stt.processingMs,
      for (final key in ['upload_ms', 'create_ms', 'wait_ms'])
        if (stt.evidence[key] is int) 'stt_$key': stt.evidence[key],
      'stt_kata': sttWords,
      'stt_segmen': _segments.length,
      'pembicara_terdeteksi': stt.speakersDetected,
      'relabel_llm': _relabeledByLlm,
      'llm_provider': aiUsed ? _providerLabel : null,
      'llm_waktu_ms': llmMs,
      'llm_kata': llmWords,
      'rasio_ringkas': sttWords == 0
          ? '-'
          : '${(llmWords / sttWords * 100).toStringAsFixed(0)}%',
      'llm_berhasil': aiUsed,
    };
  }

  /// Flips perawat<->pasien across the whole transcript. The "first voice =
  /// nurse" rule is a heuristic; when the patient happened to speak first
  /// this is the one-tap fix, and it is persisted so history matches.
  Future<void> _swapSpeakers() async {
    // Satu penyimpanan pada satu waktu: ketukan ganda dulu menggandakan baris.
    if (_swapping) return;
    setState(() {
      _swapping = true;
      _swappedAfterDraft = !_swappedAfterDraft;
      for (final s in _segments) {
        s['speaker'] = s['speaker'] == 'perawat' ? 'pasien' : 'perawat';
      }
    });
    String? error;
    if (_sessionId != null) {
      error = await BpjsSessionRepo.replaceTranscript(_sessionId!, _segments);
    }
    if (!mounted) return;
    setState(() {
      _swapping = false;
      _errorMessage = error == null
          ? null
          : 'Peran sudah ditukar di layar, tetapi gagal disimpan ($error).';
    });
  }

  /// Menyimpan suntingan perawat sebagai versi baru; draf AI asli tetap ada.
  Future<void> _saveEdits({bool leaving = false}) async {
    _autosave?.cancel();
    if (_savingEdits) return;
    final id = _sessionId;
    if (id == null) return;
    final edited = _editedDraft;
    final changed = [
      for (final e in edited.entries)
        if ('${e.value}' != '${_savedDraft[e.key] ?? ''}') e.key,
    ];
    if (changed.isEmpty && _documentSaved) return;
    if (mounted && !leaving) setState(() => _savingEdits = true);
    final metrics = <String, dynamic>{
      ...?_metrics,
      if (changed.isNotEmpty) 'disunting_perawat': true,
      if (changed.isNotEmpty) 'kolom_disunting': changed,
    };
    final error = await BpjsSessionRepo.saveDocumentation(
      sessionId: id,
      structured: edited,
      alurPercakapan: List.of(_segments),
      providerId: _credential?.id,
      perbandingan: metrics,
    );
    if (!mounted || leaving || id != _sessionId) return;
    setState(() => _savingEdits = false);
    if (error != null) {
      setState(() => _errorMessage = 'Suntingan belum tersimpan ($error).');
      return;
    }
    setState(() {
      _metrics = metrics;
      _savedDraft = edited;
      _documentSaved = true;
      _errorMessage = null;
    });
  }

  /// Menyusun ulang bagian yang gagal: lima kolom dan/atau format pengkajian.
  Future<void> _retryAi() async {
    if (_aiBusy) return;
    setState(() => _aiBusy = true);
    final transcriptText = _segments
        .map((s) => '${s['speaker']}: ${s['text']}')
        .join('\n');
    var credential = _credential;
    final credentials = await BpjsAiService.availableCredentials();
    final refs = _references ??= await ReportReferences.load(transcriptText);
    Map<String, dynamic>? five;
    if (_draftControllers.containsKey('catatan') || credential == null) {
      final generated = await BpjsAiService.generateWithFallback(
        credentials,
        transcriptText,
        references: refs,
      );
      credential = generated?.$1;
      five = generated?.$2;
    }
    final assessment = await BpjsAiService.assessmentWithFallback(
      credentials,
      transcriptText,
      refs,
    );
    final format = assessment?.$2;
    if (!mounted) return;
    setState(() {
      _aiBusy = false;
      _errorMessage = format == null
          ? 'Penyusunan AI masih gagal. Periksa koneksi atau kunci di Pengaturan → API & Agent.'
          : null;
      if (five != null) {
        _draftControllers.remove('catatan')?.dispose();
        _credential = credential;
        _providerLabel = credential?.label;
        _metrics = {
          ...?_metrics,
          'llm_provider': credential?.label,
          'llm_berhasil': true,
          'disusun_ulang': true,
        };
      }
      _metrics = {
        ...?_metrics,
        'pengkajian_versi': 'pengkajian_v2_produksi_3',
        'dokumentasi_versi': 'produksi_3',
        if (five != null || format != null) ...refs.audit,
        if (format != null) 'pengkajian_provider': assessment?.$1.label,
        'pengkajian_berhasil':
            format != null || _metrics?['pengkajian_berhasil'] == true,
      };
      for (final e in {...?five, ...?format}.entries) {
        if (_editedKeys.contains(e.key)) continue;
        final old = _draftControllers[e.key];
        // Penyusunan ulang hanya melengkapi bagian gagal, menjaga suntingan perawat.
        if (old != null &&
            old.text.trim().isNotEmpty &&
            old.text != PengkajianFormat.notExtracted &&
            old.text != PengkajianFormat.notMentioned &&
            old.text != 'Belum tersusun otomatis. Lihat transkrip asli.') {
          continue;
        }
        old?.dispose();
        _draftControllers[e.key] = TextEditingController(text: '${e.value}');
      }
    });
    if (five != null || format != null) await _saveEdits();
  }

  List<DocBlock> get _documentBlocks => BpjsExport.blocks(
    dokterNama: _doctorName ?? 'Dokter',
    dokterInstansi: _doctorInstansi,
    pasienNama: _patientName ?? 'Pasien',
    createdAt: _sessionCreatedAt ?? DateTime.now(),
    structured: _editedDraft,
    transcript: _segments,
    comparison: _metrics,
  );

  Future<void> _copyText() async {
    await _saveEdits();
    final text = BpjsDocument.toPlainText(_documentBlocks);
    await Clipboard.setData(ClipboardData(text: text));
    if (!mounted) return;
    await _markSentAndNotify(
      'Dokumen disalin, siap ditempel ke WhatsApp/Email.',
    );
  }

  Future<void> _exportAs(String format) async {
    setState(() => _exporting = true);
    try {
      await _saveEdits();
      final createdAt = _sessionCreatedAt ?? DateTime.now();
      final safeName = (_patientName ?? 'pasien').replaceAll(
        RegExp(r'[^a-zA-Z0-9]+'),
        '_',
      );
      if (format == 'laporan') {
        final bytes = await BpjsLaporanPdf.build(
          pasienNama: _patientName ?? 'Pasien',
          structured: _editedDraft,
          transcript: _segments,
        );
        await BpjsExport.shareFile(
          bytes: bytes,
          filename: 'laporan_perawat_$safeName.pdf',
          mimeSubject: 'Laporan asuhan keperawatan — $_patientName',
        );
      } else if (format == 'pdf') {
        final bytes = await BpjsExport.buildPdf(
          dokterNama: _doctorName ?? 'Dokter',
          dokterInstansi: _doctorInstansi,
          pasienNama: _patientName ?? 'Pasien',
          createdAt: createdAt,
          structured: _editedDraft,
          transcript: _segments,
          comparison: _metrics,
        );
        await BpjsExport.shareFile(
          bytes: bytes,
          filename: 'dokumentasi_bpjs_$safeName.pdf',
          mimeSubject: 'Dokumentasi BPJS — $_patientName',
        );
      } else {
        final bytes = await BpjsExport.buildDocx(
          dokterNama: _doctorName ?? 'Dokter',
          dokterInstansi: _doctorInstansi,
          pasienNama: _patientName ?? 'Pasien',
          createdAt: createdAt,
          structured: _editedDraft,
          transcript: _segments,
          comparison: _metrics,
        );
        await BpjsExport.shareFile(
          bytes: bytes,
          filename: 'dokumentasi_bpjs_$safeName.docx',
          mimeSubject: 'Dokumentasi BPJS — $_patientName',
        );
      }
      if (!mounted) return;
      await _markSentAndNotify(
        format == 'laporan'
            ? 'Laporan perawat siap dibuka atau dibagikan.'
            : 'File ${format.toUpperCase()} siap dibagikan.',
      );
    } catch (e) {
      if (!mounted) return;
      setState(() => _errorMessage = 'Gagal membuat file: $e');
    } finally {
      if (mounted) setState(() => _exporting = false);
    }
  }

  Future<void> _markSentAndNotify(String message) async {
    if (_sessionId != null) {
      await BpjsSessionRepo.markStatus(_sessionId!, 'terkirim');
    }
    if (!mounted) return;
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(message)));
  }

  void _reset() {
    if (_autosave?.isActive == true) unawaited(_saveEdits(leaving: true));
    _discardPendingAudio();
    _resetState();
  }

  void _resetState() => setState(() {
    _stage = _Stage.idle;
    _doctorName = null;
    _doctorInstansi = null;
    _patientName = null;
    _sessionId = null;
    _sessionCreatedAt = null;
    _recordingPath = null;
    _elapsed = Duration.zero;
    _segments.clear();
    for (final c in _draftControllers.values) {
      c.dispose();
    }
    _editedKeys.clear();
    _draftControllers.clear();
    _errorMessage = null;
    _processingNote = null;
    _metrics = null;
    _levelSummary = null;
    _level = null;
    _relabeledByLlm = false;
    _view = 0;
    _swapping = false;
    _swappedAfterDraft = false;
    _savedDraft = {};
    _documentSaved = false;
    _savingEdits = false;
    _references = null;
    _credential = null;
  });

  String get _elapsedLabel {
    final m = _elapsed.inMinutes.remainder(60).toString().padLeft(2, '0');
    final s = _elapsed.inSeconds.remainder(60).toString().padLeft(2, '0');
    return '$m:$s';
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: const Text('Bot BPJS'),
      actions: [
        if (_stage == _Stage.idle || _stage == _Stage.denied)
          IconButton(
            tooltip: 'Pengujian PA',
            icon: const Icon(Icons.science_outlined),
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute<void>(
                builder: (_) => const BpjsResearchScreen(),
              ),
            ),
          ),
      ],
    ),
    body: SafeArea(
      top: false,
      child: SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(20, 8, 20, 24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (_stage != _Stage.review) ...[
              const SizedBox(height: 16),
              HubCard(
                fill: AppColors.mint,
                child: const Row(
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'ASISTEN DOKUMENTASI',
                            style: TextStyle(fontSize: 10, letterSpacing: 1.4),
                          ),
                          SizedBox(height: 10),
                          Text(
                            'Bot BPJS',
                            style: TextStyle(
                              fontSize: 28,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                          SizedBox(height: 6),
                          Text(
                            'Nyalakan mikrofon untuk mulai mendokumentasikan sesi',
                            style: TextStyle(
                              fontSize: 12,
                              color: AppColors.textMuted,
                            ),
                          ),
                        ],
                      ),
                    ),
                    SizedBox(width: 12),
                    Icon(
                      Icons.smart_toy_outlined,
                      size: 48,
                      color: AppColors.accentInk,
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 28),
              Center(
                child: GestureDetector(
                  onTap: (_stage == _Stage.idle || _stage == _Stage.denied)
                      ? _startSession
                      : null,
                  child: Container(
                    width: 120,
                    height: 120,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: AppColors.butter,
                      border: Border.all(
                        color: AppColors.lineStrong,
                        width: 1.5,
                      ),
                      boxShadow: const [
                        BoxShadow(
                          color: AppColors.lineStrong,
                          offset: Offset(0, 4),
                        ),
                      ],
                    ),
                    child: const Icon(
                      Icons.mic_none_rounded,
                      size: 46,
                      color: AppColors.accentInk,
                    ),
                  ),
                ),
              ),
              if (_stage == _Stage.idle || _stage == _Stage.denied) ...[
                const SizedBox(height: 10),
                const Center(
                  child: Text(
                    'Tekan untuk mulai merekam',
                    style: TextStyle(fontSize: 12, color: AppColors.textMuted),
                  ),
                ),
                const SizedBox(height: 16),
                HubCard(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      SwitchListTile(
                        contentPadding: EdgeInsets.zero,
                        dense: true,
                        value: _deviceNs,
                        onChanged: (v) => setState(() => _deviceNs = v),
                        title: const Text(
                          'Noise canceling perangkat',
                          style: TextStyle(fontSize: 13),
                        ),
                        subtitle: const Text(
                          'Peredam noise/gema bawaan Android. Efek bergantung model HP; dicatat di data sesi.',
                          style: TextStyle(fontSize: 11),
                        ),
                      ),
                    ],
                  ),
                ),
                if (_pendingAudioPath != null) ...[
                  const SizedBox(height: 12),
                  const Center(
                    child: Text(
                      'Ada rekaman yang belum diproses. Pasien tidak perlu ditanya ulang.',
                      textAlign: TextAlign.center,
                      style: TextStyle(fontSize: 12),
                    ),
                  ),
                  const SizedBox(height: 8),
                  Center(
                    child: FilledButton.icon(
                      onPressed: _retryPending,
                      icon: const Icon(Icons.refresh_rounded),
                      label: const Text('Proses ulang rekaman'),
                    ),
                  ),
                ],
              ],
              const SizedBox(height: 30),
            ],
            HubCard(
              child: Row(
                children: [
                  IconTile(Icons.mic_none_rounded, color: AppColors.primary),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          _statusLabel,
                          style: const TextStyle(fontWeight: FontWeight.w700),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          _stage == _Stage.processing && _processingNote != null
                              ? _processingNote!
                              : _statusHint,
                          style: const TextStyle(
                            fontSize: 11,
                            color: AppColors.textMuted,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
            if (_errorMessage != null) ...[
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: AppColors.danger.withValues(alpha: .1),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Text(
                  _errorMessage!,
                  style: const TextStyle(fontSize: 12, color: AppColors.danger),
                ),
              ),
            ],
            const SizedBox(height: 20),
            if (_stage == _Stage.idle || _stage == _Stage.denied)
              const SizedBox.shrink()
            else if (_stage == _Stage.listening)
              const Center(child: CircularProgressIndicator())
            else if (_stage == _Stage.recording) ...[
              _LiveLevel(dbfs: _level),
              const SizedBox(height: 10),
              Center(
                child: Text(
                  _elapsedLabel,
                  style: const TextStyle(
                    fontSize: 22,
                    fontWeight: FontWeight.w700,
                    fontFeatures: [FontFeature.tabularFigures()],
                  ),
                ),
              ),
              const SizedBox(height: 6),
              const Center(
                child: Text(
                  'Audio direkam utuh — suara perawat dan pasien dipisahkan otomatis setelah sesi berhenti.',
                  textAlign: TextAlign.center,
                  style: TextStyle(fontSize: 11, color: AppColors.textMuted),
                ),
              ),
              const SizedBox(height: 20),
              SizedBox(
                width: double.infinity,
                child: TextButton(
                  style: TextButton.styleFrom(
                    backgroundColor: const Color(0xFFFFE7E7),
                    padding: const EdgeInsets.all(17),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(16),
                    ),
                  ),
                  onPressed: _stopAndProcess,
                  child: const Text(
                    'Hentikan Sesi',
                    style: TextStyle(
                      color: AppColors.danger,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
              ),
            ] else if (_stage == _Stage.processing)
              const Padding(
                padding: EdgeInsets.symmetric(vertical: 24),
                child: Center(child: CircularProgressIndicator()),
              )
            else if (_stage == _Stage.review) ...[
              Container(
                width: double.infinity,
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 10,
                ),
                decoration: BoxDecoration(
                  color: AppColors.warning.withValues(alpha: .15),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Padding(
                      padding: EdgeInsets.only(top: 1),
                      child: Icon(
                        Icons.auto_awesome,
                        size: 14,
                        color: AppColors.warning,
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        _providerLabel != null
                            ? 'Draf AI ($_providerLabel) — perlu verifikasi dokter'
                            : 'Draf manual (tanpa AI) — perlu verifikasi dokter',
                        softWrap: true,
                        style: const TextStyle(
                          fontSize: 12,
                          height: 1.35,
                          color: AppColors.warning,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 14),
              Text(
                'Untuk: $_doctorName${_doctorInstansi != null && _doctorInstansi!.isNotEmpty ? ' · $_doctorInstansi' : ''}',
                style: const TextStyle(fontWeight: FontWeight.w600),
              ),
              const SizedBox(height: 4),
              const Text(
                'Periksa dan benarkan isi draf, lalu salin atau ekspor PDF/DOCX untuk dibagikan ke dokter (WhatsApp, email, dll).',
                style: TextStyle(
                  fontSize: 12,
                  height: 1.4,
                  color: AppColors.textMuted,
                ),
              ),
              const SizedBox(height: 14),
              SizedBox(
                width: double.infinity,
                child: SegmentedButton<int>(
                  showSelectedIcon: false,
                  style: const ButtonStyle(
                    visualDensity: VisualDensity.compact,
                    padding: WidgetStatePropertyAll(
                      EdgeInsets.symmetric(horizontal: 4, vertical: 10),
                    ),
                  ),
                  segments: const [
                    ButtonSegment(value: 0, label: _SegLabel('Transkrip')),
                    ButtonSegment(value: 1, label: _SegLabel('Ringkasan')),
                    ButtonSegment(value: 2, label: _SegLabel('Dokumen')),
                    ButtonSegment(value: 3, label: _SegLabel('Banding')),
                  ],
                  selected: {_view},
                  onSelectionChanged: (v) => setState(() => _view = v.first),
                ),
              ),
              const SizedBox(height: 10),
              ..._reviewBody(),
              const SizedBox(height: 8),
              if (_exporting)
                const Center(child: CircularProgressIndicator())
              else ...[
                SizedBox(
                  width: double.infinity,
                  child: FilledButton.icon(
                    onPressed: _copyText,
                    icon: const Icon(Icons.copy_all_rounded, size: 18),
                    label: const Text('Salin Dokumen'),
                  ),
                ),
                const SizedBox(height: 10),
                SizedBox(
                  width: double.infinity,
                  child: OutlinedButton.icon(
                    onPressed: () => _exportAs('laporan'),
                    icon: const Icon(Icons.assignment_outlined, size: 18),
                    label: const Text('Laporan Perawat (formulir PDF)'),
                  ),
                ),
                const SizedBox(height: 10),
                Row(
                  children: [
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: () => _exportAs('pdf'),
                        icon: const Icon(
                          Icons.picture_as_pdf_outlined,
                          size: 18,
                        ),
                        label: const Text('Ekspor PDF'),
                      ),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: () => _exportAs('docx'),
                        icon: const Icon(Icons.description_outlined, size: 18),
                        label: const Text('Ekspor DOCX'),
                      ),
                    ),
                  ],
                ),
              ],
              const SizedBox(height: 18),
              SizedBox(
                width: double.infinity,
                child: TextButton(
                  onPressed: _reset,
                  child: const Text('Mulai sesi baru'),
                ),
              ),
            ],
          ],
        ),
      ),
    ),
  );

  List<Widget> _reviewBody() => switch (_view) {
    0 => _sttView(),
    1 => _aiView(),
    2 => _documentView(),
    _ => _compareView(),
  };

  List<Widget> _sttView() => [
    const Text(
      'Transkrip mentah speech-to-text, dipisah per pembicara.',
      style: TextStyle(fontSize: 12, color: AppColors.textMuted),
    ),
    if (_relabeledByLlm)
      const Padding(
        padding: EdgeInsets.only(top: 4),
        child: Text(
          'Suara terdeteksi satu orang oleh STT — peran perawat/pasien ditentukan AI dari isi kalimat.',
          style: TextStyle(fontSize: 11, color: AppColors.warning),
        ),
      ),
    const SizedBox(height: 8),
    HubCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          for (final s in _segments)
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 4),
              child: Text.rich(
                TextSpan(
                  children: [
                    TextSpan(
                      text: s['speaker'] == 'perawat'
                          ? 'Perawat: '
                          : 'Pasien: ',
                      style: TextStyle(
                        fontWeight: FontWeight.w700,
                        color: s['speaker'] == 'perawat'
                            ? AppColors.primary
                            : AppColors.accentInk,
                      ),
                    ),
                    TextSpan(text: s['text']),
                  ],
                ),
                style: const TextStyle(fontSize: 13),
              ),
            ),
        ],
      ),
    ),
    Align(
      alignment: Alignment.centerLeft,
      child: TextButton.icon(
        onPressed: _swapping ? null : _swapSpeakers,
        icon: const Icon(Icons.swap_vert_rounded, size: 18),
        label: Text(
          _swapping ? 'Menyimpan peran...' : 'Tukar peran perawat ↔ pasien',
        ),
      ),
    ),
    if (_swappedAfterDraft)
      const Text(
        'Draf disusun sebelum peran ditukar. Periksa kembali tab Ringkasan.',
        style: TextStyle(fontSize: 11, color: AppColors.warning),
      ),
  ];

  /// Persis isi yang disalin dan diekspor.
  List<Widget> _documentView() => [
    const Text(
      'Inilah isi yang disalin atau diekspor, termasuk suntingan di tab Ringkasan.',
      style: TextStyle(fontSize: 12, color: AppColors.textMuted),
    ),
    const SizedBox(height: 8),
    HubCard(
      child: SelectionArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [for (final b in _documentBlocks) _DocBlockView(b)],
        ),
      ),
    ),
  ];

  List<Widget> _aiView() => [
    if (_metrics?['rag_sources'] != null)
      Text(
        "RAG Perawat · Ringkasan ${_providerLabel ?? 'belum tersedia'} · Pengkajian ${_metrics?['pengkajian_provider'] ?? 'belum tersedia'}. Periksa SDKI dan ICD-10 secara terpisah.",
      ),
    OutlinedButton.icon(
      onPressed: _savingEdits || _aiBusy ? null : _saveEdits,
      icon: const Icon(Icons.save_outlined),
      label: Text(
        _savingEdits ? 'Menyimpan…' : 'Simpan draf / coba simpan ulang',
      ),
    ),
    const Text(
      'Draf AI, belum terverifikasi. Cocokkan dengan tab Transkrip dan ketuk kolom untuk mengedit. '
      '“Tidak disebutkan” bukan berarti “tidak ada”. “Belum tersusun” berarti hasil belum tersedia. '
      'Suntingan disimpan otomatis setelah Anda berhenti mengetik.',
      style: TextStyle(fontSize: 12, color: AppColors.textMuted),
    ),
    if (_draftControllers.containsKey('catatan') ||
        !_draftControllers.keys.any(PengkajianFormat.isFormatKey) ||
        _draftControllers.entries.any(
          (e) =>
              PengkajianFormat.isFormatKey(e.key) &&
              (e.value.text.trim().isEmpty ||
                  e.value.text == PengkajianFormat.notExtracted ||
                  e.value.text == PengkajianFormat.notMentioned),
        ))
      TextButton.icon(
        onPressed: _aiBusy ? null : _retryAi,
        icon: const Icon(Icons.refresh_rounded, size: 18),
        label: Text(
          _aiBusy
              ? 'Menyusun...'
              : _draftControllers.containsKey('catatan')
              ? 'Susun ulang dengan AI'
              : 'Periksa lagi bagian yang belum terisi dengan AI',
        ),
      ),
    const SizedBox(height: 8),
    HubCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: _draftControllers.entries
            .map(
              (e) => Padding(
                padding: const EdgeInsets.symmetric(vertical: 6),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      _humanizeKey(e.key),
                      style: const TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.w600,
                        color: AppColors.textMuted,
                      ),
                    ),
                    const SizedBox(height: 4),
                    TextField(
                      controller: e.value,
                      enabled: !_savingEdits && !_aiBusy,
                      onChanged: (_) {
                        _editedKeys.add(e.key);
                        _autosave?.cancel();
                        _autosave = Timer(
                          const Duration(milliseconds: 1200),
                          _saveEdits,
                        );
                      },
                      maxLines: null,
                      style: const TextStyle(fontSize: 13),
                      decoration: const InputDecoration(
                        isDense: true,
                        border: OutlineInputBorder(),
                        contentPadding: EdgeInsets.all(10),
                      ),
                    ),
                  ],
                ),
              ),
            )
            .toList(),
      ),
    ),
  ];

  List<Widget> _compareView() {
    final m = _metrics;
    if (m == null) return const [Text('Belum ada data perbandingan.')];
    String sec(num? ms) =>
        ms == null ? '-' : '${(ms / 1000).toStringAsFixed(1)} dtk';
    Widget row(String k, String a, String b) => Padding(
      padding: const EdgeInsets.symmetric(vertical: 5),
      child: Row(
        children: [
          Expanded(
            flex: 4,
            child: Text(
              k,
              style: const TextStyle(fontSize: 12, color: AppColors.textMuted),
            ),
          ),
          Expanded(
            flex: 3,
            child: Text(
              a,
              style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600),
            ),
          ),
          Expanded(
            flex: 3,
            child: Text(
              b,
              style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600),
            ),
          ),
        ],
      ),
    );
    return [
      HubCard(
        child: Column(
          children: [
            row('', 'STT mentah', 'Ringkasan AI'),
            const Divider(height: 8),
            row('Jumlah kata', '${m['stt_kata']}', '${m['llm_kata']}'),
            row(
              'Waktu proses',
              sec(m['stt_waktu_ms'] as num?),
              sec(m['llm_waktu_ms'] as num?),
            ),
            row(
              'Isi',
              '${m['stt_segmen']} segmen',
              m['llm_berhasil'] == true ? 'terstruktur' : 'gagal/tanpa AI',
            ),
            row('Rasio ringkas', '100%', '${m['rasio_ringkas']}'),
            const Divider(height: 8),
            row('Durasi audio', sec(m['durasi_audio_ms'] as num?), ''),
            if (m['level_suara'] is Map) ...[
              const Divider(height: 8),
              row(
                'Level rata-rata (Leq)',
                '${(m['level_suara'] as Map)['dbfs_leq']} dBFS',
                '',
              ),
              row(
                'Sepi / keras (P10 / P90)',
                '${(m['level_suara'] as Map)['dbfs_p10']} / ${(m['level_suara'] as Map)['dbfs_p90']} dBFS',
                '',
              ),
              row(
                'Puncak',
                '${(m['level_suara'] as Map)['dbfs_puncak']} dBFS',
                '',
              ),
              row(
                'dB SPL',
                '≈ ${(m['level_suara'] as Map)['db_spl_estimasi']} dB (perkiraan)',
                '',
              ),
              row(
                'Noise canceling HP',
                m['noise_cancel_perangkat'] == true ? 'aktif' : 'mati',
                '',
              ),
            ],
            row(
              'Pembicara (STT)',
              '${m['pembicara_terdeteksi']}',
              _relabeledByLlm ? 'dikoreksi AI' : '',
            ),
          ],
        ),
      ),
      const SizedBox(height: 6),
      const Text(
        'Angka ini ikut tersimpan di riwayat dan dimasukkan ke ekspor PDF/DOCX/teks untuk bahan perbandingan.',
        style: TextStyle(fontSize: 11, color: AppColors.textMuted),
      ),
    ];
  }

  String get _statusLabel => switch (_stage) {
    _Stage.idle => 'Siap merekam',
    _Stage.listening => 'Menyiapkan sesi...',
    _Stage.recording => 'Merekam sesi...',
    _Stage.processing => 'Memproses sesi...',
    _Stage.review => 'Draf siap — belum dibagikan',
    _Stage.denied => 'Izin mikrofon diperlukan',
  };

  String get _statusHint => switch (_stage) {
    _Stage.idle => 'Tekan tombol untuk mulai merekam percakapan.',
    _Stage.listening => 'Menyiapkan data sesi dan mikrofon.',
    _Stage.recording => 'Bicara dengan pasien — audio direkam utuh.',
    _Stage.processing =>
      'Memisahkan pembicara, menyusun draf, menyimpan ke database.',
    _Stage.review => 'Salin atau ekspor untuk membagikan draf ini ke dokter.',
    _Stage.denied =>
      'Aktifkan izin mikrofon di pengaturan perangkat lalu coba lagi.',
  };
}

/// "keluhan_utama" -> "Keluhan utama" — label field draf tampil seperti
/// bahasa manusia, bukan nama kolom database.
String _humanizeKey(String key) {
  if (PengkajianFormat.isFormatKey(key)) {
    return 'Pengkajian — ${PengkajianFormat.labelFor(key)}';
  }
  final t = key.replaceAll('_', ' ').trim();
  return t.isEmpty ? key : t[0].toUpperCase() + t.substring(1);
}

/// Satu blok dokumen pada tab pratinjau.
class _DocBlockView extends StatelessWidget {
  const _DocBlockView(this.block);
  final DocBlock block;

  @override
  Widget build(BuildContext context) {
    Widget text(String t, TextStyle style, [double top = 3]) => Padding(
      padding: EdgeInsets.only(top: top),
      child: Text(t, style: style),
    );
    const body = TextStyle(fontSize: 12.5, height: 1.35);
    const bold = TextStyle(fontSize: 12.5, fontWeight: FontWeight.w700);
    return switch (block.kind) {
      DocKind.title => text(
        block.text,
        const TextStyle(fontSize: 14, fontWeight: FontWeight.w800),
        0,
      ),
      DocKind.meta => text('${block.label}: ${block.text}', body),
      DocKind.part => text(
        block.text,
        const TextStyle(
          fontSize: 13,
          fontWeight: FontWeight.w800,
          color: AppColors.accentInk,
        ),
        16,
      ),
      DocKind.section => text(block.text, bold, 10),
      DocKind.note => text(
        block.text,
        const TextStyle(fontSize: 11, color: AppColors.textMuted),
      ),
      DocKind.field => Padding(
        padding: const EdgeInsets.only(top: 6),
        child: Text.rich(
          TextSpan(
            children: [
              TextSpan(
                text:
                    '${block.label}${block.fromConversation ? BpjsDocument.sourceMark : ''}: ',
                style: const TextStyle(fontWeight: FontWeight.w600),
              ),
              TextSpan(text: block.text),
            ],
          ),
          style: body,
        ),
      ),
      DocKind.text => text(block.text, body),
      // Tabel lebar tidak muat di layar HP: ditampilkan per baris.
      DocKind.table => Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          for (final row in block.rows)
            for (var c = 0; c < block.headers.length; c++)
              text(
                '${block.headers[c]}: ${c >= row.length || row[c].isEmpty ? BpjsDocument.blankMark : row[c]}',
                body,
              ),
        ],
      ),
    };
  }
}

/// Label segmen satu baris: mengecil bila sempit, tidak pernah patah dua baris.
class _SegLabel extends StatelessWidget {
  const _SegLabel(this.text);
  final String text;

  @override
  Widget build(BuildContext context) => FittedBox(
    fit: BoxFit.scaleDown,
    child: Text(text, maxLines: 1, softWrap: false),
  );
}

/// Batang level langsung dari mikrofon: bar bergulir (200 ms per batang) +
/// angka dBFS. Tinggi batang = level asli, bukan animasi hiasan.
class _LiveLevel extends StatefulWidget {
  const _LiveLevel({required this.dbfs});
  final double? dbfs;
  @override
  State<_LiveLevel> createState() => _LiveLevelState();
}

class _LiveLevelState extends State<_LiveLevel> {
  static const _bars = 28;
  final List<double> _history = List<double>.filled(_bars, 0, growable: true);
  double? _last;

  @override
  void didUpdateWidget(covariant _LiveLevel old) {
    super.didUpdateWidget(old);
    if (widget.dbfs != _last) {
      _last = widget.dbfs;
      _history
        ..removeAt(0)
        ..add(AudioLevelMeter.fraction(widget.dbfs));
    }
  }

  @override
  Widget build(BuildContext context) => Column(
    children: [
      SizedBox(
        height: 60,
        child: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          crossAxisAlignment: CrossAxisAlignment.center,
          children: [
            for (final f in _history)
              Container(
                width: 5,
                height: 4 + 52 * f,
                margin: const EdgeInsets.symmetric(horizontal: 1.5),
                decoration: BoxDecoration(
                  gradient: AppColors.gradient,
                  borderRadius: BorderRadius.circular(3),
                ),
              ),
          ],
        ),
      ),
      const SizedBox(height: 4),
      Text(
        widget.dbfs == null
            ? 'Membaca mikrofon…'
            : '${widget.dbfs!.toStringAsFixed(1)} dBFS',
        style: const TextStyle(
          fontSize: 12,
          color: AppColors.textMuted,
          fontFeatures: [FontFeature.tabularFigures()],
        ),
      ),
    ],
  );
}
