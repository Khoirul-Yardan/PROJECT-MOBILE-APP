"""Skor metode koreksi dari metode.json -> analisis_metode.json (offline, tanpa jaringan)."""
import json, pathlib, statistics as st, sys
from collections import Counter
import jiwer

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from skor import norm, KRITIS  # noqa: E402

DATA = HERE.parents[1] / "data-penelitian/suara-sintetis-v3"
R = json.loads((DATA / "metode.json").read_text(encoding="utf-8"))
D = {d["peserta"]["id"]: d for d in json.loads((DATA / "dialog.json").read_text(encoding="utf-8"))}
METODE = ["t0", "regex", "exact", "csc_proxy", "fuzzy_v3", "llm"]


def skor(ref, hyp):
    r, h = norm(ref), norm(hyp)
    o = jiwer.process_words(" ".join(r), " ".join(h) if h else "x")
    ok = [False] * len(r)
    for c in o.alignments[0]:
        if c.type == "equal":
            for i in range(c.ref_start_idx, c.ref_end_idx):
                ok[i] = True
    return dict(wer=o.wer * 100, ok=ok, r=r)


def ukur(ref, t0s, teks):
    s = skor(ref, teks)
    r = s["r"]; ok0 = t0s["ok"]; ok = s["ok"]
    kr = [i for i, w in enumerate(r) if w in KRITIS]
    return dict(wer=s["wer"], fixed=sum(1 for i in range(len(r)) if not ok0[i] and ok[i]), broken=sum(1 for i in range(len(r)) if ok0[i] and not ok[i]),
                kritis_n=len(kr), kritis_salah=sum(1 for i in kr if not ok[i]), kritis_rusak=sum(1 for i in kr if ok0[i] and not ok[i]))


rows = []  # satu baris per (masukan, metode); LLM = rata-rata run sukses
konsis, status = [], Counter()
for k, e in R.items():
    if k == "_meta":
        continue
    ref = D[e["peserta"]]["referensi"]
    t0s = skor(ref, e["t0"])
    base = dict(file=e["file"], n=e["n"], peserta=e["peserta"], naskah=e["naskah"], kondisi=e["kondisi"])
    for nm in METODE:
        if nm == "t0":
            m = ukur(ref, t0s, e["t0"]); m["ms"] = 0.0; rows.append({**base, "metode": nm, **m}); continue
        if nm != "llm":
            x = e["metode"].get(nm)
            if not x: continue
            m = ukur(ref, t0s, x["teks"]); m["ms"] = x["ms"]; rows.append({**base, "metode": nm, **m}); continue
        ok = [x for x in e.get("llm", []) if x["status"] == "success"]
        for x in e.get("llm", []): status[x["status"]] += 1
        if not ok: continue
        ms = [ukur(ref, t0s, x["teks"]) for x in ok]
        m = {kk: st.mean(a[kk] for a in ms) for kk in ms[0]}
        m["ms"] = st.mean(x["ms"] for x in ok); m["n_run"] = len(ok)
        rows.append({**base, "metode": "llm", **m})
        if len(ok) >= 2:
            pr = [(a, b) for i, a in enumerate(ok) for b in ok[i + 1:]]
            konsis.append(st.mean(skor(a["teks"], b["teks"])["wer"] for a, b in pr))


def agg(sel):
    if not sel: return None
    w = [r["wer"] for r in sel]
    return dict(n=len(sel), wer=st.mean(w), sd=st.pstdev(w), fixed=sum(r["fixed"] for r in sel), broken=sum(r["broken"] for r in sel),
                kritis_rusak=sum(r["kritis_rusak"] for r in sel), kritis_salah=sum(r["kritis_salah"] for r in sel), kritis_n=sum(r["kritis_n"] for r in sel),
                ms=st.mean(r["ms"] for r in sel))


def pasang(met, sel_all):
    """Per masukan: WER metode vs T0 -> berapa membaik/memburuk."""
    t0 = {(r["file"], r["n"]): r["wer"] for r in sel_all if r["metode"] == "t0"}
    d = [r["wer"] - t0[(r["file"], r["n"])] for r in sel_all if r["metode"] == met and (r["file"], r["n"]) in t0]
    if not d:
        return None
    return dict(mean=st.mean(d), membaik=sum(x < -0.05 for x in d), memburuk=sum(x > 0.05 for x in d), sama=sum(abs(x) <= 0.05 for x in d), n=len(d))


A = {"jumlah_masukan": len({(r["file"], r["n"]) for r in rows}), "status_llm": dict(status), "konsistensi_llm_wer": st.mean(konsis) if konsis else None}
conds = ["D35", "D50", "D60", "D65", "J35", "J50", "J60"]
for lab, flt in (("semua", lambda r: True), ("tanpa_skenario2", lambda r: r["naskah"] != 2)):
    sub = [r for r in rows if flt(r)]
    A[lab] = {}
    for n in ("N0", "N2"):
        A[lab][n] = {"total": {m: agg([r for r in sub if r["metode"] == m and r["n"] == n]) for m in METODE},
                     "pasang": {m: pasang(m, [r for r in sub if r["n"] == n]) for m in METODE if m != "t0"},
                     "kondisi": {c: {m: agg([r for r in sub if r["metode"] == m and r["n"] == n and r["kondisi"] == c]) for m in METODE} for c in conds}}
# perubahan paling sering (regex/exact/fuzzy) -> kata
ch = {}
for nm in ("regex", "exact", "csc_proxy", "fuzzy_v3"):
    c = Counter()
    for k, e in R.items():
        if k == "_meta" or nm not in e["metode"]: continue
        a, b = norm(e["t0"]), norm(e["metode"][nm]["teks"])
        import difflib
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if tag == "replace": c[(" ".join(a[i1:i2]), " ".join(b[j1:j2]))] += 1
    ch[nm] = [(f"{x} -> {y}", n) for (x, y), n in c.most_common(8)]
A["perubahan_teratas"] = ch
(DATA / "analisis_metode.json").write_text(json.dumps(A, indent=1, ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    for lab in ("semua", "tanpa_skenario2"):
        for n in ("N0", "N2"):
            print("==", lab, n)
            for m, a in A[lab][n]["total"].items():
                if a: print(f"{m:10s} n={a['n']:3.0f} WER={a['wer']:5.1f}+-{a['sd']:4.1f} fixed={a['fixed']:4.0f} broken={a['broken']:4.0f} kritis_rusak={a['kritis_rusak']:3.0f} ms={a['ms']:.1f}")
    print(A["status_llm"], A["konsistensi_llm_wer"])
    print(ch)
