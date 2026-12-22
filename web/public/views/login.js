import { h, toast, logoSvg, icon } from '../ui.js';
import { signInWithEmail, signUpWithEmail } from '../db.js';
import { navigate } from '../router.js';
import { getWorkspaceMode } from '../workspace-mode.js';
import { markPendingHomeTutorial } from '../home-tutorial.js';

const SLIDES = [
  {
    art: 'chat',
    tone: 'var(--butter)',
    tag: '01 · ASISTEN HARIAN',
    title: 'Teman berpikir,\nsetiap hari.',
    greeting: 'Hai, aku NAWALA! Ada ide yang ingin kita rapikan?',
    mascot: 'laptop',
    desc: 'Tanya, cari ide, rangkum bacaan, atau terjemahkan teks. Mulai dari satu percakapan sederhana.',
    points: [
      'Bahasa santai, jawaban langsung rapi dan mudah dibaca',
      'Bantu meringkas teks panjang dan menerjemahkan bahasa',
    ],
  },
  {
    art: 'voice',
    tone: 'var(--mint)',
    tag: '02 · CATATAN SUARA',
    title: 'Dari percakapan,\njadi catatan.',
    greeting: 'Aku NAWALA Medis. Aku bantu menyusun draf untuk Anda tinjau.',
    mascot: 'hero',
    medical: true,
    desc: 'Susun percakapan perawat-pasien menjadi draf dokumentasi, lalu periksa kembali dengan transkrip aslinya.',
    points: [
      'Otomatis menyusun poin penting dan memisahkan pembicara',
      'Transkrip asli tetap tersimpan dan bisa diedit sebelum dibagikan',
    ],
  },
  {
    art: 'modes',
    tone: 'var(--sky)',
    tag: '03 · SESUAI KEBUTUHAN',
    title: 'Satu NAWALA,\ndua ruang untukmu.',
    greeting: 'Mulai di ruang Umum. Perlu alat perawat? Ajukan akses Medis.',
    mascot: 'laptop',
    desc: 'Ruang Umum langsung tersedia. Admin meninjau permintaan akses ke ruang Medis.',
    points: [
      'Tersedia Papan Komunikasi sentuh untuk pasien yang sulit bicara',
      'Riwayat obrolan dan catatan tersimpan aman di akun Anda',
    ],
  },
];

function slideIllustration(kind) {
  if (kind === 'chat') {
    return `
      <svg viewBox="0 0 300 148" fill="none" aria-hidden="true">
        <circle cx="92" cy="74" r="56" fill="var(--accent-tint)" opacity=".75"/>
        <circle cx="222" cy="44" r="24" fill="var(--lilac)" opacity=".85"/>
        <rect x="26" y="24" width="164" height="44" rx="14" fill="var(--surface)" stroke="var(--line-strong)" stroke-width="1.8"/>
        <circle cx="46" cy="46" r="10" fill="var(--lilac)" stroke="var(--line-strong)" stroke-width="1.5"/>
        <path d="M64 41h96M64 52h64" stroke="var(--ink)" stroke-width="2.4" stroke-linecap="round" opacity=".75"/>
        <rect x="86" y="76" width="188" height="58" rx="16" fill="var(--surface)" stroke="var(--line-strong)" stroke-width="1.8"/>
        <rect x="98" y="88" width="22" height="22" rx="7" fill="var(--accent-tint)" stroke="var(--line-strong)" stroke-width="1.4"/>
        <path d="M109 93l2 4 4 2-4 2-2 4-2-4-4-2 4-2z" fill="var(--accent)"/>
        <path d="M130 94h122M130 105h104M130 116h74" stroke="var(--ink)" stroke-width="2.4" stroke-linecap="round" opacity=".8"/>
      </svg>`;
  }
  if (kind === 'voice') {
    return `
      <svg viewBox="0 0 300 148" fill="none" aria-hidden="true">
        <circle cx="204" cy="76" r="56" fill="var(--butter)" opacity=".7"/>
        <rect x="22" y="42" width="102" height="64" rx="16" fill="var(--surface)" stroke="var(--line-strong)" stroke-width="1.8"/>
        <rect x="35" y="57" width="26" height="34" rx="13" fill="var(--accent)" stroke="var(--line-strong)" stroke-width="1.5"/>
        <path d="M72 68v12M81 60v28M90 64v20M99 56v36M108 67v14" stroke="var(--accent)" stroke-width="3" stroke-linecap="round"/>
        <path d="M132 74h18m0 0-5-5m5 5-5 5" stroke="var(--ink)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
        <rect x="158" y="20" width="120" height="108" rx="16" fill="var(--surface)" stroke="var(--line-strong)" stroke-width="1.8"/>
        <rect x="172" y="34" width="54" height="14" rx="7" fill="var(--accent-tint)"/>
        <path d="M172 62h90M172 75h78M172 88h86" stroke="var(--ink)" stroke-width="2.3" stroke-linecap="round" opacity=".75"/>
        <rect x="172" y="101" width="90" height="16" rx="8" fill="var(--ok-tint)"/>
        <path d="M180 109l3 3 6-6" stroke="var(--ok)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M195 109h54" stroke="var(--ok)" stroke-width="2" stroke-linecap="round"/>
      </svg>`;
  }
  return `
    <svg viewBox="0 0 300 148" fill="none" aria-hidden="true">
      <circle cx="150" cy="74" r="58" fill="var(--accent-tint)" opacity=".6"/>
      <rect x="24" y="28" width="114" height="94" rx="16" fill="var(--surface)" stroke="var(--line-strong)" stroke-width="1.8"/>
      <rect x="36" y="40" width="68" height="20" rx="10" fill="var(--butter)" stroke="var(--line-strong)" stroke-width="1.2"/>
      <text x="70" y="53.5" text-anchor="middle" fill="var(--ink)" font-family="sans-serif" font-size="10" font-weight="700">Umum</text>
      <path d="M36 74h86M36 87h70M36 100h54" stroke="var(--ink)" stroke-width="2.2" stroke-linecap="round" opacity=".72"/>
      <rect x="162" y="28" width="114" height="94" rx="16" fill="var(--surface)" stroke="var(--line-strong)" stroke-width="1.8"/>
      <rect x="174" y="40" width="68" height="20" rx="10" fill="var(--mint)" stroke="var(--line-strong)" stroke-width="1.2"/>
      <text x="208" y="53.5" text-anchor="middle" fill="var(--ink)" font-family="sans-serif" font-size="10" font-weight="700">Medis</text>
      <path d="M174 74h86M174 87h76M174 100h62" stroke="var(--ink)" stroke-width="2.2" stroke-linecap="round" opacity=".72"/>
      <circle cx="150" cy="74" r="17" fill="var(--accent)" stroke="var(--surface)" stroke-width="3"/>
      <path d="M144 70h12m0 0-3-3m3 3-3 3M156 78h-12m0 0 3-3m-3 3 3 3" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>`;
}

