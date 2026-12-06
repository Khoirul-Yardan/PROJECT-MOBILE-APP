"""Skor laporan 20 peserta: 8 rekaman ASLI + 12 peserta SINTETIS Gemini v3 (pengganti slot), metode belum dilatih dan sudah dilatih.

Sintetis (12): v3 P02-P05 (Dewasa P), P07-P10 (Dewasa L), P17-P20 (Remaja L); 7 kondisi x N0/N2 = 168 masukan. Hasil dibaca dari latih.json dan metode.json v3 (K-029).
Asli (8): N01-N06, L01, L02; hasil dari metode.json dan latih_asli.json di data-penelitian/uji-campuran-20261125.
    python -I tool/sintesis/analisis_laporan20.py   -> data-penelitian/uji-campuran-20261125/analisis_laporan20.json
"""
import collections, json, pathlib, statistics as st, sys
import jiwer

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from skor import norm, KRITIS  # noqa: E402
from v4_campuran import DATA as DC, isi  # noqa: E402

V3 = HERE.parents[1] / "data-penelitian/suara-sintetis-v3"
MODEL = "gemini-3.1-flash-lite"
SINT = {"Remaja-lk": ["P17", "P18", "P19", "P20"], "Dewasa-pr": ["P02", "P03", "P04", "P05"], "Dewasa-lk": ["P07", "P08", "P09", "P10"]}
PES = {p: g for g, ps in SINT.items() for p in ps}
KOND = ["D35", "D50", "D60", "D65", "J35", "J50", "J60"]
MET = {"regex": ("regex_l", "regex"), "exact": ("exact_l", "exact"), "csc": ("csc_l", "csc_proxy"), "fuzzy": ("fuzzy_l", "fuzzy_v3"), "llm": ("llm_l", "llm")}

L = json.loads((V3 / "latih.json").read_text(encoding="utf-8"))
R = json.loads((V3 / "metode.json").read_text(encoding="utf-8"))
D = {d["peserta"]["id"]: d for d in json.loads((V3 / "dialog.json").read_text(encoding="utf-8"))}
REF = {p: norm(d["referensi"]) for p, d in D.items()}


def skor(ref, hyp):
    h = norm(hyp)
    o = jiwer.process_words(" ".join(ref), " ".join(h) if h else "x")
    ok = [False] * len(ref)
    for c in o.alignments[0]:
        if c.type == "equal":
            for i in range(c.ref_start_idx, c.ref_end_idx):
                ok[i] = True
    return o.wer * 100, ok


def ukur(ref, ok0, teks):
    w, ok = skor(ref, teks)
    kr = [i for i, x in enumerate(ref) if x in KRITIS]
    return dict(wer=w, fixed=sum(1 for i in range(len(ref)) if not ok0[i] and ok[i]), broken=sum(1 for i in range(len(ref)) if ok0[i] and not ok[i]),
                kritis_rusak=sum(1 for i in kr if ok0[i] and not ok[i]), kritis_n=len(kr))


def agg(rows, keys=("wer", "fixed", "broken", "kritis_rusak", "kritis_n", "ms")):
    if not rows:
        return None
    out = dict(n=len(rows))
    for k in keys:
        out[k] = st.mean(r[k] for r in rows) if k in ("wer", "ms") else sum(r[k] for r in rows)
    return out


# ---------------- sintetis Gemini v3 (12 peserta) ----------------
rows = collections.defaultdict(list)  # (n, metode, jenis) -> baris; jenis: t0/belum/latih
pasang = collections.defaultdict(collections.Counter)
for k, e in L["entri"].items():
    if e["peserta"] not in PES:
        continue
    ref = REF[e["peserta"]]; w0, ok0 = skor(ref, e["t0"])
    base = dict(wer=w0, fixed=0, broken=0, kritis_rusak=0, kritis_n=sum(1 for x in ref if x in KRITIS), ms=0.0, kondisi=e["kondisi"], kelompok=PES[e["peserta"]])
    rows[(e["n"], "t0", "t0")].append(base)
    for m, (kl, kb) in MET.items():
        if m == "llm":
            xl = e.get("llm_l"); tl = (xl["teks"], xl["ms"]) if xl and xl.get("status") == "success" else (None, None)
            r1 = [x for x in R[k].get("llm", []) if x["run"] == 1 and x["status"] == "success"]
            tb = (r1[0]["teks"], r1[0]["ms"]) if r1 else (None, None)
        else:
            xl = e["metode"].get(kl); tl = (xl["teks"], xl["ms"]) if xl else (None, None)
            xb = R[k]["metode"][kb]; tb = (xb["teks"], xb["ms"])
        if tl[0] is None or tb[0] is None:
            continue
        for jenis, (t, ms) in (("latih", tl), ("belum", tb)):
            r = ukur(ref, ok0, t); r.update(ms=ms, kondisi=e["kondisi"], kelompok=PES[e["peserta"]]); rows[(e["n"], m, jenis)].append(r)
        r = rows[(e["n"], m, "latih")][-1]
        pasang[(e["n"], m)]["membaik" if r["wer"] < w0 - 0.05 else "memburuk" if r["wer"] > w0 + 0.05 else "sama"] += 1
        rows[(e["n"], m, "t0")].append(base)  # T0 pada himpunan masukan yang sama dengan metode ini

