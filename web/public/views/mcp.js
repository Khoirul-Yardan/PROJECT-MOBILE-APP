import { h, header, icon, toast, pageIntro, emptyState, escapeHtml } from '../ui.js';
import { listMcpServers, upsertMcpServer, removeMcpServer, discoverMcpTools } from '../mcp.js';

const PRESETS = [
  {
    id: 'gdocs',
    name: 'Google Docs & Drive',
    desc: 'Baca dan buat dokumen Google Docs lewat bridge MCP (Zapier / n8n / Composio / server Anda).',
    urlPlaceholder: 'https://mcp-anda.com/google-docs/mcp',
    loginUrl: 'https://myaccount.google.com/permissions',
    loginLabel: 'Kelola izin Google',
  },
  {
    id: 'notion',
    name: 'Notion',
    desc: 'Cari catatan dan halaman Notion melalui endpoint MCP Notion.',
    url: 'https://mcp.notion.com/mcp',
    loginUrl: 'https://www.notion.so/my-integrations',
    loginLabel: 'Buka Token / Integrasi Notion',
  },
  {
    id: 'github',
    name: 'GitHub',
    desc: 'Akses repositori, issue, dan pull request lewat GitHub MCP.',
    url: 'https://api.githubcopilot.com/mcp/',
    loginUrl: 'https://github.com/settings/tokens',
    loginLabel: 'Buat / Login Token GitHub',
  },
  {
    id: 'custom',
    name: 'Server MCP Lainnya',
    desc: 'Isi manual URL HTTP/HTTPS dari server MCP apa pun yang Anda miliki.',
    urlPlaceholder: 'https://server-anda.com/mcp',
  },
];

