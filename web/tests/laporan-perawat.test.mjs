// node web/tests/laporan-perawat.test.mjs
import assert from 'node:assert/strict';
import { reportSheets, reportHtml, SAMPLE_REPORT } from '../public/laporan-perawat.js';

const sheets = reportSheets(SAMPLE_REPORT);
assert.deepEqual(sheets.map((s) => s.title), ['FORMAT ASUHAN KEPERAWATAN', '', '', 'ANALISA DATA', 'DIAGNOSA KEPERAWATAN',
  'PERENCANAAN KEPERAWATAN', 'TINDAKAN KEPERAWATAN', 'EVALUASI KEPERAWATAN', 'LAMPIRAN (di luar formulir)']);
// Contoh manual tidak boleh merembes ke sesi yang memakai data wawancara saja.
const ordinary = reportSheets({...SAMPLE_REPORT, review:{}});
for (const s of ordinary.slice(4,8)) assert.ok(s.blocks.every(b=>b.rows.flat().every(c=>c==='')),s.title);
assert.deepEqual(ordinary[3].blocks[0].rows[0].slice(2), ['', ''], 'etiologi dan masalah kosong');
assert.ok(!reportHtml(ordinary).includes('118/76'));
assert.ok(reportHtml(sheets).includes('118/76'));
for (const s of sheets.slice(4,8)) assert.ok(s.blocks[0].rows[0].every(Boolean),s.title);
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

import { guidedDraft } from '../public/report-draft.js';
const audit = ['Apa keluhan utama?', 'Sejak kapan?', 'Di bagian tubuh mana?', 'Riwayat penyakit sebelumnya?', 'Alergi?', 'Obat rutin?', 'Keluhan lain?']
  .map((pertanyaan,i)=>({pertanyaan,via:'suara',final:['Batuk','Tiga hari','Tenggorokan 4/10','Tidak pernah','Tidak tahu','Tidak ada','Sulit tidur'][i],stt_mentah:'Salah dengar'}));
const guided = guidedDraft({durasi_gejala:'Satu hari'},[],audit);
assert.equal(guided.data.durasi_gejala,'Tiga hari');
assert.match(guided.data.pk_riwayat_penyakit_sekarang,/4\/10/);
assert.match(guided.data.pk_riwayat_penyakit_dahulu,/Tidak tahu/);
assert.match(guided.data.pk_terapi_obat_digunakan,/Tidak ada/);
assert.match(guided.data.pk_pola_istirahat_tidur,/Sulit tidur/);
assert.deepEqual(guided.guided.missing,['Alergi']);
assert.ok(!JSON.stringify(guided).includes('Salah dengar'));
const skipped = guidedDraft({obat_rutin:'Tidak ada'},[],[{pertanyaan:'Obat rutin?',via:'dilewati',final:''}]);
assert.equal(skipped.data.pk_terapi_obat_digunakan,undefined);
assert.equal(skipped.guided.missing.length,7);

import { prepareSummary } from '../public/report-draft.js';
const source = {ringkasan:'Selamat pagi. Apa keluhannya? Nyeri. Sejak kapan? Sejak sore.',keluhan_utama:'Nyeri',durasi_gejala:'Sejak sore'};
assert.equal(prepareSummary(source,[]),true);
assert.ok(!source.ringkasan.includes('?') && source.ringkasan.includes('Nyeri'));
const other = {ringkasan:'Pasien tidak merasa mual.'};
assert.equal(prepareSummary(other,[]),false);
assert.equal(other.ringkasan,'Pasien tidak merasa mual.');

import {extendedQuestions} from '../public/report-draft.js';
const complete = guidedDraft({},[],[...audit,...extendedQuestions.map(([field])=>({field,via:'ketik',final:'Jawaban '+field}))]);
assert.equal(complete.guided.total,14);
for (const [field] of extendedQuestions) assert.equal(complete.data[field],'Jawaban '+field);
assert.match(complete.data.pk_data_subjektif,/Jawaban pk_pola_nutrisi/);
assert.match(complete.data.riwayat_kesehatan,/Tidak tahu/);

import {sessionDocuments} from '../public/report-draft.js';
const versions=[
  {session_id:'a',dokumentasi_terstruktur:{ringkasan:'Baru',pk_pola_nutrisi:''},perbandingan:{disunting_perawat:true}},
  {session_id:'b',dokumentasi_terstruktur:{pk_pola_aktivitas:'Sesi lain'}},
  {session_id:'a',dokumentasi_terstruktur:{ringkasan:'Awal',pk_pola_nutrisi:'Lama',pk_pola_eliminasi:'Catatan sesi',pk_tinjauan_web:{ruangan:'A',corrections:{ringkasan:'Lama'}}}},
];
const recovered = sessionDocuments(versions).get('a').dokumentasi_terstruktur;
assert.equal(recovered.pk_pola_aktivitas,undefined);
assert.equal(recovered.pk_pola_nutrisi,'');
assert.equal(recovered.pk_pola_eliminasi,'Catatan sesi');
assert.equal(recovered.pk_tinjauan_web.ruangan,'A');
assert.equal(recovered.pk_tinjauan_web.corrections.ringkasan,undefined);
assert.equal(versions[0].dokumentasi_terstruktur.pk_pola_eliminasi,undefined);