S = {}
for n in ("N0", "N2"):
    S[n] = {"t0": agg(rows[(n, "t0", "t0")]), "metode": {}}
    for m in MET:
        if (n, m, "latih") not in rows:
            continue
        S[n]["metode"][m] = dict(latih=agg(rows[(n, m, "latih")]), belum=agg(rows[(n, m, "belum")]), t0_sama=agg(rows[(n, m, "t0")]), pasang=dict(pasang[(n, m)]),
                                 kondisi={c: dict(latih=agg([r for r in rows[(n, m, "latih")] if r["kondisi"] == c]), t0=agg([r for r in rows[(n, m, "t0")] if r["kondisi"] == c])) for c in KOND},
                                 kelompok={g: dict(latih=agg([r for r in rows[(n, m, "latih")] if r["kelompok"] == g]), t0=agg([r for r in rows[(n, m, "t0")] if r["kelompok"] == g])) for g in SINT})
    S[n]["kondisi_t0"] = {c: agg([r for r in rows[(n, "t0", "t0")] if r["kondisi"] == c]) for c in KOND}
    S[n]["kelompok_t0"] = {g: agg([r for r in rows[(n, "t0", "t0")] if r["kelompok"] == g]) for g in SINT}

# ---------------- asli (8) ----------------
ME = json.loads((DC / "metode.json").read_text(encoding="utf-8")); ME.pop("_meta", None)
LA = json.loads((DC / "latih_asli.json").read_text(encoding="utf-8"))


def mu(ref, t0, t):
    from collections import Counter
    cr, c0, c1 = Counter(isi(ref)), Counter(isi(t0)), Counter(isi(t))
    m0 = {w: min(c, c0[w]) for w, c in cr.items()}; m1 = {w: min(c, c1[w]) for w, c in cr.items()}
    kr = Counter(w for w in norm(ref) if w in KRITIS); k0 = Counter(norm(t0)); k1 = Counter(norm(t))
    wer_ = jiwer.process_words(" ".join(norm(ref)), " ".join(norm(t)) or "x").wer * 100
    dub = jiwer.process_words(" ".join(norm(t0)), " ".join(norm(t)) or "x"); dub = dub.substitutions + dub.deletions + dub.insertions
    return dict(wer=wer_, isi=100 * sum(m1.values()) / max(1, sum(cr.values())), kritis=100 * sum(min(c, k1[w]) for w, c in kr.items()) / max(1, sum(kr.values())),
                fixed=sum(max(0, m1[w] - m0[w]) for w in cr), broken=sum(max(0, m0[w] - m1[w]) for w in cr),
                kritis_rusak=sum(max(0, min(c, k0[w]) - min(c, k1[w])) for w, c in kr.items()), diubah=dub)


AR = collections.defaultdict(list)  # (kelompok, n, metode, jenis) -> baris
for k, e in ME.items():
    if e["jenis"] != "asli":
        continue
    kel = "improv" if e["kode"].startswith("N") else "naskah"
    ref = e["ref"]; t0 = e["t0"]
    AR[(kel, e["n"], "t0", "t0")].append(dict(mu(ref, t0, t0), id=e["id"]))
    for m, (kl, kb) in MET.items():
        # belum dilatih
        if m == "llm":
            ok = [x for x in e["llm"] if x["status"] == "success" and x.get("model", "gemini-3.5-flash") == MODEL]
            tb = [x["teks"] for x in ok]
        else:
            tb = [e["metode"][kb]["teks"]]
        if tb:
            rs = [mu(ref, t0, t) for t in tb]
            AR[(kel, e["n"], m, "belum")].append(dict({q: st.mean(r[q] for r in rs) for q in rs[0]}, id=e["id"], n_run=len(tb)))
        # terlatih
        le = LA["entri"].get(k)
        if le:
            tx = le["llm_l"].get("teks") if m == "llm" and le.get("llm_l", {}).get("status") == "success" else le["metode"].get(kl, {}).get("teks") if m != "llm" else None
            if tx:
                AR[(kel, e["n"], m, "latih")].append(dict(mu(ref, t0, tx), id=e["id"]))


