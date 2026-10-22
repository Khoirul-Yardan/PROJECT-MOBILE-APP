import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:path_provider/path_provider.dart';
import 'package:record/record.dart';
import 'package:share_plus/share_plus.dart';

import '../services/assemblyai_service.dart';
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
    if (mounted) {
      setState(() {
        _root = root;
        _owner = uid;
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
      'recorder_request': {
        'encoder': 'aacLc',
        'sampleRate': 44100,
        'numChannels': 1,
      },
      'metadata_note': 'Konfigurasi perekam diminta; verifikasi format aktual dari berkas. SNR/F0 tidak diukur otomatis.',
    });
  }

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
    _audioSource = _archive!.audioPath;
    await _archive!.append('record_start', {'status': 'started'});
    await _recorder.start(
      const RecordConfig(
        encoder: AudioEncoder.aacLc,
        sampleRate: 44100,
        numChannels: 1,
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
    await _create();
    final source = File(picked!['path'] as String);
    final ext = source.path.split('.').last;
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
    if (mounted) {
      setState(
        () => _status = 'Audio tersimpan. Jalankan STT; rekaman tetap tersedia bila layanan gagal.',
      );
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

  Future<void> _transcribe() => _run(() async {
    final archive = _archive!;
    final attempt = 'A${++_attempt}';
    final watch = Stopwatch()..start();
    await archive.append('stt_start', {
      'attempt_id': attempt,
      'status': 'started',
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
          File(_audioSource!),
          apiKey: key,
          singleSpeaker: true,
        );
      } else {
        try {
          stt = await AssemblyAiService.transcribeWithDiarization(
            File(_audioSource!),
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
            File(_audioSource!),
            apiKey: key,
          );
        }
      }
      _stt = stt;
      _sttAttempt = attempt;
      _input = _mode == 'single'
          ? stt.plainText
          : stt.segments.map((s) => '${s.speaker}: ${s.text}').join('\n');
      await archive.append('t0_stt', {
        'attempt_id': attempt,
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
      final credential = await BpjsAiService.firstAvailableCredential();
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
    final c = await BpjsAiService.firstAvailableCredential();
    if (c == null) {
      setState(() => _status = 'Provider LLM belum tersedia.');
      return;
    }
    final pieces = AssemblyAiService.splitIntoSentences(_stt!.segments);
    final watch = Stopwatch()..start();
    await _archive!.append('relabel_start', {
      'status': 'started',
      'provider': c.id,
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
    _audioSource = audioFiles.isEmpty ? null : audioFiles.first.path;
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
                onPressed: _busy ? null : _transcribe,
                child: const Text('Proses STT / ulangi bila gagal'),
              ),
            if (_stt != null) ...[
              if (_mode == 'single' || _taskActive || _finishedArms.isNotEmpty)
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
                  (_mode == 'single' || _finishedArms.isNotEmpty))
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
