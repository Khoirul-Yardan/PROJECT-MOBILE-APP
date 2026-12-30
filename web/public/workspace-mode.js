// Mode ruang kerja: 'medis' (Tenaga Medis / RS) atau 'umum' (Penggunaan Umum).
// Akun tanpa penetapan admin langsung memakai ruang kerja perawat.
import { sb } from './db.js';

const KEY = 'nawala.workspace_mode';
export function normalizeMode(value) {
  return value === 'medis' ? 'medis' : 'umum';
}

export function workspaceModeFor(user) {
  if (!user?.id) return 'umum';
  const metadata = user.app_metadata;
  if (metadata?.workspace_mode === undefined && !metadata?.workspace_review) return 'medis';
  return normalizeMode(metadata?.workspace_mode);
}

let activeMode = 'umum';
let chatVisible = false;
export const showChatTab = () => chatVisible;
export function cachedWorkspaceMode() {
  return activeMode;
}

export function getWorkspaceMode(user) {
  const next = workspaceModeFor(user);
  const chat = next === 'medis' && menuVisible(user, '/chat');
  const changed = activeMode !== next || chatVisible !== chat;
  chatVisible = chat;
  activeMode = next;
  window.aiHubTheme.workspace('medis');
  try { localStorage.setItem(KEY, next); } catch { /* hanya cache tampilan */ }
  if (changed) window.dispatchEvent(new CustomEvent('nawala:mode-changed', { detail: { mode: next } }));
  return next;
}

export async function refreshWorkspaceMode() {
  const { data, error } = await sb.auth.getUser();
  if (error) throw error;
  return getWorkspaceMode(data.user);
}

export function workspaceRequest(user) {
  const r = user?.user_metadata?.workspace_request;
  if (!r || !['umum', 'medis'].includes(r.mode) || typeof r.id !== 'string') return null;
  const review = user?.app_metadata?.workspace_review;
  return { ...r, status: review?.id === r.id ? review.status : 'pending' };
}

export async function requestWorkspaceMode(mode, reason = '', experience = null) {
  if (mode !== 'medis') throw new Error('Mode tidak valid.');
  const { data, error } = await sb.auth.getUser();
  if (error) throw error;
  if (!data.user) throw new Error('Silakan masuk kembali.');
  const onboarding = experience !== null;
  const current = getWorkspaceMode(data.user);
  const pending = workspaceRequest(data.user);
  let request = null;
  if (pending?.status === 'pending' && pending.mode === mode && !onboarding) {
    throw new Error('Permintaan sebelumnya masih menunggu admin.');
  }
  if (current !== mode && (pending?.status !== 'pending' || pending.mode !== mode)) {
    request = { id: crypto.randomUUID(), mode, reason: String(reason).trim().slice(0, 300), requested_at: new Date().toISOString() };
  }
  if (!request && !onboarding) return null;
  const metadata = request ? { workspace_request: request } : {};
  if (onboarding) {
    Object.assign(metadata, {
      preferred_workspace: mode, experience_level: experience,
      onboarded: true, home_tutorial_done: experience === 'terbiasa',
    });
  }
  const result = await sb.auth.updateUser({ data: metadata });
  if (result.error) throw result.error;
  return request;
}


// Pengaturan tampilan dari admin. Otorisasi data tetap melalui RLS.
export function menuVisible(user, path) {
  const hidden = user?.app_metadata?.hidden_tools;
  const parent = {'/vpn-config':'/vpn','/terminal':'/vpn','/settings/add-api-key':'/settings/apikeys'};
  return !Array.isArray(hidden) || !hidden.includes(parent[path] || path);
}
