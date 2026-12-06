"""Proksi kenaturalan objektif v1 vs v2 (BUKAN pengganti uji dengar manusia)."""
import json, pathlib, statistics as st
import numpy as np, soundfile as sf, parselmouth
ROOT = pathlib.Path(__file__).resolve().parents[2]
V1, V2 = ROOT / "data-penelitian/suara-sintetis", ROOT / "data-penelitian/suara-sintetis-v2"


def f0(x, sr, jk):
    snd = parselmouth.Sound(x, sr)
    lo, hi = (75, 300) if jk == "M" else (100, 500)
    p = snd.to_pitch(time_step=0.01, pitch_floor=lo, pitch_ceiling=hi).selected_array["frequency"]
    p = p[p > 0]
    return (float(np.median(p)), float(np.std(12 * np.log2(p / np.median(p))))) if len(p) > 50 else (np.nan, np.nan)


def gaps(waktu):
    out, prev = [], None
    for w in sorted([w for w in waktu if not w.get("sela")], key=lambda w: w["mulai"]):
        if prev is not None:
            out.append(w["mulai"] - prev["selesai"])
        prev = w
    return out


def ringkas(vals):
    v = [x for x in vals if x == x]
    q = np.percentile(v, [25, 50, 75])
    return dict(n=len(v), median=float(q[1]), q1=float(q[0]), q3=float(q[2]), mn=float(min(v)), mx=float(max(v)))


def main():
    out = {}
    d1 = json.loads((V1 / "dialog.json").read_text(encoding="utf-8"))
    d2 = json.loads((V2 / "dialog.json").read_text(encoding="utf-8"))
    g1 = []
    for d in d1:
        w = json.loads((V1 / f"wav/bersih/{d['peserta']['id']}_waktu.json").read_text(encoding="utf-8"))
        g1 += gaps(w)
    g2 = []
    for d in d2:
        g2 += gaps(d["waktu"])
    out["jeda_giliran_v1"], out["jeda_giliran_v2"] = ringkas(g1), ringkas(g2)
    f1, f2 = {}, {}
    for d in d1:
        pid, jk = d["peserta"]["id"], d["peserta"]["jk"]
        x, sr = sf.read(V1 / f"wav/putar/{pid}_stereo_perawatKiri_pasienKanan.wav")
        f1[pid] = f0(x[:, 1], sr, jk) + (d["peserta"]["kel"], jk)
    for d in d2:
        pid, jk = d["peserta"]["id"], d["peserta"]["jk"]
        x, sr = sf.read(V2 / f"wav/putar/{pid}_pasien_saja.wav")
        f2[pid] = f0(x, sr, jk) + (d["peserta"]["kel"], jk)
    for nm, f in (("v1", f1), ("v2", f2)):
        out[f"f0_sd_st_{nm}"] = ringkas([v[1] for v in f.values()])
        sel = {}
        for v in f.values():
            sel.setdefault(f"{v[2]}-{v[3]}", []).append(v[0])
        out[f"f0_median_sel_{nm}"] = {k: dict(mean=float(np.nanmean(a)), sd=float(np.nanstd(a)), min=float(np.nanmin(a)), max=float(np.nanmax(a))) for k, a in sel.items()}
    out["sela_per_dialog_v2"] = st.mean(d["n_sela"] for d in d2)
    out["isian_per_dialog_v2"] = st.mean(d["n_isian"] for d in d2)
    out["durasi_v1"] = [d["durasi"] for d in d1]
    out["durasi_v2"] = [d["durasi"] for d in d2]
    (V2 / "proksi_natural.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if not k.startswith("durasi")}, indent=1)[:3500])


if __name__ == "__main__":
    main()
