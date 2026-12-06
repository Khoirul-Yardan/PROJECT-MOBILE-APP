"""Uji metode koreksi transkrip pada data CAMPURAN (asli + sintetis), lanjutan K-029.

Masukan = transkrip Whisper lokal dari tool/sintesis/v4_campuran.py (hasil_stt.json): rekaman ASLI N01-N06 + L01, SINTETIS N01-N10 (D35/D50/D60), N0 dan N2.
Metode: T0 | regex | exact | CSC-proxy (korpus leave-one-scenario-out) | Fuzzy v3 (bin-koreksi-fuzzy.exe) | LLM (koreksi_llm_v1).
Metrik:
  - SINTETIS: WER terhadap naskah (valid: ucapan = naskah) + kata diperbaiki/dirusak.
  - ASLI: WER terhadap naskah TIDAK valid (pemeran berimprovisasi). Dipakai recall kata isi dan kata kritis naskah (tidak peka sisipan),
    kata isi diperbaiki/dirusak, jumlah kata diubah. WER terhadap acuan manual dihitung bila berkas acuan berstatus DIVERIFIKASI.
    python -I tool/sintesis/uji_metode_campuran.py [--tanpa-llm] [--model gemini-3.5-flash]
Keluaran: data-penelitian/uji-campuran-20261125/metode.json, analisis_metode.json.
"""
import csv, json, pathlib, re, subprocess, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "tool"))
import metode_koreksi as M  # noqa: E402
import llm_koreksi as LK  # noqa: E402
from skor import norm, KRITIS  # noqa: E402
import v4_campuran as V4  # noqa: E402

DATA = V4.DATA
OUT = DATA / "metode.json"
EXE = ROOT / "data-penelitian/bin-koreksi-fuzzy.exe"
ARGS = sys.argv[1:]
MODEL = ARGS[ARGS.index("--model") + 1] if "--model" in ARGS else LK.MODEL
RUNS_ASLI, RUNS_SINT = 3, 1


def korpus(kode):
    """Kalimat naskah LAIN (PDF baru + naskah lama v5) + bank kalimat; skenario yang diuji dikeluarkan."""
    sents = []
    pdf = json.loads((DATA / "naskah_pdf.json").read_text(encoding="utf-8"))
    for n in pdf:
        if kode == f"N{n['no']:02d}":
            continue
        for _, t in n["dlg"]:
            sents += [s for s in re.split(r"(?<=[.?!])\s+", t) if s.strip()]
    for n in json.loads((ROOT / "data-penelitian/suara-sintetis/naskah.json").read_text(encoding="utf-8")):
        if kode.startswith("L") and n["no"] == int(kode[1:]):
            continue
        for _, t in n["dlg"]:
            sents += [s for s in re.split(r"(?<=[.?!])\s+", t) if s.strip()]
    bank = ROOT / "docs/PAKET-UJI-PA/UJI-PER-KALIMAT/bank-kalimat.csv"
    if bank.exists():
        for row in csv.DictReader(bank.open(encoding="utf-8")):
            if row.get("naskah_id_baku"):
                sents.append(row["naskah_id_baku"])
    return sents


def masukan():
    meta = {r["id"]: r for r in json.loads((DATA / "meta_asli.json").read_text(encoding="utf-8")) + json.loads((DATA / "meta_sintetis.json").read_text(encoding="utf-8"))}
    H = json.loads((DATA / "hasil_stt.json").read_text(encoding="utf-8"))
    out = {}
    for k, r in H.items():
        if r["kode"] == "L01" and "VAD" not in r["n"]:
            continue  # L01: hanya varian dengan VAD (tanpa VAD kehilangan 30 detik pertama; lihat dokumen)
        if r["kode"] != "L01" and r["n"] not in ("N0", "N2"):
            continue
        out[k] = dict(id=r["id"], kode=r["kode"], jenis=r["jenis"], peran_data=meta[r["id"]]["peran_data"], jk=meta[r["id"]]["jk"], slot=meta[r["id"]]["slot"], kondisi=r["kondisi"], n=r["n"].replace("-VAD", ""), vad="VAD" in r["n"],
                      t0=r["hyp"], ref=meta[r["id"]]["referensi"])
    return out


def main():
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    res.pop("_meta", None)
    X = masukan()
    csc = {}
    for k, x in X.items():
        e = res.setdefault(k, dict(x, metode={}, llm=[]))
        if "regex" in e["metode"]:
            continue
        if x["kode"] not in csc:
            csc[x["kode"]] = M.CscProxy(korpus(x["kode"]))
        for nama, fn in (("regex", M.regex_correct), ("exact", M.exact_correct), ("csc_proxy", csc[x["kode"]].correct)):
            t = time.perf_counter(); txt = fn(x["t0"]); e["metode"][nama] = dict(teks=txt, ms=round((time.perf_counter() - t) * 1000, 2))
    need = {k: e["t0"] for k, e in res.items() if "fuzzy_v3" not in e["metode"]}
    if need:
        fin, fout = DATA / "_fz_in.json", DATA / "_fz_out.json"
        fin.write_text(json.dumps(need, ensure_ascii=False), encoding="utf-8")
        subprocess.run([str(EXE), str(fin), str(fout)], check=True, capture_output=True)
        for k, v in json.loads(fout.read_text(encoding="utf-8")).items():
            res[k]["metode"]["fuzzy_v3"] = dict(teks=v["teks"], ms=round(v["ms"], 3), perubahan=v["perubahan"])
        fin.unlink(); fout.unlink()
    OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    print("offline selesai:", len(res), "masukan", flush=True)
    if "--tanpa-llm" in ARGS:
        return
    jobs = []
    for k, e in res.items():
        if "--hanya-asli" in ARGS and e["jenis"] != "asli":
            continue
        runs = RUNS_ASLI if e["jenis"] == "asli" else RUNS_SINT
        for run in range(1, runs + 1):
            if not any(x["run"] == run and x.get("model", "gemini-3.5-flash") == MODEL and x["status"] in ("success", "ditolak_pagar_kewarasan") for x in e["llm"]):
                jobs.append((k, run))

    def kerja(j):
        k, run = j
        txt, st, ms = LK.koreksi(res[k]["t0"], model=MODEL)
        return k, run, txt, st, ms

    n = 0
    from concurrent.futures import as_completed
    with ThreadPoolExecutor(3) as ex:
        for fut in as_completed([ex.submit(kerja, j) for j in jobs]):
            k, run, txt, st, ms = fut.result()
            e = res[k]
            e["llm"] = [x for x in e["llm"] if not (x["run"] == run and x.get("model", "gemini-3.5-flash") == MODEL)] + [dict(run=run, status=st, ms=ms, model=MODEL, **({"teks": txt} if txt else {}))]
            n += 1
            if n % 5 == 0:
                OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8"); print("LLM", n, "/", len(jobs), flush=True)
    res["_meta"] = dict(model_llm=MODEL, prompt_sha256=LK.PROMPT_SHA, prompt_version="koreksi_llm_v1", runs_asli=RUNS_ASLI, runs_sintetis=RUNS_SINT,
                        aturan_sha256=M.rules_sha256(), stt="faster-whisper large-v3-turbo (lokal)")
    OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    print("selesai, LLM", n, "panggilan baru")


if __name__ == "__main__":
    main()
