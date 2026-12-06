// Klien MCP (Model Context Protocol) via Streamable HTTP (JSON-RPC 2.0).
// Menggunakan relay bawaan (Native.httpRelay di app atau /relay/ di browser)
// agar bisa terhubung ke server MCP mana pun tanpa terhambat CORS.
import { sb } from './db.js';
import { Native } from './bridge.js';

async function storageKey() {
  const { data } = await sb.auth.getSession();
  return `nawala.mcp.${data.session?.user?.id ?? 'anon'}`;
}

export async function listMcpServers() {
  try {
    const raw = JSON.parse(localStorage.getItem(await storageKey()) || '[]');
    return Array.isArray(raw) ? raw : [];
  } catch {
    return [];
  }
}

export async function saveMcpServers(list) {
  localStorage.setItem(await storageKey(), JSON.stringify(list));
}

export async function upsertMcpServer(server) {
  const list = await listMcpServers();
  const idx = list.findIndex((s) => s.id === server.id);
  if (idx >= 0) list[idx] = { ...list[idx], ...server };
  else list.push(server);
  await saveMcpServers(list);
  return list;
}

export async function removeMcpServer(id) {
  const list = (await listMcpServers()).filter((s) => s.id !== id);
  await saveMcpServers(list);
  return list;
}

async function relayPost(url, headers, bodyObj) {
  const payload = JSON.stringify(bodyObj);
  let result;
  if (Native.attached) {
    result = await Native.httpRelay(url, { method: 'POST', headers, body: payload });
    if (!result) throw new Error('Gagal menghubungi jembatan native.');
    if (result.message) throw new Error(result.message);
  } else {
    const res = await fetch('/relay/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url, method: 'POST', headers, body: payload }),
    });
    result = await res.json();
    if (result.message && !result.status) throw new Error(result.message);
  }
  const status = Number(result.status || 0);
  const text = String(result.body || '');
  if (status < 200 || status >= 300) {
    throw new Error(`Server MCP menjawab HTTP ${status}${text ? `: ${text.slice(0, 140)}` : ''}`);
  }
  return parseRpcBody(text);
}

function parseRpcBody(text) {
  const trimmed = text.trim();
  if (!trimmed) return null;
  if (trimmed.startsWith('{') || trimmed.startsWith('[')) {
    const parsed = JSON.parse(trimmed);
    return Array.isArray(parsed) ? parsed[0] : parsed;
  }
  // Dukungan respons text/event-stream (SSE): ambil baris data JSON terakhir yang valid.
  let last = null;
  for (const line of trimmed.split(/\r?\n/)) {
    if (!line.startsWith('data:')) continue;
    const raw = line.slice(5).trim();
    if (!raw || raw === '[DONE]') continue;
    try { last = JSON.parse(raw); } catch { /* skip */ }
  }
  if (!last) throw new Error('Respons server MCP tidak dikenali.');
  return last;
}

function buildHeaders(server) {
  const headers = {
    'Content-Type': 'application/json',
    Accept: 'application/json, text/event-stream',
  };
  if (server.token) headers.Authorization = `Bearer ${server.token}`;
  return headers;
}

async function rpc(server, method, params, id = 1) {
  const msg = await relayPost(server.url, buildHeaders(server), {
    jsonrpc: '2.0',
    id,
    method,
    ...(params !== undefined ? { params } : {}),
  });
  if (msg?.error) throw new Error(msg.error.message || `MCP error ${msg.error.code || ''}`);
  return msg?.result ?? {};
}

/** Uji koneksi MCP + ambil daftar tools yang tersedia. */
export async function discoverMcpTools(server) {
  try {
    await rpc(server, 'initialize', {
      protocolVersion: '2024-11-05',
      capabilities: {},
      clientInfo: { name: 'NAWALA', version: '1.0.0' },
    }, 1);
  } catch {
    // Beberapa server MCP stateless langsung menerima tools/list tanpa initialize.
  }
  const res = await rpc(server, 'tools/list', {}, 2);
  const tools = Array.isArray(res?.tools) ? res.tools : [];
  return tools.map((t) => ({
    name: String(t.name || ''),
    description: String(t.description || ''),
    inputSchema: t.inputSchema || null,
  })).filter((t) => t.name);
}

/** Jalankan satu tool MCP berdasarkan nama dan argumen objek. */
export async function callMcpTool(toolName, args = {}) {
  const servers = (await listMcpServers()).filter((s) => s.enabled !== false);
  const owner = servers.find((s) => (s.tools || []).some((t) => t.name === toolName));
  if (!owner) {
    throw new Error(`Tool MCP "${toolName}" tidak ditemukan di server yang aktif.`);
  }
  const res = await rpc(owner, 'tools/call', { name: toolName, arguments: args }, Date.now());
  const content = Array.isArray(res?.content) ? res.content : [];
  const text = content.map((c) => (c.type === 'text' ? c.text : JSON.stringify(c))).join('\n').trim();
  return { server: owner.name, text: text || JSON.stringify(res, null, 2), isError: !!res?.isError };
}

/** Daftar seluruh tool dari server MCP yang sedang aktif. */
export async function activeMcpTools() {
  const servers = (await listMcpServers()).filter((s) => s.enabled !== false);
  return servers.flatMap((s) => (s.tools || []).map((t) => ({ ...t, serverName: s.name, serverId: s.id })));
}

