"""Terapkan metode koreksi TERLATIH (dilatih pada dataset Gemini v3, naskah lama) pada transkrip rekaman ASLI.

    python -I tool/sintesis/latih_asli.py [--tanpa-llm] [--model gemini-3.1-flash-lite]

Tanpa kebocoran naskah: N01-N06 (naskah PDF baru, tidak ada di v3) memakai model yang dilatih dari 10 skenario v3;
L01 (naskah lama no.1) dan L02 (no.2) memakai model yang dilatih HANYA dari skenario 3-10 (sama dengan lipatan f0 pada K-029).
Keluaran: data-penelitian/uji-campuran-20261125/latih_asli.json. Kunci Gemini dibaca dari GEMINI_API_KEY (tidak disimpan).
"""
import json, pathlib, sys, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import latih_metode as LM  # noqa: E402
import llm_koreksi as LK  # noqa: E402
from skor import norm  # noqa: E402
from v4_campuran import DATA as DC  # noqa: E402

OUT = DC / "latih_asli.json"
ARGS = sys.argv[1:]
MODEL = ARGS[ARGS.index("--model") + 1] if "--model" in ARGS else LK.MODEL


def latih(sk, tag):
    P = LM.pasangan_latih(sk)
    vocab = LM.kosakata(sk)
    kamus, rules = LM.latih_exact(P, vocab), LM.latih_regex(P, vocab)
    csc, info_csc = LM.latih_csc(sk)
    fz, info_fz = LM.latih_fuzzy(sk, tag)
    pr, nex = LM.prompt_terlatih(P)
    return dict(kamus=kamus, rules=rules, csc=csc, fz=fz, prompt=pr), dict(skenario_latih=sorted(sk), pasangan_latih=len(P), exact_kamus=len(kamus), regex_aturan=len(rules),
                                                                          csc=info_csc, fuzzy=info_fz, llm_contoh=nex)


def main():
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"model": {}, "entri": {}}
    meta = json.loads((DC / "metode.json").read_text(encoding="utf-8"))
    meta.pop("_meta", None)
    asli = {k: e for k, e in meta.items() if e["jenis"] == "asli"}
    modelsets = {"semua": set(range(1, 11)), "tanpa12": set(range(3, 11))}
    M = {}
    for tag, sk in modelsets.items():
        M[tag], res["model"][tag] = latih(sk, "a_" + tag)
    for k, e in asli.items():
        tag = "tanpa12" if e["kode"] in ("L01", "L02") else "semua"
        m = M[tag]
        r = res["entri"].setdefault(k, dict(id=e["id"], kode=e["kode"], n=e["n"], model_latih=tag, t0=e["t0"], metode={}))
        t0 = e["t0"]
        for nama, fn in (("exact_l", lambda t: LM.pakai_exact(m["kamus"], t)), ("regex_l", lambda t: LM.pakai_regex(m["rules"], t)), ("csc_l", m["csc"].correct)):
            a = time.perf_counter(); r["metode"][nama] = dict(teks=fn(t0), ms=round((time.perf_counter() - a) * 1000, 3))
    for tag in modelsets:
        keys = [k for k, r in res["entri"].items() if r["model_latih"] == tag]
        o = LM.jalankan_fuzzy({k: res["entri"][k]["t0"] for k in keys}, M[tag]["fz"], "a_" + tag)
        for k, v in o.items():
            res["entri"][k]["metode"]["fuzzy_l"] = dict(teks=v["teks"], ms=round(v["ms"], 3))
    OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    print("offline selesai:", len(res["entri"]), "masukan")
    if "--tanpa-llm" in ARGS:
        return
    for k, r in res["entri"].items():
        if r.get("llm_l", {}).get("status") == "success" and r["llm_l"].get("model") == MODEL:
            continue
        txt, st, ms = LK.koreksi(r["t0"], model=MODEL, prompt_sistem=M[r["model_latih"]]["prompt"], coba=3)
        r["llm_l"] = dict(status=st, ms=ms, model=MODEL, **({"teks": txt} if txt else {}))
        print(k[:40], st, flush=True)
        OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
        if st == "kuota_harian_habis":
            break


if __name__ == "__main__":
    main()
