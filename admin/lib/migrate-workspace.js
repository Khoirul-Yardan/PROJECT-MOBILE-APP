// Jalankan sekali sebelum web memakai mode yang ditetapkan admin.
// Default hanya menghitung; --apply menyimpan snapshot mode lama secara idempoten.
import { listUsers, getUser, updateUser } from './supabase.js';
import { validMode } from './workspace.js';

const apply = process.argv.includes('--apply');
const counts = { scanned: 0, existing: 0, umum: 0, medis: 0, updated: 0 };
for (let page = 1; ; page++) {
  const { users = [] } = await listUsers(page, 100);
  for (const listed of users) {
    counts.scanned++;
    const user = apply ? await getUser(listed.id) : listed;
    if (validMode(user.app_metadata?.workspace_mode)) { counts.existing++; continue; }
    // Fallback lama adalah medis. Cache lokal tanpa metadata tidak dapat dibaca server.
    const mode = validMode(user.user_metadata?.workspace_mode) ? user.user_metadata.workspace_mode : 'medis';
    counts[mode]++;
    if (apply) {
      await updateUser(user.id, { app_metadata: { ...user.app_metadata, workspace_mode: mode } });
      counts.updated++;
    }
  }
  if (users.length < 100) break;
}
console.log(JSON.stringify({ apply, ...counts }));
