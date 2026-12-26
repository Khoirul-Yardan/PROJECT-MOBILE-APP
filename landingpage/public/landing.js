const examples = [
  ['Percakapan di Android', 'Perawat bertanya, “Apa yang dirasakan hari ini?”', 'Pasien menjawab, “Saya mual sejak tadi pagi.”', 'Suara keduanya direkam dalam satu sesi.'],
  ['Draf awal dari AI', 'Keluhan yang disampaikan pasien', 'Mual sejak pagi.', 'Perawat dapat membaca kembali teks percakapan asli.'],
  ['Pemeriksaan oleh perawat', 'Apakah keluhan dan waktunya sesuai dengan jawaban pasien?', 'Perbaiki catatan jika perlu.', 'Setelah diperiksa, catatan bisa dibagikan kepada dokter.'],
];
const steps = [...document.querySelectorAll('.step')];
function selectStep(index) {
  steps.forEach((button, i) => {
    button.classList.toggle('active', index === i);
    button.setAttribute('aria-pressed', String(index === i));
  });
  const [title, source, text, detail] = examples[index];
  document.querySelector('#step-count').textContent = `${index+1} dari ${steps.length}`;
  document.querySelector('#step-preview').innerHTML = `<h3>${title}</h3><p>${source}</p><p><b>${text}</b></p><div class="preview-detail">${detail}</div>`;
}
steps.forEach((button,i) => button.addEventListener('click', () => selectStep(i)));
selectStep(0);
