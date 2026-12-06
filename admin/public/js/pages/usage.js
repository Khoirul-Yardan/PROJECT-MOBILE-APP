// Pemakaian kunci AI bawaan: hanya jumlah permintaan, tanpa isi percakapan.
import { api, esc, h, pageHead, icon } from '../lib.js';

export default async function usage(root) {
  root.append(pageHead('AI', 'Pemakaian AI', 'Jumlah permintaan lewat kunci bawaan dalam 7 hari terakhir. Hari dihitung menurut UTC (berganti pukul 07.00 WIB). Kunci pribadi pengguna tidak dihitung.',
    `<button class="btn" id="reload">${icon('refresh')} Muat ulang</button>`));
  const body = h('<div><div class="empty">Memuat…</div></div>');
  root.append(body);

  async function load() {
    try {
      const { rows, today } = await api('/usage');
      if (!rows.length) { body.innerHTML = '<div class="card"><p class="muted">Belum ada pemakaian kunci bawaan.</p></div>'; return; }
      const now = rows.filter((r) => r.day === today);
      const total = now.reduce((a, r) => a + r.used, 0);
      body.innerHTML = `<div class="grid stats">
          <div class="stat t-mint"><span class="eyebrow">Permintaan hari ini</span><div class="num">${total}</div></div>
          <div class="stat t-sky"><span class="eyebrow">Pengguna aktif hari ini</span><div class="num">${new Set(now.map((r) => r.email)).size}</div></div>
        </div>
        <div class="table-wrap" style="margin-top:20px"><table><thead><tr><th>Tanggal</th><th>Pengguna</th><th>Kunci</th><th>Dipakai</th><th>Sisa</th></tr></thead><tbody>${rows.map((r) => {
          const left = r.limit === null ? null : Math.max(0, r.limit - r.used);
          return `<tr><td>${esc(r.day)}</td><td>${esc(r.email)}</td><td>${esc(r.label)}</td><td>${esc(r.used)}${r.limit === null ? '' : ` / ${esc(r.limit)}`}</td>
            <td>${left === null ? '—' : left === 0 ? '<span class="pill bad">habis</span>' : esc(left)}</td></tr>`;
        }).join('')}</tbody></table></div>`;
    } catch (e) { body.innerHTML = `<div class="notice bad"><div><b>Gagal memuat</b><p>${esc(e.message)}</p></div></div>`; }
  }
  root.querySelector('#reload').onclick = load;
  await load();
}
