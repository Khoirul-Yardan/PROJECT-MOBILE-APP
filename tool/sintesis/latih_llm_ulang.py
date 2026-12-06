"""Ulangi koreksi LLM TERLATIH (few-shot) agar tiap masukan memiliki 3 jalan (jalan 1 = hasil lama pada latih.json / latih_asli.json).

    python -I tool/sintesis/latih_llm_ulang.py          # melanjutkan yang belum berhasil
Peserta uji = 12 peserta lain dari dataset v3 (P02-P05, P07-P10, P17-P20; 7 kondisi x N0/N2) + 8 audio asli (N0/N2).
Prompt terlatih sama dengan K-029: lipatan v3 untuk peserta v3; model 'semua' (N01-N06) dan 'tanpa12' (L01, L02) untuk audio asli.
Keluaran: data-penelitian/uji-campuran-20261125/latih_llm_ulang.json. Kunci Gemini dibaca dari GEMINI_API_KEY (tidak disimpan).
"""
import json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import latih_metode as LM  # noqa: E402
import llm_koreksi as LK  # noqa: E402
from v4_campuran import DATA as DC  # noqa: E402

OUT = DC / "latih_llm_ulang.json"
PES = ["P02", "P03", "P04", "P05", "P07", "P08", "P09", "P10", "P17", "P18", "P19", "P20"]
RUNS = (2, 3)


def main():
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    prompts = {}
    for fi, uji in enumerate(LM.FOLDS):
        prompts[f"f{fi}"] = LM.prompt_terlatih(LM.pasangan_latih(set(range(1, 11)) - set(uji)))[0]
    prompts["semua"] = LM.prompt_terlatih(LM.pasangan_latih(set(range(1, 11))))[0]
    prompts["tanpa12"] = LM.prompt_terlatih(LM.pasangan_latih(set(range(3, 11))))[0]
    L3 = json.loads((LM.DATA / "latih.json").read_text(encoding="utf-8"))
    fold_of = {s: f"f{i}" for i, uji in enumerate(LM.FOLDS) for s in uji}
    jobs = []
    for k, e in L3["entri"].items():
        if e["peserta"] in PES:
            for r in RUNS:
                jobs.append((f"v3|{k}", r, e["t0"], prompts[fold_of[e["naskah"]]]))
    LA = json.loads((DC / "latih_asli.json").read_text(encoding="utf-8"))
    for k, e in LA["entri"].items():
        for r in RUNS:
            jobs.append((f"asli|{k}", r, e["t0"], prompts[e["model_latih"]]))
    todo = [j for j in jobs if res.get(j[0], {}).get(str(j[1]), {}).get("status") != "success"]
    print("total", len(jobs), "perlu", len(todo), flush=True)

    def kerja(j):
        key, r, t0, pr = j
        txt, st, ms = LK.koreksi(t0, prompt_sistem=pr, coba=4)
        return key, r, txt, st, ms

    n = 0
    with ThreadPoolExecutor(3) as ex:
        for fut in as_completed([ex.submit(kerja, j) for j in todo]):
            key, r, txt, st, ms = fut.result()
            res.setdefault(key, {})[str(r)] = dict(status=st, ms=ms, **({"teks": txt} if txt else {}))
            n += 1
            if n % 20 == 0:
                OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8"); print(n, "/", len(todo), flush=True)
    OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    import collections
    print("selesai", dict(collections.Counter(x["status"] for v in res.values() for x in v.values())))


if __name__ == "__main__":
    main()
