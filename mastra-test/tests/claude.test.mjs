import test from 'node:test';
import assert from 'node:assert/strict';
import { parseReply, flattenPrompt, toolInstructions, claudeModel } from '../src/mastra/claude-model.ts';
import { menus, markerFor, matchMenuCommand, navigationMarker, pengkajianAturan } from '../src/mastra/tools/sistem.ts';

test('parseReply: tool valid, final, teks biasa, tool tak dikenal', () => {
  assert.deepEqual(parseReply('{"tool":"buka_menu","input":{"menu":"riwayat"}}', ['buka_menu']), { kind: 'tool', name: 'buka_menu', input: { menu: 'riwayat' } });
  assert.deepEqual(parseReply('```json\n{"final":"Halo"}\n```', ['x']), { kind: 'final', text: 'Halo' });
  assert.deepEqual(parseReply('Halo saja', []), { kind: 'final', text: 'Halo saja' });
  assert.deepEqual(parseReply('{"response":"Halo"}', []), { kind: 'final', text: 'Halo' });
  assert.deepEqual(parseReply('{"final":"A"}\n```\ncatatan', []), { kind: 'final', text: 'A' });
  assert.deepEqual(parseReply('{"tool_call":{"name":"buka_menu","arguments":{"menu":"chat"}}}', ['buka_menu']), { kind: 'tool', name: 'buka_menu', input: { menu: 'chat' } });
  assert.equal(parseReply('{"tool_call":{"name":"rm_rf","arguments":{}}}', ['buka_menu']).kind, 'final');
  assert.deepEqual(parseReply('buka_menu {"menu":"chat"}', ['buka_menu']), { kind: 'tool', name: 'buka_menu', input: { menu: 'chat' } });
  assert.deepEqual(parseReply('susun_dokumen', ['susun_dokumen']), { kind: 'tool', name: 'susun_dokumen', input: {} });
  assert.equal(parseReply('rm_rf {"a":1}', ['buka_menu']).kind, 'final');
  assert.equal(parseReply('{"tool":"rm_rf","input":{}}', ['buka_menu']).kind, 'final');
});

test('flattenPrompt memuat hasil alat dan toolInstructions memuat format', () => {
  const f = flattenPrompt([
    { role: 'system', content: 'SISTEM' },
    { role: 'user', content: [{ type: 'text', text: 'buka riwayat' }] },
    { role: 'assistant', content: [{ type: 'tool-call', toolCallId: '1', toolName: 'buka_menu', input: '{"menu":"riwayat"}' }] },
    { role: 'tool', content: [{ type: 'tool-result', toolCallId: '1', toolName: 'buka_menu', output: { type: 'json', value: { rute: '/history' } } }] },
  ]);
  assert.equal(f.system, 'SISTEM');
  assert.match(f.conversation, /Pengguna: buka riwayat/);
  assert.match(f.conversation, /Hasil alat buka_menu: \{"rute":"\/history"\}/);
  assert.match(toolInstructions([{ name: 'buka_menu', description: 'd' }]), /"action":"tool"/);
  assert.equal(toolInstructions([]), '');
});

test('claudeModel mengubah balasan menjadi tool-call atau teks', async () => {
  const tools = [{ type: 'function', name: 'buka_menu', description: 'd', inputSchema: {} }];
  const prompt = [{ role: 'user', content: [{ type: 'text', text: 'x' }] }];
  const m1 = claudeModel(async () => '{"tool":"buka_menu","input":{"menu":"chat"}}');
  const r1 = await m1.doGenerate({ prompt, tools });
  assert.equal(r1.finishReason.unified, 'tool-calls');
  assert.equal(r1.content[0].toolName, 'buka_menu');
  const m2 = claudeModel(async () => '{"final":"Selesai"}');
  const r2 = await m2.doGenerate({ prompt, tools });
  assert.deepEqual(r2.content, [{ type: 'text', text: 'Selesai' }]);
  const parts = [];
  for (const reader = (await m2.doStream({ prompt, tools })).stream.getReader();;) { const { done, value } = await reader.read(); if (done) break; parts.push(value.type); }
  assert.deepEqual(parts, ['stream-start', 'text-start', 'text-delta', 'text-end', 'finish']);
});

test('navigationMarker hanya untuk rute daftar putih', () => {
  const ok = { toolResults: [{ payload: { toolName: 'buka_menu', result: { rute: '/history' } } }] };
  assert.equal(navigationMarker(ok), markerFor('/history'));
  assert.equal(navigationMarker({ steps: [{ toolResults: [{ toolName: 'buka_menu', result: { rute: '/history' } }] }] }), '[[aihub-buka:/history]]');
  assert.equal(navigationMarker({ toolResults: [{ payload: { toolName: 'buka_menu', result: { rute: 'https://evil.example' } } }] }), '');
  assert.equal(navigationMarker({ toolResults: [{ payload: { toolName: 'calculate', result: { rute: '/history' } } }] }), '');
  assert.ok(!Object.values(menus).some((m) => m.rute === '/login' || m.rute === '/p'));
});

test('aturan dokumen melarang diagnosis dan mewajibkan transkrip asli', () => {
  const text = pengkajianAturan.join(' ');
  assert.match(text, /DILARANG menetapkan diagnosis/);
  assert.match(text, /transkrip asli/);
});

test('matchMenuCommand hanya untuk perintah buka-menu yang jelas', () => {
  assert.equal(matchMenuCommand('buka vpn')?.rute, '/vpn');
  assert.equal(matchMenuCommand('Tolong buka menu riwayat.')?.rute, '/history');
  assert.equal(matchMenuCommand('buka papan komunikasi dong')?.rute, '/papan-komunikasi');
  assert.equal(matchMenuCommand('ke pengaturan')?.rute, '/settings');
  assert.equal(matchMenuCommand('buka menu keuangan'), null);
  assert.equal(matchMenuCommand('apa itu vpn'), null);
  assert.equal(matchMenuCommand('buka vpn lalu jelaskan cara kerjanya'), null);
  assert.equal(matchMenuCommand('tolong ringkas riwayat pasien'), null);
});

test('parseReply menangkap panggilan alat yang tertulis di dalam teks', () => {
  assert.deepEqual(parseReply('Memanggil alat buka_menu dengan input {"menu":"vpn"}', ['buka_menu']), { kind: 'tool', name: 'buka_menu', input: { menu: 'vpn' } });
  assert.equal(parseReply('Menu buka_menu dipakai untuk membuka halaman.', ['buka_menu']).kind, 'final');
});
