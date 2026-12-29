import test from 'node:test';
import assert from 'node:assert/strict';
import { cleanMobileConfig } from '../../admin/lib/mobile-config.js';
import { clean, testRequest } from '../../admin/lib/shared-keys.js';

test('mobile URL is a credential-free HTTPS origin', () => {
  assert.deepEqual(cleanMobileConfig({ enabled: true, url: ' https://new.trycloudflare.com/ ' }), { enabled: true, url: 'https://new.trycloudflare.com' });
  assert.deepEqual(cleanMobileConfig({ enabled: false, url: '' }), { enabled: false, url: '' });
  for (const path of ['', '/', '/app', '/app/']) {
    assert.deepEqual(cleanMobileConfig({ enabled:true, url:'https://nawala.hcm-lab.id'+path }),
      { enabled:true, url:'https://nawala.hcm-lab.id' });
  }
  for (const url of ['https://a.example:443/app', 'https://a.example/admin', 'https://a.example/app/app', 'https://a.example/app?key=x', '', 'http://a.example', 'https://u:p@a.example', 'https://a.example/path', 'https://a.example/?key=x', 'https://a.example/#/login', 'https://a.example:444', 'javascript:alert(1)', 'https://a.example\\evil']) {
    assert.throws(() => cleanMobileConfig({ enabled: true, url }), url);
  }
  assert.throws(() => cleanMobileConfig({ enabled: 'yes', url: 'https://a.example' }));
});
test('Mastra requires explicit agent endpoint, uses capability discovery and no model override', () => {
  const body = { label: 'Mastra', format: 'mastra-agent', endpoint: 'https://agent.example/ai-hub/agents/ai-hub/', model: 'client-model', daily_limit: 20 };
  const { row, error } = clean(body, {});
  assert.equal(error, undefined);
  assert.equal(row.model, '');
  assert.equal(testRequest(row, 'fixture-token').url, 'https://agent.example/ai-hub/agents/ai-hub/capabilities');
  for (const endpoint of ['', 'https://agent.example', 'https://user:pw@agent.example/ai-hub/agents/ai-hub', 'https://agent.example/ai-hub/agents/ai-hub?key=x']) {
    assert.ok(clean({ ...body, endpoint }, {}).error);
  }
});
