// Mode ruang kerja: 'medis' (Tenaga Medis / RS) atau 'umum' (Penggunaan Umum).
// Dipilih saat daftar akun dan dapat diganti kapan saja di Pengaturan.
import { sb } from './db.js';
import { setActive as setRagActive, setEnabled as setRagEnabled } from './rag.js';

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
  return value === 'umum' ? 'umum' : 'medis';
}

export function cachedWorkspaceMode() {
  try {
    return normalizeMode(localStorage.getItem(KEY));
  } catch {
    return 'medis';
  }
}

export function getWorkspaceMode(user) {
  const fromUser = user?.user_metadata?.workspace_mode;
  if (fromUser === 'umum' || fromUser === 'medis') {
    try { localStorage.setItem(KEY, fromUser); } catch { /* ignore */ }
    return fromUser;
  }
  return cachedWorkspaceMode();
}

export async function setWorkspaceMode(mode, { syncRemote = true, syncRag = true } = {}) {
  const next = normalizeMode(mode);
  try { localStorage.setItem(KEY, next); } catch { /* ignore */ }
  if (syncRag) {
    await setRagEnabled(true).catch(() => {});
    await setRagActive(next === 'umum' ? 'umum' : 'perawat').catch(() => {});
  }
  window.dispatchEvent(new CustomEvent('nawala:mode-changed', { detail: { mode: next } }));
  if (syncRemote) {
    await sb.auth.updateUser({ data: { workspace_mode: next } }).catch(() => {});
  }
  return next;
}

