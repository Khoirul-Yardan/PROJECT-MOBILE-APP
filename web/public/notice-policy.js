// Identitas jadwal sama untuk banner dari pengaturan dan pengumuman admin.
export const maintenanceNoticeKey = (m) => `maintenance:${JSON.stringify([
  m?.starts_at ?? '', m?.ends_at ?? '', m?.message ?? '', m?.block !== false,
])}`;

export function inNoticeWindow(item, now = Date.now()) {
  const start = item?.starts_at ? Date.parse(item.starts_at) : 0;
  const end = item?.ends_at ? Date.parse(item.ends_at) : Infinity;
  return now >= start && now < end;
}

export function noticeItems(maintenance, announcements, seen, now = Date.now()) {
  const key = maintenanceNoticeKey(maintenance);
  const items = announcements.filter((a) => inNoticeWindow(a, now) && !seen.has(a.id)
    && !(a.kind === 'maintenance' && (maintenance?.enabled === false || seen.has(key))));
  const upcoming = maintenance?.enabled && Date.parse(maintenance.starts_at) > now;
  const active = maintenance?.enabled && inNoticeWindow(maintenance, now);
  if ((upcoming || active) && !seen.has(key) && !items.some((a) => a.kind === 'maintenance')) {
    items.unshift({ id: key, kind: 'maintenance', title: upcoming ? 'Pemeliharaan terjadwal' : 'Pemeliharaan berlangsung',
      body: maintenance.message || 'Layanan sedang dipelihara.', starts_at: maintenance.starts_at, ends_at: maintenance.ends_at });
  }
  return items;
}
