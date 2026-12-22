// node web/tests/laporan-perawat.test.mjs
import assert from 'node:assert/strict';
import { reportSheets, reportHtml, SAMPLE_REPORT } from '../public/laporan-perawat.js';

const sheets = reportSheets(SAMPLE_REPORT);
assert.deepEqual(sheets.map((s) => s.title), ['FORMAT ASUHAN KEPERAWATAN', '', '', 'ANALISA DATA', 'DIAGNOSA KEPERAWATAN',
  'PERENCANAAN KEPERAWATAN', 'TINDAKAN KEPERAWATAN', 'EVALUASI KEPERAWATAN', 'LAMPIRAN (di luar formulir)']);
// Lembar milik perawat tidak boleh terisi apa pun.
for (const s of sheets.slice(4, 8)) assert.ok(s.blocks.every((b) => b.rows.flat().every((c) => c === '')), s.title);
assert.deepEqual(sheets[3].blocks[0].rows[0].slice(2), ['', ''], 'etiologi dan masalah kosong');
// Tanpa format pengkajian: tidak ada isian percakapan.
const kosong = reportSheets({ structured: { ringkasan: 'R' }, pasienNama: 'X' });
assert.equal(kosong.length, 9);
assert.equal(kosong.at(-1).blocks[1].items[0].value,'R');
assert.ok(!reportHtml(kosong).includes('class="lap-value lap-talk"'));
assert.ok(!reportHtml(reportSheets({ structured: { pk_keluhan_utama: '<img>' } })).includes('<img>'));
console.log('PASS laporan-perawat');

const partial = reportHtml(reportSheets({ structured: {
  pk_pola_istirahat_tidur: 'Pasien sulit tidur',
  pk_pola_nutrisi: 'Tidak disebutkan dalam percakapan.',
}, transcript: [{ speaker: 'pasien', text: 'Saya sulit tidur.' }] }));
assert.ok(partial.includes('Belum tersusun; periksa transkrip asli.'));
assert.ok(partial.includes('Tidak disebutkan dalam percakapan.'));
assert.ok(partial.includes('Pasien sulit tidur'));
assert.ok(partial.includes('Pasien: Saya sulit tidur.'));

const patterns = sheets[1].blocks[1].rows;
assert.ok(patterns.every(row=>row[2] && row[3] && row[4]));
assert.ok(!reportHtml(sheets).includes('Tidak disebutkan dalam percakapan.'));
assert.ok(reportHtml(sheets).includes('SIM-001'));
assert.ok(reportHtml(sheets).includes('Ny. Contoh'));
