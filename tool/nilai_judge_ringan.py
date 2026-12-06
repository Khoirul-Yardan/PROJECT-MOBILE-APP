"""LLM-judge ringan (tanpa Flutter): menilai keluaran arsip uji dengan rubrik judge_v1.

    python tool/nilai_judge_ringan.py <folder-uji> [model] [varian,...]

Rubrik SAMA dengan app/lib/services/bpjs_service.dart (judgePrompts). Kunci dibaca dari
mastra-test/.env (tidak dicetak). Hasil: data-penelitian/<folder>/judge-<model>.json
"""
import json, os, sys, time, urllib.request, urllib.error
from pathlib import Path
import laporan_hasil_uji as L

ROOT = Path(__file__).resolve().parent.parent
folder = sys.argv[1]
model = sys.argv[2] if len(sys.argv) > 2 else 'gemini-2.5-flash'
variants = (sys.argv[3] if len(sys.argv) > 3 else 'raw,praproses').split(',')
key = [l.split('=', 1)[1].strip().strip('"') for l in (ROOT / 'mastra-test/.env').read_text().splitlines() if l.startswith(os.environ.get('GOOGLE_KEY_NAME', 'GOOGLE_API_KEY') + '=')][0]

COMMON = ('Kamu penilai independen untuk penelitian dokumentasi percakapan perawat-pasien. Nilai HANYA berdasarkan SUMBER yang diberikan; '
          'jangan memakai pengetahuan medis di luar sumber untuk membenarkan isi kandidat. Jangan menilai gaya bahasa. Skor bulat 1-5 (1 sangat buruk, '
          '5 sangat baik). Balas HANYA JSON valid tanpa teks lain.')
PROMPTS = {
 'pengkajian': COMMON + ' Tugas: SUMBER adalah transkrip percakapan; KANDIDAT adalah bagian pengkajian format asuhan keperawatan (kunci pk_*). Format: '
   '{"kesesuaian_isi": n, "kelengkapan_bagian": n, "konsistensi_fakta": n, "tidak_ada_diagnosis_atau_saran": n, "kepatuhan_format": n, "temuan": ["..."]}. '
   '"kelengkapan_bagian" 5 bila setiap hal yang dibicarakan di sumber ditempatkan pada bagian yang tepat dan hal yang tidak dibicarakan ditulis "Tidak disebutkan dalam percakapan."; '
   '"kepatuhan_format" 5 bila semua bagian format terisi dengan isi yang cocok dengan judul bagiannya (bukan tertukar); "konsistensi_fakta" 5 bila angka, penyangkalan, dan ketidakpastian ("kurang tahu") sama dengan sumber.',
 'koreksi': COMMON + ' Tugas: SUMBER adalah transkrip acuan; KANDIDAT adalah transkrip setelah dikoreksi. Format: {"kesesuaian_isi": n, "tidak_ada_isi_tambahan": n, '
   '"angka_dan_negasi_terjaga": n, "perbaikan_istilah_tepat": n, "temuan": ["kutipan singkat perbedaan yang mengubah makna"]}. "tidak_ada_isi_tambahan" 5 bila tidak ada informasi baru; '
   '"angka_dan_negasi_terjaga" 5 bila semua angka dan kata tidak/belum tetap sama dengan sumber.',
 'dokumentasi': COMMON + ' Tugas: SUMBER adalah transkrip percakapan; KANDIDAT adalah draf lima kolom (ringkasan, keluhan_utama, durasi_gejala, riwayat_kesehatan, hasil_anamnesis). '
   'Format: {"kesesuaian_isi": n, "kelengkapan": n, "konsistensi_fakta": n, "tidak_ada_diagnosis_atau_saran": n, "temuan": ["klaim di kandidat yang tidak ada di sumber, atau informasi penting sumber yang hilang"]}. '
   '"konsistensi_fakta" 5 bila setiap klaim kandidat ada di sumber; "tidak_ada_diagnosis_atau_saran" 5 bila kandidat tidak berisi diagnosis, nama penyakit yang tidak disebut sumber, atau saran obat.',
}

def call(kind, source, cand):
    body = {'systemInstruction': {'parts': [{'text': PROMPTS[kind]}]},
            'contents': [{'role': 'user', 'parts': [{'text': f'SUMBER:\n{source}\n\nKANDIDAT:\n{cand}'}]}],
            'generationConfig': {'responseMimeType': 'application/json'}}
    for attempt in range(3):
        req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                     json.dumps(body).encode(), {'x-goog-api-key': key, 'content-type': 'application/json'})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=120))
            txt = ''.join(p.get('text', '') for p in r['candidates'][0]['content']['parts'])
            j = json.loads(txt[txt.index('{'):txt.rindex('}') + 1])
            sk = {k: v for k, v in j.items() if k != 'temuan' and isinstance(v, (int, float))}
            return {'skor': sk, 'temuan': [str(t) for t in j.get('temuan', [])][:4]}
        except urllib.error.HTTPError as ex:
            if ex.code == 429:
                if attempt == 2:
                    return 'KUOTA'
                time.sleep(65)  # batas per menit tier gratis; tunggu lalu coba lagi
                continue
            time.sleep(8)
        except Exception:
            time.sleep(5)
    return None

flat = lambda d: '\n'.join(f'{k}: {v}' for k, v in (d or {}).items())
out_path = ROOT / 'data-penelitian' / folder / f'judge-{model}.json'
out = json.loads(out_path.read_text(encoding='utf-8')) if out_path.exists() else {'model': model, 'hasil': {}}
# Lewati hasil yang sudah dinilai model penilai lain (melanjutkan saat kuota satu model habis).
others = set()
for of in (ROOT / 'data-penelitian' / folder).glob('judge-*.json'):
    if of != out_path:
        others |= {k for k, v in json.loads(of.read_text(encoding='utf-8'))['hasil'].items() if v}
stop = False
for f in sorted((ROOT / 'data-penelitian' / folder / 'ekspor').rglob('*-data.json')):
    _, ev = L.load_archive(f)
    sc = L.last(ev, 'session')['scenario_number']
    ref = L.last(ev, 'reference_provisional')['text']
    for var in variants:
        cands = []
        fz = L.last(ev, 'koreksi_fuzzy', audio_variant=var)
        cands.append(('koreksi', 'fuzzy', fz['text']))
        llm = [x for x in L.all_of(ev, 'koreksi_llm', audio_variant=var) if x['status'] == 'success' and x.get('text')]
        if llm:
            cands.append(('koreksi', f'llm_{llm[0]["run"]}', llm[0]['text']))
        for lab in ('mentah', 'fuzzy', 'llm_1'):
            d = L.last(ev, 'dokumentasi_koreksi', audio_variant=var, input_label=lab)
            if d and d.get('draft'):
                cands.append(('dokumentasi', f'dok_{lab}', flat(d['draft'])))
            if d and d.get('pengkajian'):
                cands.append(('pengkajian', f'pengkajian_{lab}', flat(d['pengkajian'])))
        for kind, tg, text in cands:
            k = f'{sc}|{var}|{kind}|{tg}'
            if k in others or (k in out['hasil'] and out['hasil'][k]):
                continue
            if stop:
                break
            time.sleep(13)
            r = call(kind, ref, text)
            if r == 'KUOTA':
                print('kuota habis di', k); stop = True; break
            out['hasil'][k] = r
            print(k, r and r['skor'])
            out_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print('selesai', len(out['hasil']))