def aggA(rs):
    if not rs:
        return None
    return dict(n=len(rs), wer=st.mean(r["wer"] for r in rs), isi=st.mean(r["isi"] for r in rs), kritis=st.mean(r["kritis"] for r in rs),
                fixed=sum(r["fixed"] for r in rs), broken=sum(r["broken"] for r in rs), kritis_rusak=sum(r["kritis_rusak"] for r in rs), diubah=st.mean(r["diubah"] for r in rs))


Aaa = {}
for (kel, n, m, jenis), rs in AR.items():
    Aaa.setdefault(kel, {}).setdefault(n, {}).setdefault(m, {})[jenis] = aggA(rs)
# per rekaman (N0) untuk tabel 20 peserta
per = {}
for (kel, n, m, jenis), rs in AR.items():
    if n == "N0":
        for r in rs:
            per.setdefault(r["id"], {}).setdefault(m, {})[jenis] = r
# ---------------- GABUNGAN 20 PESERTA (satu ukuran untuk semua: kata isi naskah tertangkap) ----------------
SLOTNAMA = {"Remaja-pr": "Remaja perempuan", "Remaja-lk": "Remaja laki-laki", "Dewasa-pr": "Dewasa perempuan", "Dewasa-lk": "Dewasa laki-laki"}
V3META = {}
for m in json.loads((V3 / "meta.json").read_text(encoding="utf-8")):
    V3META[m["peserta"]] = m
PART = {}  # pid -> {kode, slot, topik, sumber, n -> {t0, metode -> {belum, latih}}}
for k, e in L["entri"].items():
    if e["peserta"] not in PES:
        continue
    pid = e["peserta"]; ref = D[pid]["referensi"]
    mm = V3META[pid]
    P_ = PART.setdefault(pid, dict(kode=pid, slot=f"{mm['kel']}-{'pr' if mm['jk'] == 'F' else 'lk'}", topik=mm["topik"], sumber="sintetis", wer_valid=True))
    cell = P_.setdefault(e["n"], {}).setdefault("_c", [])
    rec = dict(t0=mu(ref, e["t0"], e["t0"]), metode={})
    for m, (kl, kb) in MET.items():
        if m == "llm":
            xl = e.get("llm_l"); tl = xl["teks"] if xl and xl.get("status") == "success" else None
            r1 = [x for x in R[k].get("llm", []) if x["run"] == 1 and x["status"] == "success"]; tb = r1[0]["teks"] if r1 else None
        else:
            tl = e["metode"][kl]["teks"] if kl in e["metode"] else None; tb = R[k]["metode"][kb]["teks"]
        if tl is not None and tb is not None:
            rec["metode"][m] = dict(belum=mu(ref, e["t0"], tb), latih=mu(ref, e["t0"], tl))
    cell.append(rec)
for n_ in ("N0", "N2"):
    for pid, P_ in PART.items():
        cs = P_[n_].pop("_c")
        P_[n_]["t0"] = {q: st.mean(c["t0"][q] for c in cs) for q in ("isi", "kritis", "wer")}
        P_[n_]["metode"] = {}
        for m in MET:
            cc = [c["metode"][m] for c in cs if m in c["metode"]]
            if len(cc) == len(cs):
                P_[n_]["metode"][m] = {j: {q: st.mean(c[j][q] for c in cc) for q in ("isi", "kritis", "fixed", "broken", "kritis_rusak", "wer", "diubah")} for j in ("belum", "latih")}
MA = {m["id"]: m for f in ("meta_asli",) for m in json.loads((DC / f"{f}.json").read_text(encoding="utf-8"))}
for (kel, n, m, jenis), rs in AR.items():
    for r in rs:
        mm = MA[r["id"]]
        P_ = PART.setdefault(mm["kode"], dict(kode=mm["kode"], slot=mm["slot"], topik=mm["topik"], sumber="asli", wer_valid=mm["kode"].startswith("L")))
        Q = P_.setdefault(n, {"metode": {}})
        if m == "t0":
            Q["t0"] = {q: r[q] for q in ("isi", "kritis", "wer")}
        else:
            Q["metode"].setdefault(m, {})[jenis] = {q: r[q] for q in ("isi", "kritis", "fixed", "broken", "kritis_rusak", "wer", "diubah")}


