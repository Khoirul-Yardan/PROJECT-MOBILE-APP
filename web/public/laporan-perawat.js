// Pratinjau "laporan perawat": lembar formulir mengikuti
// DaftarPustaka/contoh file perawat-pasien.pdf (Format Asuhan Keperawatan).
// Kembaran PDF: app/lib/services/bpjs_laporan_pdf.dart; ubah bersama.
// Isian wawancara dan data administrasi yang sudah tersedia ditampilkan terpisah.
// Modul murni (tanpa DOM) supaya bisa diuji dengan Node.
import { guidedFields } from './report-draft.js';
import { speakerLabel } from './dokumen-format.js';

const NOT_EXTRACTED = 'Belum tersusun; periksa transkrip asli.';

export const hasReportData = (structured) => Object.keys(structured ?? {}).some((k) => k.startsWith('pk_'));

/** Contoh fiktif agar perawat tahu bentuk hasil sebelum merekam apa pun. */
export const SAMPLE_REPORT = {
  pasienNama: 'Tn. Contoh (fiktif)',
  structured: {
    ringkasan:'Pasien melaporkan batuk berdahak tiga minggu. Dahak putih kekuningan lebih banyak pada pagi hari dan sulit dikeluarkan. Pasien tidak merasa sesak dan kadang merasa demam pada malam hari.',
    durasi_gejala:'Tiga minggu.',
    riwayat_kesehatan:'Belum pernah dirawat atau menjalani operasi menurut pasien. Alergi obat belum diketahui.',
    hasil_anamnesis:'Tidur terputus karena batuk. Pasien merasa celana lebih longgar, tetapi belum menimbang berat badan.',
    no_rm:'SIM-001', no_registrasi:'LATIHAN-01', ruangan:'Ruang Simulasi',
    mrs:'20/12/2026', tanggal_pengkajian:'21/12/2026',
    jenis_kelamin:'Laki-laki', tanggal_lahir:'12/03/1986', umur:'40 tahun',
    agama:'Islam', suku_bangsa:'Jawa / Indonesia', alamat:'Desa Contoh, Kecamatan Simulasi',
    pj_nama:'Ny. Contoh', pj_jenis_kelamin:'Perempuan', pj_umur:'38 tahun',
    pj_agama:'Islam', pj_suku_bangsa:'Jawa / Indonesia', pj_alamat:'Desa Contoh, Kecamatan Simulasi', pj_hubungan:'Istri',
    pk_keluhan_utama: 'Batuk berdahak sejak tiga minggu.',
    pk_riwayat_penyakit_sekarang: 'Batuk sejak tiga minggu, dahak putih kekuningan, banyak pada pagi hari dan sulit dikeluarkan. Demam kadang-kadang pada malam hari, suhu belum pernah diukur. Sesak disangkal.',
    pk_riwayat_penyakit_dahulu: 'Pasien menyatakan belum pernah dirawat atau menjalani operasi. Tidak mengetahui apakah memiliki alergi obat.',
    pk_riwayat_penyakit_keluarga: 'Keluarga dengan batuk lama: setahu pasien tidak ada. Di tempat kerja banyak debu dan asap rokok.',
    pk_pola_nutrisi: 'Celana terasa lebih longgar, berat badan belum ditimbang. Sebelum MRS: makan tiga kali sehari. Saat MRS: baru menghabiskan setengah porsi sarapan.',
    pk_pola_eliminasi: 'Sebelum MRS: BAB sekali sehari, BAK tanpa keluhan. Saat MRS: sudah BAB sekali, BAK tidak nyeri.',
    pk_pola_aktivitas: 'Sebelum MRS: bekerja di pabrik dan berjalan kaki ke tempat kerja. Saat MRS: berjalan sendiri ke kamar mandi, lebih cepat lelah.',
    pk_pola_istirahat_tidur: 'Sebelum MRS: tidur sekitar tujuh jam. Saat MRS: tidur empat jam, terbangun karena batuk.',
    pk_pola_kebersihan_diri: 'Sebelum MRS: mandi sendiri dua kali sehari. Saat MRS: menyeka badan sendiri dan menyikat gigi pagi ini.',
    pk_kebiasaan_merokok_alkohol: 'Sebelum MRS: merokok sekitar 10 batang per hari, tidak minum alkohol. Saat MRS: belum merokok atau minum alkohol.',
    pk_terapi_obat_digunakan: 'Obat batuk berdahak dan parasetamol dari apotek, diminum tiga hari lalu dihentikan karena tidak ada perubahan.',
    pk_data_subjektif: '- Batuk berdahak tiga minggu\n- Dahak sulit dikeluarkan\n- Demam kadang-kadang pada malam hari\n- Mengatakan tidak sesak',
    pk_belum_tergali: 'Konfirmasi riwayat alergi obat. Pasien belum mengetahui status alerginya.',
  },
  // Isian simulasi terpisah dari data sesi dan hasil ekstraksi.
  review: {
    diagnosis_medis:'Belum ada catatan dokter pada contoh ini.',
    keadaan_umum:'Pasien duduk dan menjawab pertanyaan.', tekanan_darah:'118/76 mmHg',
    nadi:'82 kali/menit', napas:'18 kali/menit', suhu:'36,8 °C', kesadaran:'Terjaga dan merespons percakapan. Skor GCS belum dicatat.',
    rambut:'Rambut pendek, tampak bersih.', wajah:'Pasien menatap lawan bicara.',
    hidung:'Tidak tampak sekret saat pengamatan.', telinga:'Menanggapi pertanyaan lisan.',
    mulut:'Bibir tampak kering.', leher:'Menoleh saat dipanggil.',
    jantung:'Auskultasi belum dicatat.', paru:'Terlihat batuk saat wawancara. Auskultasi belum dicatat.',
    abdomen:'Belum diperiksa pada sesi latihan.', genitalia:'Tidak diperiksa pada sesi latihan.',
    ekstremitas:'Berjalan dari kursi ke tempat tidur tanpa bantuan.',
    terapi_ruangan:'Belum ada lembar terapi pada berkas latihan.',
    penunjang:[['1','Pengukuran berat badan','62','Tidak dicantumkan','kg']],
    observasi:'Pasien batuk dua kali selama wawancara. Suhu terukur 36,8 °C.',
    analisa:[['1','','Belum ditetapkan','Pasien melaporkan tidur terganggu saat batuk.']],
    diagnosis:[['1','21/12/2026','Belum ditetapkan oleh perawat pada simulasi ini.']],
    rencana:[['1','Belum ditetapkan','Data alergi memiliki sumber yang jelas.','Konfirmasi riwayat alergi dan catat sumbernya.','Pasien belum mengetahui riwayat alergi obat.']],
    tindakan:[['1','N/A','21/12/2026 09.15','Membacakan kembali ringkasan jawaban pasien.','Pasien menegaskan bahwa dahak lebih banyak pada pagi hari.','Perawat Simulasi']],
    evaluasi:[['1','N/A','21/12/2026 09.20','S: Pasien belum mengetahui riwayat alergi.\nO: Jawaban sudah dibacakan kembali.\nA: Data alergi masih perlu konfirmasi.\nP: Tandai untuk ditinjau perawat.','Perawat Simulasi']],
  },
  transcript: [
    { speaker: 'perawat', text: 'Keluhannya apa, Pak?' },
    { speaker: 'pasien', text: 'Saya batuk terus, sudah tiga minggu.' },
    { speaker: 'perawat', text: 'Batuknya berdahak atau kering?' },
    { speaker: 'pasien', text: 'Berdahak, warnanya putih kekuningan.' },
    { speaker: 'perawat', text: 'Kapan dahaknya banyak? Sulit dikeluarkan? Ada demam atau sesak?' },
    { speaker: 'pasien', text: 'Banyak pagi hari dan sulit keluar. Kadang demam malam, belum pernah ukur suhu. Tidak sesak.' },
    { speaker: 'perawat', text: 'Di keluarga ada yang batuk lama? Bapak bekerja di mana?' },
    { speaker: 'pasien', text: 'Setahu saya tidak ada. Saya di pabrik, banyak debu dan asap rokok.' },
    { speaker: 'perawat', text: 'Ada perubahan berat badan? Merokok?' },
    { speaker: 'pasien', text: 'Celana lebih longgar, belum menimbang. Merokok sekitar sepuluh batang sehari.' },
    { speaker: 'perawat', text: 'Sudah memakai obat apa?' },
    { speaker: 'pasien', text: 'Obat batuk berdahak dan parasetamol dari apotek. Saya minum selama tiga hari, lalu berhenti karena tidak ada perubahan.' },
    { speaker:'perawat', text:'Pernah dirawat atau operasi? Ada alergi obat?' },
    { speaker:'pasien', text:'Belum pernah dirawat atau operasi. Kalau alergi obat saya kurang tahu.' },
    { speaker:'perawat', text:'Bagaimana makan sebelum masuk rumah sakit dan selama dirawat?' },
    { speaker:'pasien', text:'Di rumah tiga kali sehari. Di sini baru habis setengah porsi sarapan.' },
    { speaker:'perawat', text:'Bagaimana BAB dan BAK di rumah dan di sini?' },
    { speaker:'pasien', text:'Biasanya BAB sekali sehari, BAK tidak ada keluhan. Di sini sudah BAB sekali, BAK tidak nyeri.' },
    { speaker:'perawat', text:'Biasanya berjalan ke tempat kerja? Saat dirawat perlu bantuan berjalan?' },
    { speaker:'pasien', text:'Saya jalan kaki ke pabrik. Di sini bisa ke kamar mandi sendiri, tapi lebih cepat lelah.' },
    { speaker:'perawat', text:'Bagaimana tidurnya sebelum dan selama dirawat?' },
    { speaker:'pasien', text:'Di rumah sekitar tujuh jam. Tadi malam di sini empat jam, terbangun karena batuk.' },
    { speaker:'perawat', text:'Biasanya mandi sendiri? Bagaimana pagi ini?' },
    { speaker:'pasien', text:'Biasanya mandi sendiri dua kali sehari. Pagi ini saya menyeka badan sendiri dan menyikat gigi.' },
    { speaker:'perawat', text:'Apakah minum alkohol? Selama dirawat apakah merokok atau minum alkohol?' },
    { speaker:'pasien', text:'Saya tidak minum alkohol. Sejak masuk sini belum merokok atau minum alkohol.' },
  ],
};

