"""Diagnosa ALASAN panggilan LLM koreksi gagal (kode aplikasi hanya mengembalikan 'gagal' tanpa sebab).

    python tool/diagnosa_gagal_llm.py <folder-uji> [model] [ulang]

Mengulang panggilan koreksi dengan prompt yang sama pada teks STT tiap rekaman (audio asli) lalu
mencatat penyebab tiap kegagalan: kode HTTP (503 sibuk, 429 kuota, dst.), jawaban kosong, atau
panjang jawaban ditolak aturan 70%-130% kata. Ini DIAGNOSA BARU (bukan pemeriksaan ulang panggilan
lama), jadi hanya menunjukkan jenis penyebab yang lazim. Hasil: data-penelitian/<folder>/diagnosa-gagal-llm.json
"""
import json, sys, time, urllib.request, urllib.error
from pathlib import Path
import laporan_hasil_uji as L

ROOT = Path(__file__).resolve().parent.parent
folder = sys.argv[1]
model = sys.argv[2] if len(sys.argv) > 2 else 'gemini-3.5-flash-lite'
n = int(sys.argv[3]) if len(sys.argv) > 3 else 5
key = [l.split('=', 1)[1].strip().strip('"') for l in (ROOT / 'mastra-test/.env').read_text().splitlines() if l.startswith('GOOGLE_API_KEY=')][0]
src = (ROOT / 'app/lib/services/bpjs_service.dart').read_text(encoding='utf-8')
a = src.index('static const correctionPrompt =') + len('static const correctionPrompt =')
raw = src[a:src.index("';", a) + 1]
parts = []
for ln in raw.split(chr(10)):
    ln = ln.strip()
    if ln.startswith("'") and ln.endswith("'"):
        parts.append(ln[1:-1])
PROMPT = ''.join(parts).replace('\\"', '"')
out = {'model': model, 'percobaan': []}
for f in sorted((ROOT / 'data-penelitian' / folder / 'ekspor').rglob('*-data.json')):
    _, ev = L.load_archive(f)
    sc = L.last(ev, 'session')['scenario_number']
    text = L.last(ev, 't0_stt', audio_variant='raw')['plain_text']
    before = len(text.split())
    for i in range(n):
        time.sleep(4)
        body = {'systemInstruction': {'parts': [{'text': PROMPT}]}, 'contents': [{'role': 'user', 'parts': [{'text': text}]}]}
        req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                     json.dumps(body).encode(), {'x-goog-api-key': key, 'content-type': 'application/json'})
        t0 = time.time()
        try:
            r = json.load(urllib.request.urlopen(req, timeout=90))
            c = r['candidates'][0]
            txt = ''.join(p.get('text', '') for p in c['content']['parts']).strip()
            after = len(txt.split())
            if not txt:
                why = 'jawaban kosong'
            elif after < before * 0.7 or after > before * 1.3:
                why = f'ditolak aturan panjang ({after} kata dari {before})'
            else:
                why = 'berhasil'
            fr = c.get('finishReason')
        except urllib.error.HTTPError as ex:
            why, fr = f'server menolak: HTTP {ex.code}', None
        except Exception as ex:
            why, fr = f'galat: {type(ex).__name__}', None
        out['percobaan'].append({'rekaman': sc, 'hasil': why, 'finishReason': fr, 'detik': round(time.time() - t0, 1)})
        print(sc, why, fr)
(ROOT / 'data-penelitian' / folder / 'diagnosa-gagal-llm.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
