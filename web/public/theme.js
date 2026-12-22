// Preferensi warna tidak memberikan akses ruang kerja.
(() => {
  const data = document.documentElement.dataset;
  const catalog = [
    { id:'nawala', name:'NAWALA', description:'Gading dan marun' },
    { id:'medis', name:'Medis', description:'Biru dan sian' },
  ];
  const lightKey = 'nawala.appearance';
  const themeKey = () => 'nawala.theme.' + data.workspace;
  function read(key) {
    try { return localStorage.getItem(key); } catch { return null; }
  }
  function save(key, value) {
    try { localStorage.setItem(key, value); return true; } catch { return false; }
  }
  function apply(value) {
    const fallback = data.workspace === 'medis' ? 'medis' : 'nawala';
    data.theme = catalog.some(t => t.id === value) ? value : fallback;
  }
  function appearance(value) {
    data.appearance = value === 'dark' ? 'dark' : 'light';
  }
  function workspace(mode) {
    if (data.workspace === mode) return;
    data.workspace = mode;
    apply(read(themeKey()));
    document.querySelector('link[rel="icon"]').href =
      mode === 'medis' ? 'assets/medis-emblem.png' : 'assets/nawala-emblem.png?v=2';
  }
  workspace(read('nawala.workspace_mode') === 'medis' ? 'medis' : 'umum');
  appearance(read(lightKey));
  window.aiHubTheme = {
    catalog, workspace,
    current: () => data.theme,
    set(value) { apply(value); return save(themeKey(), data.theme); },
    setAppearance(value) { appearance(value); return save(lightKey, data.appearance); },
  };
  window.addEventListener('storage', ({ key }) => {
    if (!key || key === themeKey()) apply(read(themeKey()));
    if (!key || key === lightKey) appearance(read(lightKey));
  });
})();
