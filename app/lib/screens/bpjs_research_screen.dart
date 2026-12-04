import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:math';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:path_provider/path_provider.dart';
import 'package:record/record.dart';
import 'package:share_plus/share_plus.dart';

import '../services/assemblyai_service.dart';
import '../services/audio_preprocess.dart';
import '../services/bpjs_rag.dart';
import '../services/bpjs_correction.dart';
import '../services/bpjs_format.dart';
import '../services/bpjs_research_service.dart';
import '../services/bpjs_service.dart';
import '../services/supabase_service.dart';
import '../services/web_hub_config.dart';

/// An explicit simulation workspace: archives never enter clinical session tables.
class BpjsResearchScreen extends StatefulWidget {
  const BpjsResearchScreen({super.key});
  @override
  State<BpjsResearchScreen> createState() => _BpjsResearchScreenState();
}

class _BpjsResearchScreenState extends State<BpjsResearchScreen> {
  final _recorder = AudioRecorder();
  final _code = TextEditingController();
  final _pair = TextEditingController();
  final _speakers = TextEditingController();
  final _device = TextEditingController();
  final _notes = TextEditingController();
  final _distance = TextEditingController(text: '50');
  final _reviewer = TextEditingController();
  final _reference = TextEditingController();
  final _referenceReviewer = TextEditingController();
  final _material = TextEditingController();
  final _repetition = TextEditingController(text: '1');
  final _speechDuration = TextEditingController();
  String _phase = 'pilot';
  String? _sttAttempt;
  List<Map<String, dynamic>> _credentialChoices = [];
  String? _credentialRowId;
  final _fields = {
    for (final f in BpjsResearchProtocol.fields) f: TextEditingController(),
  };
  String _condition = 'C0', _language = 'Indonesia', _mode = 'dialog';
  bool _consent = false, _busy = false, _recording = false, _taskActive = false;
  String _arm = 'baseline', _status = 'Isi kondisi sebelum merekam.';
  final _recordWatch = Stopwatch(), _taskWatch = Stopwatch();
  Timer? _timer;
  Directory? _root;
  String? _owner, _audioSource;
  BpjsResearchArchive? _archive;
  SttResult? _stt;
  String _input = '';
  int _attempt = 0;
  bool _draftSeen = false;
  final Set<String> _finishedArms = {};
  // PDF v4: praproses audio, koreksi fuzzy/LLM dan LLM-as-judge.
  bool _preprocess = false;
  // Revisi dosen (K-025): noise canceling perangkat, RAG, peserta, lingkungan dB.
  bool _deviceNs = false, _rag = false;
  String _ageGroup = 'remaja', _sex = 'perempuan';
  final _calOffset = TextEditingController(text: '0');
  Map<String, dynamic>? _ambient;
  int? _scenario;
  String? _processedPath;
  String _sttVariant = 'raw';
  String? _correctionCredId, _judgeCredId;
  String? _fuzzyText;
  int? _fuzzyMs;
  final List<String> _llmTexts = [];
  final List<int> _llmMs = [];
  Map<String, dynamic>? _draftMap;
  String _correctionSummary = '';
  // Dokumentasi yang disusun dari tiap masukan (mentah/fuzzy/llm_1): label ->
  // {lima, pk, konformitas}.
  final Map<String, Map<String, dynamic>> _docOutputs = {};

  @override
  void initState() {
    super.initState();
    _init();
  }

  Future<void> _init() async {
    final uid = SupabaseService.userId;
    if (uid == null) {
      if (mounted) setState(() => _status = 'Masuk ke akun terlebih dahulu.');
      return;
    }
    final root = await BpjsResearchArchive.ownerRoot(
      await getApplicationSupportDirectory(),
      uid,
    );
    final choices = await BpjsAiService.credentialChoices();
    if (mounted) {
      setState(() {
        _root = root;
        _owner = uid;
        _credentialChoices = choices;
      });
    }
  }

  @override
  void dispose() {
    _timer?.cancel();
    _recorder.dispose();
    for (final c in [
      _code,
      _pair,
      _speakers,
      _device,
      _notes,
      _distance,
      _calOffset,
      _reviewer,
      _reference,
      _referenceReviewer,
      _material,
      _repetition,
      _speechDuration,
      ..._fields.values,
    ]) {
      c.dispose();
    }
    super.dispose();
  }

