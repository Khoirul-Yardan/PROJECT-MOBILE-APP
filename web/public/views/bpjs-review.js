import { h, header, icon, toast, pageIntro, emptyState, escapeHtml } from '../ui.js';
import {
  fetchNurseBpjsSessions,
  fetchAllBpjsDocuments,
  fetchAllBpjsTranscripts,
  markBpjsSessionSent,
  deleteBpjsSession,
  watchBpjsSessions,
  fetchKomunikasiEvents,
  deleteKomunikasiEvents,
  watchKomunikasi,
} from '../db.js';
import { stageDocument } from '../chat-document.js';
import { navigate } from '../router.js';
import { bindReport, reviewQueue } from '../report-review.js';
import { proposeReport } from '../report-ai.js';
import { sessionDocuments, enrichDraft, guidedDraft, reviewGaps, editableKeys, prefillInterview, prepareSummary } from '../report-draft.js';
import { Native } from '../bridge.js';
import { buildBlocks, toPlainText, comparisonLines, dedupeTranscript, formatDate, SOURCE_MARK, BLANK } from '../dokumen-format.js';
import { reportSheets, reportHtml, SAMPLE_REPORT, patternPeriods } from '../laporan-perawat.js';

const STATUS_LABEL = {
  recording: 'Merekam',
  processing: 'Diproses',
  siap_dikirim: 'Siap Dikirim',
  terkirim: 'Sudah Dikirim',
};

const STATUS_TONE = {
  recording: 'warn',
  processing: 'warn',
  siap_dikirim: 'warn',
  terkirim: 'ok',
};

const KIND = {
  bpjs: { label: 'Bot Dokumentasi Anamnesis', art: 'bot' },
  anamnesis: { label: 'Bot Voice Transkrip', art: 'chat' },
  papan: { label: 'Papan Komunikasi', art: 'providers' },
};

const FILTERS = [
  ['semua', 'Semua'],
  ['bpjs', 'Bot Dokumentasi Anamnesis'],
  ['anamnesis', 'Bot Voice Transkrip'],
  ['papan', 'Papan'],
];

const fmt = (iso) => new Date(iso).toLocaleString('id-ID');
const fmtDay = (iso) => new Date(iso).toLocaleDateString('id-ID');
const fmtTime = (iso) => new Date(iso).toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' });

function describeEvent(ev) {
  const d = ev.detail || {};
  const parts = [d.label || ev.jenis];
  if (d.lokasi) parts.push(`lokasi ${String(d.lokasi).toLowerCase()}`);
  if (d.skala !== undefined && d.skala !== null) parts.push(`skala ${d.skala}/10`);
  return parts.join(', ');
}

