// Status RAG di perangkat. Sumbernya tetap (rag-seed.js) dan pengguna hanya
// memilih peran (K-035), jadi tidak ada unggahan atau penyimpanan dokumen.
// Hanya potongan relevan yang ikut ke provider AI pilihan pengguna saat chat.
// Mode 'umum' dan 'medis' dipisah agar rujukan umum dan klinis tidak bercampur.
import { sb } from './db.js';
import { BUILTIN_PROFILES, search, buildSystemText } from './rag-core.js';
import { SEED_DOCS } from './rag-seed.js';
import { cachedWorkspaceMode, refreshWorkspaceMode } from './workspace-mode.js';

const SHARED = 'all'; // dokumen untuk semua peran medis
let remoteDocs = [];
let remoteStatus = '';

// Tanpa cache lintas akun: hanya panduan aktif yang boleh dibaca lewat RLS.
export async function loadDocuments() {
  remoteDocs = [];
  remoteStatus = '';
  try {
    const { data, error } = await sb.from('rag_documents')
      .select('id,title,scope,body,keywords,source').eq('active', true).order('id').limit(1000);
    if (error) throw error;
    remoteDocs = (data || []).filter((d) => ['all', 'perawat', 'dokter', 'umum'].includes(d.scope) && typeof d.body === 'string')
      .map((d) => ({ ...d, id: `admin:${d.id}`, text: d.body }));
  } catch {
    remoteStatus = 'Dokumen admin belum dapat dimuat. Rujukan bawaan tetap digunakan.';
  }
  return { warning: remoteStatus };
}

async function prefsKey() {
  const { data } = await sb.auth.getSession();
  return `nawala.rag.${data.session?.user?.id ?? 'anon'}.${cachedWorkspaceMode()}`;
}

function profilesForCurrentMode() {
  const mode = cachedWorkspaceMode();
  return BUILTIN_PROFILES.filter((p) => p.mode === mode);
}

export async function getPrefs() {
  const allowed = profilesForCurrentMode();
  const defaultActive = allowed[0]?.id || 'perawat';
  let raw = null;
  try {
    const key = await prefsKey();
    raw = JSON.parse(localStorage.getItem(key) || 'null');
    if (!raw) {
      const legacy = JSON.parse(localStorage.getItem(key.slice(0,key.lastIndexOf('.'))) || 'null');
      if (allowed.some(p=>p.id === legacy?.active)) raw = legacy;
    }
  } catch { /* pakai bawaan */ }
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
  const docs = [...SEED_DOCS, ...remoteDocs];
  if (profileId === 'umum') return docs.filter((d) => d.scope === 'umum');
  return docs.filter((d) => d.scope === SHARED || d.scope === profileId);
}

/**
 * Untuk satu pesan pengguna: {system, sources, profile}. `system` kosong bila
 * RAG mati. Tidak pernah melempar: kegagalan RAG tidak boleh menghalangi chat.
 */
export async function ragForMessage(query, { skipRetrieval = false } = {}) {
  try {
    await refreshWorkspaceMode();
    if (skipRetrieval || !(await getPrefs()).enabled) return { system: '', sources: [], profile: null };
    await loadDocuments();
    const profile = await activeProfile();
    const { text, used } = buildSystemText(profile, search(query, docsForProfile(profile.id)));
    return {
      system: text,
      profile,
      warning: remoteStatus,
      sources: used.map((u, i) => ({ label: `S${i + 1}`, title: u.title, source: u.source })),
    };
  } catch {
    return { failed:true, system: '', sources: [], profile: null, warning: 'Konteks RAG belum dapat disiapkan. Periksa koneksi dan coba lagi.' };
  }
}
