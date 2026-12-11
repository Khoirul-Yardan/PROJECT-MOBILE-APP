import { h, header, pageIntro, escapeHtml, toast } from '../ui.js';
import { listProfiles, getPrefs, setActive, setEnabled, docsForProfile, loadDocuments } from '../rag.js';

export default async function render(root) {
  const el = h('<div class="page rag-page"></div>');
  el.appendChild(header('Basis Pengetahuan', { back: true }));
  el.appendChild(pageIntro(
    'Pilih rujukan untuk Chat.',
    'Rujukan mengikuti ruang kerja Anda. Potongan yang relevan ikut dikirim ke provider pilihan saat Chat.',
    { label: 'RAG', tone: 'intro-lilac' },
  ));
  const body = h('<div class="rag-body"></div>');
  el.appendChild(body);
  root.appendChild(el);

  async function draw() {
    const { warning } = await loadDocuments();
    const [profiles, prefs] = await Promise.all([listProfiles(), getPrefs()]);
    const active = profiles.find((p) => p.id === prefs.active);
    const docs = docsForProfile(active.id);
    const on = (p) => prefs.enabled && p.id === active.id;
    body.innerHTML = `
      ${warning ? `<p class="small" role="status">${escapeHtml(warning)}</p>` : ''}
      <h2 class="section-title">Pilih peran</h2>
      <div class="rag-profiles" role="group" aria-label="Pilih peran">
        ${profiles.map((p) => `<button type="button" class="card tappable rag-profile" data-id="${escapeHtml(p.id)}" aria-pressed="${on(p)}">
          <strong>${escapeHtml(p.name)}</strong><span class="muted small">${escapeHtml(p.description)}</span>
          <span class="rag-pick">${on(p) ? '✓ Dipakai di Chat' : 'Pilih'}</span>
        </button>`).join('')}
      </div>
      ${prefs.enabled ? '' : '<p class="muted small" role="status">RAG sedang dimatikan dari Chat. Pilih salah satu peran untuk menyalakannya.</p>'}
      <h2 class="section-title">Isi rujukan ${escapeHtml(active.name)} (${docs.length} dokumen)</h2>
      <p class="muted small">Ketuk judul untuk membaca isinya.</p>
      ${docs.map((d) => `<details class="card rag-doc"><summary>${escapeHtml(d.title)}</summary><p class="small">${escapeHtml(d.text)}</p><p class="small muted">Sumber: ${escapeHtml(d.source)}</p></details>`).join('')}
    `;
    body.querySelectorAll('.rag-profile').forEach((b) => {
      b.onclick = async () => {
        await setActive(b.dataset.id);
        await setEnabled(true);
        toast('Rujukan dipilih.');
        draw();
      };
    });
  }
  await draw();
}
