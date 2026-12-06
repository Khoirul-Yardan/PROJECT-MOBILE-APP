"""Buat ulang (terpisah) format pengkajian yang gagal dibuat pada uji langsung, lalu tambahkan sebagai
kejadian baru pada ekspor arsip dengan tanda `dibuat_ulang_terpisah`. Logika baca jawaban sama dengan
PengkajianFormat.parse (bpjs_format.dart) dan jawaban Gemini digabung dari semua bagian (K-021).

    python tool/lengkapi_dokumentasi_gagal.py <folder-uji> [model]
"""
import json, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path
import laporan_hasil_uji as L

ROOT = Path(__file__).resolve().parent.parent
folder = sys.argv[1]
model = sys.argv[2] if len(sys.argv) > 2 else 'gemini-3.5-flash-lite'
key = [l.split('=', 1)[1].strip().strip('"') for l in (ROOT / 'mastra-test/.env').read_text().splitlines() if l.startswith('GOOGLE_API_KEY=')][0]
src = (ROOT / 'app/lib/services/bpjs_format.dart').read_text(encoding='utf-8')
a = src.index('static const prompt =') + len('static const prompt =')
raw = src[a:src.index("';", a) + 1]
PROMPT = ''.join(ln.strip()[1:-1] for ln in raw.split(chr(10)) if ln.strip().startswith("'") and ln.strip().endswith("'")).replace('\\"', '"')
KEYS = ['keluhan_utama', 'riwayat_penyakit_sekarang', 'riwayat_penyakit_dahulu', 'riwayat_penyakit_keluarga', 'pola_nutrisi', 'pola_eliminasi',
        'pola_aktivitas', 'pola_istirahat_tidur', 'pola_kebersihan_diri', 'kebiasaan_merokok_alkohol', 'terapi_obat_digunakan', 'data_subjektif', 'belum_tergali']
NM = 'Tidak disebutkan dalam percakapan.'


def parse(reply):
    s, e = reply.find('{'), reply.rfind('}')
    if s == -1 or e <= s:
        return None
    try:
        j = json.loads(reply[s:e + 1])
    except Exception:
        return None
    if not isinstance(j, dict):
        return None

    def text(v):
        if v is None:
            return NM
        if isinstance(v, list):
            lines = [str(x).strip() for x in v if str(x).strip()]
            return '\n'.join(x if x.startswith('- ') else '- ' + x for x in lines) if lines else NM
        t = str(v).strip()
        return t or NM
    out = {'pk_' + k: text(j.get(k)) for k in KEYS}
    return None if out['pk_keluhan_utama'] == NM else out


def call(text):
    body = {'systemInstruction': {'parts': [{'text': PROMPT}]}, 'contents': [{'role': 'user', 'parts': [{'text': text}]}]}
    req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                 json.dumps(body).encode(), {'x-goog-api-key': key, 'content-type': 'application/json'})
    r = json.load(urllib.request.urlopen(req, timeout=90))
    parts = r['candidates'][0]['content']['parts']
    return ''.join(p.get('text', '') for p in parts if p.get('thought') is not True)


for f in sorted((ROOT / 'data-penelitian' / folder / 'ekspor').rglob('*-data.json')):
    data = json.loads(f.read_text(encoding='utf-8'))
    ev = data['events']
    changed = False
    for x in [e for e in ev if e['stage'] == 'dokumentasi_koreksi']:
        d = x['data']
        if d['status'] == 'success' or d.get('pengkajian') is not None or not d.get('draft') or len(d['draft']) < 5:
            continue
        var, label = d['audio_variant'], d['input_label']
        t0 = L.last(ev, 't0_stt', audio_variant=var)['plain_text']
        text = {'mentah': t0}.get(label) or (L.last(ev, 'koreksi_fuzzy', audio_variant=var)['text'] if label == 'fuzzy' else
                                              next(y['text'] for y in L.all_of(ev, 'koreksi_llm', audio_variant=var) if y['status'] == 'success'))
        pk = None
        for i in range(5):
            try:
                pk = parse(call(text))
            except Exception as ex:
                print('galat', type(ex).__name__)
            if pk:
                break
            time.sleep(6)
        if pk:
            nd = dict(d, status='success', pengkajian=pk, konformitas=None, dibuat_ulang_terpisah=True, percobaan_pengkajian_ulang=i + 1,
                      catatan_ulang='Dibuat ulang terpisah setelah gagal 3 kali pada uji; jawaban model digabung dari semua bagian.')
            ev.append({'stage': 'dokumentasi_koreksi', 'at_utc': datetime.now(timezone.utc).isoformat(), 'data': nd})
            changed = True
            print('dilengkapi:', f.name[:20], var, label)
        else:
            print('masih gagal:', var, label)
    if changed:
        f.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
