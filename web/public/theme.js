// Dimuat sebelum stylesheet agar tema tersimpan tampil sejak halaman dibuka.
(() => {
  const key = 'ai-hub-theme';
  const themes = ['default', 'ocean', 'lavender', 'warm'];
  const apply = (value) => {
    const theme = themes.includes(value) ? value : 'default';
    document.documentElement.dataset.theme = theme;
    return theme;
  };
  let saved;
  try { saved = localStorage.getItem(key); } catch { /* Default tetap tersedia. */ }
  apply(saved);
  window.aiHubTheme = {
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
