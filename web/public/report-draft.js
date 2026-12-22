// Isian tambahan hanya untuk pratinjau web. Kutipan dipertahankan utuh
// beserta urutan barisnya, tanpa mengubah sumber atau hasil evaluasi.
const topics = {
  pk_keluhan_utama: /keluhan utama|keluhan saya|keluhannya apa|apa keluhannya|yang paling mengganggu/i,
  pk_riwayat_penyakit_sekarang: /sejak|mulai terasa|hari yang lalu|minggu yang lalu/i,
  pk_riwayat_penyakit_dahulu: /pernah dirawat|riwayat penyakit|dulu pernah|pernah operasi/i,
  pk_riwayat_penyakit_keluarga: /\b(ayah|ibu saya|saudara saya|keluarga saya|orang tua saya)\b/i,
  pk_pola_nutrisi: /\b(makan|minum air|nafsu makan|berat badan|porsi)\b/i,
  pk_pola_eliminasi: /\b(bab|bak|buang air|kencing|sembelit|diare)\b/i,
  pk_pola_aktivitas: /\b(berjalan|jalan kaki|beraktivitas|bekerja|olahraga|aktivitas)\b/i,
  pk_pola_istirahat_tidur: /tidur|terbangun|istirahat/i,
  pk_pola_kebersihan_diri: /\b(mandi|sikat gigi|gosok gigi|keramas)\b/i,
  pk_kebiasaan_merokok_alkohol: /rokok|merokok|alkohol|minuman keras/i,
  pk_terapi_obat_digunakan: /minum obat|obat yang saya|obat dari|mengonsumsi obat|pakai obat/i,
};
const available = v => typeof v === 'string' && v.trim() && !/^(?:-$|tidak disebutkan|belum tersusun|belum tergali|tidak tersedia)/i.test(v.trim());
export function enrichDraft(source, lines) {
  const data = {...source};
  const answers = lines.map((t,i)=>({...t,n:i+1})).filter(t=>t.speaker==='pasien' && t.text?.trim());
  const quote = rows => rows.map(t=>'[Baris '+t.n+'] '+t.text).join('\n');
  for (const [key,re] of Object.entries(topics)) {
    if (available(data[key])) continue;
    const direct = source[key.slice(3)];
    const matching = answers.flatMap(t => {
      if (re.test(t.text)) return [t];
      // Jawaban pendek seperti "dua kali" harus tetap terlihat bersama pertanyaannya.
      const previous = lines[t.n-2];
      if (previous?.speaker !== 'perawat' || !re.test(previous.text) || !previous.text.includes('?')) return [];
      if (Object.values(topics).filter(pattern => pattern.test(previous.text)).length !== 1) return [];
      return [{ ...t, text:'Perawat: '+previous.text+' / Pasien: '+t.text, n:(t.n-1)+'-'+t.n }];
    });
    if (available(direct)) data[key] = direct;
    else if (matching.length) data[key] = quote(matching);
  }
  if (!available(data.pk_data_subjektif) && answers.length) data.pk_data_subjektif = quote(answers);
  const missing = Object.keys(topics).filter(k=>!available(data[k])).map(k=>k.slice(3).replaceAll('_',' '));
  if (!available(data.pk_belum_tergali) && missing.length) data.pk_belum_tergali = 'Periksa kembali: '+missing.join(', ');
  return { data, missing, total:Object.keys(topics).length };
}
