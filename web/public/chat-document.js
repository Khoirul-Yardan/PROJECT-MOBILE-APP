// Hanya selama perpindahan halaman. Tidak ada ID pasien atau teks di URL.
let pending;
export function stageDocument(session, data) {
  pending = { owner:session.perawat_id, id:session.id, data:{...data}, until:Date.now()+60000 };
  const current = pending;
  setTimeout(() => { if (pending === current) pending = null; },60000);
}

export function takeDocument(uid) {
  const doc = pending;
  pending = null;
  return uid && doc?.owner === uid && doc.until >= Date.now() ? doc : null;
}
