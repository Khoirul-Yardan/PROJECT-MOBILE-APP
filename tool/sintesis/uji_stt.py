"""Uji STT lokal (faster-whisper) pada dataset sintetis: N0 (asli) vs N2 (praproses spectral gating aplikasi).
Acuan = naskah yang diucapkan (tepat, karena TTS). Hasil: data-penelitian/suara-sintetis/hasil_stt.json (dilanjutkan bila terhenti).
    python -I tool/sintesis/uji_stt.py [MODEL]
"""
import json, pathlib, re, subprocess, sys, time
import os
import torch  # memuat cublas/cudnn CUDA 12 milik torch agar ctranslate2 menemukannya
os.add_dll_directory(str(pathlib.Path(torch.__file__).parent / "lib"))
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from skor import metrik

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "data-penelitian" / os.environ.get("SUARA_DIR", "suara-sintetis")
EXE = DATA / "bin/praproses.exe"
MODEL = sys.argv[1] if len(sys.argv) > 1 else "large-v3-turbo"


def praproses(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and (DATA / "n2_laporan" / (dst.stem + ".json")).exists():
        return json.loads((DATA / "n2_laporan" / (dst.stem + ".json")).read_text(encoding="utf-8"))
    out = subprocess.run([str(EXE), str(src), str(dst)], capture_output=True, text=True, check=True).stdout
    (DATA / "n2_laporan").mkdir(exist_ok=True)
    (DATA / "n2_laporan" / (dst.stem + ".json")).write_text(out, encoding="utf-8")
    return json.loads(out)


def main():
    from faster_whisper import WhisperModel
    meta = json.loads((DATA / "meta.json").read_text(encoding="utf-8"))
    D = {d["peserta"]["id"]: d for d in json.loads((DATA / "dialog.json").read_text(encoding="utf-8"))}
    outp = DATA / "hasil_stt.json"
    hasil = json.loads(outp.read_text(encoding="utf-8")) if outp.exists() else {}
    m = WhisperModel(MODEL, device="cuda", compute_type="int8_float16")
    jobs = []
    for r in meta:
        jobs.append((r, "N0", DATA / "wav" / r["file"]))
        n2 = DATA / "wav_n2" / r["file"]
        jobs.append((r, "N2", n2))
    t0 = time.time()
    for i, (r, n, path) in enumerate(jobs):
        key = f"{r['file']}|{n}"
        if key in hasil:
            continue
        rep = None
        if n == "N2":
            rep = praproses(DATA / "wav" / r["file"], path)
        ref = D[r["peserta"]].get("referensi") or " ".join(t["teks"] for t in D[r["peserta"]]["turns"])
        t1 = time.time()
        segs, _ = m.transcribe(str(path), language="id", beam_size=5, vad_filter=False, condition_on_previous_text=False)
        hyp = " ".join(s.text.strip() for s in segs)
        dt = time.time() - t1
        hasil[key] = dict(file=r["file"], n=n, model=MODEL, detik_stt=round(dt, 1), hyp=hyp, **metrik(ref, hyp), praproses=rep)
        outp.write_text(json.dumps(hasil, ensure_ascii=False), encoding="utf-8")
        print(f"[{i+1}/{len(jobs)}] {key} WER={hasil[key]['wer']*100:.1f}% ({dt:.0f}s, total {(time.time()-t0)/60:.1f} mnt)", flush=True)


if __name__ == "__main__":
    main()
