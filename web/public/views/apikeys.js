import { h, header, icon, toast, pageIntro, emptyState, escapeHtml } from '../ui.js';
import { listRegisteredProviders, removeProvider } from '../ai.js';
import { listCredentialSlots, removeCredentialSlot } from '../credentials.js';
import { botFace, faceEditor } from '../bot-face.js';
import { logActivity } from '../db.js';
import { navigate } from '../router.js';
import { openModelPicker, modelLabel } from '../model-picker.js';

export default async function render(root, user) {
  const uid = user.id;
  const el = h(`<div class="page apikeys-page"></div>`);
  el.appendChild(header('Provider & Agent', { back: true }));
  el.appendChild(pageIntro('Tim AI pilihanmu.', 'Hubungkan provider dan agent, lalu gunakan langsung di Chat.', { label: 'KONEKSI AI' }));

  const addRow = h('<div class="row" style="gap:10px;margin:16px 0;"></div>');
  const addProviderBtn = h(`
    <button class="btn btn-primary" style="flex:1;">
      <span aria-hidden="true">+</span> Provider AI
    </button>
  `);
  addProviderBtn.onclick = () => navigate('/settings/add-api-key?type=provider');
  const addAgentBtn = h(`
    <button class="btn btn-outline" style="flex:1;">
      <span aria-hidden="true">+</span> Agent
    </button>
  `);
  addAgentBtn.onclick = () => navigate('/settings/add-api-key?type=agent');
  addRow.appendChild(addProviderBtn);
  addRow.appendChild(addAgentBtn);
  el.appendChild(addRow);

  const listEl = h('<div class="list"></div>');
  el.appendChild(listEl);
  root.appendChild(el);

  async function renderList() {
    const request = listCredentialSlots();
    const [providers, slots] = await Promise.all([listRegisteredProviders(request), request]);
    listEl.innerHTML = '';
    if (providers.length === 0) {
      listEl.appendChild(
        emptyState('Mulai dengan satu asisten.', 'Pilih Provider AI atau Agent di atas untuk menghubungkan asisten pertamamu.')
      );
      return;
    }
    providers.forEach((p) => {
      const face = botFace(uid,p);
      const card = h(`
        <article class="card provider-entry">
          <div class="provider-entry-heading">
            <span class="feature-icon ${p.type === 'agent' ? 'tone-blue' : ''}" aria-hidden="true">${face.image}</span>
            <div class="provider-entry-identity">
              <h2 class="item-title">${face.name ? escapeHtml(face.name)+" · " : ""}${escapeHtml(p.label.replace(/\s*\(bawaan\)$/i, ''))}</h2>
              <p class="muted small">${p.type === 'agent' ? 'Agent' : 'Provider chat'}${p.slotCount > 1 ? ` · ${p.slotCount} kunci` : ''}</p>
            </div>
            <span class="pill">${p.shared ? 'Bawaan' : 'Pribadi'}</span>
          </div>
          <p class="provider-entry-note muted small">${p.shared ? 'Dikelola admin · siap digunakan di Chat' : 'Kunci tersimpan di akun Anda'}</p>
          ${!p.shared && ['openai','anthropic','gemini','mastra'].includes(p.format) ? '<button class="provider-model-control" data-model><span class="model-caption">Model</span><span class="current-model"></span><span aria-hidden="true">⌄</span></button>' : ''}
          <div class="provider-entry-actions">
            <button class="btn btn-outline" data-chat>Buka Chat <span aria-hidden="true">↗</span></button>
            ${!p.shared ? `<button class="icon-button" aria-label="Hapus semua kunci ${escapeHtml(p.label)}" data-remove>${icon('trash')}</button>` : ''}
          </div>
        </article>
      `);
      if (!p.shared) {
        const editor = faceEditor(uid,p.id);
        const save = h('<button type="button" class="btn btn-outline">Simpan karakter</button>');
        save.onclick = async () => {
          try { editor.save(); await renderList(); toast('Karakter diperbarui.'); }
          catch { toast('Karakter belum bisa disimpan di perangkat ini.'); }
        };
        editor.box.append(save);
        card.append(editor.box);
      }
      const modelButton = card.querySelector('[data-model]');
      if (modelButton) {
        card.querySelector('.current-model').textContent = modelLabel(p);
        modelButton.onclick = async () => {
          if (await openModelPicker(p)) card.querySelector('.current-model').textContent = modelLabel(p);
        };
      }
      card.querySelector('[data-chat]').onclick = () => navigate(`/chat?provider=${encodeURIComponent(p.id)}`);
      const remove = card.querySelector('[data-remove]');
      if (remove) remove.onclick = async () => {
        remove.disabled = true;
        try {
        await removeProvider(p.id);
        await logActivity({ category: 'AI', title: 'API diputus', subtitle: p.label, badge: 'Info' });
        toast(`${p.label} dihapus.`);
        await renderList();
        } catch (error) { toast(error.message); remove.disabled = false; }
      };

      // Multiple key slots behind this one provider — list each inside the
      // same card (not a separate block) so a single slot (e.g. a dead key)
      // can be removed without disconnecting the rest.
      const providerSlots = slots.filter((s) => s.id === p.id);
      if (providerSlots.length > 1) {
        const slotSection = h('<div class="slot-section"></div>');
        slotSection.appendChild(h('<p class="slot-section-label">Kunci tersimpan — otomatis bergantian saat salah satu kena limit</p>'));
        providerSlots.forEach((slot) => {
          const slotRow = h(`
            <div class="slot-row">
              <span class="slot-dot" aria-hidden="true"></span>
              <span class="grow">${escapeHtml(slot.label)}</span>
              <button class="icon-button" aria-label="Hapus kunci ${escapeHtml(slot.label)}" data-remove-slot>${icon('trash')}</button>
            </div>
          `);
          slotRow.querySelector('[data-remove-slot]').onclick = async () => {
            await removeCredentialSlot(slot.slotId);
            await logActivity({ category: 'AI', title: 'Slot kunci dihapus', subtitle: slot.label, badge: 'Info' });
            toast(`Kunci "${slot.label}" dihapus.`);
            renderList();
          };
          slotSection.appendChild(slotRow);
        });
        card.appendChild(slotSection);
      }

      listEl.appendChild(card);
    });
  }

  listEl.textContent = 'Memuat koneksi…';
  renderList().catch(() => { listEl.textContent = 'Koneksi belum dapat dimuat.'; });

  el.appendChild(
    h(`
    <p class="helper-note">
      Provider dan agent yang terhubung akan tersedia di pilihan asisten pada halaman Chat.
    </p>
  `)
  );
}
