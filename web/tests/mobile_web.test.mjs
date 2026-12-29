import test from 'node:test';
import assert from 'node:assert/strict';
import relay from '../relay/shared.js';

test('Relay mobile mengarah ke login pada domain yang diaktifkan', async t => {
  let setting;
  t.mock.method(globalThis, 'fetch', async url => {
    assert.match(url,/app_settings\?key=eq.mobile_web&is_public=eq.true&select=value&limit=1$/);
    return Response.json([{value:setting}]);
  });
  for (const [enabled,url,status] of [
    [true,'https://awal.example',302], [true,'https://baru.example',302],
    [false,'https://lama.example',503], [true,'javascript:alert(1)',503],
    [true,'https://user@invalid.example',503], [true,'https://invalid.example/path',503],
  ]) {
    setting = { enabled,url };
    const result = {};
    await relay.mobileWeb({
      setHeader(k,v) { result[k]=v; },
      writeHead(code,headers) { result.status=code; Object.assign(result,headers); },
      end() {},
    });
    assert.equal(result.status,status);
    assert.equal(result.Location,status===302 ? url+'/app/#/login' : undefined);
    assert.equal(result['Cache-Control'],'no-store');
  }
});
