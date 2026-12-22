// node web/tests/dokumen-format.test.mjs  (--tulis untuk memperbarui berkas acuan)
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { buildBlocks, comparisonLines, toPlainText, dedupeTranscript, pengkajianSections } from '../public/dokumen-format.js';

const dir = new URL('../../app/test/fixtures/', import.meta.url);
const input = JSON.parse(readFileSync(new URL('dokumen_masukan.json', dir), 'utf8'));
const text = toPlainText(buildBlocks({ ...input, processLines: comparisonLines(input.comparison) }));
const acuan = new URL('dokumen_acuan.txt', dir);
if (process.argv.includes('--tulis')) writeFileSync(acuan, text);
assert.equal(text, readFileSync(acuan, 'utf8').replace(/\r\n/g, '\n'));

// Bagian milik perawat tetap kosong; hanya baris dari percakapan yang berisi.
for (const s of pengkajianSections(input.structured, 'Pasien Uji')) {
  for (const r of s.rows) if (!r.fromConversation && !r.label.includes('Nama')) assert.equal(r.value, '', r.label);
}

const row = (offset, textSegment, speaker = 'pasien', created = '1') =>
  ({ timestamp_offset_ms: offset, text_segment: textSegment, speaker, created_at: created });
const alur = [{ offset: '0', text: 'Halo' }, { offset: '5', text: 'Iya.' }, { offset: '5', text: 'Iya.' }];
// Ditulis dua kali: tersisa sesuai alur, ucapan yang memang diulang tetap dua.
const doubled = [row(0, 'Halo', 'perawat'), row(0, 'Halo', 'pasien', '2'), row(5, 'Iya.'), row(5, 'Iya.'),
  row(5, 'Iya.', 'pasien', '2'), row(5, 'Iya.', 'pasien', '2')];
const clean = dedupeTranscript(doubled, alur);
assert.equal(clean.removed, 3);
assert.deepEqual(clean.rows.map((r) => r.text_segment), ['Halo', 'Iya.', 'Iya.']);
assert.equal(clean.rows[0].speaker, 'pasien', 'peran dari simpanan terbaru');
// Tanpa pembanding tidak ada yang dibuang.
assert.equal(dedupeTranscript(doubled, undefined).removed, 0);
console.log('PASS dokumen-format');

const backup = [{speaker:'pasien',offset:0,text:'Keluhannya apa?'},{speaker:'pasien',offset:8,text:'Batuk.'}];
const recovered = dedupeTranscript([row(0,'Keluhannya apa?','perawat')],backup);
assert.equal(recovered.recovered,1);
assert.equal(recovered.rows[0].speaker,'perawat');
assert.equal(recovered.rows[1].text_segment,'Batuk.');
assert.equal(dedupeTranscript([row(0,'Koreksi')],backup).rows.length,1);
