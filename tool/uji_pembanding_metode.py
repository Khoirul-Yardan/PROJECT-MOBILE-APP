"""Eksperimen PA: metode koreksi pembanding (regex, exact, CSC-proxy) vs Fuzzy dan LLM pada 3 rekaman.

    python tool/uji_pembanding_metode.py            # jalankan (LLM lewat Mastra, perlu bridge Claude aktif)
    python tool/uji_pembanding_metode.py --ulang    # abaikan hasil LLM tersimpan dan panggil lagi

Masukan : arsip uji 10 November (data-penelitian/uji-langsung-20261110-lengkap-v3): transkrip STT mentah (T0),
          acuan SEMENTARA (naskah dialog), dan keluaran Fuzzy v3 yang sudah tersimpan. STT TIDAK diulang.
Metode  : T0 | regex | exact | CSC-proxy | Fuzzy v3 (tersimpan) | LLM x3 (Claude lewat Mastra, agent koreksi-stt)
Keluaran: data-penelitian/uji-pembanding-metode-20261118/hasil.json (dapat dihitung ulang tanpa jaringan)
Pagar   : pipeline Bot BPJS tidak disentuh; ini skrip evaluasi offline. Semua data fiktif.
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

ARGS = [a for a in sys.argv[1:] if a.startswith('--')]
sys.argv = sys.argv[:1]  # laporan_3_rekaman membaca argv[1] sebagai nama folder

import laporan_3_rekaman as X  # noqa: E402  (memuat arsip 10 November)
import laporan_hasil_uji as L  # noqa: E402
import metode_koreksi as M  # noqa: E402
from laporan_data_asli import align  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'data-penelitian' / 'uji-pembanding-metode-20261118'
HASIL = OUT / 'hasil.json'
ENDPOINT = 'http://localhost:4111/ai-hub/agents/koreksi-stt/chat'
RUNS = 3
NEG = {'tidak', 'belum', 'bukan', 'nggak', 'enggak', 'ndak', 'tak', 'jangan'}
ANGKA = {'nol', 'satu', 'dua', 'tiga', 'empat', 'lima', 'enam', 'tujuh', 'delapan', 'sembilan', 'sepuluh',
         'sebelas', 'belas', 'puluh', 'ratus', 'seribu', 'setengah'}


def kritis(tok):
    return tok in NEG or tok in ANGKA or any(c.isdigit() for c in tok)


def impact(ref_m, hyp_m):
    """Dampak koreksi per kata acuan, dibanding T0: diperbaiki, dirusak, dan khusus kata kritis."""
    ref = ref_m['ref']
    t0_bad = set(ref_m['ops'])
    hy_bad = set(hyp_m['ops'])
    fixed = sorted(t0_bad - hy_bad)
    broken = sorted(hy_bad - t0_bad)
    ck = [i for i, t in enumerate(ref) if kritis(t)]
    return {
        'diperbaiki': len(fixed), 'dirusak': len(broken),
        'kritis_total': len(ck), 'kritis_salah_t0': sum(i in t0_bad for i in ck),
        'kritis_salah': sum(i in hy_bad for i in ck), 'kritis_dirusak': sum(i in broken for i in ck),
        'contoh_diperbaiki': [(ref[i], ref_m['ops'][i][1]) for i in fixed[:8]],
        'contoh_dirusak': [(ref[i], hy_bad and hyp_m['ops'][i][1]) for i in broken[:8]],
    }


def metrics(ref, hyp, t0_m):
    m = align(ref, hyp)
    out = {k: m[k] for k in ('N', 'S', 'D', 'I', 'wer')}
    out.update(impact(t0_m, m))
    return out


def call_mastra(text, token):
    req = urllib.request.Request(ENDPOINT, json.dumps({'messages': [{'role': 'user', 'content': text}]}).encode('utf-8'),
                                 {'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'})
    t = time.perf_counter()
    with urllib.request.urlopen(req, timeout=150) as r:
        data = json.load(r)
    return data['text'], round((time.perf_counter() - t) * 1000)


def sane(src, out):
    """Pagar kewarasan yang sama dengan BpjsAiService.correctTranscript (0,7 sampai 1,3 kali jumlah kata)."""
    out = re.sub(r'^```[a-zA-Z]*\n([\s\S]*?)\n?```$', r'\1', out.strip()).strip()
    b, a = len(src.split()), len(out.split())
    return out if out and 0.7 * b <= a <= 1.3 * b else None


def dasar_audio(srcs):
    """Identitas audio dan STT tiap rekaman dari arsip: berkas, hash, durasi, mesin STT, pengaturan."""
    out = {}
    for s in srcs:
        _, ev = L.load_archive(ROOT / s['berkas'])
        sess, pre = L.last(ev, 'session'), L.last(ev, 'praproses')
        sc = sess['scenario_number']
        aac = sorted((ROOT / 'audio').glob(f'{sc}-*.aac'))
        d = {'berkas_audio': aac[0].name if aac else None, 'perangkat': sess['device'], 'kondisi': sess['condition'],
             'praproses': {'metode': pre['report']['params']['metode'], 'high_pass_hz': pre['report']['params']['high_pass_hz'],
                           'wav_asli_sha256': pre['input_sha256'], 'wav_praproses_sha256': pre['output_sha256']}, 'var': {}}
        for var in ('raw', 'praproses'):
            t0 = L.last(ev, 't0_stt', audio_variant=var)
            req = L.last(ev, 'stt_start', audio_variant=var)['request']
            d['var'][var] = {'durasi_ms': t0['audio_duration_ms_provider'], 'stt_ms': t0['stt_processing_ms'],
                             'pembicara_terdeteksi': t0.get('speakers_detected'), 'pengaturan_stt': req,
                             'wav_sha256': pre['input_sha256'] if var == 'raw' else pre['output_sha256'],
                             't0_sha256': hashlib.sha256(t0['plain_text'].encode('utf-8')).hexdigest()}
        out[str(sc)] = d
    return out


def env_token():
    for l in (ROOT / 'mastra-test' / '.env').read_text(encoding='utf-8-sig').splitlines():
        if l.startswith('AI_HUB_AGENT_TOKEN='):
            return l.split('=', 1)[1].strip().strip('"\'')
    raise SystemExit('AI_HUB_AGENT_TOKEN tidak ada di mastra-test/.env')


def main():
    R, srcs, checks = X.load()
    refs = [r['ref'] for r in R.values()]
    prev = json.loads(HASIL.read_text(encoding='utf-8')) if HASIL.exists() and '--ulang' not in ARGS else {}
    sents = M.corpus_sentences(refs)
    csc = M.CscProxy(sents)
    token = None
    hasil = {
        'dibuat': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
        'sumber_arsip': srcs, 'cek_wer_arsip_cocok': checks,
        'aturan_sha256': M.rules_sha256(), 'korpus_csc': {'kalimat': len(sents), 'kosakata': len(csc.vocab)},
        'llm': {'via': 'Mastra agent koreksi-stt (Claude lewat Claude Code, alias model sonnet)', 'runs': RUNS,
                'prompt_version': 'koreksi_llm_v1'},
        'stt': {'mesin': 'AssemblyAI', 'dijalankan': 'sekali per jenis audio (uji 10 November); tidak diulang di eksperimen ini'},
        'dasar_audio': dasar_audio(srcs),
        'rekaman': {},
    }
    # prompt hash dihitung dari berkas Dart yang sama dengan uji sebelumnya
    dart = (ROOT / 'app/lib/services/bpjs_service.dart').read_text(encoding='utf-8')
    block = dart[dart.index('static const correctionPrompt ='):dart.index('static const correctionPromptVersion')]
    prompt = ''.join(re.findall(r"'((?:[^'\\]|\\.)*)'", block))
    hasil['llm']['prompt_sha256'] = hashlib.sha256(prompt.encode('utf-8')).hexdigest()

    for sc, rec in sorted(R.items()):
        ref = rec['ref']
        hasil['rekaman'][str(sc)] = {'kode': rec['code'], 'kondisi': rec['cond'], 'var': {}}
        for var, v in rec['var'].items():
            t0 = v['stt_text']
            t0_m = align(ref, t0)
            t0_hash = hashlib.sha256(t0.encode('utf-8')).hexdigest()
            assert v['fz']['input_sha256'] == t0_hash  # Fuzzy tersimpan memakai teks T0 yang sama persis
            assert t0_hash == hasil['dasar_audio'][str(sc)]['var'][var]['t0_sha256']
            entry = {'t0': t0, 't0_sha256': t0_hash, 'ref': ref, 'metode': {}}
            outs = {}
            for nama, fn in (('regex', M.regex_correct), ('exact', M.exact_correct), ('csc_proxy', csc.correct)):
                t = time.perf_counter()
                outs[nama] = (fn(t0), round((time.perf_counter() - t) * 1000, 2))
            outs['fuzzy'] = (v['fz']['text'], v['fz'].get('elapsed_ms'))
            outs['t0'] = (t0, 0)
            for nama, (txt, ms) in outs.items():
                entry['metode'][nama] = {'teks': txt, 'ms': ms, **metrics(ref, txt, t0_m)}
            # LLM x3 lewat Mastra
            old = (prev.get('rekaman', {}).get(str(sc), {}).get('var', {}).get(var, {}).get('llm') or [])
            llm = []
            for run in range(1, RUNS + 1):
                cached = next((x for x in old if x['run'] == run and x.get('status') == 'success'), None)
                if cached:
                    llm.append(cached)
                    continue
                token = token or env_token()
                try:
                    raw, ms = call_mastra(t0, token)
                    txt = sane(t0, raw)
                    row = {'run': run, 'status': 'success' if txt else 'ditolak_pagar_kewarasan', 'ms': ms}
                    if txt:
                        row.update({'teks': txt, **metrics(ref, txt, t0_m)})
                    else:
                        row['teks_mentah_ditolak'] = raw
                except Exception as e:  # noqa: BLE001
                    row = {'run': run, 'status': 'gagal', 'galat': type(e).__name__}
                llm.append(row)
                print(f'rekaman {sc} {var} LLM {run}: {row["status"]}', flush=True)
            entry['llm'] = llm
            ok = [x for x in llm if x['status'] == 'success']
            if len(ok) >= 2:
                pairs = [(a, b) for i, a in enumerate(ok) for b in ok[i + 1:]]
                entry['llm_konsistensi_wer_antar_pemanggilan'] = sum(align(a['teks'], b['teks'])['wer'] for a, b in pairs) / len(pairs)
            hasil['rekaman'][str(sc)]['var'][var] = entry
    OUT.mkdir(parents=True, exist_ok=True)
    HASIL.write_text(json.dumps(hasil, ensure_ascii=False, indent=1), encoding='utf-8')
    print('tersimpan:', HASIL)


if __name__ == '__main__':
    main()
