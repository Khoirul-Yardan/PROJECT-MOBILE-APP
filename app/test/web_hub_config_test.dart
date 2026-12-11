import 'package:flutter_test/flutter_test.dart';
import 'package:ai_hub/services/web_hub_config.dart';

void main() {
  test('remote URL accepts only HTTPS origins', () {
    expect(
      WebHubConfig.validRemoteUrl(' https://new.trycloudflare.com/ '),
      'https://new.trycloudflare.com',
    );
    for (final value in [
      'http://a.example',
      'https://u:p@a.example',
      'https://a.example/path',
      'https://a.example/?token=x',
      'https://a.example/#/login',
      'javascript:alert(1)',
      'https://a.example:444',
      'https://a.example\\evil',
      '',
      null,
    ]) {
      expect(WebHubConfig.validRemoteUrl(value), isNull, reason: '$value');
    }
  });
  test('fresh remote origin replaces cache and is persisted', () async {
    String? saved;
    await WebHubConfig.resolve(
      readCache: () async => 'https://old.example',
      fetchSetting: () async => {
        'enabled': true,
        'url': 'https://new.example/',
      },
      writeCache: (value) async {
        saved = value;
      },
    );
    expect(WebHubConfig.initialUrl, 'https://new.example/#/login');
    expect(saved, 'https://new.example');
  });
  test(
    'network failure and malformed configuration retain valid cache',
    () async {
      for (final invalid in [
        null,
        {'enabled': true, 'url': 'http://unsafe.example'},
        {'enabled': 'yes'},
      ]) {
        await WebHubConfig.resolve(
          readCache: () async => 'https://cached.example',
          fetchSetting: () async => invalid,
        );
        expect(WebHubConfig.baseUrl, 'https://cached.example');
      }
      await WebHubConfig.resolve(
        readCache: () async => 'https://cached.example',
        fetchSetting: () async => throw Exception('offline'),
      );
      expect(WebHubConfig.baseUrl, 'https://cached.example');
    },
  );
  test('disable clears stale remote cache; storage failure does not discard fresh URL', () async {
    var cleared = false;
    await WebHubConfig.resolve(
      readCache: () async => 'https://cached.example',
      fetchSetting: () async => {'enabled': false},
      writeCache: (value) async {
        cleared = value == null;
      },
    );
    expect(cleared, isTrue);
    expect(WebHubConfig.baseUrl, isNot('https://cached.example'));
    await WebHubConfig.resolve(
      readCache: () async => throw Exception('locked'),
      fetchSetting: () async => {
        'enabled': true,
        'url': 'https://fresh.example',
      },
      writeCache: (_) async => throw Exception('locked'),
    );
    expect(WebHubConfig.baseUrl, 'https://fresh.example');
  });
}
