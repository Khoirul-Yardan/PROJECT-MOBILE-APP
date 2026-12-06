"""Ringkas hasil uji STT dataset v2 -> analisis_v2.json."""
import json, os, pathlib, statistics as st
DATA = pathlib.Path(__file__).resolve().parents[2] / "data-penelitian" / os.environ.get("SUARA_DIR", "suara-sintetis-v2")
H = json.loads((DATA / "hasil_stt.json").read_text(encoding="utf-8"))
M = {r["file"]: r for r in json.loads((DATA / "meta.json").read_text(encoding="utf-8"))}
rows = []
for v in H.values():
    m = M[v["file"]]
    rows.append({**m, "n": v["n"], "wer": v["wer"] * 100, "kritis": v["recall_kritis"] * 100, "rep": v.get("praproses") or {}})


def agg(sel):
    if not sel: return None
    w = [r["wer"] for r in sel]
    o = dict(n=len(w), mean=st.mean(w), sd=st.pstdev(w), mn=min(w), mx=max(w), kritis=st.mean(r["kritis"] for r in sel))
    if sel[0]["rep"]:
        o["snr_sebelum"] = st.mean(r["rep"]["before"]["snr_estimate_db"] for r in sel)
        o["snr_sesudah"] = st.mean(r["rep"]["after"]["snr_estimate_db"] for r in sel)
    return o


A = {}
U = [r for r in rows if r["file"].startswith("utama")]
A["kondisi"] = {f"{k}|{n}": agg([r for r in U if r["kondisi"] == k and r["n"] == n]) for k in ("D35", "D50", "D60", "D65", "J35", "J50", "J60") for n in ("N0", "N2")}
A["sel"] = {f"{kel}-{jk}|{n}": agg([r for r in U if r["kondisi"].startswith("D") and r["kel"] == kel and r["jk"] == jk and r["n"] == n]) for kel in ("Dewasa", "Remaja") for jk in ("F", "M") for n in ("N0", "N2")}
A["logat"] = {f"{lg}|{n}": agg([r for r in U if r["kondisi"] in ("D35", "D50") and r["logat"] == lg and r["n"] == n]) for lg in sorted({r["logat"] for r in U}) for n in ("N0", "N2")}
T = [r for r in rows if r["file"].startswith("tangga")]
A["tangga"] = {f"{j}|{int(s)}|{n}": agg([r for r in T if r["derau"] == j and r["derau_spl"] == s and r["n"] == n]) for j in ("stasioner", "bicara") for s in (40., 50., 60., 64., 66., 68., 70., 75.) for n in ("N0", "N2")}
by = {}
for r in rows: by.setdefault(r["file"], {})[r["n"]] = r["wer"]


def grp(f):
    m = M[f]; k = m["kondisi"]; s = m["derau_spl"]
    if f.startswith("tangga"): return f"{m['derau']}<=60" if s <= 60 else f"{m['derau']}>=64"
    return ("jauh_pelan_" if k[0] == "J" else "normal_") + ("<=50" if s <= 50 else ">=60")


G = {}
for f, v in by.items():
    if len(v) == 2: G.setdefault(grp(f), []).append(v["N2"] - v["N0"])
A["pasang"] = {g: dict(n=len(d), mean=st.mean(d), up=sum(x < -0.05 for x in d), down=sum(x > 0.05 for x in d), same=sum(abs(x) <= 0.05 for x in d)) for g, d in sorted(G.items())}
(DATA / "analisis_v2.json").write_text(json.dumps(A, indent=1), encoding="utf-8")
if __name__ == "__main__":
    for k in ("kondisi", "sel", "logat", "tangga"):
        print("==", k)
        for a, b in A[k].items():
            if b: print(f"{a:18s} n={b['n']:2d} WER={b['mean']:5.1f}+-{b['sd']:4.1f} kritis={b['kritis']:.0f}%" + (f" SNR {b['snr_sebelum']:.1f}->{b['snr_sesudah']:.1f}" if "snr_sebelum" in b else ""))
    print("== pasang")
    for g, b in A["pasang"].items(): print(g, b)
