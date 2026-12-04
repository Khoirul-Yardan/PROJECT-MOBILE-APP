import { Agent } from '@mastra/core/agent';
import { claudeModel } from '../claude-model.ts';

// Agent koreksi STT untuk eksperimen PA "metode koreksi pembanding". Prompt SAMA PERSIS
// dengan BpjsAiService.correctionPrompt (app/lib/services/bpjs_service.dart,
// koreksi_llm_v1) agar hasilnya sebanding dengan uji sebelumnya; tests/koreksi.test.mjs
// memeriksa kesamaannya. Tanpa alat, tanpa memori: Claude hanya mengembalikan teks.
export const correctionPrompt =
  'Kamu memperbaiki hasil Speech-to-Text percakapan perawat-pasien '
  + 'berbahasa Indonesia. Perbaiki HANYA kata yang jelas salah dengar atau '
  + 'salah eja (contoh: istilah medis yang tertulis keliru). Aturan: '
  + '(1) dilarang menambah, menghapus, menyusun ulang, meringkas, atau '
  + 'menyimpulkan isi; (2) jangan mengubah angka, penyangkalan ("tidak", '
  + '"belum"), tanda ketidakpastian ("kurang tahu"), atau koreksi diri '
  + 'pembicara ("lima hari, eh, enam hari"); (3) bila ragu, biarkan kata '
  + 'apa adanya; (4) jangan menetapkan diagnosis atau memberi saran. '
  + 'Balas HANYA berupa teks hasil perbaikan, tanpa penjelasan, tanpa '
  + 'tanda kutip, tanpa format markdown.';

export const koreksiAgent = new Agent({
  id: 'koreksi-stt',
  name: 'Mastra Koreksi STT',
  instructions: correctionPrompt,
  model: claudeModel(),
  maxRetries: 0,
});
