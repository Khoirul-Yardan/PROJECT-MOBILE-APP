// Dimuat sebelum stylesheet agar tema tersimpan tampil sejak halaman dibuka.
(() => {
  const key = 'ai-hub-theme';
  const catalog = [
    { id:'nawala', name:'NAWALA', description:'Arang dan gading, aksen marun, tipografi tenang, serta navigasi ringkas.' },
    { id:'studio', name:'Studio', description:'Biru elektrik, menu horizontal, dan ruang kerja modern.' },
    { id:'parchment', name:'Lontar', description:'Lembar krem, daftar bernomor, dan judul bergaya naskah.' },
    { id:'default', name:'Default', description:'Kartu kertas, garis tinta, dan warna pastel.' },
    { id:'ocean', name:'Biru Laut', description:'Panel modern, bayangan halus, tombol membulat.' },
    { id:'lavender', name:'Lavender', description:'Sudut ekstra bulat dan navigasi berbentuk pil.' },
    { id:'warm', name:'Hangat', description:'Nuansa jurnal, judul serif, dan bingkai hangat.' },
    { id:'minimal', name:'Minimal', description:'Daftar ringkas tanpa ilustrasi, garis tipis, dan monokrom.' },
    { id:'forest', name:'Taman', description:'Hijau alami dengan bentuk kartu melengkung.' },
    { id:'editorial', name:'Editorial', description:'Indeks bernomor, judul serif, dan garis editorial.' },
    { id:'retro', name:'Retro Pop', description:'Bingkai tebal, bayangan tegas, dan aksen cerah.' },
  ];
  const themes = catalog.map((theme) => theme.id);
  const apply = (value) => {
    const theme = themes.includes(value) ? value : 'default';
    document.documentElement.dataset.theme = theme;
    return theme;
  };
  let saved;
  try { saved = localStorage.getItem(key); } catch { /* Default tetap tersedia. */ }
  // Preferensi pengguna lama tetap dipakai; perangkat baru memakai identitas NAWALA.
  apply(saved == null ? 'nawala' : saved);
  window.aiHubTheme = {
    catalog,
    current: () => document.documentElement.dataset.theme,
    set(value) {
      const theme = apply(value);
      try { localStorage.setItem(key, theme); return true; } catch { return false; }
    },
  };
  window.addEventListener('storage', (event) => {
    if (event.key === key || event.key === null) apply(event.newValue);
  });
})();
