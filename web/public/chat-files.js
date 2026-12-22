// Parser lokal, dimuat hanya saat diperlukan. Berkas asli tidak dikirim ke penyedia.
// pdfjs-dist 5.4.624 (legacy), fflate 0.8.2. Lisensi ada di folder masing-masing.
export async function fileText(file) {
  if (!file || file.size > 8 * 1024 * 1024) throw new Error('Pilih berkas hingga 8 MB.');
  const ext = file.name.split('.').pop().toLowerCase();
  let text = '';
  if (ext === 'pdf') {
    const pdf = await import('./vendor/pdfjs/pdf.min.js');
    pdf.GlobalWorkerOptions.workerSrc = new URL('./vendor/pdfjs/pdf.worker.min.js', import.meta.url).href;
    const task = pdf.getDocument({ data:await file.arrayBuffer(), isEvalSupported:false, disableFontFace:true, verbosity:0 });
    try {
      const doc = await task.promise;
      if (doc.numPages > 80) throw new Error('Pilih PDF hingga 80 halaman.');
      for (let i = 1; i <= doc.numPages; i++) {
        const page = await doc.getPage(i);
        const { items } = await page.getTextContent();
        text += items.map(t => t.str + (t.hasEOL ? '\n' : ' ')).join('') + '\n';
        page.cleanup();
        if (text.length > 500000) throw new Error('Pilih bagian PDF yang lebih pendek.');
      }
    } finally { await task.destroy(); }
  } else if (ext === 'docx') {
    const { unzipSync } = await import('./vendor/fflate/browser.js');
    const xml = unzipSync(new Uint8Array(await file.arrayBuffer()), {
      filter: f => f.name === 'word/document.xml' && f.originalSize <= 4000000,
    })['word/document.xml'];
    if (!xml) throw new Error('Isi DOCX terlalu besar atau tidak terbaca.');
    const body = new DOMParser().parseFromString(new TextDecoder().decode(xml), 'application/xml');
    text = Array.from(body.getElementsByTagNameNS('*','p'), p =>
      Array.from(p.getElementsByTagNameNS('*','t'), t => t.textContent).join('')).join('\n');
  } else if (['txt','md','csv','tsv'].includes(ext)) {
    text = await file.text();
  } else throw new Error('Format belum didukung.');
  if (!text.trim()) throw new Error('Tidak ada teks. PDF hasil pindai perlu diubah ke teks dahulu.');
  return text.trim();
}
