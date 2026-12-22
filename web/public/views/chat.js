import { h, icon, emptyState, toast } from '../ui.js';
import { sendChat, listRegisteredProviders, getAgentSkills } from '../ai.js';
import { saveMessage, loadMessages, getLatestSessionId, clearConversation } from '../chat-history.js';
import { sb, logActivity } from '../db.js';
import { navigate } from '../router.js';
import { openModelPicker, modelLabel } from '../model-picker.js';
import { Native } from '../bridge.js';
import { cachedWorkspaceMode } from '../workspace-mode.js';
import { programming, blockedReply, REPLY_STYLE, MEDICAL_LIMIT, prepareMessages } from '../chat-policy.js';
import { botFace } from '../bot-face.js';
import { groupPicker, teamRole, teamError } from '../chat-groups.js';
import { chatExtras } from '../chat-extras.js';
import { skillsFor, providerSkills } from '../skills.js';
import { showChatProgress } from '../chat-progress.js';
import { ragForMessage, listProfiles, getPrefs, setEnabled, setActive } from '../rag.js';
import { activeMcpTools, callMcpTool } from '../mcp.js';
import { extractAgentAction, looksLikeTranscript, chooseTranscriptAction } from '../agent-actions.js';

// Telegram-style skill commands: type "/" as the first character, or tap
// the skill button next to the input, to get the same picker. What it lists
// follows the selected provider (see skills.js).

// One picker, everything equal: every provider (ChatGPT, Gemini, ...) and
// agent (Hermes, OpenClaw, ...) the user has connected sits in the same
// chip row — pick whichever, there's no separate "agent menu" to dig
// through first.
// Chat state lives at module level, not inside render(): the router disposes
// this view whenever the user switches menu, which used to throw away the
// open conversation and orphan any reply still on its way. The request itself
// keeps running (nothing aborts it), so its result lands in this shared list
// and is simply shown the next time Chat is opened.
function newState() { return {
  messages: new Map(), // entry.id -> bubbles of the open session
  session: new Map(), // entry.id -> open session id
  inflight: new Map(), // entry.id -> Promise of the reply being fetched
  startedAt: new Map(), // Waktu asli dipertahankan saat pengguna berpindah menu.
  aborts: new Map(), // entry.id -> { cancelled: boolean }
  lastEntryId: null,
}; }
let cache;

