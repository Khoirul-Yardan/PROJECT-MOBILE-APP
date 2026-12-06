"""Skor metode TERLATIH (latih.json) vs belum dilatih (metode.json) pada 140 percakapan uji -> analisis_latih.json (offline)."""
import collections, json, pathlib, statistics as st, sys
import jiwer

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from skor import norm, KRITIS  # noqa: E402

DATA = HERE.parents[1] / "data-penelitian/suara-sintetis-v3"
L = json.loads((DATA / "latih.json").read_text(encoding="utf-8"))
R = json.loads((DATA / "metode.json").read_text(encoding="utf-8"))
P1 = json.loads((DATA / "latih_percobaan1_tanpa_pagar.json").read_text(encoding="utf-8"))
D = {d["peserta"]["id"]: d for d in json.loads((DATA / "dialog.json").read_text(encoding="utf-8"))}
REF = {p: norm(d["referensi"]) for p, d in D.items()}
# nama tampil -> (kunci terlatih, kunci belum dilatih)
MET = {"regex": ("regex_l", "regex"), "exact": ("exact_l", "exact"), "csc": ("csc_l", "csc_proxy"), "fuzzy": ("fuzzy_l", "fuzzy_v3"), "llm": ("llm_l", "llm")}
KOND = ["D35", "D50", "D60", "D65", "J35", "J50", "J60"]


def skor(ref, hyp):
    h = norm(hyp)
    o = jiwer.process_words(" ".join(ref), " ".join(h) if h else "x")
    ok = [False] * len(ref)
    for c in o.alignments[0]:
        if c.type == "equal":
            for i in range(c.ref_start_idx, c.ref_end_idx): ok[i] = True
    return o.wer * 100, ok


def ukur(ref, ok0, teks):
    w, ok = skor(ref, teks)
    kr = [i for i, x in enumerate(ref) if x in KRITIS]
    return dict(wer=w, fixed=sum(1 for i in range(len(ref)) if not ok0[i] and ok[i]), broken=sum(1 for i in range(len(ref)) if ok0[i] and not ok[i]),
                kritis_rusak=sum(1 for i in kr if ok0[i] and not ok[i]), kritis_n=len(kr))


def teks_latih(e, key):
    if key == "llm_l":
        x = e.get("llm_l")
        return (x["teks"], x["ms"]) if x and x.get("status") == "success" else (None, None)
    x = e["metode"].get(key); return (x["teks"], x["ms"]) if x else (None, None)


def teks_belum(k, key):
    e = R[k]
    if key == "llm":
        r1 = [x for x in e.get("llm", []) if x["run"] == 1 and x["status"] == "success"]
        return (r1[0]["teks"], r1[0]["ms"]) if r1 else (None, None)
    x = e["metode"][key]; return x["teks"], x["ms"]


def agg(rows):
    if not rows: return None
    return dict(n=len(rows), wer=st.mean(r["wer"] for r in rows), fixed=sum(r["fixed"] for r in rows), broken=sum(r["broken"] for r in rows),
                kritis_rusak=sum(r["kritis_rusak"] for r in rows), kritis_n=sum(r["kritis_n"] for r in rows), ms=st.mean(r["ms"] for r in rows))


A = {"n": {}}
rows = {"t0": collections.defaultdict(list), "latih": collections.defaultdict(list), "belum": collections.defaultdict(list)}  # (n, metode) -> baris
pasang = collections.defaultdict(lambda: collections.Counter())
for k, e in L["entri"].items():
    ref = REF[e["peserta"]]; w0, ok0 = skor(ref, e["t0"])
    base = dict(kondisi=e["kondisi"], wer=w0, fixed=0, broken=0, kritis_rusak=0, kritis_n=sum(1 for x in ref if x in KRITIS), ms=0.0)
    rows["t0"][(e["n"], "t0")].append(base)
    for m, (kl, kb) in MET.items():
        tl, msl = teks_latih(e, kl); tb, msb = teks_belum(k, kb)
        if tl is not None:
            r = ukur(ref, ok0, tl); r.update(ms=msl, kondisi=e["kondisi"]); rows["latih"][(e["n"], m)].append(r)
            pasang[(e["n"], m)]["membaik" if r["wer"] < w0 - 0.05 else "memburuk" if r["wer"] > w0 + 0.05 else "sama"] += 1
        if tb is not None and tl is not None:  # hanya masukan yang sama (LLM: yang berhasil pada keduanya)
            r = ukur(ref, ok0, tb); r.update(ms=msb, kondisi=e["kondisi"]); rows["belum"][(e["n"], m)].append(r)
        if tl is not None:
            rows["t0"][(e["n"], "t0|" + m)].append(base)  # T0 pada himpunan masukan yang sama dengan metode ini

for n in ("N0", "N2"):
    A[n] = {"t0": agg(rows["t0"][(n, "t0")]), "metode": {}}
    for m in MET:
        if (n, m) not in rows["latih"]: continue
        A[n]["metode"][m] = dict(latih=agg(rows["latih"][(n, m)]), belum=agg(rows["belum"][(n, m)]), t0_sama=agg(rows["t0"][(n, "t0|" + m)]),
                                 pasang=dict(pasang[(n, m)]),
                                 kondisi={c: dict(latih=agg([r for r in rows["latih"][(n, m)] if r["kondisi"] == c]),
                                                  belum=agg([r for r in rows["belum"][(n, m)] if r["kondisi"] == c]),
                                                  t0=agg([r for r in rows["t0"][(n, "t0|" + m)] if r["kondisi"] == c])) for c in KOND})
    A[n]["kondisi_t0"] = {c: agg([r for r in rows["t0"][(n, "t0")] if r["kondisi"] == c]) for c in KOND}

# percobaan pertama (tanpa pagar generalisasi): audio asli (N0) dan berpraproses (N2)
p1 = {"N0": {}, "N2": {}}
for n in ("N0", "N2"):
    for m, (kl, _) in MET.items():
        if m == "llm": continue
        p1[n][m] = st.mean(skor(REF[e["peserta"]], e["metode"][kl]["teks"])[0] for e in P1["entri"].values() if e["n"] == n)
A["percobaan1"] = p1
A["percobaan1_N0"] = p1["N0"]
A["model"] = L["model"]
A["status_llm_latih"] = dict(collections.Counter(e["llm_l"]["status"] for e in L["entri"].values() if "llm_l" in e))
(DATA / "analisis_latih.json").write_text(json.dumps(A, indent=1, ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    for n in ("N0", "N2"):
        print("==", n, "tanpa koreksi", round(A[n]["t0"]["wer"], 2))
        for m, v in A[n]["metode"].items():
            l, b = v["latih"], v["belum"]
            print(f"{m:6s} n={l['n']:3d} belum={b['wer'] if b else float('nan'):5.2f} latih={l['wer']:5.2f} t0(sama)={v['t0_sama']['wer']:5.2f} fixed={l['fixed']:4d} broken={l['broken']:4d} kritis_rusak={l['kritis_rusak']} ms={l['ms']:.1f} {v['pasang']}")
    print("percobaan1", {n: {k: round(v, 2) for k, v in d.items()} for n, d in p1.items()}, A["status_llm_latih"])
