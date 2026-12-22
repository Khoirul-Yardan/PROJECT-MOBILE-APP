// Mode ruang kerja: 'medis' (Tenaga Medis / RS) atau 'umum' (Penggunaan Umum).
// Penetapan mode berasal dari app_metadata yang hanya bisa ditulis admin.
import { sb } from './db.js';

const KEY = 'nawala.workspace_mode';
export const MODES = [
  {
    id: 'umum',
    title: 'Penggunaan Umum',
    description: 'Chat AI, diskusi ide, dan bantuan harian tanpa menu klinis.',
  },
  {
    id: 'medis',
    title: 'Tenaga Medis / RS',
    description: 'Bot BPJS, Anamnesis Terpandu, Papan Komunikasi, dan Dokumentasi.',
  },
];

export function normalizeMode(value) {
  return value === 'medis' ? 'medis' : 'umum';
}

let activeMode = 'umum';
export function cachedWorkspaceMode() {
  return activeMode;
}

export function getWorkspaceMode(user) {
  const next = normalizeMode(user?.app_metadata?.workspace_mode);
  const changed = activeMode !== next;
  activeMode = next;
  window.aiHubTheme.workspace(next);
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

export async function requestWorkspaceMode(mode, reason = '') {
  if (!['umum', 'medis'].includes(mode)) throw new Error('Mode tidak valid.');
  const { data, error } = await sb.auth.getUser();
  if (error) throw error;
  if (!data.user) throw new Error('Silakan masuk kembali.');
  if (getWorkspaceMode(data.user) === mode) return null;
  if (workspaceRequest(data.user)?.status === 'pending') throw new Error('Permintaan sebelumnya masih menunggu admin.');
  const request = { id: crypto.randomUUID(), mode, reason: String(reason).trim().slice(0, 300), requested_at: new Date().toISOString() };
  const result = await sb.auth.updateUser({ data: { workspace_request: request } });
  if (result.error) throw result.error;
  return request;
}

