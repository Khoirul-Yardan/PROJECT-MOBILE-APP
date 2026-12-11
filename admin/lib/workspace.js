// Hanya app_metadata (GoTrue admin) yang menentukan ruang kerja aktif.
export const validMode = (mode) => ['umum', 'medis'].includes(mode);
export function workspaceInfo(user) {
  const mode = validMode(user.app_metadata?.workspace_mode) ? user.app_metadata.workspace_mode : 'umum';
  const raw = user.user_metadata?.workspace_request;
  const review = user.app_metadata?.workspace_review;
  const request = raw && validMode(raw.mode) && typeof raw.id === 'string' && raw.id.length <= 80
    ? { id: raw.id, mode: raw.mode, reason: String(raw.reason || '').slice(0, 300),
      requested_at: raw.requested_at, status: review?.id === raw.id ? review.status : 'pending' } : null;
  return { workspace_mode: mode, workspace_request: request };
}

export function workspacePatch(user, body) {
  const info = workspaceInfo(user);
  const request = info.workspace_request;
  const fail = (status, message) => { const e = new Error(message); e.status = status; throw e; };
  if (!['set', 'approve', 'reject'].includes(body.action)) fail(400, 'Tindakan ruang kerja tidak valid');
  if (body.action !== 'set' && (!request || request.status !== 'pending' || request.id !== body.request_id)) {
    fail(409, 'Permintaan sudah berubah atau telah ditinjau. Muat ulang pengguna.');
  }
  const mode = body.action === 'set' ? body.mode : body.action === 'approve' ? request.mode : info.workspace_mode;
  if (!validMode(mode)) fail(400, 'Mode ruang kerja tidak valid');
  const patch = { ...user.app_metadata, workspace_mode: mode };
  if (request?.status === 'pending') patch.workspace_review = {
    id: request.id, status: body.action === 'reject' ? 'rejected' : mode === request.mode ? 'approved' : 'superseded',
    reviewed_at: new Date().toISOString(),
  };
  return patch;
}
