"""Uji metode koreksi pada transkrip STT dataset v3: T0 | regex | exact | CSC-proxy | Fuzzy v3 | LLM x3.

    python -I tool/sintesis/uji_metode.py             # offline (regex/exact/CSC/fuzzy) + LLM (butuh kunci Gemini); aman diulang
    python -I tool/sintesis/uji_metode.py --tanpa-llm
Keluaran: data-penelitian/suara-sintetis-v3/metode.json (teks keluaran tiap metode; skor dihitung di analisis_metode.py).
Pagar: SINTETIS; hanya evaluasi offline; pipeline Bot BPJS tidak disentuh.
Adil: korpus CSC leave-one-scenario-out (kalimat skenario yang diuji tidak ikut korpus); lihat catatan fuzzy v3 di laporan.
"""
import csv, json, pathlib, re, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "tool"))
import metode_koreksi as M  # noqa: E402
import llm_koreksi as LK  # noqa: E402

DATA = ROOT / "data-penelitian/suara-sintetis-v3"
OUT = DATA / "metode.json"
EXE = ROOT / "data-penelitian/bin-koreksi-fuzzy.exe"
RUNS = 3
ARGS = set(a for a in sys.argv[1:] if a.startswith("--"))


def korpus_loso(n_uji, naskah):
    """Kalimat dari naskah skenario LAIN + bank kalimat (tanpa skenario yang diuji)."""
    sents = []
    for n in naskah:
        if n["no"] == n_uji:
            continue
        for _, t in n["dlg"]:
            sents += [s for s in re.split(r"(?<=[.?!])\s+", t) if s.strip()]
    bank = ROOT / "docs/PAKET-UJI-PA/UJI-PER-KALIMAT/bank-kalimat.csv"
    if bank.exists():
        for row in csv.DictReader(bank.open(encoding="utf-8")):
            if row.get("naskah_id_baku"):
                sents.append(row["naskah_id_baku"])
    return sents


def main():
    H = json.loads((DATA / "hasil_stt.json").read_text(encoding="utf-8"))
    meta = {m["file"]: m for m in json.loads((DATA / "meta.json").read_text(encoding="utf-8"))}
    naskah = json.loads((ROOT / "data-penelitian/suara-sintetis/naskah.json").read_text(encoding="utf-8"))
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    keys = [k for k in H if k.startswith("utama/")]
    # 1) metode offline
    csc_cache = {}
    for k in keys:
        if k in res and "metode" in res[k]:
            continue
        m = meta[H[k]["file"]]
        t0 = H[k]["hyp"]
        if m["naskah"] not in csc_cache:
            csc_cache[m["naskah"]] = M.CscProxy(korpus_loso(m["naskah"], naskah))
        e = {"file": H[k]["file"], "n": H[k]["n"], "peserta": m["peserta"], "naskah": m["naskah"], "kondisi": m["kondisi"], "t0": t0, "metode": {}}
        for nama, fn in (("regex", M.regex_correct), ("exact", M.exact_correct), ("csc_proxy", csc_cache[m["naskah"]].correct)):
            t = time.perf_counter(); txt = fn(t0)
            e["metode"][nama] = {"teks": txt, "ms": round((time.perf_counter() - t) * 1000, 2)}
        res[k] = e
    # 2) fuzzy v3 (kode aplikasi)
    need = {k: res[k]["t0"] for k in keys if "fuzzy_v3" not in res[k]["metode"]}
    if need:
        fin, fout = DATA / "_fz_in.json", DATA / "_fz_out.json"
        fin.write_text(json.dumps(need, ensure_ascii=False), encoding="utf-8")
        subprocess.run([str(EXE), str(fin), str(fout)], check=True, capture_output=True)
        fo = json.loads(fout.read_text(encoding="utf-8"))
        for k, v in fo.items():
            res[k]["metode"]["fuzzy_v3"] = {"teks": v["teks"], "ms": round(v["ms"], 3), "perubahan": v["perubahan"]}
        fin.unlink(); fout.unlink()
    OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    print("offline selesai:", len(keys), "masukan", flush=True)
    if "--tanpa-llm" in ARGS:
        return
    # 3) LLM x RUNS (dilanjutkan; berhenti bila kuota harian habis)
    n = 0
    for run in range(1, RUNS + 1):
        for k in keys:
            e = res[k]
            e.setdefault("llm", [])
            if any(x["run"] == run and x["status"] in ("success", "ditolak_pagar_kewarasan") for x in e["llm"]):
                continue
            txt, st, ms = LK.koreksi(e["t0"])
            e["llm"] = [x for x in e["llm"] if x["run"] != run] + [{"run": run, "status": st, "ms": ms, **({"teks": txt} if txt else {})}]
            n += 1
            if n % 10 == 0:
                OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
                print("LLM", n, "panggilan", flush=True)
            if st == "kuota_harian_habis":
                OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
                print("berhenti: kuota harian LLM habis"); return
            time.sleep(0.5)
    e = None
    res["_meta"] = {"model_llm": LK.MODEL, "prompt_sha256": LK.PROMPT_SHA, "prompt_version": "koreksi_llm_v1", "runs": RUNS,
                    "aturan_sha256": M.rules_sha256(), "stt": "faster-whisper large-v3-turbo (lokal)"}
    OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    print("selesai, LLM", n, "panggilan baru")


if __name__ == "__main__":
    main()