def gab(pids, n, wer_only=False):
    out = {}
    ps = [PART[p] for p in pids if (not wer_only or PART[p]["wer_valid"])]
    if not ps:
        return None
    out["n"] = len(ps)
    out["t0"] = {q: st.mean(p[n]["t0"][q] for p in ps) for q in ("isi", "kritis", "wer")}
    out["metode"] = {}
    for m in MET:
        if all(m in p[n]["metode"] and "belum" in p[n]["metode"][m] and "latih" in p[n]["metode"][m] for p in ps):
            out["metode"][m] = {j: {q: st.mean(p[n]["metode"][m][j][q] for p in ps) for q in ("isi", "kritis", "fixed", "broken", "kritis_rusak", "wer", "diubah")} for j in ("belum", "latih")}
            out["metode"][m]["pasang"] = dict(collections.Counter("membaik" if p[n]["metode"][m]["latih"]["isi"] > p[n]["t0"]["isi"] + 0.05 else "memburuk" if p[n]["metode"][m]["latih"]["isi"] < p[n]["t0"]["isi"] - 0.05 else "sama" for p in ps))
    return out


ALL = sorted(PART)
G = {"semua": {n: gab(ALL, n) for n in ("N0", "N2")}, "wer_valid": {n: gab(ALL, n, True) for n in ("N0", "N2")},
     "asli": {n: gab([p for p in ALL if PART[p]["sumber"] == "asli"], n) for n in ("N0", "N2")},
     "sintetis": {n: gab([p for p in ALL if PART[p]["sumber"] == "sintetis"], n) for n in ("N0", "N2")}}
for sl in SLOTNAMA:
    G[sl] = {n: gab([p for p in ALL if PART[p]["slot"] == sl], n) for n in ("N0", "N2")}
# per kondisi (12 peserta dengan derau terkendali), kata isi
KONDISI = {}
for k, e in L["entri"].items():
    if e["peserta"] in PES and e["n"] == "N0":
        ref = D[e["peserta"]]["referensi"]
        for m, (kl, kb) in MET.items():
            x = e.get("llm_l") if m == "llm" else e["metode"].get(kl)
            if x and x.get("teks"):
                KONDISI.setdefault(e["kondisi"], {}).setdefault(m, []).append(mu(ref, e["t0"], x["teks"])["isi"])
        KONDISI.setdefault(e["kondisi"], {}).setdefault("t0", []).append(mu(ref, e["t0"], e["t0"])["isi"])
KONDISI = {c: {m: st.mean(v) for m, v in d.items()} for c, d in KONDISI.items()}

OUT = dict(gabungan=G, peserta20={p: PART[p] for p in ALL}, kondisi_isi=KONDISI, slotnama=SLOTNAMA, sintetis=S, asli=Aaa, asli_per_rekaman=per, sint_peserta=SINT, sint_peserta_semua=sorted(PES), model_llm=MODEL, model_latih=L["model"], model_latih_asli=LA["model"],
           status_llm_latih_sint=dict(collections.Counter(e["llm_l"]["status"] for e in L["entri"].values() if e["peserta"] in PES and "llm_l" in e)),
           status_llm_asli=dict(collections.Counter(x["status"] for e in ME.values() if e["jenis"] == "asli" for x in e["llm"] if x.get("model", "gemini-3.5-flash") == MODEL)),
           status_llm_latih_asli=dict(collections.Counter(e.get("llm_l", {}).get("status") for e in LA["entri"].values())))
(DC / "analisis_laporan20.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf-8")

if __name__ == "__main__":
    for n in ("N0", "N2"):
        print("== SINTETIS", n, "T0", round(S[n]["t0"]["wer"], 2), "n", S[n]["t0"]["n"])
        for m, v in S[n]["metode"].items():
            l, b = v["latih"], v["belum"]
            print(f"  {m:6s} belum={b['wer']:5.2f} latih={l['wer']:5.2f} t0={v['t0_sama']['wer']:5.2f} +{l['fixed']}/-{l['broken']} kr={l['kritis_rusak']} ms={l['ms']:.1f} {v['pasang']}")
    for kel in Aaa:
        for n in ("N0", "N2"):
            print("== ASLI", kel, n)
            for m, v in Aaa[kel][n].items():
                print("  ", m, {j: (round(a['wer'], 1), round(a['isi'], 1), round(a['kritis'], 1), a['fixed'], a['broken'], round(a['diubah'], 1), a['n']) for j, a in v.items() if a})
    print(OUT["status_llm_latih_sint"], OUT["status_llm_asli"], OUT["status_llm_latih_asli"])
