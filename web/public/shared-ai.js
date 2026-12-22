// AI bawaan dari admin (K-042). Browser tidak pernah menerima kuncinya: token
// login dipakai di tempat kunci, relay yang memasang kunci asli.
import { sb } from './db.js';

const PREFIX = 'shared:';
export const isShared = (providerId) => String(providerId).startsWith(PREFIX);

export async function sharedToken() {
  const { data } = await sb.auth.getSession();
  return data.session?.access_token ?? null;
}

/** Gagal memuat = daftar kosong; AI pribadi tidak boleh ikut terhalang. */
export async function listShared() {
  try {
    const token = await sharedToken();
    if (!token) return [];
    const res = await fetch('/relay/shared', {
      headers: { Authorization: `Bearer ${token}` }, signal: AbortSignal.timeout(5000),
    });
    if (!res.ok) return [];
    return ((await res.json()).keys || []).map((k) => ({
      id: PREFIX + k.id,
      label: `${k.label} (bawaan)`,
      type: ['mastra-agent', 'agentic'].includes(k.format) ? 'agent' : 'chat',
      format: k.format,
      endpoint: `${location.origin}/relay/shared/${k.id}${k.format === 'gemini' ? '/models' : ''}`,
      model: k.model,
      slotCount: k.poolCount || 1,
      shared: true,
      face:k.face,
    }));
  } catch {
    return [];
  }
}
