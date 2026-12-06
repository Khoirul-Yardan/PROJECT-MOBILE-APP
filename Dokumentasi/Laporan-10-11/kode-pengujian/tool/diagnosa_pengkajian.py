"""Diagnosa kenapa format pengkajian gagal dibuat: ulangi panggilan, catat jumlah bagian jawaban,
finishReason, dan apakah JSON bisa dibaca (logika sama dengan PengkajianFormat.parse)."""
import json, sys, time, urllib.request, urllib.error
from pathlib import Path
import laporan_hasil_uji as L

ROOT = Path(__file__).resolve().parent.parent
folder, model = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'gemini-3.5-flash-lite')
n = int(sys.argv[3]) if len(sys.argv) > 3 else 4
key = [l.split('=', 1)[1].strip().strip('"') for l in (ROOT / 'mastra-test/.env').read_text().splitlines() if l.startswith('GOOGLE_API_KEY=')][0]
src = (ROOT / 'app/lib/services/bpjs_format.dart').read_text(encoding='utf-8')
a = src.index('static const prompt =') + len('static const prompt =')
raw = src[a:src.index("';", a) + 1]
PROMPT = ''.join(ln.strip()[1:-1] for ln in raw.split(chr(10)) if ln.strip().startswith("'") and ln.strip().endswith("'")).replace('\\"', '"')
KEYS = ['keluhan_utama']
out = []
for f in sorted((ROOT / 'data-penelitian' / folder / 'ekspor').rglob('*-data.json')):
    _, ev = L.load_archive(f)
    sc = L.last(ev, 'session')['scenario_number']
    for d in L.all_of(ev, 'dokumentasi_koreksi'):
        if d['status'] == 'success' or d.get('pengkajian') is not None:
            continue
        label, var = d['input_label'], d['audio_variant']
        t0 = L.last(ev, 't0_stt', audio_variant=var)['plain_text']
        if label == 'mentah':
            text = t0
        elif label == 'fuzzy':
            text = L.last(ev, 'koreksi_fuzzy', audio_variant=var)['text']
        else:
            text = next(x['text'] for x in L.all_of(ev, 'koreksi_llm', audio_variant=var) if x['status'] == 'success')
        for i in range(n):
            time.sleep(4)
            body = {'systemInstruction': {'parts': [{'text': PROMPT}]}, 'contents': [{'role': 'user', 'parts': [{'text': text}]}]}
            req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                         json.dumps(body).encode(), {'x-goog-api-key': key, 'content-type': 'application/json'})
            try:
                r = json.load(urllib.request.urlopen(req, timeout=90))
                c = r['candidates'][0]
                parts = c['content']['parts']
                first = parts[0].get('text', '')
                alltxt = ''.join(p.get('text', '') for p in parts)

                def ok(t):
                    s, e = t.find('{'), t.rfind('}')
                    if s == -1 or e <= s:
                        return 'tidak ada JSON'
                    try:
                        j = json.loads(t[s:e + 1])
                    except Exception as ex:
                        return 'JSON rusak'
                    return 'berhasil' if str(j.get('keluhan_utama', '')).strip() else 'keluhan_utama kosong'
                res = {'rekaman': sc, 'audio': var, 'dari': label, 'bagian_jawaban': len(parts), 'finishReason': c.get('finishReason'),
                       'hasil_bagian_pertama_saja': ok(first), 'hasil_semua_bagian': ok(alltxt)}
            except urllib.error.HTTPError as ex:
                res = {'rekaman': sc, 'audio': var, 'dari': label, 'hasil_bagian_pertama_saja': f'HTTP {ex.code}'}
            out.append(res)
            print(res)
(ROOT / 'data-penelitian' / folder / 'diagnosa-pengkajian.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
