// node web/tests/rag-core.test.mjs  (--tulis untuk memperbarui acuan Dart)
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { tokenize, search, buildSystemText, BUILTIN_PROFILES, RAG_GUARD } from '../public/rag-core.js';
import { SEED_DOCS } from '../public/rag-seed.js';

const docs = SEED_DOCS.filter((d) => d.scope === 'all' || d.scope === 'perawat');
assert.ok(SEED_DOCS.every((d) => d.source && d.keywords && d.text.length <= 1400), 'tiap dokumen bersumber dan satu potongan');
assert.deepEqual(tokenize('Nafasnya sakit'), ['napas', 'nyeri']);
const set = JSON.parse(readFileSync(new URL('rag-eval.json', import.meta.url), 'utf8'));
// Acuan bersama: Dart harus mengambil dokumen yang sama dengan urutan sama.
const result = [...set.latih, ...set.uji].map(([q]) => [q, search(q, docs, { k: 3 }).map((h) => h.docId)]);
const acuan = new URL('../../app/test/fixtures/rag_acuan.json', import.meta.url);
if (process.argv.includes('--tulis')) writeFileSync(acuan, `${JSON.stringify(result, null, 1)}\n`);
assert.deepEqual(result, JSON.parse(readFileSync(acuan, 'utf8')));
const built = buildSystemText(BUILTIN_PROFILES[0], search('cuci tangan', docs));
assert.match(built.text, /\[S1\] \(Kebersihan tangan.*sumber: WHO/);
assert.ok(built.text.endsWith(RAG_GUARD));
console.log('PASS rag-core');