function friendlyAuthError(err) {
  const msg = String(err?.message || err || '');
  const low = msg.toLowerCase();
  if (low.includes('invalid login credentials')) return 'Email atau kata sandi belum sesuai. Periksa kembali lalu coba lagi.';
  if (low.includes('email not confirmed')) return 'Email belum dikonfirmasi. Cek kotak masuk atau folder spam Anda.';
  if (low.includes('user already registered')) return 'Email ini sudah terdaftar. Silakan masuk melalui tab Masuk.';
  if (low.includes('rate limit')) return 'Terlalu banyak percobaan. Tunggu sebentar lalu coba lagi.';
  if (low.includes('failed to fetch') || low.includes('network')) return 'Tidak dapat terhubung ke server. Periksa koneksi internet Anda.';
  return msg || 'Terjadi kendala saat memproses. Silakan coba lagi.';
}

export default async function render(root) {
  let isRegister = false;
  let loading = false;
  let showAuth = false;
  let slideIdx = 0;

  const el = h(`
    <div class="page login-page nw-ob">
      <style>
        .page.login-page.nw-ob {
          display: flex;
          flex-direction: column;
          justify-content: flex-start;
          gap: 24px;
          width: 100%;
          max-width: 480px;
          min-height: 0;
          margin: 0 auto;
          padding: 0;
          border: 0;
          border-radius: 0;
          background: transparent;
          box-shadow: none;
          overflow: visible;
        }
        .nw-ob-top {
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 12px;
        }
        .nw-ob-brand {
          display: flex;
          align-items: center;
          gap: 10px;
          min-width: 0;
        }
        .nw-ob-brand strong {
          display: block;
          font-size: 16px;
          letter-spacing: .06em;
          line-height: 1.1;
        }
        .nw-ob-brand span {
          display: block;
          font-size: 11px;
          color: var(--ink-muted);
          margin-top: 2px;
        }
        .nw-ob-skip {
          flex-shrink: 0;
          min-height: 38px;
          padding: 7px 14px;
          border: 1px solid var(--line-strong);
          border-radius: 999px;
          background: var(--surface);
          color: var(--ink);
          font-size: 12px;
          font-weight: 600;
          box-shadow: 0 2px 0 var(--line-strong);
        }
        .nw-ob-main {
          flex: 1;
          display: flex;
          flex-direction: column;
          justify-content: center;
          min-width: 0;
        }
        .nw-ob-card {
          background: var(--surface);
          border: 1.5px solid var(--line-strong);
          border-radius: var(--radius-lg);
          overflow: hidden;
          box-shadow: var(--shadow);
          animation: nw-in .26s ease;
        }
        .nw-ob-hero {
          position: relative;
          padding: 18px 18px 12px;
          border-bottom: 1px solid var(--line);
          overflow: hidden;
        }
        .nw-ob-hero-top {
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 8px;
          margin-bottom: 10px;
        }
        .nw-ob-tag {
          display: inline-flex;
          align-items: center;
          gap: 6px;
          padding: 4px 10px;
          border-radius: 999px;
          background: var(--surface);
          border: 1px solid var(--line-strong);
          font-size: 10px;
          font-weight: 700;
          letter-spacing: .7px;
          color: var(--accent-ink);
        }
        .nw-ob-step-count {
          font-size: 11px;
          font-weight: 700;
          color: var(--ink-muted);
        }
        .nw-ob-art {
          width: 100%;
          max-width: 300px;
          margin: 0 auto;
        }
        .nw-ob-art svg {
          display: block;
          width: 100%;
          height: auto;
        }
        .nw-ob-body {
          padding: 20px 20px 22px;
        }
        .nw-ob-body h1 {
          margin: 0 0 8px;
          font-size: 21px;
          line-height: 1.25;
          letter-spacing: -.02em;
        }
        .nw-ob-desc {
          margin: 0;
          font-size: 13.5px;
          line-height: 1.58;
          color: var(--ink-muted);
        }
        .nw-ob-points {
          display: grid;
          gap: 9px;
          margin-top: 16px;
          padding-top: 14px;
          border-top: 1px solid var(--line);
        }
        .nw-ob-point {
          display: flex;
          align-items: flex-start;
          gap: 10px;
          font-size: 13px;
          line-height: 1.45;
          color: var(--ink);
        }
        .nw-ob-check {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          width: 20px;
          height: 20px;
          border-radius: 50%;
          background: var(--accent-tint);
          color: var(--accent-ink);
          flex-shrink: 0;
          margin-top: 1px;
        }
        .nw-ob-foot {
          display: grid;
          gap: 10px;
          margin-top: 14px;
        }
        .nw-ob-dots {
          display: flex;
          justify-content: center;
          gap: 7px;
          margin-bottom: 2px;
        }
        .nw-ob-dot {
          width: 8px;
          height: 8px;
          min-height: 8px;
          border-radius: 999px;
          border: 0;
          padding: 0;
          background: var(--line-strong);
          opacity: .24;
          transition: width .2s ease, opacity .2s ease, background .2s ease;
        }
        .nw-ob-dot[aria-current="step"] {
          width: 26px;
          opacity: 1;
          background: var(--accent);
        }
        .nw-ob-actions {
          display: flex;
          gap: 10px;
        }
        .nw-ob-actions .btn-prev {
          flex: 0 0 auto;
          width: auto;
          min-width: 112px;
        }
        .nw-ob-actions .btn-next {
          flex: 1;
        }
        .nw-auth-card {
          padding: 22px 20px 24px;
        }
        .nw-auth-back {
          display: inline-flex;
          align-items: center;
          gap: 6px;
          min-height: 36px;
          padding: 4px 0;
          margin-bottom: 10px;
          font-size: 13px;
          font-weight: 600;
          color: var(--accent-ink);
        }
        .auth-tabs {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 6px;
          padding: 4px;
          border-radius: var(--radius-sm);
          background: var(--surface-sunken);
          border: 1px solid var(--line);
          margin-bottom: 16px;
        }
        .auth-tab {
          min-height: 40px;
          border: 0;
          border-radius: 8px;
          font-size: 13px;
          font-weight: 600;
          background: transparent;
          color: var(--ink-muted);
        }
        .auth-tab[aria-pressed="true"] {
          background: var(--surface);
          color: var(--ink);
          box-shadow: 0 1px 3px rgba(0, 0, 0, .08);
        }
        .pw-wrap { position: relative; }
        .pw-toggle {
          position: absolute;
          right: 8px;
          top: 50%;
          transform: translateY(-50%);
          border: 0;
          background: none;
          font-size: 12px;
          font-weight: 600;
          color: var(--accent-ink);
          padding: 8px 10px;
        }
        .nw-auth-note {
          margin: 14px 0 0;
          text-align: center;
          font-size: 12px;
          color: var(--ink-muted);
        }
        @keyframes nw-in {
          from { opacity: 0; transform: translateY(8px); }
          to { opacity: 1; transform: none; }
        }
        @media (min-width: 700px) {
          .page.login-page.nw-ob {
            max-width: 500px;
            justify-content: center;
            gap: 18px;
          }
          .nw-ob-main { flex: 0 1 auto; }
          .nw-ob-body { padding: 24px 26px 26px; }
          .nw-auth-card { padding: 28px 26px; }
        }
        @media (max-width: 359px) {
          .nw-ob-hero { padding: 14px 14px 10px; }
          .nw-ob-body { padding: 16px; }
          .nw-ob-body h1 { font-size: 19px; }
          .nw-ob-actions { flex-direction: column-reverse; }
          .nw-ob-actions .btn-prev { width: 100%; }
        }
        @media (prefers-reduced-motion: reduce) {
          .nw-ob-card { animation: none; }
        }
        .nw-welcome { display: none; }
        .nw-ob-top { padding-bottom: 18px; border-bottom: 1px solid var(--line); }
        .nw-ob-card { border-color: var(--line); box-shadow: 0 12px 36px #182b2010; }
        .nw-ob-skip { box-shadow: none; border-color: var(--line); }
        .nw-ob-hero { padding: 22px 20px 18px; }
        .nw-ob-body { padding: 24px; }
        .nw-ob-foot { gap: 14px; margin-top: 22px; }
        .nw-auth-card { padding: 26px; }
        .nw-auth-card input { min-height: 50px; background: var(--surface); }
        .nw-auth-card .btn-primary { min-height: 50px; }
        .nw-auth-card #title { font-size: 28px; letter-spacing: -.7px; margin: 0 0 8px; }
        .nw-auth-card #auth-desc { margin: 0 0 22px; font-size: 14px; line-height: 1.6; }
        .nw-auth-card .field label { font-size: 14px; margin-bottom: 8px; }
        .nw-auth-card input { font-size: 16px; }
        .nw-auth-card .pw-toggle { min-width: 54px; min-height: 44px; }
        .nw-auth-help { margin: 7px 0 0; font-size: 12px; color: var(--ink-muted); }
        .nw-auth-card .nw-auth-back { display: flex; justify-content: center; width: 100%; min-height: 44px; margin: 16px 0 0; }
        .nw-auth-card input[aria-invalid="true"] { border-color: var(--bad); }
        .nw-auth-card .error-text { padding: 10px 12px; border-radius: 10px; background: var(--bad-tint); }
        .nw-auth-back { font-size: 12px; }
        .nw-ob-dot { position: relative; width: 28px; height: 28px; min-height: 28px; background: transparent; opacity: 1; }
        .nw-ob-dot::after { content: ''; position: absolute; width: 7px; height: 7px; left: 50%; top: 50%; transform: translate(-50%,-50%); border-radius: 99px; background: var(--line); }
        .nw-ob-dot[aria-current="step"] { width: 32px; background: transparent; }
        .nw-ob-dot[aria-current="step"]::after { width: 24px; background: var(--accent); }
        @media (max-width: 899px) {
          #app:has(.nw-ob) { padding: max(16px,env(safe-area-inset-top)) 20px max(24px,env(safe-area-inset-bottom)); }
          .page.login-page.nw-ob { gap: 24px; margin: 0 auto; }
          .nw-ob-top { padding: 0; border: 0; border-radius: 0; background: transparent; }
          .nw-ob-brand strong { color: var(--ink); letter-spacing: .1em; }
          .nw-ob-brand span { color: var(--ink-muted); font-size: 11px; }
          .nw-ob-skip { padding: 8px 10px; min-height: 44px; font-size: 11px; }
          #ob-slide-box .nw-ob-card { border: 0; border-radius: 0; background: transparent; box-shadow: none; }
          .nw-ob-hero { padding: 16px 16px 12px; border: 1px solid var(--line); border-radius: 20px; }
          .nw-ob-art { max-width: 260px; }
          .nw-ob-body { padding: 22px 2px 0; }
          .nw-ob-body h1 { font-size: 25px; line-height: 1.2; letter-spacing: -.6px; margin-bottom: 12px; }
          .nw-ob-desc { font-size: 14px; line-height: 1.65; }
          .nw-ob-points { margin-top: 16px; padding-top: 14px; gap: 10px; }
          .nw-ob-point { font-size: 12px; }
          .nw-ob-foot { margin-top: 14px; gap: 10px; }
          .nw-ob-dots { gap: 2px; margin: 0; }
          .nw-ob-actions .btn { min-height: 52px; border-radius: 14px; font-size: 15px; }
          #ob-login { min-height: 44px; border: 0; box-shadow: none; background: transparent; font-size: 13px; }
          .nw-auth-card { border: 0; border-radius: 0; box-shadow: none; background: transparent; padding: 0 2px; animation: none; }
          .nw-auth-card #title { font-size: 30px; line-height: 1.2; }
          .nw-auth-card #auth-desc { max-width: 320px; margin-bottom: 20px; }
          .nw-auth-card .auth-tabs { margin-bottom: 24px; }
          .nw-auth-card .auth-tab { min-height: 44px; font-size: 14px; }
          .nw-auth-card input { min-height: 54px; border-radius: 14px; padding-inline: 14px; }
          .nw-auth-card .field { margin-bottom: 18px; }
          .nw-auth-card .btn-primary { min-height: 54px; border-radius: 14px; font-size: 16px; }
          .nw-auth-card .nw-auth-back { margin-top: 14px; font-size: 13px; }
          body.keyboard-open .nw-ob-top { display: none; }
          body.keyboard-open .nw-auth-card #auth-desc { margin-bottom: 12px; }
        }
        @media (min-width: 900px) {
          #app:has(.nw-ob) { max-width: 1160px; padding: 36px; }
          .page.login-page.nw-ob { display: grid; grid-template-columns: minmax(0,1.1fr) minmax(0,1fr); max-width: none; gap: 32px 48px; align-items: center; }
          .nw-ob-top { grid-column: 1 / -1; }
          .nw-welcome { display: flex; flex-direction: column; align-self: stretch; justify-content: center; grid-column: 1; grid-row: 2; padding: 38px; border: 1px solid #665234; border-radius: 28px; background: radial-gradient(ellipse at 70% 25%,#44331f,transparent 65%),#191b1a; color: #eee9de; overflow: hidden; }
          .nw-welcome-kicker { color: #e9bd68; font-size: 10px; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; }
          .nw-welcome h2 { font-size: clamp(32px,3.4vw,46px); font-weight: 500; letter-spacing: -1.6px; line-height: 1.15; color: #fff7e8; margin: 20px 0 16px; }
          .nw-welcome h2 span { color: #edbb59; }
          .nw-welcome p { font-size: 14px; line-height: 1.85; color: #c5c2b8; margin: 0; }
          .nw-welcome-art { display: grid; place-items: center; margin: 26px 0; background: radial-gradient(circle,#edbb591c,transparent 65%); }
          .nw-welcome-art img { width: 210px; height: 210px; object-fit: contain; filter: drop-shadow(0 12px 18px #0006); image-rendering: pixelated; }
          .nw-welcome-tags { display: flex; flex-wrap: wrap; gap: 8px; }
          .nw-welcome-tags span { padding: 6px 10px; border: 1px solid #635238; border-radius: 99px; color: #e6cf9e; font-size: 11px; }
          #landing-section, #auth-section { grid-column: 2; grid-row: 2; min-width: 0; }
          .nw-ob-body h1 { font-size: 25px; }
          .nw-auth-card { padding: 32px; }
        }
        .nw-ob-hero { border: 0; border-radius: 26px; padding: 16px; background: radial-gradient(ellipse at 72% 60%,var(--slide-tone),transparent 72%),var(--surface-sunken); }
        .nw-ob-hero-top { margin-bottom: 0; position: relative; z-index: 2; }
        .nw-scene-label { font-size: 10px; font-weight: 700; letter-spacing: .8px; color: var(--ink-muted); }
        .nw-ob-step-count { padding: 4px 9px; border: 1px solid var(--line); border-radius: 99px; background: var(--surface); }
        .nw-scene { position: relative; height: 220px; isolation: isolate; }
        .nw-scene::before { content: ''; position: absolute; width: 185px; height: 185px; right: -10px; top: 20px; border: 1px dashed var(--line); border-radius: 50%; z-index: -1; }
        .nw-scene::after { content: '✦'; position: absolute; right: 4px; top: 12px; color: var(--accent); font-size: 24px; }
        .nw-mascot { position: absolute; width: 205px; height: 220px; object-fit: contain; right: -20px; bottom: -10px; filter: drop-shadow(0 8px 5px #62462418); pointer-events: none; }
        .nw-mascot[data-pose="hero"] { width: 174px; right: -4px; bottom: -6px; }
        .nw-mascot-speech { position: absolute; left: 0; top: 20px; width: 49%; margin: 0; padding: 12px; border: 1px solid var(--line); border-radius: 16px 16px 4px 16px; background: var(--surface); color: var(--ink); font-size: 12px; line-height: 1.6; box-shadow: 0 4px 12px #62462408; z-index: 1; }
        .nw-scene .nw-ob-art { position: absolute; left: -8px; bottom: 12px; width: 51%; max-width: 190px; transform: rotate(-5deg); }
        .nw-ob .nw-welcome-art { grid-template-columns:1fr 1fr; }
        .nw-ob .nw-welcome-art img { width:100%; max-width:148px; height:auto; }
        .nw-ob[data-slide="medis"] { --accent:#075db8; --accent-ink:#064c99; --accent-tint:#d8edff; }
        .nw-ob[data-slide="medis"] .nw-ob-hero { background:linear-gradient(125deg,var(--surface),var(--info-tint)); }
        :root[data-appearance="dark"] .nw-ob[data-slide="medis"] { --accent:#176aca; --accent-ink:#8ddaff; --accent-tint:#193f64; }
        .nw-ob[data-slide="medis"] .nw-ob-brand strong { font-size:15px; }
        .nw-ob-body h1 { white-space: pre-line; }
        .nw-ob-body > .nw-ob-tag { margin-bottom: 12px; padding: 0; background: transparent; border: 0; font-size: 10px; letter-spacing: 1.3px; }
        .nw-ob-points { border: 0; padding-top: 0; }
        .nw-ob-point { padding: 9px 10px; border: 1px solid var(--line); border-radius: 12px; background: var(--surface); }
        .nw-auth-card { position: relative; }
        .nw-auth-mascot { float: right; width: 76px; height: 86px; object-fit: contain; margin: -8px -6px 0 8px; }
        .nw-auth-card .auth-tabs { clear: both; }
        @media (max-width: 899px) {
          .page.login-page.nw-ob { gap: 20px; }
          .nw-ob-body { padding-top: 20px; }
          .nw-ob-body h1 { font-size: 30px; letter-spacing: -1px; }
          .nw-ob-points { gap: 8px; }
          .nw-ob-foot { margin-top: 8px; }
          .nw-ob-skip { background: transparent; border-color: var(--line); }
        }
        @media (max-width: 359px) {
          .nw-ob-hero { padding: 12px; }
          .nw-mascot { width: 170px; right: -20px; }
          .nw-mascot[data-pose="hero"] { width: 150px; right: -8px; }
          .nw-mascot-speech { font-size: 11px; padding: 10px; }
          .nw-ob-body h1 { font-size: 27px; }
        }
        @media (max-width: 899px) and (max-height: 740px) {
          .nw-scene { height: 180px; }
          .nw-mascot { height: 185px; width: 175px; }
          .nw-mascot[data-pose="hero"] { width: 145px; }
          .nw-scene::before { width: 150px; height: 150px; }
        }
      </style>

      <header class="nw-ob-top">
        <div class="nw-ob-brand">
          ${logoSvg(40)}
          <div>
            <strong>NAWALA</strong>
            <span>Asisten AI &amp; Catatan Rapi</span>
          </div>
        </div>
        <button type="button" class="nw-ob-skip" id="ob-skip">Lewati →</button>
      </header>

      <aside class="nw-welcome" aria-label="Selamat datang di NAWALA">
        <span class="nw-welcome-kicker">Ruang untuk setiap percakapan</span>
        <h2>Percakapan bermakna.<br><span>Catatan tertata.</span></h2>
        <p>Tempat untuk bertanya, merapikan ide, dan menyusun dokumentasi percakapan yang bisa Anda tinjau kembali.</p>
        <div class="nw-welcome-art">${logoSvg(110)}${logoSvg(110, 'medis')}</div>
        <div class="nw-welcome-tags"><span>Asisten harian</span><span>Catatan percakapan</span><span>Umum &amp; Medis</span></div>
      </aside>

      <div id="landing-section" style="display:flex;flex-direction:column;">
        <div class="nw-ob-main" id="ob-slide-box" aria-live="polite"></div>
        <div class="nw-ob-foot">
          <div class="nw-ob-dots" id="ob-dots" role="group" aria-label="Navigasi slide pengenalan"></div>
          <div class="nw-ob-actions">
            <button type="button" class="btn btn-outline btn-prev" id="ob-prev" hidden>← Sebelumnya</button>
            <button type="button" class="btn btn-primary btn-next" id="ob-next">Lanjut →</button>
          </div>
          <button type="button" class="btn btn-outline" id="ob-login">Sudah punya akun? Masuk</button>
        </div>
      </div>

      <main id="auth-section" class="nw-ob-main" hidden>
        <form id="auth-form" class="nw-ob-card nw-auth-card" novalidate aria-labelledby="title">
          <img class="nw-auth-mascot" src="assets/nawala-mascot-laptop.png" alt="" width="76" height="86" />
          <h1 id="title">Selamat datang.</h1>
          <p class="muted" id="auth-desc">Masuk untuk melanjutkan percakapan dan catatan Anda.</p>
          <div class="auth-tabs" role="group" aria-label="Pilih masuk atau buat akun">
            <button type="button" class="auth-tab" id="tab-login" aria-pressed="true">Masuk</button>
            <button type="button" class="auth-tab" id="tab-register" aria-pressed="false">Buat akun</button>
          </div>
          <div class="field">
            <label for="email">Email</label>
            <input id="email" type="email" autocomplete="email" inputmode="email" enterkeyhint="next" autocapitalize="none" spellcheck="false" placeholder="nama@email.com" aria-describedby="error" required />
          </div>
          <div class="field">
            <label for="password">Kata sandi</label>
            <div class="pw-wrap">
              <input id="password" type="password" autocomplete="current-password" enterkeyhint="done" placeholder="Masukkan kata sandi" style="padding-right:70px;" aria-describedby="pw-help error" required />
              <button type="button" class="pw-toggle" id="pw-toggle" aria-label="Tampilkan kata sandi" aria-pressed="false">Lihat</button>
            </div>
            <p id="pw-help" class="nw-auth-help" hidden>Gunakan minimal 6 karakter.</p>
          </div>
          <p id="error" class="error-text" role="alert" style="display:none;"></p>
          <button type="submit" id="submit" class="btn btn-primary" style="margin-top:6px;">Masuk</button>
          <p class="nw-auth-note" id="auth-note">Akun baru akan dipandu memilih tampilan yang paling sesuai dalam 2 langkah singkat.</p>
          <button type="button" class="nw-auth-back" id="back-landing">Baru mengenal NAWALA? Lihat fitur →</button>
        </form>
      </main>
    </div>
  `);
  root.appendChild(el);

  const landingEl = el.querySelector('#landing-section');
  const authEl = el.querySelector('#auth-section');
  const authForm = el.querySelector('#auth-form');
  const skipBtn = el.querySelector('#ob-skip');
  const slideBox = el.querySelector('#ob-slide-box');
  const dotsEl = el.querySelector('#ob-dots');
  const prevBtn = el.querySelector('#ob-prev');
  const nextBtn = el.querySelector('#ob-next');
  const loginBtn = el.querySelector('#ob-login');
  const tabLogin = el.querySelector('#tab-login');
  const tabRegister = el.querySelector('#tab-register');
  const titleEl = el.querySelector('#title');
  const descEl = el.querySelector('#auth-desc');
  const noteEl = el.querySelector('#auth-note');
  const submitEl = el.querySelector('#submit');
  const errorEl = el.querySelector('#error');
  const emailEl = el.querySelector('#email');
  const pwEl = el.querySelector('#password');
  const pwToggle = el.querySelector('#pw-toggle');
  for (const input of [emailEl, pwEl]) {
    input.addEventListener('input', () => {
      input.removeAttribute('aria-invalid');
      errorEl.style.display = 'none';
    });
  }
  emailEl.addEventListener('keydown', (event) => {
    if (event.key === 'Enter') {
      event.preventDefault();
      pwEl.focus();
    }
  });

  function renderSlide() {
    const s = SLIDES[slideIdx];
    const total = SLIDES.length;
    const mode = s.medical ? 'medis' : 'umum';
    el.dataset.slide = mode;
    el.querySelector('.nw-auth-mascot').src = s.medical ? 'assets/medis-hero.png' : 'assets/nawala-mascot-laptop.png';
    el.querySelector('.nw-ob-brand img').replaceWith(h(logoSvg(40, mode)));
    el.querySelector('.nw-ob-brand strong').textContent = s.medical ? 'NAWALA Medis' : 'NAWALA';
    slideBox.innerHTML = `
      <article class="nw-ob-card">
        <div class="nw-ob-hero" style="--slide-tone:${s.tone};">
          <div class="nw-ob-hero-top">
            <span class="nw-scene-label">${s.medical ? 'NAWALA MEDIS' : 'NAWALA UMUM'}</span>
            <span class="nw-ob-step-count">${slideIdx + 1} dari ${total}</span>
          </div>
          <div class="nw-scene">
            <p class="nw-mascot-speech">${s.greeting}</p>
            <div class="nw-ob-art">${slideIllustration(s.art)}</div>
            <img class="nw-mascot" data-pose="${s.mascot}" src="assets/${s.medical ? 'medis-hero' : 'nawala-mascot-' + s.mascot}.png" alt="Maskot NAWALA ${s.medical ? 'Medis' : 'Umum'}" width="205" height="220" />
          </div>
        </div>
        <div class="nw-ob-body">
          <span class="nw-ob-tag">${s.tag}</span>
          <h1>${s.title}</h1>
          <p class="nw-ob-desc">${s.desc}</p>
          <div class="nw-ob-points">
            ${s.points.map((pt) => `
              <div class="nw-ob-point">
                <span class="nw-ob-check" aria-hidden="true">✓</span>
                <span>${pt}</span>
              </div>
            `).join('')}
          </div>
        </div>
      </article>`;
    dotsEl.innerHTML = SLIDES.map((_, i) =>
      `<button type="button" class="nw-ob-dot" data-dot="${i}" aria-label="Slide ${i + 1} dari ${total}" ${i === slideIdx ? 'aria-current="step"' : ''}></button>`
    ).join('');
    dotsEl.querySelectorAll('[data-dot]').forEach((d) => {
      d.onclick = () => {
        slideIdx = Number(d.dataset.dot);
        renderSlide();
      };
    });
    prevBtn.hidden = slideIdx === 0;
    const isLast = slideIdx === total - 1;
    nextBtn.textContent = isLast ? 'Mulai & Buat Akun' : 'Lanjut →';
  }

  let touchStartX = 0;
  slideBox.addEventListener('touchstart', (e) => {
    touchStartX = e.touches[0].clientX;
  }, { passive: true });
  slideBox.addEventListener('touchend', (e) => {
    const dx = e.changedTouches[0].clientX - touchStartX;
    if (Math.abs(dx) < 40) return;
    if (dx < 0 && slideIdx < SLIDES.length - 1) {
      slideIdx++;
      renderSlide();
    } else if (dx > 0 && slideIdx > 0) {
      slideIdx--;
      renderSlide();
    }
  }, { passive: true });

  const onKeyDown = (e) => {
    if (showAuth) return;
    if (e.key === 'ArrowRight' && slideIdx < SLIDES.length - 1) {
      slideIdx++;
      renderSlide();
    } else if (e.key === 'ArrowLeft' && slideIdx > 0) {
      slideIdx--;
      renderSlide();
    }
  };
  window.addEventListener('keydown', onKeyDown);

  prevBtn.onclick = () => {
    if (slideIdx > 0) {
      slideIdx--;
      renderSlide();
    }
  };
  nextBtn.onclick = () => {
    if (slideIdx < SLIDES.length - 1) {
      slideIdx++;
      renderSlide();
    } else {
      openAuth(true);
    }
  };
  loginBtn.onclick = () => openAuth(false);
  skipBtn.onclick = () => openAuth(false);

  function openAuth(registerMode) {
    isRegister = registerMode;
    showAuth = true;
    errorEl.style.display = 'none';
    refresh();
    setTimeout(() => emailEl.focus(), 50);
  }

  function refresh() {
    landingEl.style.display = showAuth ? 'none' : 'flex';
    skipBtn.hidden = showAuth;
    authEl.hidden = !showAuth;
    tabLogin.setAttribute('aria-pressed', String(!isRegister));
    tabRegister.setAttribute('aria-pressed', String(isRegister));
    titleEl.textContent = isRegister ? 'Mulai bersama NAWALA.' : 'Selamat datang.';
    descEl.textContent = isRegister
      ? 'Daftar dengan email Anda, lalu pilih tampilan yang paling cocok.'
      : 'Masuk untuk melanjutkan percakapan dan catatan Anda.';
    noteEl.hidden = !isRegister;
    el.querySelector('#pw-help').hidden = !isRegister;
    submitEl.textContent = loading ? 'Memproses…' : isRegister ? 'Buat akun' : 'Masuk';
    submitEl.disabled = loading;
    tabLogin.disabled = loading;
    tabRegister.disabled = loading;
    el.querySelector('#back-landing').disabled = loading;
    authForm.setAttribute('aria-busy', String(loading));
    pwEl.autocomplete = isRegister ? 'new-password' : 'current-password';
  }

  tabLogin.onclick = () => {
    isRegister = false;
    errorEl.style.display = 'none';
    emailEl.removeAttribute('aria-invalid');
    pwEl.removeAttribute('aria-invalid');
    refresh();
  };
  tabRegister.onclick = () => {
    isRegister = true;
    errorEl.style.display = 'none';
    emailEl.removeAttribute('aria-invalid');
    pwEl.removeAttribute('aria-invalid');
    refresh();
  };
  pwToggle.onclick = () => {
    const show = pwEl.type === 'password';
    pwEl.type = show ? 'text' : 'password';
    pwToggle.textContent = show ? 'Tutup' : 'Lihat';
    pwToggle.setAttribute('aria-label', show ? 'Sembunyikan kata sandi' : 'Tampilkan kata sandi');
    pwToggle.setAttribute('aria-pressed', String(show));
  };
  el.querySelector('#back-landing').onclick = () => {
    showAuth = false;
    errorEl.style.display = 'none';
    renderSlide();
    refresh();
  };

  authForm.onsubmit = async (e) => {
    e.preventDefault();
    if (loading) return;
    const email = emailEl.value.trim();
    const password = pwEl.value;
    emailEl.removeAttribute('aria-invalid');
    pwEl.removeAttribute('aria-invalid');
    if (!email || emailEl.validity.typeMismatch) {
      emailEl.setAttribute('aria-invalid', 'true');
      errorEl.textContent = 'Masukkan alamat email yang valid.';
      errorEl.style.display = 'block';
      emailEl.focus();
      return;
    }
    if (password.length < 6) {
      pwEl.setAttribute('aria-invalid', 'true');
      errorEl.textContent = 'Kata sandi minimal 6 karakter.';
      errorEl.style.display = 'block';
      pwEl.focus();
      return;
    }
    loading = true;
    errorEl.style.display = 'none';
    refresh();
    try {
      const { error, data } = isRegister
        ? await signUpWithEmail(email, password)
        : await signInWithEmail(email, password);
      if (error) throw error;
      if (!data.session) {
        if (isRegister) {
          try { localStorage.setItem('nawala.pending_welcome', '1'); } catch { /* ignore */ }
          markPendingHomeTutorial();
        }
        errorEl.textContent = isRegister
          ? 'Akun berhasil dibuat. Cek email Anda untuk konfirmasi, lalu masuk.'
          : 'Tidak dapat masuk dengan akun ini.';
        errorEl.style.display = 'block';
        return;
      }
      if (isRegister) {
        markPendingHomeTutorial();
        navigate('/welcome');
        return;
      }
      let pendingWelcome = false;
      try { pendingWelcome = localStorage.getItem('nawala.pending_welcome') === '1'; } catch { /* ignore */ }
      if (pendingWelcome && !data.user?.user_metadata?.onboarded) {
        markPendingHomeTutorial();
        navigate('/welcome');
        return;
      }
      getWorkspaceMode(data.user);
      toast('Berhasil masuk.');
      navigate('/home');
    } catch (err) {
      errorEl.textContent = friendlyAuthError(err);
      errorEl.style.display = 'block';
    } finally {
      loading = false;
      refresh();
    }
  };

  renderSlide();
  refresh();

  return {
    dispose() {
      window.removeEventListener('keydown', onKeyDown);
    },
  };
}
