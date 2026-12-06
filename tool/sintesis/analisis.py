"""Ringkas hasil_stt.json -> analisis.json (per kondisi / sel / tangga dB / jauh-pelan+AC / SNR praproses)."""
import json, pathlib, statistics as st
DATA = pathlib.Path(__file__).resolve().parents[2] / "data-penelitian/suara-sintetis"
H = json.loads((DATA / "hasil_stt.json").read_text(encoding="utf-8"))
M = {r["file"]: r for r in json.loads((DATA / "meta.json").read_text(encoding="utf-8"))}
rows = []
for v in H.values():
    m = M[v["file"]]
    rows.append({**m, "n": v["n"], "wer": v["wer"] * 100, "kritis": v["recall_kritis"] * 100,
                 "sub": v["sub"], "hapus": v["hapus"], "sisip": v["sisip"], "n_ref": v["n_ref"], "rep": v.get("praproses") or {}})


def agg(sel):
    if not sel:
        return None
    w = [r["wer"] for r in sel]
    out = dict(n=len(w), mean=st.mean(w), sd=st.pstdev(w), mn=min(w), mx=max(w), kritis=st.mean(r["kritis"] for r in sel))
    if sel[0]["rep"]:
        out["snr_sebelum"] = st.mean(r["rep"]["before"]["snr_estimate_db"] for r in sel)
        out["snr_sesudah"] = st.mean(r["rep"]["after"]["snr_estimate_db"] for r in sel)
    return out


A = {}
utama = lambda k, n: [r for r in rows if r["file"].startswith("utama") and r["kondisi"] == k and r["n"] == n]
A["kondisi"] = {f"{k}|{n}": agg(utama(k, n)) for k in ("tenang", "ac", "jauh_pelan") for n in ("N0", "N2")}
A["sel"] = {f"{kel}-{jk}|{n}": agg([r for r in rows if r["file"].startswith("utama") and r["kel"] == kel and r["jk"] == jk and r["n"] == n])
            for kel in ("Dewasa", "Remaja") for jk in ("F", "M") for n in ("N0", "N2")}
A["jp_ac"] = {f"{k}|{n}": agg([r for r in rows if r["kondisi"] == k and r["n"] == n]) for k in ("jp_ac50", "jp_ac60") for n in ("N0", "N2")}
# tangga: gabungan 4 dialog (tangga/ + tambahan/ normal); AC utama 50 dB juga dihitung dari 4 dialog yang sama
empat = ("P01", "P06", "P11", "P16")
tang = {}
for r in rows:
    if r["peserta"] not in empat or r["derau"] not in ("ac", "ramai"):
        continue
    if r["kondisi"] in ("tenang", "jauh_pelan") or r["kondisi"].startswith("jp_"):
        continue
    if r["file"].startswith("utama") and r["kondisi"] != "ac":
        continue
    tang.setdefault((r["derau"], r["derau_spl"], r["n"]), []).append(r)
A["tangga"] = {f"{f}|{int(s)}|{n}": agg(v) for (f, s, n), v in sorted(tang.items())}
byf = {}
for r in rows:
    byf.setdefault(r["file"], {})[r["n"]] = r["wer"]
d = [v["N2"] - v["N0"] for v in byf.values() if len(v) == 2]
A["delta_n2"] = dict(mean=st.mean(d), membaik=sum(x < -0.05 for x in d), memburuk=sum(x > 0.05 for x in d), sama=sum(abs(x) <= 0.05 for x in d), n=len(d))
# dialog durasi
Dg = json.loads((DATA / "dialog.json").read_text(encoding="utf-8"))
A["durasi"] = {d["peserta"]["id"]: d["durasi"] for d in Dg}
(DATA / "analisis.json").write_text(json.dumps(A, indent=1), encoding="utf-8")

if __name__ == "__main__":
    for k in ("kondisi", "sel", "jp_ac", "tangga"):
        print("==", k)
        for a, b in A[k].items():
            if b:
                print(f"{a:20s} n={b['n']:2d} WER={b['mean']:5.1f}+-{b['sd']:4.1f} [{b['mn']:.1f}-{b['mx']:.1f}] kritis={b['kritis']:.0f}%"
                      + (f" SNR {b['snr_sebelum']:.1f}->{b['snr_sesudah']:.1f}" if "snr_sebelum" in b else ""))
    print(A["delta_n2"])
    ds = list(A["durasi"].values()); print("durasi", min(ds), max(ds), st.mean(ds))