export default async function render(root) {
  const el = h('<div class="page mcp-page"></div>');
  el.appendChild(header('Server MCP', { back: true }));
  el.appendChild(pageIntro(
    'Pilih layanan untuk dihubungkan.',
    'Ketuk salah satu layanan di bawah, login atau tempel token bila diminta, lalu sambungkan agar tool-nya langsung bisa dipakai di Chat (/mcp).',
    { label: 'MODEL CONTEXT PROTOCOL', art: 'providers' },
  ));

  const presetTitle = h('<h2 class="section-title">Katalog MCP</h2>');
  const presetGrid = h('<div class="row" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin-bottom:16px;"></div>');
  for (const p of PRESETS) {
    const card = h(`
      <button type="button" class="card tappable" style="text-align:left;padding:14px;">
        <strong style="display:block;font-size:15px;">${escapeHtml(p.name)}</strong>
        <span class="muted small" style="display:block;margin-top:4px;">${escapeHtml(p.desc)}</span>
        <span class="card-action" style="margin-top:8px;">Pilih &amp; hubungkan ↗</span>
      </button>
    `);
    card.onclick = () => selectPreset(p);
    presetGrid.appendChild(card);
  }
  el.append(presetTitle, presetGrid);

  const formCard = h(`
    <form class="card" id="mcp-form" style="margin-bottom:16px;" hidden>
      <div class="row-between" style="margin-bottom:10px;">
        <h3 id="mcp-form-title" style="margin:0;">Hubungkan Server MCP</h3>
        <button type="button" class="btn-text" id="mcp-cancel">Tutup</button>
      </div>
      <p id="mcp-preset-note" class="muted small" style="margin:0 0 10px;" hidden></p>
      <div id="mcp-login-wrap" style="margin-bottom:12px;" hidden>
        <a id="mcp-login-link" class="btn btn-outline" target="_blank" rel="noopener">Login / Ambil Token ↗</a>
      </div>
      <div class="field">
        <label for="mcp-name">Nama server</label>
        <input id="mcp-name" required maxlength="60" placeholder="mis. Google Docs / Notion" />
      </div>
      <div class="field">
        <label for="mcp-url">URL Endpoint MCP (HTTP / HTTPS)</label>
        <input id="mcp-url" type="url" required placeholder="https://server-anda.com/mcp" />
      </div>
      <div class="field">
        <label for="mcp-token">Token / API Key (jika layanan meminta login)</label>
        <input id="mcp-token" type="password" autocomplete="off" placeholder="Kosongkan jika server tanpa token" />
      </div>
      <button type="submit" class="btn btn-primary" id="mcp-save">Simpan &amp; Hubungkan</button>
    </form>
  `);
  el.appendChild(formCard);

  const listTitle = h('<h2 class="section-title">Server MCP Terhubung</h2>');
  const listEl = h('<div id="mcp-list" style="display:grid;gap:10px;"></div>');
  el.append(listTitle, listEl);
  root.appendChild(el);

  function selectPreset(p) {
    formCard.hidden = false;
    el.querySelector('#mcp-form-title').textContent = `Hubungkan ${p.name}`;
    el.querySelector('#mcp-name').value = p.id === 'custom' ? '' : p.name;
    el.querySelector('#mcp-url').value = p.url || '';
    el.querySelector('#mcp-url').placeholder = p.urlPlaceholder || p.url || 'https://server-anda.com/mcp';
    el.querySelector('#mcp-token').value = '';
    const noteEl = el.querySelector('#mcp-preset-note');
    noteEl.textContent = p.desc;
    noteEl.hidden = false;
    const loginWrap = el.querySelector('#mcp-login-wrap');
    const loginLink = el.querySelector('#mcp-login-link');
    if (p.loginUrl) {
      loginLink.href = p.loginUrl;
      loginLink.textContent = `${p.loginLabel || 'Login / Ambil Token'} ↗`;
      loginWrap.hidden = false;
    } else {
      loginWrap.hidden = true;
    }
    formCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  el.querySelector('#mcp-cancel').onclick = () => { formCard.hidden = true; };

  async function renderList() {
    const servers = await listMcpServers();
    listEl.replaceChildren();
    if (!servers.length) {
      listEl.appendChild(emptyState('Belum ada server MCP.', 'Pilih salah satu layanan di Katalog MCP di atas untuk mulai menghubungkan.'));
      return;
    }
    for (const s of servers) {
      const tools = s.tools || [];
      const card = h(`
        <div class="card">
          <div class="row-between" style="gap:8px;align-items:flex-start;">
            <div>
              <strong style="display:block;">${escapeHtml(s.name)}</strong>
              <span class="muted small" style="word-break:break-all;">${escapeHtml(s.url)}</span>
            </div>
            <span class="pill ${s.enabled !== false ? 'pill--ok' : ''}">${s.enabled !== false ? 'Aktif' : 'Mati'}</span>
          </div>
          <p class="muted small" style="margin:8px 0;">${tools.length ? `${tools.length} tool tersedia: ${tools.map((t) => `<code>${escapeHtml(t.name)}</code>`).join(', ')}` : 'Belum ada tool termuat — tekan Muat Tools.'}</p>
          <div class="row" style="gap:8px;flex-wrap:wrap;">
            <button type="button" class="btn btn-outline" data-test>${icon('spark')} Muat Tools</button>
            <button type="button" class="btn btn-outline" data-toggle>${s.enabled !== false ? 'Nonaktifkan' : 'Aktifkan'}</button>
            <button type="button" class="icon-button" data-del aria-label="Hapus ${escapeHtml(s.name)}">${icon('trash')}</button>
          </div>
        </div>
      `);
      card.querySelector('[data-test]').onclick = async (e) => {
        const btn = e.currentTarget;
        btn.disabled = true;
        try {
          const found = await discoverMcpTools(s);
          await upsertMcpServer({ ...s, tools: found, lastChecked: new Date().toISOString() });
          toast(`${s.name}: ${found.length} tool ditemukan.`);
          await renderList();
        } catch (err) {
          toast(err.message || 'Gagal menghubungi server MCP.', true);
        } finally {
          btn.disabled = false;
        }
      };
      card.querySelector('[data-toggle]').onclick = async () => {
        await upsertMcpServer({ ...s, enabled: s.enabled === false });
        await renderList();
      };
      card.querySelector('[data-del]').onclick = async () => {
        await removeMcpServer(s.id);
        toast('Server MCP dihapus.');
        await renderList();
      };
      listEl.appendChild(card);
    }
  }

  formCard.onsubmit = async (e) => {
    e.preventDefault();
    const name = el.querySelector('#mcp-name').value.trim();
    const url = el.querySelector('#mcp-url').value.trim();
    const token = el.querySelector('#mcp-token').value.trim();
    if (!name || !url) return;
    const btn = el.querySelector('#mcp-save');
    btn.disabled = true;
    btn.textContent = 'Menghubungkan…';
    const server = { id: `mcp-${Date.now()}`, name, url, token, enabled: true, tools: [] };
    try {
      server.tools = await discoverMcpTools(server);
      server.lastChecked = new Date().toISOString();
      await upsertMcpServer(server);
      toast(`Terhubung! ${server.tools.length} tool ditemukan.`);
      formCard.reset();
      formCard.hidden = true;
    } catch (err) {
      await upsertMcpServer(server);
      toast(`Tersimpan, namun tes koneksi gagal: ${err.message}`, true);
    } finally {
      btn.disabled = false;
      btn.textContent = 'Simpan & Hubungkan';
      await renderList();
    }
  };

  await renderList();
}
