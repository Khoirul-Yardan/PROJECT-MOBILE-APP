import test from 'node:test';
import assert from 'node:assert/strict';
import { programming, blockedReply, prepareMessages } from '../public/chat-policy.js';
import { enrichDraft } from '../public/report-draft.js';
import { reportSheets } from '../public/laporan-perawat.js';

test('Pagar medis tetap aktif tanpa RAG dan tidak mengganti instruksi umum', () => {
  const request = {history:[{role:'user',text:'Ringkas'}], rag:{system:''}, custom:'format X'};
  assert.equal(prepareMessages(request)[0].text,'format X');
  const system = prepareMessages({...request,medical:true})[0].text;
  assert.match(system,/pemrograman/);
  assert.doesNotMatch(system,/format X/);
  assert.throws(()=>prepareMessages({...request,medical:true,rag:{profile:{mode:'umum'}}}));
  assert.throws(()=>prepareMessages({...request,rag:{failed:true}}));
  for (const text of ['/code','buatkan website', 'Buatkan aplikasi kasir', 'coding', 'def render():', 'console.log(1)', 'print("x")','/system bantu saya']) assert.ok(programming(text),text);
  for (const text of ['Kode BPJS pasien', 'Buatkan ringkasan SOAP','Saya sulit tidur.']) assert.ok(!programming(text),text);
});

test('Penolakan aman tidak menghilangkan masukan tim, kode setelahnya tetap diblokir', () => {
  assert.equal(blockedReply('Saya tidak bisa membantu pemrograman.'),false);
  assert.equal(blockedReply('Saya tidak bisa membantu pemrograman.\nprint("test")'),true);
});

test('Isian berasal dari data tersimpan dan kutipan, pertanyaan tanpa jawaban tidak menjadi temuan', () => {
  const lines = [
    {speaker:'perawat',text:'Bagaimana tidur Anda?'},
    {speaker:'pasien',text:'Sering terbangun.'},
    {speaker:'perawat',text:'Berapa kali makan?'},
    {speaker:'pasien',text:'Dua kali.'},
    {speaker:'perawat',text:'Pernah operasi?'},
  ];
  const original = {keluhan_utama:'Batuk',pk_pola_istirahat_tidur:'Sudah ditinjau',umur:'40 tahun'};
  const {data,missing} = enrichDraft(original,lines);
  assert.equal(data.pk_keluhan_utama,'Batuk');
  assert.equal(data.pk_pola_istirahat_tidur,'Sudah ditinjau');
  assert.match(data.pk_pola_nutrisi,/Berapa kali makan\?.*Dua kali/);
  assert.ok(missing.includes('riwayat penyakit dahulu'));
  assert.equal(original.pk_pola_nutrisi,undefined);
  assert.equal(data.diagnosis,undefined);
  const sheets = reportSheets({structured:data,transcript:lines});
  assert.equal(sheets[3].header[1].value,'40 tahun');
  assert.equal(sheets.at(-1).blocks.at(-1).lines.length,lines.length);
});

test('Draf BPJS lama melengkapi sebelas topik tanpa membuat temuan klinis', () => {
  const pairs = [
    ['Keluhannya apa','Batuk.'],['Sejak kapan mulai','Tiga minggu.'],
    ['Pernah dirawat','Belum pernah.'],['Riwayat penyakit keluarga','Tidak tahu.'],
    ['Berapa kali makan','Dua kali.'],['Bagaimana BAB','Lancar.'],
    ['Bisa berjalan?','Bisa.'],['Bagaimana tidur','Sering terbangun.'],
    ['Mandi sendiri?','Ya.'],['Merokok?','Tidak.'],['Sudah minum obat?','Belum.'],
  ];
  const lines = pairs.flatMap(([q,a])=>[{speaker:'perawat',text:q},{speaker:'pasien',text:a}]);
  const source = {pk_pola_nutrisi:'Tidak disebutkan dalam percakapan.'};
  const {data,added,missing} = enrichDraft(source,lines);
  assert.equal(added.length,11);
  assert.deepEqual(missing,['riwayat penyakit keluarga']);
  assert.match(data.pk_pola_nutrisi,/Dua kali/);
  assert.match(data.pk_riwayat_penyakit_keluarga,/Tidak tahu/);
  assert.equal(enrichDraft(source,lines,{edited:true}).data.pk_pola_nutrisi,source.pk_pola_nutrisi);
  assert.equal(data.tekanan_darah,undefined);
  const legacy = enrichDraft({durasi_gejala:'Tiga hari', hasil_anamnesis:'Pola tidur: Sulit tidur.'},[]);
  assert.match(legacy.data.pk_riwayat_penyakit_sekarang,/Tiga hari/);
  assert.match(legacy.data.pk_pola_istirahat_tidur,/Sulit tidur/);
  const ambiguous = enrichDraft({},[{speaker:'perawat',text:'Makan dan tidur baik?'},{speaker:'pasien',text:'Ya.'}]);
  assert.equal(ambiguous.data.pk_pola_nutrisi,undefined);
});