export default async function render(root) {
  const sessionUser = async () => (await sb.auth.getSession()).data.session?.user?.id;
  const uid = await sessionUser();
  const medical = cachedWorkspaceMode() === 'medis';
  if (cache?.uid !== uid || cache?.medical !== medical) {
    cache?.state.aborts.forEach(task => { task.cancelled = true; });
    cache = { uid, medical, state:newState() };
  }
  const shared = cache.state;
  const allowedSkill = s => (!entry?.members || ['/terjemah','/ringkas','/jelaskan','/help','/skills'].includes(s.cmd))
    && (!medical || (s.cmd !== '/mcp' && !programming(s.cmd || '/' + s.name) && !/code|terminal|shell|programming/i.test(s.name || '')));
  let entry = null;
  let sending = false;
  let loading = true;
  let providers = [];
  let disposed = false;
  let clearProgress = () => {};

  const messagesByEntry = shared.messages;
  const systemPromptByEntry = new Map();
  // Which session (conversation thread) is currently open per provider —
  // "Sesi Baru" swaps this to a fresh id without touching the old thread,
  // which stays reachable from the History screen.
  const sessionIdByEntry = shared.session;
  // Agent-reported toolsets from the A2A discovery card (GET
  // .well-known/agent.json) — shown in the "/" palette so the user knows
  // what the agent can actually do, since it uses these tools on its own
  // when it decides to, not via a local command (see getAgentSkills's note).
  const agentSkillsByEntry = new Map();
  let skillMenuQuery = null;
  // Per-provider set of enabled toggle skills (e.g. 'search' for Gemini).
  const toolsByEntry = new Map();
  const activeTools = (e) => [...(toolsByEntry.get(e.id) || [])].filter((t) => providerSkills(e).some((s) => s.toggle === t));

  const el = h(`
    <div class="page chat-page">
      <div class="topbar">
        <h1 id="chat-title">Chat</h1>
        <div class="row" style="gap:8px;flex-shrink:0;">
          <button class="icon-button" id="team-btn" aria-label="Buat atau pilih tim bot" title="Tim bot">${icon('users')}</button>
          <button class="icon-button" id="new-session" aria-label="Sesi baru">${icon('edit')}</button>
          <button class="icon-button" id="chat-history" aria-label="Riwayat chat">${icon('clock')}</button>
          <button class="icon-button" id="manage-provider" aria-label="Kelola asisten">${icon('layers')}</button>
        </div>
      </div>
      <div id="picker" class="tabs"></div>
      <button id="chat-model" class="provider-model-control chat-model" hidden><span class="model-caption">Pilih model</span><span class="current-model"></span><span aria-hidden="true">⌄</span></button>
      <a id="direct-session-link" class="direct-session-link" hidden target="_blank" rel="noopener">Agent minta persetujuan langsung? Buka sesi Telegram ↗</a>
      <p id="model-notice" class="model-notice" role="status" aria-live="polite" hidden></p>
      <div id="messages" class="chat-scroll" role="log" aria-label="Pesan" aria-live="polite"></div>
      <div id="skill-menu" class="skill-menu hidden"></div>
      <div class="rag-bar" role="group" aria-label="Basis pengetahuan">
        <select id="rag-profile" aria-label="Profil RAG"></select>
        <button id="rag-manage" class="rag-manage" type="button" aria-label="Lihat isi basis pengetahuan">Lihat isi</button>
      </div>
      <div id="chat-context" hidden>
        <button type="button" id="review-file" aria-label="Tinjau lampiran"></button>
        <button type="button" id="clear-file" aria-label="Hapus lampiran">×</button>
      </div>
      <div class="chat-input-row">
        <button id="chat-add" class="icon-btn" aria-label="Tambah lampiran" disabled>+</button>
        <button id="skill-btn" class="icon-btn" aria-label="Skills">/</button>
        <textarea id="input" aria-label="Pesan" rows="1" placeholder="Tulis pesan…" enterkeyhint="enter"></textarea>
        <button id="send" class="send-btn" aria-label="Kirim pesan">&#8594;</button>
      </div>
    </div>
  `);
  root.appendChild(el);
  el.querySelector('#manage-provider').onclick = () => navigate('/settings/apikeys');
  el.querySelector('#chat-history').onclick = () => navigate('/history');
  el.querySelector('#new-session').onclick = () => startNewSession();
  const ragSelect = el.querySelector('#rag-profile');
  el.querySelector('#rag-manage').onclick = () => navigate('/settings/rag');
  (async () => {
    const [profiles, prefs] = await Promise.all([listProfiles(), getPrefs()]);
    ragSelect.innerHTML = '<option value="__off">RAG mati</option>'
      + profiles.map((p) => `<option value="${escapeHtml(p.id)}">RAG · ${escapeHtml(p.name)}</option>`).join('');
    ragSelect.value = prefs.enabled ? (profiles.some((p) => p.id === prefs.active) ? prefs.active : profiles[0].id) : '__off';
    ragSelect.onchange = async () => {
      if (ragSelect.value === '__off') await setEnabled(false);
      else { await setEnabled(true); await setActive(ragSelect.value); }
    };
  })().catch(() => { el.querySelector('.rag-bar').hidden = true; });

  const titleEl = el.querySelector('#chat-title');
  const pickerEl = el.querySelector('#picker');
  const messagesEl = el.querySelector('#messages');
  // Delegated, not per-image: renderMessages() rebuilds messagesEl's whole
  // innerHTML on every send/receive, which would detach a per-image
  // listener immediately — the parent container survives those rebuilds.
  messagesEl.addEventListener('click', (e) => {
    const img = e.target.closest('.chat-image');
    if (img) openImageLightbox(img.src, img.alt);
  });
  const skillMenuEl = el.querySelector('#skill-menu');
  const skillBtnEl = el.querySelector('#skill-btn');
  const newSessionEl = el.querySelector('#new-session');
  const inputEl = el.querySelector('#input');
  const sendEl = el.querySelector('#send');
  const modelEl = el.querySelector('#chat-model');
  const noticeEl = el.querySelector('#model-notice');
  const directSessionEl = el.querySelector('#direct-session-link');
  const extras = chatExtras({ el, uid, medical, input:inputEl, active:()=>entry });
  const groups = groupPicker({ uid, medical, bots:()=>providers, choose:selectEntry,
    forget(id) {
      messagesByEntry.delete(id);
      sessionIdByEntry.delete(id);
      if (entry?.id === id) selectEntry(providers[0]);
      else renderPicker();
    },
  });
  const teamButton = el.querySelector('#team-btn');
  teamButton.onclick = groups.open;
  function fitInput() {
    inputEl.style.height = 'auto';
    inputEl.style.height = inputEl.scrollHeight + 'px';
  }
  inputEl.addEventListener('input',fitInput);
  modelEl.onclick = async () => {
    if (sending || !entry) return;
    if (await openModelPicker(entry)) {
      noticeEl.hidden = true;
      updateModel();
    }
  };

  // No model-selection concept for self-hosted agent formats (a2a/openclaw)
  // — they don't expose a model list the way a provider API does.
  const NO_MODEL_FORMATS = new Set(['openclaw', 'a2a', 'hermes-api']);

  function updateModel() {
    modelEl.hidden = !entry || !!entry.members || entry.shared || NO_MODEL_FORMATS.has(entry.format) || ['mastra-agent', 'agentic', 'openclaw-http'].includes(entry.format);
    if (entry) modelEl.querySelector('.current-model').textContent = modelLabel(entry);
    modelEl.disabled = loading || sending;
    sendEl.disabled = loading || !entry;
    ragSelect.disabled = sending;
    el.querySelector('#chat-add').disabled = loading || !entry || sending;
    teamButton.disabled = loading || sending;
    el.querySelectorAll('#chat-context button').forEach(button => { button.disabled = sending; });
    sendEl.innerHTML = sending ? '&#9632;' : '&#8594;';
    sendEl.setAttribute('aria-label', sending ? 'Hentikan jawaban' : 'Kirim pesan');
    sendEl.title = sending ? 'Hentikan' : 'Kirim';
    skillBtnEl.disabled = loading || sending || !entry;
    newSessionEl.disabled = loading || sending || !entry;
    pickerEl.querySelectorAll('button').forEach((b) => { b.disabled = loading || sending; });
    // 'model' is repurposed to hold this optional link for self-hosted
    // agents (see add-api-key.js) — shown so the user has a one-tap way to
    // the real direct session an agent might ask for (e.g. Hermes Agent
    // refusing a sensitive action requested over A2A, which it deliberately
    // never trusts, and asking for approval "in your direct session"
    // instead — there's no way to grant that through A2A itself).
    directSessionEl.hidden = !entry || !NO_MODEL_FORMATS.has(entry.format) || !entry.model;
    if (entry?.model) directSessionEl.href = entry.model;
  }

  function hideSkillMenu() {
    skillMenuQuery = null;
    skillMenuEl.classList.add('hidden');
    skillMenuEl.innerHTML = '';
  }

  function showSkillMenu(filterText) {
    skillMenuQuery = filterText || '/';
    const q = (skillMenuQuery || '/').toLowerCase();
    const common = skillsFor(null).filter(allowedSkill).filter((s) => s.cmd.startsWith(q));
    const own = providerSkills(entry).filter(allowedSkill).filter((s) => s.cmd.startsWith(q));
    const agentSkills = (entry ? agentSkillsByEntry.get(entry.id) || [] : [])
      .filter(allowedSkill).filter((s) => `/${s.name}`.toLowerCase().startsWith(q));
    if (common.length === 0 && own.length === 0 && agentSkills.length === 0) {
      hideSkillMenu();
      return;
    }
    skillMenuEl.innerHTML = '';
    const heading = (text) => skillMenuEl.appendChild(h(`<div class="skill-menu-heading">${escapeHtml(text)}</div>`));

    // Provider-specific first: it's the part that differs per provider, and
    // the menu scrolls, so it must not sit below the shared commands.
    if (own.length > 0) heading(`Khusus ${entry.label}`);
    for (const s of own) skillMenuEl.appendChild(localSkillRow(s));

    if (agentSkills.length > 0) {
      heading(`Kemampuan ${entry.label}`);
      for (const s of agentSkills) {
        const row = h(`
          <button class="skill-item">
            <span class="skill-cmd">/${escapeHtml(s.name)}</span>
            <span class="skill-label">${escapeHtml(s.description || '')}</span>
          </button>
        `);
        // A real command, not a draft sentence: inserts "/web " and the
        // user just types their request after it, same as /system — the
        // whole thing (slash included) is sent straight to the agent as
        // the message, which already understands it in plain language
        // (see send()'s localCmd check: anything not matching a local
        // command just passes through as-is).
        row.onclick = () => {
          inputEl.value = `/${s.name} `;
          hideSkillMenu();
          inputEl.focus();
        };
        skillMenuEl.appendChild(row);
      }
    }

    if (common.length > 0) {
      if (own.length > 0 || agentSkills.length > 0) heading('Umum');
      for (const s of common) skillMenuEl.appendChild(localSkillRow(s));
    }
    skillMenuEl.classList.remove('hidden');
  }

  function localSkillRow(s) {
    const on = s.toggle && (toolsByEntry.get(entry.id) || new Set()).has(s.toggle);
    const row = h(`
      <button class="skill-item" ${s.toggle ? `data-toggle="${s.toggle}" aria-pressed="${on ? 'true' : 'false'}"` : ''}>
        <span class="skill-cmd">${s.cmd}</span>
        <span class="skill-label">${s.label}${s.toggle ? (on ? ' — AKTIF' : ' — mati') : ''}</span>
      </button>
    `);
    row.onclick = () => {
      inputEl.value = s.needsArgs ? `${s.cmd} ` : s.cmd;
      inputEl.focus();
      if (!s.needsArgs) {
        hideSkillMenu();
        send();
      } else {
        showSkillMenu(s.cmd);
      }
    };
    return row;
  }

  /** Fetches and caches this provider's A2A toolset list (if it has one)
   * the first time it's opened — a no-op for non-A2A entries. Re-renders an
   * open skill menu once it resolves, since the first open right after
   * connecting won't have it cached yet. */
  async function prefetchAgentSkills(target, force = false) {
    if (!['a2a', 'mastra', 'mastra-agent', 'agentic'].includes(target.format) || (!force && agentSkillsByEntry.has(target.id))) return;
    try {
      const skills = await getAgentSkills(target);
      if (disposed) return;
      const reserved = new Set(skillsFor(target).map(s => s.cmd));
      agentSkillsByEntry.set(target.id, skills.filter(s => /^[\w-]+$/.test(s.name)
        && !reserved.has('/'+s.name.toLowerCase())));
      if (force && entry?.id === target.id) noticeEl.hidden = true;
      if (skillMenuQuery !== null && entry?.id === target.id) showSkillMenu(skillMenuQuery);
      return true;
    } catch (error) {
      agentSkillsByEntry.delete(target.id);
      if (!disposed && entry?.id === target.id) {
        noticeEl.hidden = false;
        noticeEl.textContent = `${error.message} Ketik /skills untuk mencoba lagi.`;
      }
      return false;
    }
  }

  skillBtnEl.onclick = () => {
    if (!skillMenuEl.classList.contains('hidden')) {
      hideSkillMenu();
      return;
    }
    inputEl.value = '/';
    inputEl.focus();
    showSkillMenu('/');
  };

  inputEl.addEventListener('input', () => {
    if (inputEl.value.startsWith('/')) showSkillMenu(inputEl.value.split(' ')[0]);
    else hideSkillMenu();
  });

  async function loadPicker(preferredId, preferredSessionId) {
    providers = await listRegisteredProviders();
    if (preferredId) entry = providers.find((p) => p.id === preferredId) || null;
    if (!entry && shared.lastEntryId) entry = [...providers,...groups.list()].find((p) => p.id === shared.lastEntryId) || null;
    if (!entry && providers.length > 0) entry = providers[0];
    renderPicker();
    if (entry) {
      if (preferredSessionId && entry.id === preferredId && sessionIdByEntry.get(entry.id) !== preferredSessionId) {
        // Opened a specific past session from History: drop the cached thread.
        sessionIdByEntry.set(entry.id, preferredSessionId);
        messagesByEntry.delete(entry.id);
      }
      shared.lastEntryId = entry.id;
      await hydrateMessages(entry);
    }
  }

  function renderPicker() {
    pickerEl.innerHTML = '';

    if (providers.length === 0) {
      const emptyProvider = h(`
        <button class="chip" style="background:var(--accent-tint);color:var(--accent-ink);">
          + Hubungkan Provider AI
        </button>
      `);
      emptyProvider.onclick = () => navigate('/settings/add-api-key?type=provider');
      const emptyAgent = h(`
        <button class="chip" style="background:var(--ok-tint);color:var(--ok);">
          + Hubungkan Agent
        </button>
      `);
      emptyAgent.onclick = () => navigate('/settings/add-api-key?type=agent');
      pickerEl.appendChild(emptyProvider);
      pickerEl.appendChild(emptyAgent);
      return;
    }

    for (const p of [...groups.list(),...providers]) {
      const active = entry?.id === p.id;
      const face = botFace(uid,p);
      const image = p.members ? '<span class="team-faces">'+p.members.map(t=>botFace(uid,t).image).join('')+'</span>' : face.image;
      const chip = h(`
        <button class="chip ${active ? 'active' : ''}">
          ${image}<span>${escapeHtml(face.name || p.label)}</span>
        </button>
      `);
      chip.setAttribute('aria-pressed',String(active));
      chip.onclick = () => { if (!active) selectEntry(p); };
      pickerEl.appendChild(chip);
    }

    pickerEl.querySelector('[aria-pressed="true"]')?.scrollIntoView({block:'nearest',inline:'nearest'});
    updateModel();
  }

  async function selectEntry(next) {
    if (sending) return;
    if (!next.members) extras.reset();
    hideSkillMenu();
    entry = next;
    loading = true;
    shared.lastEntryId = next.id;
    noticeEl.hidden = true;
    renderPicker();
    if (inputEl.value.trim() === '/') inputEl.value = '';
    messagesEl.textContent = 'Memuat obrolan…';
    try { await hydrateMessages(next); }
    catch {
      if (disposed || entry !== next) return;
      messagesEl.textContent = 'Obrolan belum dapat dimuat. Pilih bot lain atau buka kembali chat.';
      pickerEl.querySelectorAll('button').forEach(b=>{ b.disabled = false; });
      return;
    }
    loading = false;
    if (disposed || entry !== next) return;
    watchInflight(next);
    updateModel();
    renderMessages();
  }

  /** Loads this provider's current session from Supabase the first time
   * it's opened in this page instance (messagesByEntry is otherwise just
   * an in-memory cache so re-selecting an already-open entry doesn't
   * re-fetch). Picks up the most recent session if one exists, or mints a
   * fresh session id for a provider that's never been chatted with yet. */
  async function hydrateMessages(target) {
    if (target.members) {
      if (!messagesByEntry.has(target.id)) {
        const names = target.members.map((t,i)=>(botFace(uid,t).name || t.label)+' · '+teamRole(t,i).title);
        messagesByEntry.set(target.id,[{ text:target.label+'\n'+names.join('\n')+'\nKetua menyatukan jawaban tim. Setiap pertanyaan dikirim terpisah.', fromMe:false, local:true }]);
      }
      return;
    }
    prefetchAgentSkills(target);
    if (messagesByEntry.has(target.id)) return;
    let sessionId = sessionIdByEntry.get(target.id);
    if (!sessionId) {
      sessionId = (await getLatestSessionId(target.id)) || crypto.randomUUID();
      if (disposed) return;
      sessionIdByEntry.set(target.id, sessionId);
    }
    const saved = await loadMessages(target.id, sessionId);
    if (disposed) return;
    messagesByEntry.set(
      target.id,
      saved.length > 0
        ? saved
        : [{ text: `Hai! Kamu terhubung ke ${target.label}. Tanyakan apa saja.`, fromMe: false, local: true }]
    );
  }

  /** Starts a fresh conversation thread for the active provider — the old
   * thread isn't deleted, just no longer the one shown here; it stays
   * reachable from the History screen. */
  function startNewSession() {
    if (sending || !entry) return;
    extras.reset();
    sessionIdByEntry.set(entry.id, crypto.randomUUID());
    messagesByEntry.set(entry.id, [
      { text: `Sesi baru dengan ${entry.label} dimulai.`, fromMe: false, local: true },
    ]);
    noticeEl.hidden = true;
    renderMessages();
  }

  function guessImageFilename(src) {
    const stamp = new Date().toISOString().replace(/[:.]/g, '-');
    const dataMatch = src.match(/^data:image\/([a-zA-Z0-9+.-]+);base64,/);
    if (dataMatch) {
      const ext = dataMatch[1] === 'jpeg' ? 'jpg' : dataMatch[1].replace(/[^a-z0-9]/gi, '');
      return `ai-hub-image-${stamp}.${ext || 'png'}`;
    }
    try {
      const pathExt = new URL(src).pathname.match(/\.([a-zA-Z0-9]+)$/)?.[1];
      if (pathExt && /^(png|jpe?g|gif|webp|bmp)$/i.test(pathExt)) return `ai-hub-image-${stamp}.${pathExt}`;
    } catch {
      /* not a parseable absolute URL — fall through to the default */
    }
    return `ai-hub-image-${stamp}.png`;
  }

  async function downloadImage(src) {
    const filename = guessImageFilename(src);
    if (Native.attached) {
      const payload = src.startsWith('data:') ? { dataUrl: src, filename } : { url: src, filename };
      const result = await Native.saveImage(payload);
      if (result?.ok) toast('Gambar disimpan — pilih tujuan di menu share.');
      else toast(result?.message || 'Gagal menyimpan gambar.');
      return;
    }
    // Plain-browser dev preview: a real <a download> works directly for
    // data: URIs; for a cross-origin https image it may just open a new
    // tab instead (no native share sheet to fall back to here), same class
    // of browser-only limitation as other web-only fallbacks in this app.
    const a = document.createElement('a');
    a.href = src;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
  }

  function openImageLightbox(src, alt) {
    const overlay = h(`
      <div class="image-lightbox" role="dialog" aria-modal="true">
        <button type="button" class="image-lightbox-close" aria-label="Tutup">${icon('close')}</button>
        <img src="${src}" alt="${escapeAttr(alt || '')}" />
        <button type="button" class="image-lightbox-download">${icon('download')}<span>Unduh</span></button>
      </div>
    `);
    const close = () => {
      overlay.remove();
      document.removeEventListener('keydown', onKey);
    };
    const onKey = (e) => {
      if (e.key === 'Escape') close();
    };
    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) close();
    });
    overlay.querySelector('.image-lightbox-close').onclick = close;
    overlay.querySelector('.image-lightbox-download').onclick = () => downloadImage(src);
    document.addEventListener('keydown', onKey);
    document.body.appendChild(overlay);
  }

  function bubble(text, fromMe, { isError = false, ragSources = [], ragProfile = '', author = entry, local = false, privateTurn = false, contributions = [] } = {}) {
    const cls = fromMe ? 'me' : isError ? 'them error' : 'them';
    // Agent/AI replies often come back as literal Markdown (**bold**, "- "
    // bullets) — an LLM writing for a chat UI, not knowing this one didn't
    // render it, so it shows as raw asterisks. User's own messages don't
    // need this (they rarely type Markdown on purpose), kept as plain
    // escaped text.
    const content = fromMe ? escapeHtml(text) : formatMarkdownLite(text);
    // Rujukan RAG ditampilkan terpisah (tidak ikut tersimpan/dikirim ulang) agar bisa diaudit.
    const refs = ragSources.length
      ? `<details class="rag-refs"><summary>${ragSources.length} rujukan · ${escapeHtml(ragProfile)}</summary>${ragSources.map(r =>
        `<div title="${escapeAttr(r.source ?? '')}">[${escapeHtml(r.label)}] ${escapeHtml(r.title)}</div>`).join('')}</details>`
      : '';
    const face = botFace(uid,author);
    const byline = !fromMe && !isError && (!local || privateTurn)
      ? `<strong class="tag">${face.image} ${escapeHtml(face.name || author.label)}${contributions.length ? ' · Ketua' : ''}</strong>` : '';
    const note = privateTurn && fromMe ? '<small class="rag-refs">Pesan terpisah · tidak disimpan di riwayat NAWALA</small>' : '';
    const ragNote = ragProfile && !refs ? `<small class="rag-refs">Tidak ada rujukan yang cocok di ${escapeHtml(ragProfile)}.</small>` : '';
    const node = h(`<div class="bubble ${cls}">${byline}<span>${content}</span>${refs}${ragNote}${note}</div>`);
    if (!fromMe && !isError && (!local || privateTurn)) {
      node.style.setProperty('--bot-light',face.light);
      node.style.setProperty('--bot-dark',face.dark);
    }
    if (contributions.length) {
      // Masukan tetap terlihat terpisah dari sintesis dan tidak ikut riwayat.
      const notes = h('<div class="team-notes"></div>');
      for (const { peer, role, opinion, reason } of contributions) {
        const avatar = botFace(uid,peer);
        const item = opinion
          ? h('<details><summary>'+avatar.image+'<span></span></summary><p></p></details>')
          : h('<div class="team-status"><span></span><p></p></div>');
        item.style.setProperty('--bot-light',avatar.light);
        item.style.setProperty('--bot-dark',avatar.dark);
        item.querySelector('span').textContent = (avatar.name || peer.label)+' · '+role.title;
        if (opinion) item.querySelector('p').innerHTML = formatMarkdownLite(opinion, false);
        else item.querySelector('p').textContent = reason;
        notes.append(item);
      }
      node.append(notes);
    }
    return node;
  }

  function escapeHtml(s) {
    const d = document.createElement('div');
    d.textContent = s;
    return d.innerHTML;
  }

  // escapeHtml's textContent/innerHTML round-trip only escapes &, <, > —
  // correct for text *content*, but " stays literal, which is exactly the
  // character that breaks out of a quoted HTML attribute. Needed wherever a
  // value lands inside src="..."/alt="..." rather than between tags.
  function escapeAttr(s) {
    return String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  // For text that already went through escapeHtml (so &/</> are already
  // entities) and now additionally needs to land inside an attribute —
  // escapeAttr here would double-escape the &; this only adds the one
  // thing escapeHtml's text-content escaping doesn't cover.
  function escapeQuotesOnly(s) {
    return String(s).replace(/"/g, '&quot;');
  }

  /** Just enough Markdown to stop raw '**'/'- '/'![]()' showing up literally
   * in a chat bubble — not a full renderer. Escapes first, then only turns
   * already-escaped text into **bold**, "- "/"* " bullets into "• ", and
   * ![alt](url) into a real <img>, so there's no way for the source text to
   * inject real HTML — the image URL itself is re-validated against a
   * strict allowlist (see IMAGE_URL_RE) rather than trusted just because it
   * survived escapeHtml, since it's about to land inside an attribute
   * rather than text content. Agents (e.g. Hermes computer_use screenshots)
   * send images this way — same Markdown shape as normal LLM replies,
   * just with a data: URI instead of a link. */
  const IMAGE_URL_RE = /^(?:data:image\/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=]+|https:\/\/[A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]+)$/;

  function formatMarkdownLite(text, images = true) {
    // Hanya format tampilan. Kutipan, URL, kode dan transkrip tetap utuh.
    let fenced = false;
    const readable = text.split('\n').map(line => {
      if (/^\s*(?:\x60{3}|~~~)/.test(line)) { fenced = !fenced; return line; }
      if (fenced || /^\s*(?:>|pasien:|perawat:)/i.test(line)) return line;
      return line.replace(/https?:\/\/\S+|\x60[^\x60]*\x60|"[^"]*"|“[^”]*”|^\s*—\s+|[ \t]*(?:—|&mdash;|&#8212;|&#x2014;)[ \t]*/gi,
        (part, offset) => {
          if (/^(?:https?:|\x60|"|“)/i.test(part)) return part;
          const before = line.slice(0,offset);
          const after = line.slice(offset + part.length);
          if (!before) return '• ';
          if (!after) return '';
          if (/\d$/.test(before) && /^\d/.test(after)) return '–';
          if (/[.!?,:]$/.test(before)) return ' ';
          return /^(?:\d+[.)]\s+|[-*]\s+)/.test(before) ? ': ' : ', ';
        });
    }).join('\n');
    let html = escapeHtml(readable);
    html = html.replace(/^#{1,6}[ \t]+(.+)$/gm, '<strong class="reply-heading">$1</strong>');
    html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/(^|\n)[-*]\s+/g, '$1• ');
    html = html.replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g, (match, alt, url) => {
      if (!images || (medical && !url.startsWith('data:')) || !IMAGE_URL_RE.test(url)) return match;
      return `<img src="${url}" alt="${escapeQuotesOnly(alt)}" class="chat-image" loading="lazy" />`;
    });
    // API grounding sources are plain URL lines. Link only whole lines so
    // URLs inside an already-rendered image attribute cannot become HTML.
    html = html.replace(/^(https?:\/\/[^\s<>"]+)$/gm, (url) => `<a href="${escapeQuotesOnly(url)}" target="_blank" rel="noopener noreferrer">${url}</a>`);
    return html;
  }

  function renderMessages(focusReply = false) {
    clearProgress();
    clearProgress = () => {};
    messagesEl.innerHTML = '';
    if (!entry) {
      const welcome = emptyState('Ide bagus dimulai dari obrolan.', 'Hubungkan provider atau agent di atas, lalu ceritakan apa yang ingin kamu kerjakan.', 'chat');
      welcome.classList.add('chat-welcome');
      const prompts = h('<div class="prompt-grid"></div>');
      for (const [label, prompt, mark] of [
        ['Cari ide', 'Bantu saya mencari ide untuk ', 'spark'],
        ['Susun rencana', 'Bantu saya menyusun rencana untuk ', 'calendar'],
        ['Rapikan tulisan', 'Bantu saya merapikan tulisan berikut: ', 'edit'],
      ]) {
        const button = h(`<button class="prompt-button">${icon(mark)}<span>${label}</span><span aria-hidden="true">↗</span></button>`);
        button.onclick = () => { inputEl.value = prompt; inputEl.focus(); };
        prompts.appendChild(button);
      }
      welcome.appendChild(prompts);
      messagesEl.appendChild(welcome);
      return;
    }
    const list = messagesByEntry.get(entry.id) || [
      { text: `Hai! Kamu terhubung ke ${entry.label}. Tanyakan apa saja.`, fromMe: false, local: true },
    ];
    messagesByEntry.set(entry.id, list);
    list.forEach((m) => messagesEl.appendChild(bubble(m.text, m.fromMe, m)));
    if (sending) clearProgress = showChatProgress(messagesEl, {
      provider: entry.label,
      face: botFace(uid,entry.members?.[0] || entry),
      startedAt: shared.startedAt.get(entry.id) ?? Date.now(),
      onStop: () => stopInflight(entry),
    });
    const last = messagesEl.lastElementChild;
    // Saat balasan panjang tiba, mulai dari judul agar baris pertama tidak terlewat.
    if (focusReply && last?.classList.contains('them')) {
      messagesEl.scrollTop += last.getBoundingClientRect().top - messagesEl.getBoundingClientRect().top - 8;
    } else messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  async function runSkill(text) {
    const [cmd, ...rest] = text.split(' ');
    const arg = rest.join(' ').trim();
    const list = messagesByEntry.get(entry.id) || [];
    messagesByEntry.set(entry.id, list);

    switch (cmd) {
      case '/system': {
        if (!arg) {
          list.push({ text: 'Pakai: /system <instruksi untuk AI>', fromMe: false, isError: true });
          break;
        }
        systemPromptByEntry.set(entry.id, arg);
        list.push({ text: `Instruksi sistem diatur: "${arg}"`, fromMe: false, local: true });
        break;
      }
      case '/clear': {
        list.length = 0;
        clearConversation(entry.id, sessionIdByEntry.get(entry.id));
        break;
      }
      case '/help': {
        const lines = skillsFor(entry).filter(allowedSkill).map((s) => `${s.hint} — ${s.label}`).join('\n');
        const remote = (agentSkillsByEntry.get(entry.id) || []).filter(allowedSkill).map((s) => `/${s.name} <permintaan> — ${s.description || s.name}`).join('\n');
        list.push({ text: `Perintah tersedia untuk ${entry.label}:\n${lines}${remote ? '\n' + remote : ''}\nTools mengikuti dukungan model dan akun provider. Tools berbayar dapat memakai kuota tambahan.`, fromMe: false, local: true });
        break;
      }
      case '/skills': {
        const target = entry;
        const loaded = await prefetchAgentSkills(target, true);
        if (disposed || entry?.id !== target.id) return;
        if (loaded === false) break;
        const own = providerSkills(target).filter(allowedSkill).map((s) => s.cmd);
        const remote = (agentSkillsByEntry.get(target.id) || []).filter(allowedSkill).map((s) => `/${s.name}`);
        const common = ['/ringkas', '/jelaskan', '/terjemah'];
        if (!medical && !target.members) common.push('/mcp');
        const mcpCount = medical || target.members ? 0 : (await activeMcpTools()).length;
        const parts = ['Kemampuan ' + target.label];
        if (own.length) parts.push(`Bawaan ${target.label}: ${own.join(', ')}`);
        if (remote.length) parts.push(`Tool agent: ${remote.join(', ')}`);
        parts.push(`Perintah umum: ${common.join(', ')}`);
        if (mcpCount) parts.push(`MCP aktif: ${mcpCount} tool (ketik /mcp untuk daftar)`);
        list.push({ text: `${parts.join('\n')}\n\nKetuk tombol "/" untuk memilih perintah.`, fromMe: false, local: true });
        break;
      }
      case '/mcp': {
        if (medical && arg) { list.push({ text:MEDICAL_LIMIT, fromMe:false, local:true }); break; }
        if (!arg) {
          const mcpTools = await activeMcpTools();
          list.push({
            text: mcpTools.length
              ? `Tool MCP aktif:\n${mcpTools.map((t) => `• ${t.name} (${t.serverName})${t.description ? ` — ${t.description}` : ''}`).join('\n')}\n\nPakai: /mcp <nama_tool> {"key":"value"}`
              : 'Belum ada tool MCP yang aktif. Hubungkan server MCP di menu Lainnya → Server MCP.',
            fromMe: false,
            local: true,
          });
          break;
        }
        const sp = arg.indexOf(' ');
        const toolName = sp === -1 ? arg : arg.slice(0, sp).trim();
        const rawArgs = sp === -1 ? '' : arg.slice(sp + 1).trim();
        let parsedArgs = {};
        if (rawArgs) {
          try { parsedArgs = JSON.parse(rawArgs); }
          catch { parsedArgs = { input: rawArgs, query: rawArgs }; }
        }
        try {
          const res = await callMcpTool(toolName, parsedArgs);
          list.push({ text: `[MCP · ${res.server} · ${toolName}]\n${res.text}`, fromMe: false, isError: res.isError, local: true });
        } catch (err) {
          list.push({ text: err.message || String(err), fromMe: false, isError: true });
        }
        break;
      }
      case '/ringkas':
      case '/jelaskan':
      case '/terjemah': {
        list.push({ text: `Pakai: ${cmd} <teks atau topik>`, fromMe: false, isError: true });
        break;
      }
      default: {
        const toggleSkill = providerSkills(entry).find((s) => s.cmd === cmd && s.toggle);
        if (toggleSkill) {
          const set = toolsByEntry.get(entry.id) || new Set();
          toolsByEntry.set(entry.id, set);
          const nowOn = !set.has(toggleSkill.toggle);
          if (nowOn) set.add(toggleSkill.toggle); else set.delete(toggleSkill.toggle);
          list.push({ text: `${toggleSkill.label}: ${nowOn ? 'AKTIF' : 'dimatikan'} untuk ${entry.label}.`, fromMe: false, local: true });
          break;
        }
        list.push({ text: `Perintah tidak dikenal: ${cmd}. Ketik /help untuk daftar perintah.`, fromMe: false, isError: true });
      }
    }
    renderMessages();
  }

  async function send() {
    let text = inputEl.value.trim();
    if (!text || loading || sending || !entry) return;
    const [leader,...team] = entry.members || [entry];
    const attachment = extras.get();
    const privateTurn = !!(team.length || attachment);
    if (medical && (programming(text) || programming(attachment) || /^\/mcp\b/i.test(text))) {
      const thread = messagesByEntry.get(entry.id);
      hideSkillMenu();
      thread?.push({ text:MEDICAL_LIMIT, fromMe:false, local:true });
      renderMessages();
      return;
    }
    hideSkillMenu();
    const command = text.match(/^\/([\w-]+)(?:\s+|$)/)?.[0].trim();
    const local = skillsFor(entry).filter(allowedSkill).find(s => s.cmd === command);
    const remote = (agentSkillsByEntry.get(entry.id) || []).filter(allowedSkill).find(s => '/'+s.name === command);
    if (command && !local && !remote) {
      toast('Perintah belum tersedia untuk '+entry.label+'. Buka / untuk melihat pilihan.');
      showSkillMenu('/');
      return;
    }
    const argument = command ? text.slice(command.length).trim() : '';
    if (local?.needsArgs && !argument) {
      toast(local.hint);
      inputEl.focus();
      return;
    }
    const greeting = !attachment && /^(?:halo+|hai+|hi+|hello+|selamat (?:pagi|siang|sore|malam)|assalamualaikum)[\s!,.?]*$/i.test(text);
    const translation = command === '/terjemah' || (!command && /^(?:tolong\s+)?(?:terjemah(?:kan|in)?|translate)\s+\S/i.test(text));
    // Transkrip yang ditempel ke agent Mastra: tanya dulu mau diapakan, supaya
    // pengguna tidak menebak apa yang akan dilakukan agent.
    if (!command && !translation && !privateTurn && entry.format === 'mastra-agent' && looksLikeTranscript(text)) {
      const chosen = await chooseTranscriptAction(text);
      if (chosen === null) return; // dibatalkan: teks tetap di kotak pesan
      text = chosen;
    }
    inputEl.value = '';
    fitInput();

    const promptTemplates = {
      '/ringkas': (a) => `Ringkas teks berikut menjadi poin-poin inti yang jelas:\n\n${a}`,
      '/jelaskan': (a) => `Jelaskan topik berikut dengan bahasa yang sederhana dan mudah dipahami:\n\n${a}`,
      '/terjemah': (a) => `Terjemahkan teks berikut (jika bahasa Inggris ke Indonesia, jika bahasa Indonesia ke Inggris) secara alami:\n\n${a}`,
    };
    if (local && promptTemplates[command]) {
      text = promptTemplates[command](argument);
    } else if (local) {
      if (privateTurn && !['/help','/skills'].includes(command)) {
        toast('Gunakan pertanyaan biasa atau pilih /ringkas, /jelaskan atau /terjemah.');
        inputEl.value = text;
        return;
      }
      runSkill(command + (argument ? ' '+argument : ''));
      return;
    }

    if (privateTurn && JSON.stringify(attachment).length + text.length > 15500 - team.length * 1700) {
      inputEl.value = text;
      toast('Persingkat pertanyaan atau lampiran agar ada ruang untuk jawaban tim.');
      return;
    }
    const list = messagesByEntry.get(entry.id) || [];
    const requestEntry = entry;
    const sessionId = sessionIdByEntry.get(requestEntry.id);
    messagesByEntry.set(entry.id, list);
    if (privateTurn && !window.confirm('Kirim pertanyaan' + (attachment ? ' dan teks yang ditinjau' : '') + ' ke ' + [leader,...team].map(t=>t.label).join(', ') + '? Pastikan identitas pasien sudah dihapus. Penyedia dapat menyimpan data.')) {
      inputEl.value = text;
      return;
    }
    extras.reset();
    list.push({ text, fromMe:true, local:privateTurn, privateTurn });
    sending = true;
    const cancelState = { cancelled: false };
    shared.aborts.set(requestEntry.id, cancelState);
    shared.startedAt.set(requestEntry.id, Date.now());
    updateModel();
    renderMessages();
    logActivity({ category: 'AI', title: `Pesan dikirim · ${entry.label}` });

    let contributions = [];
    const task = (async () => {
    try {
      if (!uid || (await sessionUser()) !== uid) return;
      const history = privateTurn || translation ? [{ role:'user', text }] : list.filter((m) => !m.isError && !m.local && (!medical || !programming(m.text))).map((m) => ({ role: m.fromMe ? 'user' : 'assistant', text: m.text }));
      // Cegah pengiriman tanpa batas ruang kerja saat profil tidak dapat dimuat.
      // Pertanyaan lanjutan yang pendek ("lalu dicatat bagaimana?") dicari
      // bersama pertanyaan sebelumnya supaya rujukannya tidak meleset.
      const asked = history.filter((m) => m.role === 'user');
      const ragQuery = text.split(/\s+/).length < 6 && asked.length > 1 ? `${asked[asked.length - 2].text} ${text}` : text;
      const rag = await ragForMessage(ragQuery + (attachment ? ' ' + attachment.slice(0,1200) : ''), { skipRetrieval: translation || greeting });
      if ((cachedWorkspaceMode() === 'medis') !== medical || (await sessionUser()) !== uid) throw new Error('Ruang kerja berubah. Buka ulang chat.');
      if (cancelState.cancelled) return;
      if (rag.warning) toast(rag.warning);
      const messagesFor = (bot, role, advice) => prepareMessages({
        medical, rag, history, attachment, advice, translation, role:[role, greeting && 'Ini hanya sapaan. Jawab ramah dalam satu kalimat pendek. Jangan mengulang riwayat, daftar layanan atau status rujukan.', REPLY_STYLE].filter(Boolean).join(' '),
        custom:systemPromptByEntry.get(bot.id), style:botFace(uid,bot).style === 'Seimbang' ? '' : 'Gaya jawaban: '+botFace(uid,bot).style,
      });
      // Paling banyak dua rekan. Tunggu bersamaan agar latensi tidak dijumlahkan.
      contributions = await Promise.all(team.map(async (peer,i) => {
        const role = teamRole(peer,i+1);
        const instruction = greeting
          ? 'Peran tim: '+role.title+'. Ini hanya sapaan. Beri satu kalimat sambutan singkat tanpa daftar fitur, alat atau batasan.'
          : 'Peran tim: '+role.title+'. '+role.task+' Berikan masukan singkat untuk ketua sesuai permintaan, maksimal 100 kata.';
        try {
          const result = await sendChat(peer,messagesFor(peer,instruction));
          const opinion = (peer.format === 'mastra-agent' ? extractAgentAction(result).text : result).trim();
          if (!opinion) return { peer, role, reason:'Bot tidak mengirim teks jawaban.' };
          if (medical && blockedReply(opinion)) return { peer, role, reason:'Masukan disaring oleh batas pemrograman mode Medis.' };
          return { peer, role, opinion };
        } catch (error) {
          return { peer, role, reason:teamError(error) };
        }
      }));
      if (cancelState.cancelled || (await sessionUser()) !== uid) return;
      const advice = contributions.filter(c=>c.opinion)
        .map(c=>c.role.title+': '+c.opinion.slice(0,1500)).join('\n');
      const messages = messagesFor(leader,team.length ? 'Peran tim: Ketua. '+teamRole(leader,0).task : '',advice);
      if (!privateTurn) saveMessage(requestEntry.id, requestEntry.label, sessionId, 'user', text);
      const reply = await sendChat(leader, messages,
        { tools: privateTurn || translation ? [] : activeTools(requestEntry).filter(t=>!medical || !/code/i.test(t)), onModelChange(result) {
          if (disposed || cancelState.cancelled) return;
          updateModel();
          if (result.changed) {
            noticeEl.hidden = false;
            noticeEl.textContent = result.previousModel
              ? `Model sebelumnya tidak tersedia. Dialihkan ke ${result.model}.${result.persisted ? '' : ' Pilihan baru belum tersimpan; dipakai untuk sesi ini.'}`
              : `Model otomatis: ${result.model}.`;
          }
        },
        onSlotChange(newSlotLabel) {
          if (disposed || cancelState.cancelled) return;
          noticeEl.hidden = false;
          noticeEl.textContent = `Kunci sebelumnya kena limit — otomatis dialihkan ke kunci "${newSlotLabel}".`;
        } }
      );
      if (cancelState.cancelled) return;
      // Penanda navigasi agent Mastra dibuang dari teks, lalu halaman dibuka bila rutenya diizinkan.
      if ((await sessionUser()) !== uid || cancelState.cancelled) return;
      if (medical && blockedReply(reply)) {
        list.push({ text:MEDICAL_LIMIT, fromMe:false, local:true });
        return;
      }
      const action = leader.format === 'mastra-agent' ? extractAgentAction(reply) : { text: reply, route: null };
      list.push({ text: action.text, fromMe: false, author:leader, contributions, local:privateTurn, privateTurn, ragSources: rag.sources, ragProfile: rag.profile?.name });
      if (!privateTurn) saveMessage(requestEntry.id, requestEntry.label, sessionId, 'assistant', action.text);
      if (!privateTurn && !translation && action.route && !disposed && entry?.id === requestEntry.id) {
        navigate(action.route);
      }
    } catch (e) {
      if (cancelState.cancelled) return;
      if (contributions.some(c=>c.opinion) && await sessionUser() === uid && !cancelState.cancelled) {
        list.push({ text:'Ketua belum berhasil menyatukan jawaban. Buka masukan anggota di bawah.', author:leader, contributions, fromMe:false, local:true, privateTurn:true });
        return;
      }
      if (!cancelState.cancelled) list.push({ text: privateTurn ? "Pesan belum terkirim. Periksa panjang lampiran atau koneksi bot." : e.message, fromMe: false, isError: true });
    } finally {
      if (!cancelState.cancelled) {
        shared.inflight.delete(requestEntry.id);
        shared.startedAt.delete(requestEntry.id);
        shared.aborts.delete(requestEntry.id);
      }
    }
    })();
    shared.inflight.set(requestEntry.id, task);
    watchInflight(requestEntry, cancelState);
  }

  function stopInflight(target = entry) {
    if (!target) return;
    const cancelState = shared.aborts.get(target.id);
    if (cancelState) cancelState.cancelled = true;
    shared.inflight.delete(target.id);
    shared.startedAt.delete(target.id);
    shared.aborts.delete(target.id);
    if (entry?.id === target.id) {
      sending = false;
      const list = messagesByEntry.get(target.id) || [];
      list.push({ text: 'Permintaan dihentikan.', fromMe: false, local: true });
      messagesByEntry.set(target.id, list);
      updateModel();
      renderMessages();
    }
  }

  /** Re-renders once the reply for `target` arrives, but only if this view
   * instance is still alive and still showing that provider. A view opened
   * mid-request attaches here too, so the answer appears without retyping. */
  function watchInflight(target, cancelState = shared.aborts.get(target.id)) {
    const task = shared.inflight.get(target.id);
    if (!task) return;
    sending = true;
    task.finally(() => {
      if (disposed || entry?.id !== target.id || cancelState?.cancelled) return;
      sending = false;
      updateModel();
      renderMessages(true);
    });
  }

  // Jangan biarkan tombol Kirim mencuri fokus dari textarea di HP, supaya
  // keyboard tidak turun dulu dan membatalkan/menunda ketukan kirim.
  sendEl.addEventListener('pointerdown', (e) => e.preventDefault());
  sendEl.addEventListener('mousedown', (e) => e.preventDefault());
  sendEl.onclick = () => { if (sending) stopInflight(); else send(); };
  inputEl.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && !matchMedia('(pointer: coarse)').matches) {
      e.preventDefault();
      send();
    }
  });

  const params = new URLSearchParams((location.hash.split('?')[1] || ''));
  updateModel();
  pickerEl.textContent = 'Memuat asisten…';
  async function initialize() {
    await loadPicker(params.get('provider'), params.get('session'));
    if (disposed) return;
    loading = false;
    titleEl.textContent = 'Chat';
    if (entry) watchInflight(entry);
    updateModel();
    renderMessages();
    if (medical && params.get('document')) {
      if (entry) requestAnimationFrame(() => {
        if (!disposed && el.isConnected) extras.edit(params.get('document'));
      });
      else toast('Hubungkan AI atau agen dahulu, lalu pilih dokumentasi melalui tombol +.');
    }
  }
  initialize().catch(() => {
    if (disposed) return;
    pickerEl.replaceChildren();
    messagesEl.textContent = 'Chat belum dapat dimuat. Periksa koneksi dan buka kembali chat.';
  });
  return { dispose() { disposed = true; clearProgress(); } };
}
