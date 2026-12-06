// Status RAG di perangkat. Sumbernya tetap (rag-seed.js) dan pengguna hanya
// memilih peran (K-035), jadi tidak ada unggahan atau penyimpanan dokumen.
// Hanya potongan relevan yang ikut ke provider AI pilihan pengguna saat chat.
// Mode 'umum' dan 'medis' dipisah agar rujukan umum dan klinis tidak bercampur.
import { sb } from './db.js';
import { BUILTIN_PROFILES, search, buildSystemText } from './rag-core.js';
import { SEED_DOCS } from './rag-seed.js';
import { cachedWorkspaceMode } from './workspace-mode.js';

const SHARED = 'all'; // dokumen untuk semua peran medis

async function prefsKey() {
  const { data } = await sb.auth.getSession();
  return `nawala.rag.${data.session?.user?.id ?? 'anon'}`;
}

function profilesForCurrentMode() {
  const mode = cachedWorkspaceMode();
  return BUILTIN_PROFILES.filter((p) => p.mode === mode);
}

export async function getPrefs() {
  const allowed = profilesForCurrentMode();
  const defaultActive = allowed[0]?.id || 'perawat';
  let raw = null;
  try { raw = JSON.parse(localStorage.getItem(await prefsKey()) || 'null'); } catch { /* pakai bawaan */ }
  const p = { enabled: true, active: defaultActive, ...(raw && typeof raw === 'object' ? raw : {}) };
  if (!allowed.some((x) => x.id === p.active)) p.active = defaultActive;
  return { enabled: !!p.enabled, active: p.active };
}

async function savePrefs(p) {
  try { localStorage.setItem(await prefsKey(), JSON.stringify(p)); return true; } catch { return false; }
}

export async function listProfiles() {
  return profilesForCurrentMode();
}

export async function activeProfile() {
  const { active } = await getPrefs();
  return BUILTIN_PROFILES.find((x) => x.id === active);
}

export async function setActive(id) {
  return savePrefs({ ...(await getPrefs()), active: id });
}

export async function setEnabled(enabled) {
  return savePrefs({ ...(await getPrefs()), enabled: !!enabled });
}

/** Dokumen yang berlaku untuk peran: umum terpisah penuh dari medis. */
export function docsForProfile(profileId) {
  if (profileId === 'umum') return SEED_DOCS.filter((d) => d.scope === 'umum');
  return SEED_DOCS.filter((d) => d.scope === SHARED || d.scope === profileId);
}

/**
 * Untuk satu pesan pengguna: {system, sources, profile}. `system` kosong bila
 * RAG mati. Tidak pernah melempar: kegagalan RAG tidak boleh menghalangi chat.
 */
export async function ragForMessage(query) {
  try {
    if (!(await getPrefs()).enabled) return { system: '', sources: [], profile: null };
    const profile = await activeProfile();
    const { text, used } = buildSystemText(profile, search(query, docsForProfile(profile.id)));
    return {
      system: text,
      profile,
      sources: used.map((u, i) => ({ label: `S${i + 1}`, title: u.title, source: u.source })),
    };
  } catch {
    return { system: '', sources: [], profile: null };
  }
}
