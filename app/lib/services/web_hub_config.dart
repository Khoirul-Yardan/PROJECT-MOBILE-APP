import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import 'supabase_service.dart';

/// URL mobile dari Supabase, cache lokal, lalu alamat bawaan APK.
/// WEB_HUB_URL tetap dapat dipakai untuk build pengembangan eksplisit.
class WebHubConfig {
  WebHubConfig._();

  static const _override = String.fromEnvironment('WEB_HUB_URL');
  static const _defaultServer =
      'https://violin-intervention-docs-crm.trycloudflare.com';
  static const _cacheKey = 'nawala.mobile_web_url';
  static const _storage = FlutterSecureStorage();
  static String _resolved = _defaultServer;

  static String get baseUrl => (_override.isNotEmpty ? _override : _resolved)
      .replaceFirst(RegExp(r'/+$'), '');

  /// Initial WebView route pointing directly to `/#/login`.
  static String get initialUrl => '$baseUrl/#/login';

  static String? validRemoteUrl(Object? value) {
    if (value is! String || value.length > 2048) return null;
    final raw = value.trim();
    final uri = Uri.tryParse(raw);
    if (uri == null ||
        uri.scheme != 'https' ||
        !uri.host.contains('.') ||
        uri.userInfo.isNotEmpty ||
        uri.hasPort ||
        uri.hasQuery ||
        uri.hasFragment ||
        (uri.path.isNotEmpty && uri.path != '/') ||
        RegExp(r'[\\\s]').hasMatch(raw)) {
      return null;
    }
    return uri.origin;
  }

  /// Supabase tetap terjangkau saat tunnel web berganti. Cache hanya alamat.
  static Future<void> resolve({
    Future<Object?> Function()? fetchSetting,
    Future<String?> Function()? readCache,
    Future<void> Function(String?)? writeCache,
  }) async {
    if (_override.isNotEmpty) return;
    _resolved = _defaultServer;
    try {
      final cached = await (readCache?.call() ?? _storage.read(key: _cacheKey))
          .timeout(const Duration(seconds: 1));
      _resolved = validRemoteUrl(cached) ?? _defaultServer;
    } catch (_) {
      /* cache opsional */
    }
    try {
      final Object? value = await (fetchSetting?.call() ?? _fetchSetting())
          .timeout(const Duration(seconds: 4));
      if (value is! Map) return;
      String? next;
      if (value['enabled'] == false) {
        _resolved = _defaultServer;
      } else if (value['enabled'] == true) {
        next = validRemoteUrl(value['url']);
        if (next == null) return;
        _resolved = next;
      } else {
        return;
      }
      try {
        await (writeCache != null
                ? writeCache(next)
                : next == null
                ? _storage.delete(key: _cacheKey)
                : _storage.write(key: _cacheKey, value: next))
            .timeout(const Duration(seconds: 1));
      } catch (_) {
        /* alamat valid tetap dipakai saat penyimpanan gagal */
      }
    } catch (_) {
      /* offline/tabel belum ada: gunakan cache atau bawaan */
    }
  }

  static Future<Object?> _fetchSetting() async {
    final row = await SupabaseService.client
        .from('app_settings')
        .select('value')
        .eq('key', 'mobile_web')
        .maybeSingle();
    return row?['value'];
  }
}