// Dokumentasi — satu riwayat yang bisa dicari untuk semua data yang
// disimpan sistem: Bot Dokumentasi Anamnesis, Bot Voice Transkrip, dan Papan Komunikasi.
// Setiap entri menampilkan asal datanya (siapa/apa yang membuatnya: ucapan
// pasien, hasil STT mentah, ringkasan AI, atau pilihan sentuhan) supaya
// perawat bisa memeriksa dari mana tiap isi berasal. Tidak ada review dokter
// di sini: draf diteruskan perawat langsung lewat salin-teks, PDF, atau DOCX.
export default async function render(root) {
  const el = h(`<div class="page bpjs-review-page"></div>`);
  const listPage = h('<div></div>');
  listPage.appendChild(header('Dokumentasi', { back: true }));
  listPage.appendChild(pageIntro('Catatan yang tertata.', 'Cari dan periksa kembali semua data: Bot Dokumentasi Anamnesis, Bot Voice Transkrip, dan Papan Komunikasi.', { art: 'bot', label: 'RIWAYAT & PENCARIAN', tone: 'intro-mint' }));

  const search = h(`<label class="pk-ref" style="margin-bottom:10px;">
    <span class="small muted">Cari (nama/kode pasien, keluhan, isi percakapan, tanggal)</span>
    <input id="doc-search" type="search" placeholder="mis. nyeri perut, TES-01, 15/10" autocomplete="off"/></label>`);
  const filterBar = h('<div class="doc-filters" role="tablist"></div>');
  const summaryEl = h('<p class="muted small" style="margin:6px 0 12px;"></p>');
  const listEl = h('<div class="list"></div>');
  const sampleBtn = h('<button type="button" class="btn btn-outline lap-sample-open">Lihat contoh laporan perawat</button>');
  sampleBtn.onclick = () => openSample();
  [sampleBtn, search, filterBar, summaryEl, listEl].forEach((n) => listPage.appendChild(n));
  el.appendChild(listPage);
  root.appendChild(el);

  let sessions = [];
  let docs = new Map();
  let transcripts = new Map();
  let events = [];
  let entries = [];
  let filter = 'semua';
  let query = '';

  async function load() {
    const [s, d, t, ev] = await Promise.all([
      fetchNurseBpjsSessions(),
      fetchAllBpjsDocuments(),
      fetchAllBpjsTranscripts(),
      fetchKomunikasiEvents(),
    ]);
    sessions = s;
    docs = sessionDocuments(d);
    transcripts = new Map();
    t.forEach((x) => {
      if (!transcripts.has(x.session_id)) transcripts.set(x.session_id, []);
      transcripts.get(x.session_id).push(x);
    });
    events = ev;
    buildEntries();
  }

  function buildEntries() {
    const out = [];
    sessions.forEach((s) => {
      const doc = docs.get(s.id);
      const tr = transcripts.get(s.id) ?? [];
      const kind = doc?.perbandingan?.sumber === 'anamnesis_terpandu' ? 'anamnesis' : 'bpjs';
      const structured = doc?.dokumentasi_terstruktur ?? {};
      const searchText = [
        KIND[kind].label, s.pasien_nama, s.dokter_nama, s.dokter_instansi, STATUS_LABEL[s.status], fmt(s.created_at), fmtDay(s.created_at),
        doc?.ringkasan, ...Object.values(structured).map(String), ...tr.map((x) => x.text_segment),
      ].filter(Boolean).join(' ').toLowerCase();
      out.push({ kind, id: s.id, created: s.created_at, title: s.pasien_nama, session: s, searchText });
    });
    // Papan Komunikasi: one entry per patient code per day.
    const groups = new Map();
    events.forEach((ev) => {
      const key = `${ev.pasien_ref || ''}|${fmtDay(ev.created_at)}`;
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(ev);
    });
    groups.forEach((evs, key) => {
      const ref = evs[0].pasien_ref || '';
      const searchText = [
        KIND.papan.label, ref || 'tanpa kode', fmtDay(evs[0].created_at), ...evs.map((e) => describeEvent(e) + (e.mendesak ? ' mendesak' : '')),
      ].join(' ').toLowerCase();
      out.push({ kind: 'papan', id: key, created: evs[0].created_at, title: ref || 'Tanpa kode pasien', events: evs, searchText });
    });
    out.sort((a, b) => new Date(b.created) - new Date(a.created));
    entries = out;
  }

  function visible() {
    const tokens = query.toLowerCase().split(/\s+/).filter(Boolean);
    return entries.filter((e) => (filter === 'semua' || e.kind === filter) && tokens.every((t) => e.searchText.includes(t)));
  }

  function drawFilters() {
    filterBar.replaceChildren();
    FILTERS.forEach(([key, label]) => {
      const n = key === 'semua' ? entries.length : entries.filter((e) => e.kind === key).length;
      const b = h(`<button type="button" role="tab" class="pk-tab ${filter === key ? 'on' : ''}">${label} <span class="doc-count">${n}</span></button>`);
      b.onclick = () => { filter = key; renderList(); };
      filterBar.appendChild(b);
    });
  }

  function renderList() {
    drawFilters();
    listEl.replaceChildren();
    const shown = visible();
    summaryEl.textContent = query || filter !== 'semua'
      ? `${shown.length} dari ${entries.length} entri cocok`
      : `${entries.length} entri tersimpan`;
    if (entries.length === 0) {
      listEl.appendChild(emptyState('Belum ada data.', 'Buka menu Bot untuk menggunakan Papan Komunikasi. Di Android, tersedia juga Bot Dokumentasi Anamnesis dan Bot Voice Transkrip.', 'bot'));
      return;
    }
    if (shown.length === 0) {
      listEl.appendChild(h('<div class="empty-state">Tidak ada entri yang cocok dengan pencarian.</div>'));
      return;
    }
    shown.forEach((e) => {
      let sub;
      let pill;
      if (e.kind === 'papan') {
        const urgent = e.events.filter((x) => x.mendesak).length;
        sub = `${e.events.length} pesan pasien${urgent ? ` · ${urgent} mendesak` : ''} · ${fmtDay(e.created)}`;
        pill = urgent ? '<span class="pill pill--bad">mendesak</span>' : '<span class="pill pill--ok">tercatat</span>';
      } else {
        const s = e.session;
        sub = `Untuk: ${escapeHtml(s.dokter_nama)}${s.dokter_instansi ? ' · ' + escapeHtml(s.dokter_instansi) : ''} · ${fmt(s.created_at)}`;
        pill = `<span class="pill pill--${STATUS_TONE[s.status] ?? 'warn'}">${STATUS_LABEL[s.status] ?? escapeHtml(s.status)}</span>`;
      }
      const card = h(`
        <div class="card row" style="margin-bottom:10px;">
          <button type="button" class="row grow bpjs-open" style="text-align:left;background:none;border:none;padding:0;min-height:0;display:block;">
            <div class="row-between">
              <h3 style="margin:0;">${escapeHtml(e.title)}</h3>
              ${pill}
            </div>
            <p class="muted small" style="margin-top:4px;"><span class="doc-kind doc-kind--${e.kind}">${KIND[e.kind].label}</span> ${sub}</p>
          </button>
          <button class="icon-button" aria-label="Hapus ${escapeHtml(e.title)}" data-delete>${icon('trash')}</button>
        </div>
      `);
      card.querySelector('.bpjs-open').onclick = () => openEntry(e);
      card.querySelector('[data-delete]').onclick = () => confirmDelete(e);
      listEl.appendChild(card);
    });
  }

  search.querySelector('input').oninput = (ev) => { query = ev.target.value; renderList(); };

  /** Confirms before deleting — a stray tap shouldn't be enough to lose a
   * documented entry. For sessions the transcript and AI draft go with it
   * (cascade, see db.js); for Papan Komunikasi it removes that day's
   * messages for the patient code. */
  function confirmDelete(entry, afterDelete) {
    const what = entry.kind === 'papan'
      ? `${entry.events.length} pesan Papan Komunikasi untuk <strong>${escapeHtml(entry.title)}</strong> pada ${fmtDay(entry.created)}`
      : `Dokumentasi untuk <strong>${escapeHtml(entry.title)}</strong> (${escapeHtml(entry.session.dokter_nama)}), termasuk transkrip dan draf yang sudah dibuat`;
    const dialog = h(`
      <dialog class="model-sheet">
        <form method="dialog" style="padding:4px;">
          <h3 style="margin-top:0;">Hapus entri ini?</h3>
          <p class="muted small">${what} akan dihapus permanen. Tindakan ini tidak bisa dibatalkan.</p>
          <div class="row" style="gap:10px;justify-content:flex-end;margin-top:14px;">
            <button type="button" class="btn btn-outline" data-cancel>Batal</button>
            <button type="button" class="btn" style="background:var(--bad);color:var(--on-danger,#fff);" data-confirm>Hapus</button>
          </div>
        </form>
      </dialog>
    `);
    document.body.appendChild(dialog);
    dialog.querySelector('[data-cancel]').onclick = () => dialog.close();
    dialog.querySelector('[data-confirm]').onclick = async () => {
      try {
        if (entry.kind === 'papan') await deleteKomunikasiEvents(entry.events.map((x) => x.id));
        else await deleteBpjsSession(entry.id);
        toast('Entri dihapus.');
        await load();
        if (afterDelete) afterDelete();
        else renderList();
      } catch (e) {
        toast('Gagal menghapus: ' + e.message);
      } finally {
        dialog.close();
      }
    };
    dialog.addEventListener('close', () => dialog.remove());
    dialog.showModal();
  }

  // Dokumen yang dilihat = yang disalin, dicetak, dan diekspor.
  function documentHtml(blocks) {
    const multi = (t) => escapeHtml(t).replace(/\n/g, '<br>');
    return blocks.map((b) => {
      if (b.kind === 'title') return `<h2 class="dok-title">${escapeHtml(b.text)}</h2>`;
      if (b.kind === 'meta') return `<p class="dok-meta"><strong>${escapeHtml(b.label)}:</strong> ${escapeHtml(b.text)}</p>`;
      if (b.kind === 'part') return `<h3 class="dok-part">${escapeHtml(b.text)}</h3>`;
      if (b.kind === 'section') return `<h4 class="dok-section">${escapeHtml(b.text)}</h4>`;
      if (b.kind === 'note') return `<p class="dok-note">${escapeHtml(b.text)}</p>`;
      if (b.kind === 'text') return `<p class="dok-text">${multi(b.text)}</p>`;
      if (b.kind === 'field') {
        const mark = b.fromConversation ? `<span class="dok-source">${escapeHtml(SOURCE_MARK.trim())}</span>` : '';
        return `<div class="dok-field${b.text === BLANK ? ' dok-field--blank' : ''}"><div class="dok-label">${escapeHtml(b.label)} ${mark}</div><div>${multi(b.text)}</div></div>`;
      }
      return `<div class="dok-table-wrap" tabindex="0"><table class="dok-table"><thead><tr>${b.headers.map((x) => `<th>${escapeHtml(x)}</th>`).join('')}</tr></thead><tbody>${
        b.rows.map((row) => `<tr>${b.headers.map((_, i) => `<td>${multi(row[i] || '')}</td>`).join('')}</tr>`).join('')
      }</tbody></table></div>`;
    }).join('');
  }

  let activeQueue;
  const flush = () => activeQueue?.flush();
  function leaveReport() {
    flush();
    if (activeQueue) activeQueue.notify = ()=>{};
    activeQueue = null;
  }
  function showList() {
    leaveReport();
    el.replaceChildren(listPage);
    renderList();
  }

  function detailShell(title, onDelete) {
    const detailEl = h(`<div class="page bpjs-detail-page"></div>`);
    const backBar = h(`
      <div class="topbar no-print">
        <button class="btn-text" aria-label="Kembali" style="font-size:20px;padding:0 8px 0 0;">&larr;</button>
        <h1 style="flex:1">${escapeHtml(title)}</h1>
        <button class="icon-button" aria-label="Hapus entri" data-delete-detail>${icon('trash')}</button>
      </div>
    `);
    backBar.querySelector('button').onclick = showList;
    const del = backBar.querySelector('[data-delete-detail]');
    if (onDelete) del.onclick = onDelete;
    else del.remove();
    detailEl.appendChild(backBar);
    return detailEl;
  }

  async function copyAction(text, afterCopy) {
    try {
      await navigator.clipboard.writeText(text);
      toast('Teks disalin.');
      if (afterCopy) await afterCopy();
    } catch (e) {
      toast('Gagal menyalin: ' + e.message);
    }
  }

  const LEGEND = '<p class="muted small no-print"><span class="lap-key"></span> Periksa isian dari percakapan. Data yang belum tercatat perlu dikonfirmasi. Lengkapi pemeriksaan, diagnosis dan rencana hanya dari catatan yang sah.</p>';

  function openSample() {
    const detailEl = detailShell('Contoh laporan', null);
    detailEl.appendChild(h('<p class="card small" role="status"><strong>CONTOH dengan data fiktif.</strong> Contoh sembilan lembar dengan 11 topik wawancara. Data administrasi, hasil pengamatan dan tindak lanjut disimulasikan sebagai isian perawat. Tidak ada diagnosis yang ditetapkan.</p>'));
    detailEl.appendChild(h(LEGEND));
    detailEl.appendChild(h(`<div class="lap-report lap-report--sample">${reportHtml(reportSheets(SAMPLE_REPORT))}</div>`));
    el.replaceChildren(detailEl);
    window.scrollTo(0, 0);
  }

  function openEntry(entry) {
    if (entry.kind === 'papan') openPapan(entry);
    else openSession(entry);
  }

  function openPapan(entry) {
    const detailEl = detailShell(entry.title, () => confirmDelete(entry, () => { renderList(); showList(); }));
    const evs = [...entry.events].sort((a, b) => new Date(a.created_at) - new Date(b.created_at));
    detailEl.appendChild(h(`
      <div class="card" style="margin-bottom:14px;">
        <h3 style="margin-top:0;">Asal data</h3>
        <p class="small" style="margin:4px 0;"><strong>Sumber:</strong> Papan Komunikasi — pilihan sentuhan pasien (bukan hasil AI atau STT).</p>
        <p class="small" style="margin:4px 0;"><strong>Kode pasien:</strong> ${escapeHtml(entry.title)} · <strong>Tanggal:</strong> ${fmtDay(entry.created)}</p>
        <p class="small muted" style="margin:4px 0;">Isi dicatat apa adanya saat pasien menekan tombol. Perlu diverifikasi perawat.</p>
      </div>`));
    detailEl.appendChild(h(`
      <div class="card" style="margin-bottom:14px;">
        <h3 style="margin-top:0;">Pesan pasien (urut waktu)</h3>
        <div class="pk-log">${evs.map((e) => `
          <div class="pk-log-row ${e.mendesak ? 'urgent' : ''}">
            <span class="pk-time">${fmtTime(e.created_at)}</span>
            <span>${escapeHtml(describeEvent(e))}</span>
            ${e.mendesak ? '<span class="pill pill--bad">mendesak</span>' : ''}
          </div>`).join('')}</div>
      </div>`));
    const text = [
      'CATATAN KOMUNIKASI PASIEN (Papan Komunikasi)',
      `Kode pasien: ${entry.title}`,
      `Tanggal: ${fmtDay(entry.created)}`,
      '',
      ...evs.map((e) => `${fmtTime(e.created_at)} – ${describeEvent(e)}${e.mendesak ? ' (mendesak)' : ''}`),
      '',
      'Catatan: dicatat otomatis dari pilihan pasien; perlu diverifikasi perawat.',
    ].join('\n');
    const actionsEl = h('<div class="row no-print" style="gap:10px;flex-wrap:wrap;"></div>');
    const copyBtn = h('<button class="btn btn-primary" style="flex:1;min-width:140px;">Salin Teks</button>');
    copyBtn.onclick = () => copyAction(text);
    const printBtn = h('<button class="btn btn-outline" style="flex:1;min-width:140px;">Cetak / Simpan PDF</button>');
    printBtn.onclick = () => window.print();
    actionsEl.append(copyBtn, printBtn);
    detailEl.appendChild(actionsEl);
    el.replaceChildren(detailEl);
    window.scrollTo(0, 0);
  }

  function openSession(entry) {
    const session = entry.session;
    const kind = entry.kind;
    const archived = docs.get(session.id);
    const canCreate = !archived && session.perawat_id && transcripts.get(session.id)?.length && !['recording','processing'].includes(session.status);
    const queue = activeQueue = reviewQueue(archived || (canCreate ? {isNew:true,session_id:session.id} : null),session);
    const doc = queue.doc;
    if (doc) docs.set(session.id,doc);
    const { rows: transcript, removed, recovered } = dedupeTranscript(transcripts.get(session.id) ?? [], doc?.alur_percakapan);
    const source = { ...doc?.dokumentasi_terstruktur };
    const review = queue.review ? structuredClone(queue.review) : structuredClone(source.pk_tinjauan_web && typeof source.pk_tinjauan_web === 'object' ? source.pk_tinjauan_web : {});
    delete source.pk_tinjauan_web;
    const comparison = doc?.perbandingan ?? null;
    const guided = kind === 'anamnesis';
    const audit = comparison?.audit_jawaban;
    const edited = comparison?.disunting_perawat === true;
    const protectedKeys = new Set(edited ? (Array.isArray(comparison.kolom_disunting) ?
      comparison.kolom_disunting : Object.keys(source)) : []);
    if (!edited && !source.ringkasan && doc?.ringkasan) source.ringkasan = doc.ringkasan;
    const lines = transcript.map(t=>({speaker:t.speaker,text:t.text_segment}));
    if (guided && !lines.length && Array.isArray(audit)) {
      for (const a of audit) {
        if (a?.via === 'dilewati' || !a?.final || !a.pertanyaan) continue;
        lines.push({speaker:'perawat',text:a.pertanyaan},{speaker:'pasien',text:a.final});
      }
    }
    const draft = guided ? guidedDraft(source,lines,audit,edited) : enrichDraft(source,[]);
    for (const key of protectedKeys) if (Object.hasOwn(source,key)) draft.data[key]=source[key];
    const structured = draft.data;
    if (!guided) {
      const filled = {...structured};
      prefillInterview(filled,[]);
      for (const [key,value] of Object.entries(filled)) {
        if (!protectedKeys.has(key)) structured[key]=value;
      }
    }
    if (!structured.tanggal_pengkajian && session.created_at) structured.tanggal_pengkajian = formatDate(session.created_at);
    const localSummary = !protectedKeys.has('ringkasan') && !Object.hasOwn(review.corrections || {},'ringkasan') && prepareSummary(structured,lines);
    for (const changes of [review.proposed, review.corrections]) {
      for (const [key,value] of Object.entries(changes || {})) {
        if (editableKeys.has(key) && typeof value==='string') structured[key] = value;
      }
    }
    const patientName = () => review.nama_pasien ?? session.pasien_nama;
    const documentBlocks = () => buildBlocks({
      dokterNama: session.dokter_nama,
      dokterInstansi: session.dokter_instansi,
      pasienNama: patientName(),
      tanggal: formatDate(session.created_at),
      structured,
      transcript: lines,
      processLines: comparisonLines(comparison),
      anamnesis: kind === 'anamnesis',
      edited: edited && !draft?.added.length,
    });
    const blocks = documentBlocks();

    const detailEl = detailShell(session.pasien_nama, () => confirmDelete(entry, () => { renderList(); showList(); }));

    const provider = doc?.perbandingan?.llm_provider || doc?.generated_by_llm_provider;
    detailEl.appendChild(h(`
      <div class="card no-print" style="margin-bottom:14px;">
        <h3 style="margin-top:0;">Asal data</h3>
        <p class="small" style="margin:4px 0;"><strong>Sumber:</strong> ${KIND[kind].label} — ${kind === 'anamnesis' ? 'jawaban pasien (suara atau ketikan) atas pertanyaan standar' : 'rekaman percakapan perawat–pasien'}.</p>
        <p class="small" style="margin:4px 0;"><strong>Dibuat:</strong> ${fmt(session.created_at)} · <strong>Status:</strong> ${STATUS_LABEL[session.status] ?? escapeHtml(session.status)}</p>
        <p class="small" style="margin:4px 0;"><strong>Ringkasan oleh:</strong> ${provider ? 'AI (' + escapeHtml(provider) + ')' : 'tanpa AI (isi mentah)'}</p>
        <p class="small muted" style="margin:4px 0;">Draf otomatis — perlu diverifikasi sebelum dipakai.</p>
      </div>`));

    const origin = detailEl.querySelector('.card.no-print');
    if (typeof comparison?.pengkajian_berhasil === 'boolean') {
      const assessment = h('<p class="small"></p>');
      assessment.textContent = comparison.pengkajian_berhasil
        ? 'Pengkajian AI · ' + (comparison.pengkajian_provider || 'Penyedia tidak tercatat') + '. Periksa isinya bersama transkrip.'
        : 'Pengkajian AI belum tersedia. Periksa jawaban dan lengkapi bagian yang kurang.';
      origin.append(assessment);
    }
    const timings = [comparison?.stt_upload_ms, comparison?.stt_create_ms, comparison?.stt_wait_ms];
    if (timings.every(ms => Number.isFinite(ms) && ms >= 0)) {
      const [upload, create, wait] = timings.map(ms => (ms / 1000).toLocaleString('id-ID', { maximumFractionDigits: 2 }));
      const duration = h('<details class="small"><summary>Waktu transkripsi</summary><p></p></details>');
      duration.querySelector('p').textContent = `Unggah ${upload} detik · Buat tugas ${create} detik · Tunggu hasil ${wait} detik`;
      origin.append(duration);
    }

    const attribution = detailEl.querySelector('.card p:nth-of-type(3)');
    function showSource() {
      if (Object.hasOwn(review.corrections || {},'ringkasan')) attribution.textContent = 'Ringkasan disunting perawat.';
      else if (review.proposed?.ringkasan) attribution.textContent = 'Draf ringkasan AI · '+review.assistant;
      else if (localSummary) attribution.textContent = 'Ringkasan awal dari catatan sesi. Periksa kembali dengan transkrip.';
    }
    showSource();
    if (localSummary && source.ringkasan) {
      const old = h('<details class="card no-print"><summary>Lihat isi kolom ringkasan asli</summary><p></p></details>');
      old.querySelector('p').textContent = source.ringkasan;
      detailEl.append(old);
    }
    if (recovered) detailEl.appendChild(h(`<p class="muted small" role="status">${recovered} baris dilengkapi dari arsip percakapan sesi ini.</p>`));
    if (draft?.added.length) detailEl.appendChild(h(`<p class="card small" role="status">${draft.added.length} bagian dilengkapi dari catatan sesi ini. Periksa di Pratinjau laporan perawat sebelum dibagikan. Arsip asli tetap tersimpan.</p>`));
    if (removed > 0) {
      detailEl.appendChild(h(`<p class="muted small no-print" role="status">${removed} baris transkrip yang tersimpan ganda tidak ditampilkan dan tidak ikut disalin.</p>`));
    }

    const ask = h('<button type="button" class="btn btn-outline no-print" style="margin-bottom:14px">Tinjau dan tanya di Chat</button>');
    ask.onclick = () => {
      stageDocument(session, structured);
      navigate('/chat?document=selected');
    };
    detailEl.appendChild(ask);
    if (kind === 'anamnesis' && Array.isArray(audit) && audit.length > 0) {
      detailEl.appendChild(h(`
        <div class="card no-print" style="margin-bottom:14px;">
          <h3 style="margin-top:0;">Jejak jawaban (transparansi)</h3>
          <p class="muted small" style="margin:0 0 8px;">Perbandingan hasil pengenalan suara mentah dengan jawaban akhir setelah diperiksa perawat.</p>
          ${audit.map((a, i) => `
            <div class="doc-audit">
              <div class="small"><strong>${i + 1}. ${escapeHtml(a.pertanyaan)}</strong></div>
              <div class="small"><span class="muted">Cara:</span> ${a.via === 'suara' ? 'suara (STT)' : a.via === 'dilewati' ? 'dilewati' : 'diketik'}${a.dikoreksi ? ' · <strong>dikoreksi perawat</strong>' : ''}</div>
              ${a.via === 'suara' ? `<div class="small"><span class="muted">STT mentah:</span> ${escapeHtml(a.stt_mentah || '(kosong)')}</div>` : ''}
              <div class="small"><span class="muted">Jawaban akhir:</span> ${escapeHtml(a.final || '(dilewati)')}</div>
            </div>`).join('')}
        </div>`));
    }

    // Dua tampilan hasil: dokumen teks dan lembar formulir laporan perawat.
    const docView = h(`<div><p class="muted small no-print">Isi yang disalin, dicetak, dan diekspor sebagai dokumen.</p>
      <article class="card dok-paper">${documentHtml(blocks)}</article></div>`);
    let reportView = null;
    let tab = 'dokumen';
    {
      const sheets = reportSheets({ structured, pasienNama:session.pasien_nama, transcript:lines, review, guided });

      const markDirty = () => {
        showSource();
        queue.schedule(review);
        updateGaps();
        detailEl.querySelector('[data-export="pdf"]').hidden = true;
        save.disabled = !(doc?.id || doc?.isNew);
        if (doc?.id || doc?.isNew) status.textContent = 'Menunggu simpan otomatis…';
      };
      reportView = h(`<div hidden>${LEGEND}
        <div class="card no-print small" style="margin-bottom:12px">
          ${guided ? '<strong>Bot Voice Transkrip · '+(draft.guided.total-draft.guided.missing.length)+' dari '+draft.guided.total+' jawaban jelas</strong><p>Pertanyaan standar dibacakan aplikasi (TTS). '+(draft.guided.missing.length ? 'Periksa '+escapeHtml(draft.guided.missing.join(', '))+'.' : 'Semua pertanyaan standar terjawab.')+'</p>' : ''}
          <div class="report-refs small"></div>
          <button type="button" class="btn btn-outline" id="draft-ai">Susun draf dengan AI</button>
          <p class="small">AI dapat menyusun ringkasan dan mengisi bagian wawancara dari jawaban pasien. Periksa saran sebelum menerapkannya.</p>
          <strong class="review-count" aria-live="polite"></strong>
          <p></p><div class="review-gaps"></div>
          Ketuk kolom untuk melengkapi laporan. Salin diagnosis medis hanya dari catatan dokter. Gunakan Salin Laporan atau Cetak untuk menyertakan kolom manual.
          <p role="status" class="review-status">${doc?.id || doc?.isNew ? (doc.dokumentasi_terstruktur?.pk_tinjauan_web ? 'Isian tersimpan telah dimuat.' : 'Perubahan disimpan otomatis ke akun Anda.') : 'Penyimpanan tidak tersedia. Salin atau cetak sebelum keluar.'}</p>
          <button class="btn btn-primary" type="button" id="save-review" disabled>Simpan isian laporan</button>
        </div>
        <div class="lap-report">${reportHtml(sheets)}</div></div>`);
      function showReferences() {
        const sources = review.rag?.sources || comparison?.rag_sources;
        const roles = review.rag ? review.assistant : [
          comparison?.llm_provider && 'Ringkasan oleh '+comparison.llm_provider,
          comparison?.pengkajian_provider && 'Pengkajian oleh '+comparison.pengkajian_provider,
        ].filter(Boolean).join(' · ');
        const labels = Array.isArray(sources) ? [...new Set(sources.filter(Boolean).map(s=>[s.title,s.source].filter(Boolean).join(' · ')))] : [];
        const note = reportView.querySelector('.report-refs');
        note.textContent = labels.length ? 'RAG Perawat · '+(roles || 'Penyedia belum tercatat') : 'Rujukan AI belum tercatat.';
        if (labels.length) {
          const details = h('<details><summary>Lihat rujukan struktur laporan</summary></details>');
          for (const label of labels) {
            const line = document.createElement('p');
            line.textContent = label;
            details.append(line);
          }
          note.append(details);
          if (review.rag ? review.rag.warning : comparison?.rag_bawaan_saja) note.append(' Panduan admin tidak termuat. Rujukan bawaan digunakan.');
        }
        note.append(' Kesesuaian SDKI dan ICD-10 perlu diverifikasi.');
      }
      showReferences();
      const save = reportView.querySelector('#save-review');
      const status = reportView.querySelector('.review-status');
      const counter = reportView.querySelector('.review-count');
      const pending = reportView.querySelector('.review-gaps');
      function updateGaps() {
        const keys = reviewGaps(structured);
        if (!source.pk_belum_tergali && !review.proposed?.pk_belum_tergali && !Object.hasOwn(review.corrections || {},'pk_belum_tergali')) {
          const topics = keys.map(k=>k.slice(3).replaceAll('_',' '));
          const text = topics.length ? 'Periksa kembali: '+topics.join(', ') : 'Semua topik memiliki isian. Periksa kembali dengan perawat.';
          structured.pk_belum_tergali = text;
          const field = reportView.querySelector('[data-draft-key="pk_belum_tergali"]');
          if (field && document.activeElement !== field) field.textContent = text;
        }
        counter.textContent = 'Pengkajian · '+(draft.total-keys.length)+' dari '+draft.total+' topik terisi';
        pending.replaceChildren();
        for (const key of keys) {
          const button = h('<button type="button" class="btn-text"></button>');
          button.textContent = key.slice(3).replaceAll('_',' ');
          button.onclick = () => {
            const cell = reportView.querySelector('[data-draft-key="'+key+'"]');
            cell.focus();
            cell.scrollIntoView({block:'center',inline:'nearest'});
          };
          pending.append(button);
        }
        pending.previousElementSibling.textContent = keys.length
          ? 'Pilih topik yang masih perlu dikonfirmasi.' : 'Semua topik memiliki isian. Periksa kesesuaiannya dengan sumber.';
      }
      updateGaps();
      queue.notify = (message,disabled) => {
        save.disabled = disabled;
        status.textContent = message;
        if (doc && docs.get(session.id)?.id === doc.id) docs.set(session.id,doc);
      };
      save.onclick = queue.flush;
      if (queue.review) {
        queue.notify('Menyinkronkan perubahan…',true);
        queue.flush();
      }
      bindReport(reportView,review,markDirty);
      for (const cell of reportView.querySelectorAll('[data-draft-key]')) {
        cell.contentEditable = 'plaintext-only';
        cell.spellcheck = false;
        cell.setAttribute('role','textbox');
        cell.setAttribute('aria-label',cell.dataset.draftKey.replace(/^pk_/,'').replaceAll('_',' '));
        cell.onfocus = () => {
          if (/^(Belum tersusun|Tidak disebutkan dalam percakapan)/i.test(cell.innerText.trim())) {
            const range = document.createRange();
            range.selectNodeContents(cell);
            const selection = window.getSelection();
            selection.removeAllRanges();
            selection.addRange(range);
          }
        };
        cell.oninput = () => {
          const value = cell.innerText.trim();
          const row = cell.closest('tr');
          if (row && row.cells.length === 5) {
            const periods = patternPeriods(value,cell.dataset.draftKey,{...draft.data,...review});
            row.cells[3].textContent = periods[0];
            row.cells[4].textContent = periods[1];
          }
          structured[cell.dataset.draftKey] = value;
          (review.corrections ??= {})[cell.dataset.draftKey] = value;
          markDirty();
        };
      }
      reportView.querySelector('#draft-ai').onclick = () => proposeReport({
        session,lines,
        locked:key=>(guided && key==='durasi_gejala') || Object.hasOwn(review.corrections || {},key) || protectedKeys.has(key),
        apply(changes,label,rag) {
          if (!reportView.isConnected) return;
          review.rag = rag;
          review.assistant = label;
          showReferences();
          for (const {key,text} of changes) {
            const cell = reportView.querySelector('[data-draft-key="'+key+'"]');
            if (!cell) continue;
            cell.textContent = text;
            structured[key] = text;
            (review.proposed ??= {})[key] = text;
            if (key==='ringkasan') review.assistant = label;
            const row = cell.closest('tr');
            if (row?.cells.length === 5) {
              const periods = patternPeriods(text,key,review);
              row.cells[3].textContent = periods[0];
              row.cells[4].textContent = periods[1];
            }
          }
          markDirty();
          status.textContent='Draf AI diterapkan. Menunggu simpan otomatis…';
        },
      });
      const tabs = h(`<div class="doc-filters no-print" role="tablist" aria-label="Bentuk hasil">
        <button type="button" role="tab" class="pk-tab on" data-tab="dokumen" aria-selected="true">Dokumen</button>
        <button type="button" role="tab" class="pk-tab" data-tab="laporan" aria-selected="false">Pratinjau laporan perawat</button>
      </div>`);
      tabs.querySelectorAll('[data-tab]').forEach((b) => {
        b.onclick = () => {
          tab = b.dataset.tab;
          if (tab === 'dokumen') docView.querySelector('.dok-paper').innerHTML = documentHtml(documentBlocks());
          tabs.querySelectorAll('[data-tab]').forEach((x) => {
            x.classList.toggle('on', x === b);
            x.setAttribute('aria-selected', String(x === b));
          });
          docView.hidden = tab !== 'dokumen';
          reportView.hidden = tab !== 'laporan';
          copyBtn.textContent = tab === 'laporan' ? 'Salin Laporan' : 'Salin Dokumen';
          detailEl.querySelector('[data-export="docx"]').hidden = tab === 'laporan';
          detailEl.querySelector('[data-export="pdf"]').hidden = tab === 'laporan' && (guided || Object.keys(review).length>0);
        };
      });
      detailEl.appendChild(tabs);
    }
    detailEl.appendChild(docView);
    if (reportView) detailEl.appendChild(reportView);

    async function markSentOnce() {
      if (session.status !== 'terkirim') {
        await markBpjsSessionSent(session.id);
        session.status = 'terkirim';
        await load();
      }
    }

    const actionsEl = h('<div class="row no-print" style="gap:10px;flex-wrap:wrap;"></div>');
    const copyBtn = h('<button class="btn btn-primary" style="flex:1;min-width:140px;">Salin Dokumen</button>');
    copyBtn.onclick = () => copyAction(tab === 'laporan' ? reportView.querySelector('.lap-report').innerText : toPlainText(documentBlocks()), markSentOnce);
    actionsEl.appendChild(copyBtn);

    // "Cetak" needs no native bridge or extra library: every browser's own
    // print dialog can print to a real printer OR save as PDF — see the
    // @media print rule in style.css.
    const printBtn = h('<button class="btn btn-outline" style="flex:1;min-width:140px;">Cetak / Simpan PDF</button>');
    printBtn.onclick = async () => { await markSentOnce(); window.print(); };
    actionsEl.appendChild(printBtn);

    // PDF/DOCX as an actual file reuses the native export code through the
    // bridge — only available inside the installed app.
    for (const format of ['pdf', 'docx']) {
      const exportBtn = h(`<button class="btn btn-outline" data-export="${format}" style="flex:1;min-width:140px;">Ekspor ${format.toUpperCase()}</button>`);
      exportBtn.onclick = async () => {
        if (!Native.attached) {
          toast('Ekspor file hanya tersedia di aplikasi terpasang — gunakan "Cetak / Simpan PDF" di browser.');
          return;
        }
        exportBtn.disabled = true;
        const original = exportBtn.textContent;
        exportBtn.textContent = 'Membuat file...';
        try {
          const result = await Native.exportBpjs({
            // Di tab laporan, tombol PDF menghasilkan lembar formulir.
            format: format === 'pdf' && tab === 'laporan' ? 'laporan' : format,
            dokterNama: session.dokter_nama,
            dokterInstansi: session.dokter_instansi,
            pasienNama: patientName(),
            createdAt: session.created_at,
            structured,
            transcript: lines,
            comparison: draft?.added.length && edited ? {...comparison,disunting_perawat:false} : comparison,
          });
          if (!result || !result.ok) throw new Error(result?.message || 'Jembatan native tidak merespons.');
          toast(`File ${format.toUpperCase()} siap dibagikan.`);
          await markSentOnce();
        } catch (e) {
          toast('Gagal membuat file: ' + e.message);
        } finally {
          exportBtn.disabled = false;
          exportBtn.textContent = original;
        }
      };
      actionsEl.appendChild(exportBtn);
    }
    detailEl.appendChild(actionsEl);

    el.replaceChildren(detailEl);
    window.scrollTo(0, 0);
  }

  await load();
  renderList();

  const refresh = async () => {
    await load();
    // Don't yank the user out of an open detail view; only redraw the list.
    if (el.firstChild === listPage) renderList();
  };
  const unwatchA = watchBpjsSessions(refresh);
  const unwatchB = watchKomunikasi(refresh);
  const syncEvents = [[window,'online'],[window,'pagehide'],[document,'visibilitychange']];
  for (const [target,event] of syncEvents) target.addEventListener(event,flush);
  return { dispose: () => {
    leaveReport();
    for (const [target,event] of syncEvents) target.removeEventListener(event,flush);
    unwatchA(); unwatchB();
  } };
}