export function patternPeriods(text, key, data) {
  const match = text.match(/\bsebelum (?:MRS|masuk rumah sakit|dirawat)[:,]?\s+(.+?)[,.;]?\s+(?:saat MRS|saat dirawat|selama dirawat)[:,]?\s+(.+)$/is);
  return ['sebelum','saat'].map((period,i)=>{
    const saved = data[key+'_'+period+'_mrs'];
    return typeof saved === 'string' ? saved : match?.[i+1] || '';
  });
}

/** Daftar lembar: {title, header, blocks}. */
export function reportSheets({ structured = {}, pasienNama = '', transcript = [], review = {}, guided = false }) {
  // Tanpa format pengkajian, kolom percakapan dibiarkan kosong, bukan diisi tebakan.
  const filled = hasReportData(structured);
  const v = (k) => (filled ? String(structured[k] ?? '').trim() || NOT_EXTRACTED : '');
  const talk = (label, key) => ({ label, value: v(key), talk: true, key });
  const blank = (label, value = '', manual = '') => ({ label, value:manual && typeof review[manual]==='string' ? review[manual] : value, manual });
  const manualFields = (labels,keys) => labels.map((label,i)=>blank(label,'',keys[i]));
  const head = (text) => ({ type: 'head', text });
  const fields = (items) => ({ type: 'fields', items });
  const table = (headers, rows, minRows = 0) => ({
    type: 'table',
    headers,
    rows: [...rows, ...Array.from({ length: Math.max(0, minRows - rows.length) }, () => headers.map(() => ''))],
  });
  const stored = key => ['string','number'].includes(typeof structured[key]) ? String(structured[key]) : '';
  const info = key => typeof review[key]==='string' ? review[key] : stored(key);
  const biodata = ['jenis_kelamin','tanggal_lahir','umur','agama','suku_bangsa','alamat'];
  const patient = typeof review.nama_pasien === 'string' ? review.nama_pasien : pasienNama;
  const identity = [['Nama', patient], ['Umur', info('umur')], ['Ruangan', info('ruangan')], ['No. Registrasi', info('no_registrasi')]].map(([l, x]) => blank(l, x));
  const sheet = (title, blocks, header = null) => ({ title, header, blocks });

  const sheets = [
    sheet('FORMAT ASUHAN KEPERAWATAN', [
      fields([blank('No. RM',info('no_rm')), blank('MRS',info('mrs')), blank('Ruang',info('ruangan')), blank('Tgl. Pengkajian',info('tanggal_pengkajian')), blank('Diagnosa Medis','','diagnosis_medis')]),
      head('1). Identitas'),
      head('a. Biodata Pasien'),
      fields([blank('Nama', patient), ...['Jenis Kelamin', 'Tanggal Lahir', 'Umur', 'Agama', 'Suku/Bangsa', 'Alamat'].map((l,i) => blank(l,info(biodata[i])))]),
      head('b. Penanggung Jawab'),
      fields(['Nama', 'Jenis Kelamin', 'Umur', 'Agama', 'Suku/Bangsa', 'Alamat', 'Hubungan dengan pasien'].map((l,i) => blank(l,info('pj_'+['nama','jenis_kelamin','umur','agama','suku_bangsa','alamat','hubungan'][i])))),
      head('2). Riwayat Kesehatan'),
      fields([
        talk('a. Keluhan Utama', 'pk_keluhan_utama'),
        talk('b. Riwayat Penyakit Sekarang', 'pk_riwayat_penyakit_sekarang'),
        talk('c. Riwayat Penyakit Dahulu', 'pk_riwayat_penyakit_dahulu'),
        talk('d. Riwayat Penyakit Keluarga', 'pk_riwayat_penyakit_keluarga'),
      ]),
    ]),
    sheet('', [
      head('3). Pola Kebiasaan Sehari-hari'),
      table(['No', 'Pola', 'Dari percakapan', 'Sebelum MRS', 'Saat MRS'], [
        ['Personal Hygiene', 'pk_pola_kebersihan_diri'],
        ['Aktivitas / Ketergantungan', 'pk_pola_aktivitas'],
        ['Pola Nutrisi / Metabolisme', 'pk_pola_nutrisi'],
        ['Eliminasi', 'pk_pola_eliminasi'],
        ['Istirahat - Tidur', 'pk_pola_istirahat_tidur'],
        ['Merokok / Alkohol', 'pk_kebiasaan_merokok_alkohol'],
      ].map(([name, key], i) => [String(i + 1), name, v(key), ...patternPeriods(v(key),key,{...structured,...review})])),
      head('4). Pemeriksaan Fisik'),
      fields(manualFields(['a. Keadaan Umum', 'b. Tekanan Darah', 'c. Frekuensi Nadi', 'd. Frekuensi Napas', 'e. Suhu Tubuh', 'f. Kesadaran & GCS'],['keadaan_umum','tekanan_darah','nadi','napas','suhu','kesadaran'])),
      head('5). Pemeriksaan Head to Toe'),
      fields(manualFields(['a. Kepala: rambut', 'Wajah', 'Hidung', 'Telinga', 'Gigi & mulut', 'b. Leher', 'c. Dada: jantung', 'Paru-paru', 'd. Abdomen', 'e. Genetalia & Rektum', 'f. Ekstremitas'],['rambut','wajah','hidung','telinga','mulut','leher','jantung','paru','abdomen','genitalia','ekstremitas'])),
    ]),
    sheet('', [
      head('6). Terapi Obat'),
      fields([talk('Sudah digunakan (menurut pasien)', 'pk_terapi_obat_digunakan'), blank('Terapi ruangan / dokter','','terapi_ruangan')]),
      head('7). Pemeriksaan Penunjang'),
      table(['No', 'Pemeriksaan', 'Hasil', 'Nilai Rujukan', 'Satuan'], [], 12),
    ]),
    sheet('ANALISA DATA', [
      table(['No', 'Data subjektif (DS)', 'Etiologi', 'Masalah'], [['1', v('pk_data_subjektif'), '', '']], 3),
    ], identity),
    sheet('DIAGNOSA KEPERAWATAN', [table(['No', 'Tanggal', 'Diagnosa Keperawatan'], [], 8)], identity),
    sheet('PERENCANAAN KEPERAWATAN', [
      table(['No', 'Diagnosis Keperawatan', 'Tujuan dan Hasil Kriteria', 'Intervensi (Tindakan)', 'Rasional'], [], 6),
    ], identity),
    sheet('TINDAKAN KEPERAWATAN', [
      table(['No', 'No. Dx', 'Tgl/Jam', 'Implementasi', 'Respon', 'Nama + Paraf'], [], 10),
    ], identity),
    sheet('EVALUASI KEPERAWATAN', [
      table(['No', 'No. Dx', 'Tgl/Jam', 'Evaluasi (S, O, A, P)', 'Nama + Paraf'], [], 8),
    ], identity),
  ];
  const admin = (block,keys) => block.items.forEach((item,i)=>{ if (keys[i]) item.manual = keys[i]; });
  admin(sheets[0].blocks[0],['no_rm','mrs','ruangan','tanggal_pengkajian']);
  admin(sheets[0].blocks[3],['nama_pasien',...biodata]);
  admin(sheets[0].blocks[5],['pj_nama','pj_jenis_kelamin','pj_umur','pj_agama','pj_suku_bangsa','pj_alamat','pj_hubungan']);
  identity.forEach((item,i)=>{item.manual=['nama_pasien','umur','ruangan','no_registrasi'][i];});
  const ids = ['penunjang','analisa','diagnosis','rencana','tindakan','evaluasi'];
  ids.forEach((id,index)=>{
    const block = sheets[index+2].blocks.find(b=>b.type==='table');
    block.manual = id;
    const saved = Array.isArray(review[id]) ? review[id] : [];
    while (block.rows.length < saved.length) block.rows.push(block.headers.map(()=>''));
    block.rows = block.rows.map((row,r)=>row.map((value,c)=>
      value || (typeof saved[r]?.[c]==='string' ? saved[r][c] : '')));
    while (block.rows.length>1 && block.rows.at(-1).every(v=>!v)) block.rows.pop();
  });
  sheets[3].blocks.push(fields([blank('DO (pengamatan perawat)','','observasi')]));
  if (guided) sheets[0].blocks.push(head('Bot Voice Transkrip · jawaban akhir'),fields(
    guidedFields.map(([key,label])=>({label,key,value:stored(key)}))));
  identity[1].value = info('umur');
  identity[2].value = info('ruangan');
  sheets[1].blocks[1].keys = ['pk_pola_kebersihan_diri','pk_pola_aktivitas','pk_pola_nutrisi',
    'pk_pola_eliminasi','pk_pola_istirahat_tidur','pk_kebiasaan_merokok_alkohol'];
  sheets[3].blocks[0].keys = ['pk_data_subjektif'];
  const appendix = [];
  const summary = [['Ringkasan','ringkasan'],['Durasi gejala','durasi_gejala'],
    ['Riwayat kesehatan','riwayat_kesehatan'],['Hasil anamnesis','hasil_anamnesis']]
    .filter(([,key])=>!guided || key!=='durasi_gejala').map(([label,key])=>({label,key,value:info(key)}));
  if (summary.length) appendix.push(head('Ringkasan dan catatan wawancara'),fields(summary));
  if (filled) appendix.push(head('Belum tergali dalam wawancara'), fields([talk('Topik', 'pk_belum_tergali')]));
  if (transcript.length) {
    appendix.push(head(guided ? 'Tanya-jawab asli (pertanyaan standar via TTS)' : 'Transkrip asli (hasil STT per pembicara)'),
      { type: 'lines', lines: transcript.map((t) => `${guided && t.speaker==='perawat' ? 'Pertanyaan TTS' : speakerLabel(t.speaker)}: ${t.text}`) });
  }
  if (appendix.length) sheets.push(sheet('LAMPIRAN (di luar formulir)', appendix));
  return sheets;
}