  Future<void> _run(Future<void> Function() action) async {
    if (_busy) return;
    if (_owner == null || SupabaseService.userId != _owner) {
      setState(
        () => _status = 'Akun berubah. Tutup halaman lalu buka kembali.',
      );
      return;
    }
    setState(() => _busy = true);
    try {
      await action();
    } catch (_) {
      // Provider errors can contain request text/URLs. Never log or archive them.
      if (mounted) {
        setState(
          () => _status = 'Proses gagal. Bukti yang sudah tersimpan tetap ada; periksa koneksi, key, atau ruang penyimpanan.',
        );
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _create() async {
    if (_root == null ||
        !_consent ||
        _code.text.trim().isEmpty ||
        _speakers.text.trim().isEmpty ||
        _device.text.trim().isEmpty) {
      throw StateError('Lengkapi kode, penutur, perangkat dan persetujuan.');
    }
    final repetition = int.tryParse(_repetition.text.trim());
    if (_material.text.trim().isEmpty || repetition == null || repetition < 1) {
      throw StateError('Isi kode bahan dan nomor pengulangan positif.');
    }
    _archive = await BpjsResearchArchive.create(_root!, {
      'recording_code': _code.text.trim(),
      'pair_code': _pair.text.trim(),
      'condition': _condition,
      'condition_label': BpjsResearchProtocol.conditions[_condition],
      'speaker_codes': _speakers.text.trim(),
      'device': _device.text.trim(),
      'distance_cm_reported': double.tryParse(_distance.text.trim()),
      'language_reported': _language,
      'mode': _mode,
      'study_phase': _phase,
      'material_id': _material.text.trim(),
      'repetition': repetition,
      'notes': _notes.text.trim(),
      'consent_simulated_external_processing': true,
      'recorder_request': _preprocess
          ? {'encoder': 'wav', 'sampleRate': 16000, 'numChannels': 1}
          : {'encoder': 'aacLc', 'sampleRate': 44100, 'numChannels': 1},
      'preprocess_requested': _preprocess,
      'noise_cancel_device_requested': _deviceNs,
      'rag_requested': _rag,
      'rag_version': _rag ? BpjsRag.version : null,
      'participant': {'age_group': _ageGroup, 'sex': _sex},
      'test_device_type': 'smartphone',
      'ambient': _ambient,
      if (_scenario != null) ...{
        'protocol_doc': 'Perbandingan-Metode-Word-Error-PA-v4',
        'scenario_number': _scenario,
        'patient_group': PaScenario.of(_scenario!).group,
        'topic': PaScenario.of(_scenario!).topic,
      },
      'metadata_note': 'Konfigurasi perekam diminta; verifikasi format aktual dari berkas. SNR/F0 tidak diukur otomatis.',
    });
  }

  /// Mengukur level lingkungan 8 detik sebelum merekam. Nilai dasar dBFS
  /// (skala digital mikrofon HP); dB SPL hanya ESTIMASI = dBFS + offset
  /// kalibrasi dari alat/aplikasi pengukur dB acuan. Isi suara tidak disimpan.
  Future<void> _measureAmbient() => _run(() async {
    if (!await _recorder.hasPermission()) {
      setState(() => _status = 'Izin mikrofon diperlukan.');
      return;
    }
    final dir = await getTemporaryDirectory();
    final path = '${dir.path}/ambient_tmp.wav';
    await _recorder.start(
      const RecordConfig(
        encoder: AudioEncoder.wav,
        sampleRate: 16000,
        numChannels: 1,
        noiseSuppress: false,
        echoCancel: false,
        autoGain: false,
      ),
      path: path,
    );
    final v = <double>[];
    for (var i = 0; i < 32; i++) {
      await Future.delayed(const Duration(milliseconds: 250));
      final a = await _recorder.getAmplitude();
      if (a.current.isFinite) v.add(a.current);
    }
    await _recorder.stop();
    try {
      await File(path).delete();
    } catch (_) {}
    if (v.isEmpty) {
      setState(() => _status = 'Pengukuran lingkungan gagal.');
      return;
    }
    // Rata-rata energi (bukan rata-rata dB): level ekuivalen (Leq).
    final meanDb =
        10 * log(v.map((d) => pow(10, d / 10)).reduce((a, b) => a + b) / v.length) / ln10;
    final sorted = [...v]..sort();
    final off = double.tryParse(_calOffset.text.trim()) ?? 0;
    setState(() {
      _ambient = {
        'duration_s': 8,
        'dbfs_leq': double.parse(meanDb.toStringAsFixed(1)),
        'dbfs_p10': double.parse(sorted[(sorted.length * 0.1).floor()].toStringAsFixed(1)),
        'dbfs_p90': double.parse(sorted[(sorted.length * 0.9).floor()].toStringAsFixed(1)),
        'calibration_offset_db': off,
        'db_spl_estimate': double.parse((meanDb + off).toStringAsFixed(1)),
        'note': 'dBFS dari mikrofon HP; dB SPL = estimasi dengan offset kalibrasi, bukan pengukuran terkalibrasi.',
      };
      _status = 'Lingkungan: ${meanDb.toStringAsFixed(1)} dBFS (estimasi ${(meanDb + off).toStringAsFixed(0)} dB SPL).';
    });
  });

  Future<void> _start() => _run(() async {
    if (_code.text.trim().isEmpty ||
        _material.text.trim().isEmpty ||
        (int.tryParse(_repetition.text.trim()) ?? 0) < 1 ||
        _speakers.text.trim().isEmpty ||
        _device.text.trim().isEmpty) {
      setState(
        () => _status = 'Isi kode rekaman, bahan, pengulangan positif, pemeran, dan model HP.',
      );
      return;
    }
    if (!await _recorder.hasPermission()) {
      setState(() => _status = 'Izin mikrofon diperlukan.');
      return;
    }
    await _create();
    // WAV 16 kHz mono (tanpa kompresi) bila praproses aktif: Dart tidak punya
    // dekoder AAC, dan audio asli tetap utuh sebagai pembanding.
    _audioSource = _preprocess
        ? '${_archive!.directory.path}/audio.wav'
        : _archive!.audioPath;
    await _archive!.append('record_start', {'status': 'started'});
    await _recorder.start(
      _preprocess
          ? RecordConfig(
              encoder: AudioEncoder.wav,
              sampleRate: 16000,
              numChannels: 1,
              noiseSuppress: _deviceNs,
              echoCancel: _deviceNs,
            )
          : RecordConfig(
              encoder: AudioEncoder.aacLc,
              sampleRate: 44100,
              numChannels: 1,
              noiseSuppress: _deviceNs,
              echoCancel: _deviceNs,
            ),
      path: _audioSource!,
    );
    _recordWatch
      ..reset()
      ..start();
    _timer = Timer.periodic(const Duration(seconds: 1), (_) {
      if (mounted) setState(() {});
    });
    if (mounted) {
      setState(() {
        _recording = true;
        _status =
            'Merekam simulasi. Audio disimpan pada arsip privat akun ini.';
      });
    }
  });

  Future<void> _stop() => _run(() async {
    _audioSource = await _recorder.stop() ?? _audioSource;
    _recordWatch.stop();
    _timer?.cancel();
    if (mounted) setState(() => _recording = false);
    await _saveAudio('microphone');
  });

  Future<void> _import() => _run(() async {
    if (!_consent ||
        _code.text.trim().isEmpty ||
        _material.text.trim().isEmpty ||
        (int.tryParse(_repetition.text.trim()) ?? 0) < 1 ||
        _speakers.text.trim().isEmpty ||
        _device.text.trim().isEmpty) {
      setState(() => _status = 'Lengkapi data dan persetujuan dahulu.');
      return;
    }
    final picked = await const MethodChannel('aihub/file_picker')
        .invokeMapMethod<String, dynamic>('pickResearchAudio');
    if (picked?['ok'] != true) {
      if (mounted) {
        setState(
          () => _status = 'Impor dibatalkan atau berkas tidak dapat dibaca.',
        );
      }
      return;
    }
    final source = File(picked!['path'] as String);
    final ext = source.path.split('.').last.toLowerCase();
    if (_preprocess && ext != 'wav') {
      await source.delete();
      if (mounted) {
        setState(
          () => _status = 'Praproses hanya menerima WAV PCM 16-bit. Ubah dahulu: ffmpeg -i rekaman.aac -ar 16000 -ac 1 rekaman.wav',
        );
      }
      return;
    }
    await _create();
    _audioSource = '${_archive!.directory.path}/audio.$ext';
    await source.copy(_audioSource!);
    await source.delete();
    await _saveAudio('import');
  });

  Future<void> _saveAudio(String source) async {
    final file = File(_audioSource!);
    await _archive!.append('audio', {
      'source': source,
      'file': file.uri.pathSegments.last,
      'sha256': await BpjsResearchArchive.digest(await file.readAsBytes()),
      'bytes': await file.length(),
      'recorder_elapsed_ms': source == 'microphone'
          ? _recordWatch.elapsedMilliseconds
          : null,
      'status': 'saved',
    });
    _processedPath = null;
    _sttVariant = 'raw';
    if (_preprocess) await _runPreprocess(file);
    if (mounted) {
      setState(
        () => _status = _processedPath == null
            ? 'Audio tersimpan. Jalankan STT; rekaman tetap tersedia bila layanan gagal.'
            : 'Audio asli dan hasil praproses tersimpan. Jalankan STT pada keduanya untuk dibandingkan.',
      );
    }
  }

  Future<void> _runPreprocess(File source) async {
    final watch = Stopwatch()..start();
    final target = File('${_archive!.directory.path}/audio_praproses.wav');
    try {
      final report = await AudioPreprocessor.processFile(source, target);
      _processedPath = target.path;
      await _archive!.append('praproses', {
        'status': 'success',
        'elapsed_ms': watch.elapsedMilliseconds,
        'input_file': source.uri.pathSegments.last,
        'input_sha256': await BpjsResearchArchive.digest(
          await source.readAsBytes(),
        ),
        'output_file': 'audio_praproses.wav',
        'output_sha256': await BpjsResearchArchive.digest(
          await target.readAsBytes(),
        ),
        'report': report,
      });
    } catch (_) {
      // Audio asli sudah tersimpan; kegagalan praproses dicatat, bukan disembunyikan.
      await _archive!.append('praproses', {
        'status': 'failed',
        'elapsed_ms': watch.elapsedMilliseconds,
        'input_file': source.uri.pathSegments.last,
      });
    }
  }

  Future<String?> _key() async {
    final existing = await AssemblyAiConfigService.load();
    if (existing != null && existing.isNotEmpty) return existing;
    if (!mounted) return null;
    final controller = TextEditingController();
    final key = await showDialog<String>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('API key AssemblyAI'),
        content: TextField(
          controller: controller,
          obscureText: true,
          decoration: const InputDecoration(
            helperText: 'Diperlukan untuk uji satu penutur/API langsung.',
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: const Text('Batal'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(ctx, controller.text.trim()),
            child: const Text('Simpan'),
          ),
        ],
      ),
    );
    if (key != null && key.isNotEmpty) {
      await AssemblyAiConfigService.save(key);
      return key;
    }
    return null;
  }

  Future<void> _transcribe([String variant = 'raw']) => _run(() async {
    final archive = _archive!;
    final audio = File(
      variant == 'praproses' && _processedPath != null
          ? _processedPath!
          : _audioSource!,
    );
    _fuzzyText = null;
    _fuzzyMs = null;
    _llmTexts.clear();
    _llmMs.clear();
    _docOutputs.clear();
    _correctionSummary = '';
    final attempt = 'A${++_attempt}';
    final watch = Stopwatch()..start();
    await archive.append('stt_start', {
      'attempt_id': attempt,
      'status': 'started',
      'audio_variant': variant,
      'request': AssemblyAiService.transcriptionOptions(
        singleSpeaker: _mode == 'single',
      ),
    });
    try {
      SttResult stt;
      if (_mode == 'single') {
        final key = await _key();
        if (key == null) throw StateError('cancelled');
        stt = await AssemblyAiService.transcribeWithDiarization(
          audio,
          apiKey: key,
          singleSpeaker: true,
        );
      } else {
        try {
          stt = await AssemblyAiService.transcribeWithDiarization(
            audio,
            relayBaseUrl: WebHubConfig.baseUrl,
          );
        } on AssemblyAiRelayNotConfiguredException {
          await archive.append('stt_route_fallback', {
            'attempt_id': attempt,
            'status': 'relay_not_configured',
          });
          final key = await _key();
          if (key == null) throw StateError('cancelled');
          stt = await AssemblyAiService.transcribeWithDiarization(
            audio,
            apiKey: key,
          );
        }
      }
      _stt = stt;
      _sttAttempt = attempt;
      _sttVariant = variant;
      _input = _mode == 'single'
          ? stt.plainText
          : stt.segments.map((s) => '${s.speaker}: ${s.text}').join('\n');
      await archive.append('t0_stt', {
        'attempt_id': attempt,
        'audio_variant': variant,
        'status': stt.plainText.trim().isEmpty ? 'empty' : 'success',
        'elapsed_ms': watch.elapsedMilliseconds,
        'stt_processing_ms': stt.processingMs,
        'audio_duration_ms_provider': stt.audioDurationMs,
        'speakers_detected': stt.speakersDetected,
        'evidence': stt.evidence,
        'plain_text': stt.plainText,
        'segments': stt.segments
            .map(
              (s) => {
                'speaker': s.speaker,
                'text': s.text,
                'start_ms': s.offsetMs,
              },
            )
            .toList(),
        'shared_input': _input,
        'input_sha256': await BpjsResearchArchive.digest(utf8.encode(_input)),
      });
      if (mounted) {
        setState(
          () => _status = 'STT mentah tersimpan dan dibekukan. Baseline serta draf memakai masukan yang sama.',
        );
      }
    } catch (_) {
      await archive.append('stt_failed', {
        'attempt_id': attempt,
        'audio_variant': variant,
        'status': 'failed_or_cancelled',
        'elapsed_ms': watch.elapsedMilliseconds,
      });
      rethrow;
    }
  });

  Future<void> _beginTask(String arm) => _run(() async {
    if (_reviewer.text.trim().isEmpty) {
      setState(() => _status = 'Isi kode penyusun catatan.');
      return;
    }
    if (arm == 'baseline' && _draftSeen) {
      setState(
        () => _status = 'Draf sudah terlihat. Baseline pada sesi ini hanya dapat dikerjakan dari paket ekspor oleh penilai lain.',
      );
      return;
    }
    _arm = arm;
    for (final f in _fields.values) {
      f.clear();
    }
    final inputHash = await BpjsResearchArchive.digest(utf8.encode(_input));
    if (arm == 'proposed') {
      if (_credentialRowId == null) {
        setState(
          () => _status = 'Pilih provider dan model LLM untuk pengujian ini.',
        );
        return;
      }
      final credential = await BpjsAiService.firstAvailableCredential(
        rowId: _credentialRowId,
      );
      if (credential == null) {
        setState(
          () => _status =
              'Hubungkan satu provider LLM di Pengaturan terlebih dahulu.',
        );
        return;
      }
      final watch = Stopwatch()..start();
      await _archive!.append('llm_start', {
        'status': 'started',
        'input_sha256': inputHash,
        'provider': credential.id,
        'credential_slot_id': credential.rowId,
        'model': credential.model,
        'format': credential.format,
        'sampling': 'provider_default',
        'system_prompt': BpjsAiService.documentationPrompt,
        'prompt_sha256': await BpjsResearchArchive.digest(
          utf8.encode(BpjsAiService.documentationPrompt),
        ),
      });
      final draft = await BpjsAiService.generateDocumentation(
        credential: credential,
        transcriptText: _input,
        ragContext: _ragContext(_input),
      );
      final valid =
          draft != null &&
          BpjsResearchProtocol.fields.every((k) => draft[k] is String) &&
          draft.keys.every(BpjsResearchProtocol.fields.contains);
      await _archive!.append('d0_draft', {
        'status': draft == null
            ? 'failed'
            : valid
            ? 'success'
            : 'invalid_schema',
        'elapsed_ms': watch.elapsedMilliseconds,
        'input_sha256': inputHash,
        'draft': draft,
      });
      if (!valid) {
        if (mounted) {
          setState(
            () => _status = 'LLM gagal atau format lima kolom tidak lengkap. Hasil/status tersimpan untuk evaluasi.',
          );
        }
        return;
      }
      _draftSeen = true;
      _draftMap = draft;
      for (final f in _fields.entries) {
        f.value.text = draft[f.key] as String;
      }
    }
    await _archive!.append('${arm}_start', {
      'status': 'started',
      'reviewer_id': _reviewer.text.trim(),
      'input_sha256': inputHash,
      'pilot_same_device': _finishedArms.isNotEmpty,
    });
    _taskWatch
      ..reset()
      ..start();
    if (mounted) {
      setState(() {
        _taskActive = true;
        _status =
            'Timer kerja berjalan. Isi/periksa lima kolom, lalu tekan Selesai.';
      });
    }
  });

  Future<void> _finishTask() => _run(() async {
    final elapsed = _taskWatch.elapsedMilliseconds;
    await _archive!.append('${_arm}_final', {
      'status': 'completed',
      'reviewer_id': _reviewer.text.trim(),
      'elapsed_ms': elapsed,
      'input_sha256': await BpjsResearchArchive.digest(utf8.encode(_input)),
      'document': {for (final f in _fields.entries) f.key: f.value.text},
    });
    _taskWatch.stop();
    _finishedArms.add(_arm);
    if (mounted) {
      setState(() {
        _taskActive = false;
        _status = 'Catatan akhir dan waktu kerja tersimpan.';
      });
    }
  });

  Future<void> _relabel() => _run(() async {
    if (_credentialRowId == null) {
      setState(() => _status = 'Pilih provider dan model sebelum uji relabel.');
      return;
    }
    final c = await BpjsAiService.firstAvailableCredential(
      rowId: _credentialRowId,
    );
    if (c == null) {
      setState(() => _status = 'Provider LLM belum tersedia.');
      return;
    }
    final pieces = AssemblyAiService.splitIntoSentences(_stt!.segments);
    final watch = Stopwatch()..start();
    await _archive!.append('relabel_start', {
      'status': 'started',
      'provider': c.id,
      'credential_slot_id': c.rowId,
      'model': c.model,
      'prompt': BpjsAiService.relabelPrompt,
      'sentences': pieces.map((p) => p.text).toList(),
      'reason': _stt!.speakersDetected < 2
          ? 'product_fallback'
          : 'exploratory_forced',
    });
    final labels = await BpjsAiService.relabelSpeakers(
      credential: c,
      sentences: pieces.map((p) => p.text).toList(),
    );
    await _archive!.append('t1_relabel', {
      'status': labels == null ? 'failed' : 'success',
      'elapsed_ms': watch.elapsedMilliseconds,
      'labels': labels,
      'sentences': pieces.map((p) => p.text).toList(),
      'used_for_main_draft': false,
    });
    if (mounted) {
      setState(
        () => _status = 'Hasil relabel tersimpan terpisah. Masukan utama tetap STT sebelum relabel.',
      );
    }
  });

  Future<void> _score() => _run(() async {
    if (_reference.text.trim().isEmpty ||
        _referenceReviewer.text.trim().isEmpty) {
      setState(
        () =>
            _status = 'Isi referensi dari audio dan kode pemeriksa referensi.',
      );
      return;
    }
    final durationText = _speechDuration.text.trim().replaceAll(',', '.');
    final duration = double.tryParse(durationText);
    if (durationText.isNotEmpty &&
        (duration == null || !duration.isFinite || duration <= 0)) {
      setState(() => _status = 'Durasi tuturan harus berupa detik positif.');
      return;
    }
    final score = BpjsResearchProtocol.wer(_reference.text, _stt!.plainText);
    await _archive!.append('manual_reference_wer', {
      'status': 'scored',
      'reference': _reference.text,
      'hypothesis_stage': 't0_stt',
      'attempt_id': _sttAttempt,
      'audio_variant': _sttVariant,
      'input_sha256': await BpjsResearchArchive.digest(utf8.encode(_input)),
      'reviewer_id': _referenceReviewer.text.trim(),
      'utterance_duration_seconds_manual': _mode == 'single' ? duration : null,
      'duration_method': _mode == 'single' && duration != null
          ? 'manual_audio_first_to_last_speech_including_internal_pauses'
          : null,
      ...score,
    });
    final value = score['WER_persen'] as num?;
    if (mounted) {
      setState(
        () => _status = value == null
            ? 'Referensi tidak mengandung kata; WER tidak berlaku.'
            : 'WER leksikal: ${value.toStringAsFixed(2)}%. Penilaian fakta/peran tetap di lembar manusia.',
      );
    }
  });

  // ---------- PDF v4: koreksi kata, metrik, LLM-as-judge ----------

  Future<BpjsAiCredential?> _credential(String? rowId, String need) async {
    if (rowId == null) {
      setState(() => _status = 'Pilih provider dan model untuk $need.');
      return null;
    }
    final c = await BpjsAiService.firstAvailableCredential(rowId: rowId);
    if (c == null && mounted) {
      setState(() => _status = 'Koneksi untuk $need tidak tersedia.');
    }
    return c;
  }

  Future<void> _runFuzzy() => _run(() async {
    const corrector = FuzzyCorrector();
    final raw = _stt!.plainText;
    final watch = Stopwatch()..start();
    final result = corrector.correct(raw);
    watch.stop();
    _fuzzyText = result.text;
    _fuzzyMs = watch.elapsedMilliseconds;
    await _archive!.append('koreksi_fuzzy', {
      'status': 'success',
      'attempt_id': _sttAttempt,
      'audio_variant': _sttVariant,
      'method_version': FuzzyCorrector.version,
      'threshold': corrector.threshold,
      'lexicon_size': FuzzyCorrector.defaultLexicon.length,
      'elapsed_ms': watch.elapsedMilliseconds,
      'input_sha256': await BpjsResearchArchive.digest(utf8.encode(raw)),
      'changes': result.changes.map((c) => c.toJson()).toList(),
      'text': result.text,
    });
    if (mounted) {
      setState(
        () => _status =
            'Fuzzy selesai: ${result.changes.length} kata diubah. Teks mentah tidak ditimpa.',
      );
    }
  });

  Future<void> _runLlmCorrection() => _run(() async {
    final c = await _credential(_correctionCredId, 'koreksi LLM');
    if (c == null) return;
    final raw = _stt!.plainText;
    final inputHash = await BpjsResearchArchive.digest(utf8.encode(raw));
    final promptHash = await BpjsResearchArchive.digest(
      utf8.encode(BpjsAiService.correctionPrompt),
    );
    _llmTexts.clear();
    _llmMs.clear();
    // 3 pemanggilan per rekaman karena keluaran LLM dapat berbeda tiap kali.
    for (var run = 1; run <= 3; run++) {
      final watch = Stopwatch()..start();
      final text = await BpjsAiService.correctTranscript(
        credential: c,
        transcriptText: raw,
      );
      watch.stop();
      await _archive!.append('koreksi_llm', {
        'status': text == null ? 'failed_or_rejected' : 'success',
        'attempt_id': _sttAttempt,
        'audio_variant': _sttVariant,
        'run': run,
        'provider': c.id,
        'credential_slot_id': c.rowId,
        'model': c.model,
        'format': c.format,
        'sampling': 'provider_default',
        'prompt_version': BpjsAiService.correctionPromptVersion,
        'prompt_sha256': promptHash,
        'input_sha256': inputHash,
        'elapsed_ms': watch.elapsedMilliseconds,
        'text': text,
      });
      if (text != null) {
        _llmTexts.add(text);
        _llmMs.add(watch.elapsedMilliseconds);
      }
    }
    if (mounted) {
      setState(
        () => _status =
            'Koreksi LLM: ${_llmTexts.length} dari 3 pemanggilan berhasil. Yang gagal tidak diganti provider lain.',
      );
    }
  });

  static String _pct(Object? v) =>
      v is num ? '${v.toStringAsFixed(2)}%' : 'tidak berlaku';

  Future<void> _scoreCorrections() => _run(() async {
    if (_reference.text.trim().isEmpty ||
        _referenceReviewer.text.trim().isEmpty) {
      setState(
        () => _status = 'Isi referensi manual dan kode pemeriksanya pada bagian WER di atas.',
      );
      return;
    }
    final ref = _reference.text;
    final raw = _stt!.plainText;
    Map<String, dynamic> row(String text) => {
      ...BpjsResearchProtocol.wer(ref, text),
      'dampak': CorrectionImpact.compute(ref, raw, text).toJson(),
    };
    final conditions = <String, dynamic>{
      'mentah': BpjsResearchProtocol.wer(ref, raw),
      if (_fuzzyText != null) 'fuzzy': row(_fuzzyText!),
      if (_llmTexts.isNotEmpty) 'llm': [for (final t in _llmTexts) row(t)],
    };
    final consistency = CorrectionImpact.consistencyWerPercent(_llmTexts);
    await _archive!.append('koreksi_metrik', {
      'status': 'scored',
      'attempt_id': _sttAttempt,
      'audio_variant': _sttVariant,
      'reviewer_id': _referenceReviewer.text.trim(),
      'input_sha256': await BpjsResearchArchive.digest(utf8.encode(raw)),
      'kondisi': conditions,
      'llm_konsistensi_wer_antar_pemanggilan_persen': consistency,
      'waktu_tambahan_ms': {'fuzzy': _fuzzyMs, 'llm': _llmMs},
      'catatan': 'WER leksikal. Benar-jadi-salah dihitung dari penjajaran kata terhadap acuan manual.',
    });
    final lines = <String>[
      'Mentah: ${_pct((conditions['mentah'] as Map)['WER_persen'])}',
      if (conditions['fuzzy'] != null)
        'Fuzzy: ${_pct((conditions['fuzzy'] as Map)['WER_persen'])} '
            '(benar→salah ${((conditions['fuzzy'] as Map)['dampak'] as Map)['benar_jadi_salah']}, '
            'salah→benar ${((conditions['fuzzy'] as Map)['dampak'] as Map)['salah_jadi_benar']})',
      if (conditions['llm'] != null)
        for (final (i, r) in (conditions['llm'] as List).indexed)
          'LLM #${i + 1}: ${_pct((r as Map)['WER_persen'])} '
              '(benar→salah ${(r['dampak'] as Map)['benar_jadi_salah']}, '
              'salah→benar ${(r['dampak'] as Map)['salah_jadi_benar']})',
      if (consistency != null)
        'Konsistensi LLM (selisih antar pemanggilan): ${consistency.toStringAsFixed(2)}%',
    ];
    if (mounted) {
      setState(() {
        _correctionSummary = lines.join('\n');
        _status = 'Metrik koreksi tersimpan di arsip.';
      });
    }
  });

  /// LLM-as-judge: penilai TAMBAHAN. Skor tidak menggantikan penilaian manusia
  /// dan tidak dipakai sebagai hasil utama PA tanpa validasi terhadap penilai
  /// manusia; ditandai `supplementary` di arsip.
  Future<void> _runJudge() => _run(() async {
    final c = await _credential(_judgeCredId, 'LLM-as-judge');
    if (c == null) return;
    final hasRef = _reference.text.trim().isNotEmpty;
    final source = hasRef ? _reference.text : _input;
    final candidates = <(String target, String kind, String text)>[
      if (_fuzzyText != null) ('fuzzy', 'koreksi', _fuzzyText!),
      for (final (i, t) in _llmTexts.indexed) ('llm_${i + 1}', 'koreksi', t),
      for (final e in _docOutputs.entries) ...[
        if (e.value['lima'] is Map)
          (
            'dok_${e.key}',
            'dokumentasi',
            (e.value['lima'] as Map).entries
                .map((x) => '${x.key}: ${x.value}')
                .join('\n'),
          ),
        if (e.value['pk'] is Map)
          (
            'pengkajian_${e.key}',
            'pengkajian',
            (e.value['pk'] as Map).entries
                .map((x) => '${x.key}: ${x.value}')
                .join('\n'),
          ),
      ],
      if (_draftMap != null)
        (
          'draf_d0',
          'dokumentasi',
          _draftMap!.entries.map((e) => '${e.key}: ${e.value}').join('\n'),
        ),
    ];
    if (candidates.isEmpty) {
      setState(
        () => _status =
            'Belum ada keluaran koreksi atau draf yang dapat dinilai.',
      );
      return;
    }
    var done = 0;
    for (final cand in candidates) {
      final watch = Stopwatch()..start();
      final result = await BpjsAiService.judge(
        credential: c,
        kind: cand.$2,
        source: source,
        candidate: cand.$3,
      );
      watch.stop();
      await _archive!.append('judge_${cand.$2}', {
        'status': result == null ? 'failed_or_invalid' : 'success',
        'target': cand.$1,
        'attempt_id': _sttAttempt,
        'audio_variant': _sttVariant,
        'rubric_version': BpjsAiService.judgeRubricVersion,
        'prompt_sha256': await BpjsResearchArchive.digest(
          utf8.encode(BpjsAiService.judgePrompts[cand.$2]!),
        ),
        'judge_provider': c.id,
        'judge_slot_id': c.rowId,
        'judge_model': c.model,
        'same_slot_as_generator':
            c.rowId == _correctionCredId || c.rowId == _credentialRowId,
        'source_of_truth': hasRef ? 'referensi_manual' : 'stt_mentah',
        'supplementary': true,
        'elapsed_ms': watch.elapsedMilliseconds,
        'candidate_sha256': await BpjsResearchArchive.digest(
          utf8.encode(cand.$3),
        ),
        ...?result,
      });
      if (result != null) done++;
    }
    if (mounted) {
      setState(
        () => _status =
            'LLM-judge: $done dari ${candidates.length} keluaran dinilai. Skor bersifat tambahan; penilaian fakta/peran tetap oleh manusia.',
      );
    }
  });

  /// Kutipan RAG hanya bila kondisi RAG dipilih; kueri = transkrip masukan.
  String _ragContext(String input) =>
      _rag ? BpjsRag.contextFor(BpjsRag.search(input)) : '';

  String _docInput(String label) {
    if (label == 'fuzzy') return _fuzzyText ?? '';
    if (label == 'llm_1') return _llmTexts.isEmpty ? '' : _llmTexts.first;
    return _stt!.plainText;
  }

  /// Menyusun dokumentasi (lima kolom + format pengkajian) dari tiga masukan
  /// yang SAMA kecuali koreksinya: STT mentah, hasil fuzzy, hasil LLM #1.
  /// Prompt lima kolom tidak diubah; format pengkajian panggilan terpisah.
  Future<void> _runDocs() => _run(() async {
    final c = await _credential(_credentialRowId, 'penyusunan dokumentasi');
    if (c == null) return;
    final labels = [
      'mentah',
      if (_fuzzyText != null) 'fuzzy',
      if (_llmTexts.isNotEmpty) 'llm_1',
    ];
    _docOutputs.clear();
    var ok = 0;
    for (final label in labels) {
      final input = _docInput(label);
      final watch = Stopwatch()..start();
      final five = await BpjsAiService.generateDocumentation(
        credential: c,
        transcriptText: input,
        ragContext: _ragContext(input),
      );
      final fiveValid =
          five != null &&
          BpjsResearchProtocol.fields.every((k) => five[k] is String) &&
          five.keys.every(BpjsResearchProtocol.fields.contains);
      final pk = await BpjsAiService.generatePengkajian(
        credential: c,
        transcriptText: input,
      );
      watch.stop();
      final conformity = pk == null
          ? null
          : PengkajianFormat.conformity({...?five, ...pk}, input);
      await _archive!.append('dokumentasi_koreksi', {
        'status': fiveValid && pk != null ? 'success' : 'incomplete_or_failed',
        'input_label': label,
        'attempt_id': _sttAttempt,
        'audio_variant': _sttVariant,
        'input_sha256': await BpjsResearchArchive.digest(utf8.encode(input)),
        'provider': c.id,
        'credential_slot_id': c.rowId,
        'model': c.model,
        'format': c.format,
        'prompt_sha256': await BpjsResearchArchive.digest(
          utf8.encode(BpjsAiService.documentationPrompt),
        ),
        'pengkajian_version': PengkajianFormat.version,
        'pengkajian_prompt_sha256': await BpjsResearchArchive.digest(
          utf8.encode(PengkajianFormat.prompt),
        ),
        'elapsed_ms': watch.elapsedMilliseconds,
        'draft': five,
        'pengkajian': pk,
        'konformitas': conformity,
      });
      if (fiveValid && pk != null) ok++;
      _docOutputs[label] = {'lima': five, 'pk': pk, 'konformitas': conformity};
    }
    if (mounted) {
      setState(
        () => _status =
            'Dokumentasi tersusun dari ${labels.length} masukan; lengkap: $ok. Yang gagal tidak diganti provider lain.',
      );
    }
  });

  String _docSummary() {
    final lines = <String>[];
    for (final e in _docOutputs.entries) {
      final k = e.value['konformitas'] as Map?;
      if (k == null) {
        lines.add('${e.key}: format pengkajian gagal dibuat');
        continue;
      }
      lines.add(
        '${e.key}: lima kolom ${e.value['lima'] == null ? 'GAGAL' : 'ada'}; '
        'format ${k['bagian_ada']}/${k['bagian_total']} bagian, '
        '${k['bagian_terisi_dari_percakapan']} terisi dari percakapan; '
        'penanda diagnosis ${(k['penanda_diagnosis'] as List).length}, '
        'penyakit di luar sumber ${(k['nama_penyakit_tidak_di_sumber'] as List).length}, '
        'angka di luar sumber ${(k['angka_tidak_di_sumber'] as List).length}',
      );
    }
    return lines.join('\n');
  }

  Widget _credDropdown(
    String label,
    String? value,
    ValueChanged<String?> onChanged,
  ) => Padding(
    padding: const EdgeInsets.only(bottom: 12),
    child: DropdownButtonFormField<String>(
      key: ValueKey('$label-${_archive?.id}-$value'),
      initialValue: _credentialChoices.any((c) => c['id'] == value)
          ? value
          : null,
      isExpanded: true,
      decoration: InputDecoration(labelText: label),
      items: _credentialChoices
          .map(
            (c) => DropdownMenuItem(
              value: c['id'] as String,
              child: Text(
                '${c['label']} — ${c['model'] ?? c['provider_id']}',
                overflow: TextOverflow.ellipsis,
              ),
            ),
          )
          .toList(),
      onChanged: _busy ? null : onChanged,
    ),
  );

  Widget _correctionPanel() => ExpansionTile(
    initiallyExpanded: true,
    title: const Text('Koreksi kata: fuzzy vs LLM + LLM-judge (PDF v4)'),
    children: [
      const Text(
        'Fuzzy dan LLM menerima transkrip STT yang sama; teks mentah tidak ditimpa. Pengaturan dibekukan setelah 6 rekaman latihan.',
      ),
      const SizedBox(height: 8),
      _credDropdown(
        'Model untuk koreksi LLM',
        _correctionCredId,
        (v) => setState(() => _correctionCredId = v),
      ),
      Wrap(
        spacing: 8,
        children: [
          OutlinedButton(
            onPressed: _busy ? null : _runFuzzy,
            child: const Text('Koreksi fuzzy'),
          ),
          OutlinedButton(
            onPressed: _busy ? null : _runLlmCorrection,
            child: const Text('Koreksi LLM ×3'),
          ),
          FilledButton(
            onPressed: _busy ? null : _scoreCorrections,
            child: const Text('Hitung metrik koreksi'),
          ),
        ],
      ),
      if (_fuzzyText != null) ...[
        const SizedBox(height: 8),
        const Text('Hasil fuzzy:'),
        SelectableText(_fuzzyText!),
      ],
      for (final (i, t) in _llmTexts.indexed) ...[
        const SizedBox(height: 8),
        Text('Hasil LLM #${i + 1}:'),
        SelectableText(t),
      ],
      if (_correctionSummary.isNotEmpty) ...[
        const SizedBox(height: 8),
        SelectableText(_correctionSummary),
      ],
      const Divider(),
      const Text(
        'Dokumentasi dari tiap masukan (mentah, fuzzy, LLM #1): lima kolom + format pengkajian keperawatan.',
      ),
      const SizedBox(height: 8),
      _credDropdown(
        'Model untuk menyusun dokumentasi',
        _credentialRowId,
        (v) => setState(() => _credentialRowId = v),
      ),
      FilledButton(
        onPressed: _busy ? null : _runDocs,
        child: const Text('Susun dokumentasi dari tiap masukan'),
      ),
      if (_docOutputs.isNotEmpty) ...[
        const SizedBox(height: 8),
        SelectableText(_docSummary()),
      ],
      const Divider(),
      ..._judgeControls(),
    ],
  );

  List<Widget> _judgeControls() => [
    const Text(
      'LLM-as-judge (tambahan). Pakai model berbeda dari pembuat keluaran agar tidak menilai karyanya sendiri; bila sama, tercatat di arsip.',
    ),
    const SizedBox(height: 8),
    _credDropdown(
      'Model penilai',
      _judgeCredId,
      (v) => setState(() => _judgeCredId = v),
    ),
    OutlinedButton(
      onPressed: _busy ? null : _runJudge,
      child: const Text('Nilai keluaran dengan LLM-judge'),
    ),
  ];

  Future<void> _export(BpjsResearchArchive archive) => _run(() async {
    final temp = await getTemporaryDirectory();
    final files = await archive.export(
      Directory('${temp.path}/pa_exports/${archive.id}'),
    );
    await SharePlus.instance.share(
      ShareParams(
        files: files.map((f) => XFile(f.path)).toList(),
        subject: 'Data uji PA ${archive.id}',
      ),
    );
    if (mounted) {
      setState(
        () => _status = 'Paket audio, JSON dan CSV disiapkan. Pastikan berkas tersimpan di tujuan pilihan Anda.',
      );
    }
  });

  Future<void> _openArchive(BpjsResearchArchive archive) => _run(() async {
    final events = await archive.events();
    final meta =
        events.firstWhere((e) => e['stage'] == 'session')['data']
            as Map<String, dynamic>;
    final audioFiles = await archive.directory
        .list()
        .where((f) => f is File && f.uri.pathSegments.last.startsWith('audio.'))
        .toList();
    final transcriptions = events.where((e) => e['stage'] == 't0_stt').toList();
    _archive = archive;
    _code.text = meta['recording_code'] as String? ?? archive.id;
    _condition = meta['condition'] as String? ?? 'C0';
    _mode = meta['mode'] as String? ?? 'dialog';
    _phase = meta['study_phase'] as String? ?? 'pilot';
    final priorLlm = events.where((e) => e['stage'] == 'llm_start').toList();
    final priorSlot = priorLlm.isEmpty
        ? null
        : priorLlm.last['data']['credential_slot_id'];
    _credentialRowId = _credentialChoices.any((c) => c['id'] == priorSlot)
        ? priorSlot as String?
        : null;
    _audioSource = audioFiles.isEmpty ? null : audioFiles.first.path;
    final processed = File('${archive.directory.path}/audio_praproses.wav');
    _processedPath = await processed.exists() ? processed.path : null;
    _preprocess = meta['preprocess_requested'] == true;
    _rag = meta['rag_requested'] == true;
    _deviceNs = meta['noise_cancel_device_requested'] == true;
    _scenario = (meta['scenario_number'] as num?)?.toInt();
    _fuzzyText = null;
    _fuzzyMs = null;
    _llmTexts.clear();
    _llmMs.clear();
    _draftMap = null;
    _correctionSummary = '';
    for (final e in events) {
      final d = e['data'] as Map<String, dynamic>;
      switch (e['stage']) {
        case 't0_stt':
          _fuzzyText = null;
          _fuzzyMs = null;
          _llmTexts.clear();
          _llmMs.clear();
          _docOutputs.clear();
        case 'dokumentasi_koreksi' when d['status'] == 'success':
          _docOutputs[d['input_label'] as String] = {
            'lima': d['draft'],
            'pk': d['pengkajian'],
            'konformitas': d['konformitas'],
          };
        case 'koreksi_fuzzy' when d['status'] == 'success':
          _fuzzyText = d['text'] as String?;
          _fuzzyMs = (d['elapsed_ms'] as num?)?.toInt();
        case 'koreksi_llm' when d['status'] == 'success':
          _llmTexts.add(d['text'] as String);
          _llmMs.add((d['elapsed_ms'] as num?)?.toInt() ?? 0);
        case 'd0_draft' when d['status'] == 'success':
          _draftMap = d['draft'] as Map<String, dynamic>?;
      }
    }
    _attempt = events.where((e) => e['stage'] == 'stt_start').length;
    _finishedArms.clear();
    for (final arm in ['baseline', 'proposed']) {
      if (events.any((e) => e['stage'] == '${arm}_final')) {
        _finishedArms.add(arm);
      }
    }
    _draftSeen = events.any(
      (e) => e['stage'] == 'd0_draft' && e['data']['status'] == 'success',
    );
    _reference.clear();
    _referenceReviewer.clear();
    _speechDuration.clear();
    _reviewer.clear();
    _stt = null;
    _input = '';
    if (transcriptions.isNotEmpty) {
      final data = transcriptions.last['data'] as Map<String, dynamic>;
      _sttAttempt = data['attempt_id'] as String?;
      _sttVariant = data['audio_variant'] as String? ?? 'raw';
      _stt = SttResult(
        segments: (data['segments'] as List)
            .map(
              (s) => DiarizedSegment(
                speaker: s['speaker'] as String,
                text: s['text'] as String,
                offsetMs: (s['start_ms'] as num).toInt(),
              ),
            )
            .toList(),
        processingMs: (data['stt_processing_ms'] as num).toInt(),
        audioDurationMs: (data['audio_duration_ms_provider'] as num).toInt(),
        speakersDetected: (data['speakers_detected'] as num).toInt(),
      );
      _input = data['shared_input'] as String;
    }
    if (mounted) {
      setState(
        () => _status = 'Arsip dibuka. Tugas yang terputus tidak dianggap selesai; tahap sebelumnya tetap tersimpan.',
      );
    }
  });

  Future<void> _history() async {
    if (_root == null) return;
    if (SupabaseService.userId != _owner) return;
    final dirs = await _root!
        .list()
        .where((d) => d is Directory)
        .cast<Directory>()
        .toList();
    dirs.sort((a, b) => b.path.compareTo(a.path));
    if (!mounted) return;
    await showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      builder: (ctx) => SafeArea(
        child: SizedBox(
          height: MediaQuery.sizeOf(ctx).height * .65,
          child: ListView(
            children: [
              const ListTile(
                title: Text('Arsip privat akun ini'),
                subtitle: Text(
                  'Ketuk untuk membuka/melanjutkan. Ikon berbagi mengekspor bukti.',
                ),
              ),
              if (dirs.isEmpty)
                const ListTile(title: Text('Belum ada rekaman uji.')),
              for (final dir in dirs)
                ListTile(
                  title: FutureBuilder<List<Map<String, dynamic>>>(
                    future: BpjsResearchArchive(dir).events(),
                    builder: (_, snapshot) => Text(
                      snapshot.data?.firstOrNull?['data']?['recording_code']
                              ?.toString() ??
                          BpjsResearchArchive(dir).id,
                    ),
                  ),
                  subtitle: Text(BpjsResearchArchive(dir).id),
                  leading: const Icon(Icons.folder_outlined),
                  trailing: IconButton(
                    icon: const Icon(Icons.ios_share),
                    onPressed: () {
                      Navigator.pop(ctx);
                      _export(BpjsResearchArchive(dir));
                    },
                  ),
                  onTap: () {
                    Navigator.pop(ctx);
                    _openArchive(BpjsResearchArchive(dir));
                  },
                ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _text(
    TextEditingController controller,
    String label, {
    int lines = 1,
    bool enabled = true,
  }) => Padding(
    padding: const EdgeInsets.only(bottom: 12),
    child: TextField(
      controller: controller,
      enabled: enabled && !_busy,
      minLines: lines,
      maxLines: lines == 1 ? 1 : lines + 3,
      decoration: InputDecoration(
        labelText: label,
        border: const OutlineInputBorder(),
      ),
    ),
  );

  @override
  Widget build(BuildContext context) => PopScope(
    canPop: !_recording && !_busy && !_taskActive,
    child: Scaffold(
      appBar: AppBar(
        title: const Text('Pengujian PA — Bot BPJS'),
        actions: [
          IconButton(
            onPressed: _busy || _recording || _taskActive ? null : _history,
            tooltip: 'Arsip uji',
            icon: const Icon(Icons.folder_open),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Text(
            'Simulasi perawat–pasien',
            style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
          ),
          const Text(
            'Audio dan bukti tiap tahap disimpan privat di HP. Ekspor setelah setiap uji. Layanan STT/LLM memproses data sesuai koneksi yang dipilih.',
          ),
          const SizedBox(height: 12),
          if (_archive == null) ...[
            DropdownButtonFormField<int>(
              key: ValueKey('skenario-$_scenario'),
              initialValue: _scenario,
              isExpanded: true,
              decoration: const InputDecoration(
                labelText: 'Skenario PDF v4 (rekaman 1–30, opsional)',
              ),
              items: [
                for (final sc in PaScenario.all)
                  DropdownMenuItem(
                    value: sc.number,
                    child: Text(
                      '${sc.number} · ${sc.group} · ${sc.topic} · ${sc.condition}',
                      overflow: TextOverflow.ellipsis,
                    ),
                  ),
              ],
              onChanged: _busy
                  ? null
                  : (n) => setState(() {
                      _scenario = n;
                      if (n == null) return;
                      final sc = PaScenario.of(n);
                      _code.text = sc.code;
                      _material.text = sc.topic;
                      _speakers.text = 'PERAWAT1,${sc.actor}';
                      _condition = sc.condition;
                      _distance.text = sc.condition == 'C2' ? '100' : '50';
                      _mode = 'koreksi';
                      _language = 'Indonesia percakapan';
                    }),
            ),
            const SizedBox(height: 12),
            SwitchListTile(
              value: _preprocess,
              onChanged: _busy ? null : (v) => setState(() => _preprocess = v),
              title: const Text(
                'Praproses audio: naikkan volume + hilangkan noise',
              ),
              subtitle: const Text(
                'Rekam/impor WAV. Audio asli tetap disimpan; STT dapat dijalankan pada audio asli dan hasil praproses untuk dibandingkan.',
              ),
            ),
            SwitchListTile(
              value: _deviceNs,
              onChanged: _busy ? null : (v) => setState(() => _deviceNs = v),
              title: const Text('Noise canceling perangkat saat merekam'),
              subtitle: const Text(
                'Meminta peredam noise dan peredam gema bawaan Android. Efek bergantung pada HP; catat model HP.',
              ),
            ),
            SwitchListTile(
              value: _rag,
              onChanged: _busy ? null : (v) => setState(() => _rag = v),
              title: const Text('Kondisi RAG pada penyusunan dokumentasi'),
              subtitle: const Text(
                'Menambahkan kutipan panduan umum (BM25) ke prompt. Isi tetap dari transkrip.',
              ),
            ),
            DropdownButtonFormField<String>(
              initialValue: _ageGroup,
              decoration: const InputDecoration(labelText: 'Kelompok usia peserta'),
              items: const [
                DropdownMenuItem(value: 'remaja', child: Text('Remaja')),
                DropdownMenuItem(value: 'dewasa', child: Text('Dewasa')),
              ],
              onChanged: _busy ? null : (v) => setState(() => _ageGroup = v ?? _ageGroup),
            ),
            DropdownButtonFormField<String>(
              initialValue: _sex,
              decoration: const InputDecoration(labelText: 'Jenis kelamin peserta'),
              items: const [
                DropdownMenuItem(value: 'perempuan', child: Text('Perempuan')),
                DropdownMenuItem(value: 'laki-laki', child: Text('Laki-laki')),
              ],
              onChanged: _busy ? null : (v) => setState(() => _sex = v ?? _sex),
            ),
            _text(_calOffset, 'Offset kalibrasi dB (alat ukur dB minus dBFS HP)'),
            OutlinedButton.icon(
              onPressed: _busy || _recording ? null : _measureAmbient,
              icon: const Icon(Icons.graphic_eq),
              label: Text(
                _ambient == null
                    ? 'Ukur kebisingan lingkungan (8 detik)'
                    : 'Lingkungan ${_ambient!['dbfs_leq']} dBFS, estimasi ${_ambient!['db_spl_estimate']} dB (ukur ulang)',
              ),
            ),
            _text(_code, 'Kode rekaman, mis. S01-C0-P01'),
            _text(_material, 'Kode bahan, mis. S01 atau K04'),
            _text(_repetition, 'Pengulangan ke (mulai dari 1)'),
            _text(_pair, 'Kode rekaman acuan, mis. T-K04-P01-B0'),
            DropdownButtonFormField<String>(
              initialValue: _phase,
              decoration: const InputDecoration(labelText: 'Tahap penelitian'),
              items: const [
                DropdownMenuItem(
                  value: 'pilot',
                  child: Text('Pilot / latihan'),
                ),
                DropdownMenuItem(
                  value: 'main',
                  child: Text('Data utama sesuai protokol'),
                ),
              ],
              onChanged: _busy ? null : (v) => setState(() => _phase = v!),
            ),
            DropdownButtonFormField<String>(
              initialValue: _condition,
              isExpanded: true,
              decoration: const InputDecoration(
                labelText: 'Kondisi yang diuji',
              ),
              items: BpjsResearchProtocol.conditions.entries
                  .map(
                    (e) => DropdownMenuItem(
                      value: e.key,
                      child: Text(
                        '${e.key}: ${e.value}',
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                  )
                  .toList(),
              onChanged: _busy ? null : (v) => setState(() => _condition = v!),
            ),
            DropdownButtonFormField<String>(
              initialValue: _mode,
              decoration: const InputDecoration(labelText: 'Unit rekaman'),
              items: const [
                DropdownMenuItem(
                  value: 'dialog',
                  child: Text('Percakapan dua pemeran'),
                ),
                DropdownMenuItem(
                  value: 'single',
                  child: Text('Satu tuturan — uji komponen'),
                ),
                DropdownMenuItem(
                  value: 'koreksi',
                  child: Text('Percakapan — uji koreksi kata (PDF v4)'),
                ),
              ],
              onChanged: _busy ? null : (v) => setState(() => _mode = v!),
            ),
            DropdownButtonFormField<String>(
              initialValue: _language,
              decoration: const InputDecoration(
                labelText: 'Bahasa yang benar-benar diucapkan',
              ),
              items: [
                'Indonesia',
                'Indonesia percakapan',
                'Campur Jawa–Indonesia',
              ].map((v) => DropdownMenuItem(value: v, child: Text(v))).toList(),
              onChanged: _busy ? null : (v) => setState(() => _language = v!),
            ),
            const SizedBox(height: 12),
            _text(_speakers, 'Kode pemeran, mis. P01 dan P02'),
            _text(_device, 'Model HP / sumber berkas'),
            _text(
              _distance,
              'Jarak mikrofon (cm); rincian tiap orang di catatan',
            ),
            _text(
              _notes,
              'Catatan: noise, tempo, penekanan, jeda, sumber/SNR terukur',
              lines: 3,
            ),
            CheckboxListTile(
              value: _consent,
              onChanged: _busy ? null : (v) => setState(() => _consent = v!),
              title: const Text(
                'Data fiktif; pemeran menyetujui rekaman dan pemrosesan layanan eksternal.',
              ),
            ),
            FilledButton.icon(
              onPressed:
                  _busy ||
                      !_consent ||
                      _root == null ||
                      _condition.startsWith('N')
                  ? null
                  : _start,
              icon: const Icon(Icons.mic),
              label: const Text('Mulai rekaman uji'),
            ),
            OutlinedButton.icon(
              onPressed: _busy || !_consent || _root == null ? null : _import,
              icon: const Icon(Icons.audio_file),
              label: const Text('Impor audio uji dari HP'),
            ),
          ],
          if (_recording) ...[
            Text(
              'Durasi: ${_recordWatch.elapsed.inSeconds} detik',
              style: const TextStyle(fontSize: 24),
            ),
            FilledButton(
              onPressed: _busy ? null : _stop,
              child: const Text('Hentikan dan simpan audio'),
            ),
          ],
          if (_archive != null && !_recording) ...[
            Text('Kode: ${_code.text} · $_condition · $_mode'),
            if (_stt == null && _audioSource != null)
              FilledButton(
                onPressed: _busy ? null : () => _transcribe(),
                child: const Text('Proses STT / ulangi bila gagal'),
              ),
            if (_mode == 'koreksi' && _processedPath != null)
              Wrap(
                spacing: 8,
                children: [
                  OutlinedButton(
                    onPressed: _busy ? null : () => _transcribe('raw'),
                    child: const Text('STT audio asli'),
                  ),
                  OutlinedButton(
                    onPressed: _busy ? null : () => _transcribe('praproses'),
                    child: const Text('STT audio praproses'),
                  ),
                ],
              ),
            if (_stt != null)
              Text(
                'Masukan STT: audio ${_sttVariant == 'raw' ? 'asli' : 'hasil praproses'}',
              ),
            if (_stt != null) ...[
              if (_mode == 'single' ||
                  _mode == 'koreksi' ||
                  _taskActive ||
                  _finishedArms.isNotEmpty)
                ExpansionTile(
                  initiallyExpanded: true,
                  title: const Text('T0 — Transkrip mentah'),
                  children: [SelectableText(_input)],
                ),
              if (_mode == 'dialog' && !_taskActive && _finishedArms.isEmpty)
                const Text(
                  'Transkrip dibuka saat timer tugas dimulai agar waktu membaca ikut tercatat.',
                ),
              Text(
                'STT ${_stt!.processingMs} ms · durasi layanan ${_stt!.audioDurationMs} ms · pembicara ${_stt!.speakersDetected}',
              ),
              if (_mode == 'dialog') ...[
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  key: ValueKey('${_archive?.id}-$_credentialRowId'),
                  initialValue: _credentialRowId,
                  isExpanded: true,
                  decoration: const InputDecoration(
                    labelText: 'Provider dan model LLM untuk uji',
                  ),
                  items: _credentialChoices
                      .map(
                        (c) => DropdownMenuItem(
                          value: c['id'] as String,
                          child: Text(
                            '${c['label']} — ${c['model'] ?? c['provider_id']}',
                            overflow: TextOverflow.ellipsis,
                          ),
                        ),
                      )
                      .toList(),
                  onChanged: _busy || _taskActive || _draftSeen
                      ? null
                      : (v) => setState(() => _credentialRowId = v),
                ),
                const Text(
                  'Pilih satu konfigurasi sebelum uji. Tidak ada perpindahan provider otomatis saat gagal.',
                ),
                if (_credentialChoices.isEmpty)
                  const Text(
                    'Hubungkan provider LLM di Pengaturan, lalu buka ulang halaman ini.',
                  ),
                const SizedBox(height: 12),
                _text(
                  _reviewer,
                  'Kode penyusun catatan',
                  enabled: !_taskActive,
                ),
                const Text(
                  'Uji utama: peserta berbeda untuk rekaman yang sama. Mengerjakan kedua kondisi pada HP ini merupakan pilot dan berisiko efek belajar.',
                ),
                if (!_taskActive)
                  Wrap(
                    spacing: 8,
                    children: [
                      OutlinedButton(
                        onPressed:
                            _busy ||
                                _draftSeen ||
                                _finishedArms.contains('baseline')
                            ? null
                            : () => _beginTask('baseline'),
                        child: const Text('Mulai baseline tanpa LLM'),
                      ),
                      FilledButton(
                        onPressed: _busy || _finishedArms.contains('proposed')
                            ? null
                            : () => _beginTask('proposed'),
                        child: const Text('Buat draf + mulai proposed'),
                      ),
                    ],
                  ),
                if (_taskActive) ...[
                  Text('Tugas: $_arm — timer berjalan'),
                  for (final entry in _fields.entries)
                    _text(
                      entry.value,
                      entry.key.replaceAll('_', ' '),
                      lines: 2,
                    ),
                  FilledButton(
                    onPressed: _busy ? null : _finishTask,
                    child: const Text('Selesai — simpan catatan dan waktu'),
                  ),
                ],
                if (!_taskActive)
                  OutlinedButton(
                    onPressed: _busy ? null : _relabel,
                    child: const Text('Uji relabel terpisah (tambahan)'),
                  ),
              ],
              if (!_taskActive &&
                  (_mode == 'single' ||
                      _mode == 'koreksi' ||
                      _finishedArms.isNotEmpty))
                ExpansionTile(
                  title: const Text('Penilaian WER dengan referensi manual'),
                  children: [
                    const Text(
                      'Referensi disusun dari audio secara independen. Angka 4/empat belum disamakan; tanda baca diabaikan. Ini WER seluruh rekaman, bukan skor ringkasan.',
                    ),
                    _text(
                      _reference,
                      'Referensi manual tanpa label pembicara',
                      lines: 4,
                    ),
                    _text(
                      _referenceReviewer,
                      'Kode pemeriksa referensi (hasil kesepakatan)',
                    ),
                    if (_mode == 'single')
                      _text(
                        _speechDuration,
                        'Durasi tuturan aktual (detik, opsional; ukur dari audio)',
                      ),
                    OutlinedButton(
                      onPressed: _busy ? null : _score,
                      child: const Text('Hitung dan simpan WER'),
                    ),
                  ],
                ),
              if (_mode == 'koreksi') _correctionPanel(),
              if (_mode == 'dialog' && !_taskActive && _draftMap != null) ...[
                const Divider(),
                ..._judgeControls(),
              ],
            ],
            if (!_taskActive) ...[
              FilledButton.icon(
                onPressed: _busy ? null : () => _export(_archive!),
                icon: const Icon(Icons.ios_share),
                label: const Text('Ekspor audio + data JSON + CSV'),
              ),
              OutlinedButton(
                onPressed: _busy
                    ? null
                    : () {
                        setState(() {
                          _archive = null;
                          _stt = null;
                          _audioSource = null;
                          _input = '';
                          _draftSeen = false;
                          _finishedArms.clear();
                          _attempt = 0;
                          _reference.clear();
                          _referenceReviewer.clear();
                          _speechDuration.clear();
                          _sttAttempt = null;
                          _credentialRowId = null;
                          _code.clear();
                          _consent = false;
                          _status = 'Isi kode rekaman berikutnya. Arsip sebelumnya tetap tersimpan.';
                        });
                      },
                child: const Text('Rekaman berikutnya'),
              ),
            ],
          ],
          if (_busy) const LinearProgressIndicator(),
          const SizedBox(height: 12),
          Text(_status),
        ],
      ),
    ),
  );
}
