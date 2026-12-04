import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { correctionPrompt } from '../src/mastra/agents/koreksi.ts';
import { flattenPrompt } from '../src/mastra/claude-model.ts';

test('prompt koreksi sama persis dengan koreksi_llm_v1 di Dart', () => {
  const dart = readFileSync(new URL('../../app/lib/services/bpjs_service.dart', import.meta.url), 'utf8');
  const block = dart.slice(dart.indexOf('static const correctionPrompt ='), dart.indexOf('static const correctionPromptVersion'));
  const parts = [...block.matchAll(/'((?:[^'\\]|\\.)*)'/g)].map((m) => m[1]);
  assert.equal(parts.join(''), correctionPrompt);
});

test('tanpa alat, giliran tidak diberi perintah balas JSON', () => {
  const prompt = [{ role: 'system', content: 'S' }, { role: 'user', content: [{ type: 'text', text: 'teks stt' }] }];
  assert.equal(flattenPrompt(prompt, false).conversation, 'Pengguna: teks stt');
  assert.match(flattenPrompt(prompt, true).conversation, /objek JSON/);
});