const escape = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const multi = (s) => escape(s).replace(/\n/g, '<br>');

export function reportHtml(sheets) {
  const field = (f) => `<div class="lap-field"><span class="lap-label">${escape(f.label)}</span><span class="lap-colon">:</span>
    <span ${f.manual ? `data-manual="${f.manual}"` : ''} ${f.key ? `data-draft-key="${f.key}"` : ''} class="lap-value${f.talk && f.value ? ' lap-talk' : ''}">${multi(f.value)}</span></div>`;
  const block = (b) => {
    if (b.type === 'head') return `<h4 class="lap-head">${escape(b.text)}</h4>`;
    if (b.type === 'fields') return b.items.map(field).join('');
    if (b.type === 'lines') return b.lines.map((l) => `<p class="lap-line">${escape(l)}</p>`).join('');
    // Kolom yang bersumber dari percakapan diwarnai sama seperti isian garis.
    const talkCol = b.headers.indexOf('Dari percakapan') >= 0 ? b.headers.indexOf('Dari percakapan') : b.headers.indexOf('Data subjektif (DS)');
    return `<div class="lap-table-wrap" tabindex="0"><table data-table="${b.manual || ''}" class="lap-table lap-table--${b.headers.length}">
      <thead><tr>${b.headers.map((x) => `<th>${escape(x)}</th>`).join('')}</tr></thead>
      <tbody>${b.rows.map((r,row) => `<tr>${r.map((c, i) => `<td${i === talkCol && b.keys?.[row] ? ` data-draft-key="${b.keys[row]}"` : ''}${i === talkCol && c ? ' class="lap-talk"' : ''}>${multi(c)}</td>`).join('')}</tr>`).join('')}</tbody>
    </table></div>`;
  };
  return sheets.map((s, i) => `<section class="lap-sheet" aria-label="Lembar ${i + 1}">
    <p class="lap-page">Lembar ${i + 1} dari ${sheets.length}</p>
    ${s.title ? `<h3 class="lap-title">${escape(s.title)}</h3>` : ''}
    ${s.header ? `<div class="lap-identity">${s.header.map(field).join('')}</div>` : ''}
    ${s.blocks.map(block).join('')}
  </section>`).join('');
}
