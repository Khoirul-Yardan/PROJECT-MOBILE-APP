"""Skor DUA pengujian pada 20 peserta -> analisis_dua_pengujian.json

Pengujian A (praproses peredam derau): audio apa adanya vs audio berpraproses, per kondisi kebisingan (dB), tanpa metode koreksi.
Pengujian B (koreksi word error): STT saja vs Regex/Exact/CSC/Fuzzy/LLM, sebelum dan sesudah dilatih. LLM = rata-rata 3 jalan.

Ukuran "word error" = 100 - (% kata isi naskah yang tertangkap). Sama arahnya dengan WER (makin kecil makin baik), tetapi dihitung pada
kata bermakna sehingga tidak terpengaruh kalimat tambahan yang diucapkan peserta di luar naskah.
    python -I tool/sintesis/analisis_dua_pengujian.py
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
SLOT_URUT = ["Remaja-pr", "Remaja-lk", "Dewasa-pr", "Dewasa-lk"]

L = json.loads((V3 / "latih.json").read_text(encoding="utf-8"))
R = json.loads((V3 / "metode.json").read_text(encoding="utf-8"))
D = {d["peserta"]["id"]: d["referensi"] for d in json.loads((V3 / "dialog.json").read_text(encoding="utf-8"))}
V3META = {m["peserta"]: m for m in json.loads((V3 / "meta.json").read_text(encoding="utf-8"))}
ME = json.loads((DC / "metode.json").read_text(encoding="utf-8")); ME.pop("_meta", None)
LA = json.loads((DC / "latih_asli.json").read_text(encoding="utf-8"))
EXF = DC / "latih_llm_ulang.json"
EX = json.loads(EXF.read_text(encoding="utf-8")) if EXF.exists() else {}
MA = {m["id"]: m for m in json.loads((DC / "meta_asli.json").read_text(encoding="utf-8"))}


def mu(ref, t0, t):
    cr, c0, c1 = collections.Counter(isi(ref)), collections.Counter(isi(t0)), collections.Counter(isi(t))
    m0 = {w: min(c, c0[w]) for w, c in cr.items()}; m1 = {w: min(c, c1[w]) for w, c in cr.items()}
    tot = max(1, sum(cr.values()))
    return dict(err=100 - 100 * sum(m1.values()) / tot, fixed=sum(max(0, m1[w] - m0[w]) for w in cr), broken=sum(max(0, m0[w] - m1[w]) for w in cr))


def rata(ms):
    return {q: st.mean(m[q] for m in ms) for q in ("err", "fixed", "broken")}


def jalan_sint(k, e):
    """-> (belum: list teks 3 jalan, latih: list teks 3 jalan) untuk satu masukan v3."""
    belum = [x["teks"] for x in sorted(R[k].get("llm", []), key=lambda x: x["run"]) if x["status"] == "success"]
    latih = []
    if e.get("llm_l", {}).get("status") == "success":
        latih.append(e["llm_l"]["teks"])
    for r in ("2", "3"):
        x = EX.get(f"v3|{k}", {}).get(r)
        if x and x["status"] == "success":
            latih.append(x["teks"])
    return belum, latih


def jalan_asli(k, e):
    belum = [x["teks"] for x in sorted(e["llm"], key=lambda x: x["run"]) if x["status"] == "success" and x.get("model") == MODEL]
    latih = []
    le = LA["entri"][k]
    if le.get("llm_l", {}).get("status") == "success":
        latih.append(le["llm_l"]["teks"])
    for r in ("2", "3"):
        x = EX.get(f"asli|{k}", {}).get(r)
        if x and x["status"] == "success":
            latih.append(x["teks"])
    return belum, latih


# ============ B: per peserta (audio apa adanya) ============
PART = {}
RUNS = {"belum": collections.defaultdict(list), "latih": collections.defaultdict(list)}  # pid -> [per jalan: list nilai]


def tambah(pid, meta, rec_list):
    P = PART.setdefault(pid, dict(kode=pid, slot=meta["slot"], topik=meta["topik"], asal=meta["asal"], cond=[]))
    P["cond"].append(rec_list)


for k, e in L["entri"].items():
    if e["peserta"] not in PES or e["n"] != "N0":
        continue
    pid = e["peserta"]; ref = D[pid]; mm = V3META[pid]
    rec = dict(stt=mu(ref, e["t0"], e["t0"]), met={})
    for m, (kl, kb) in MET.items():
        if m == "llm":
            tb, tl = jalan_sint(k, e)
            if len(tb) == 0 or len(tl) == 0:
                continue
            bl = [mu(ref, e["t0"], t) for t in tb]; la = [mu(ref, e["t0"], t) for t in tl]
            rec["met"][m] = dict(belum=rata(bl), latih=rata(la), runs_belum=[x["err"] for x in bl], runs_latih=[x["err"] for x in la])
        else:
            if kl not in e["metode"]:
                continue
            rec["met"][m] = dict(belum=rata([mu(ref, e["t0"], R[k]["metode"][kb]["teks"])]), latih=rata([mu(ref, e["t0"], e["metode"][kl]["teks"])]))
    tambah(pid, dict(slot=f"{mm['kel']}-{'pr' if mm['jk'] == 'F' else 'lk'}", topik=mm["topik"], asal="v3"), rec)

for k, e in ME.items():
    if e["jenis"] != "asli" or e["n"] != "N0":
        continue
    mm = MA[e["id"]]; ref = e["ref"]
    rec = dict(stt=mu(ref, e["t0"], e["t0"]), met={})
    for m, (kl, kb) in MET.items():
        le = LA["entri"][k]
        if m == "llm":
            tb, tl = jalan_asli(k, e)
            if len(tb) == 0 or len(tl) == 0:
                continue
            bl = [mu(ref, e["t0"], t) for t in tb]; la = [mu(ref, e["t0"], t) for t in tl]
            rec["met"][m] = dict(belum=rata(bl), latih=rata(la), runs_belum=[x["err"] for x in bl], runs_latih=[x["err"] for x in la])
        else:
            rec["met"][m] = dict(belum=rata([mu(ref, e["t0"], e["metode"][kb]["teks"])]), latih=rata([mu(ref, e["t0"], le["metode"][kl]["teks"])]))
    tambah(mm["kode"], dict(slot=mm["slot"], topik=mm["topik"], asal="asli"), rec)

URUT = [p for sl in SLOT_URUT for p in sorted((k for k, v in PART.items() if v["slot"] == sl), key=lambda k: (PART[k]["asal"] != "asli", k))]
PES_OUT = {}
for no, pid in enumerate(URUT, 1):
    P = PART[pid]; cs = P["cond"]
    out = dict(no=no, kode=pid, slot=P["slot"], topik=P["topik"], asal=P["asal"], n_kondisi=len(cs),
               stt=rata([c["stt"] for c in cs]), met={})
    for m in MET:
        cc = [c["met"][m] for c in cs if m in c["met"]]
        if len(cc) != len(cs):
            continue
        out["met"][m] = dict(belum=rata([c["belum"] for c in cc]), latih=rata([c["latih"] for c in cc]))
        if m == "llm":
            n_run = min(min(len(c["runs_belum"]) for c in cc), min(len(c["runs_latih"]) for c in cc))
            out["met"][m]["runs_belum"] = [st.mean(c["runs_belum"][i] for c in cc) for i in range(n_run)]
            out["met"][m]["runs_latih"] = [st.mean(c["runs_latih"][i] for c in cc) for i in range(n_run)]
    PES_OUT[pid] = out

LS = list(PES_OUT.values())
B = {"stt": st.mean(p["stt"]["err"] for p in LS), "metode": {}}
for m in MET:
    sel = [p for p in LS if m in p["met"]]
    if len(sel) != len(LS):
        continue
    d = dict(belum=st.mean(p["met"][m]["belum"]["err"] for p in sel), latih=st.mean(p["met"][m]["latih"]["err"] for p in sel),
             fixed=sum(p["met"][m]["latih"]["fixed"] for p in sel), broken=sum(p["met"][m]["latih"]["broken"] for p in sel),
             membaik=sum(1 for p in sel if p["met"][m]["latih"]["err"] < p["stt"]["err"] - 0.05), memburuk=sum(1 for p in sel if p["met"][m]["latih"]["err"] > p["stt"]["err"] + 0.05))
    d["sama"] = len(sel) - d["membaik"] - d["memburuk"]
    if m == "llm":
        n_run = min(len(p["met"][m]["runs_latih"]) for p in sel); n_runb = min(len(p["met"][m]["runs_belum"]) for p in sel)
        d["runs_latih"] = [st.mean(p["met"][m]["runs_latih"][i] for p in sel) for i in range(n_run)]
        d["runs_belum"] = [st.mean(p["met"][m]["runs_belum"][i] for p in sel) for i in range(n_runb)]
    B["metode"][m] = d
B["kelompok"] = {}
for sl in SLOT_URUT:
    sel = [p for p in LS if p["slot"] == sl]
    B["kelompok"][sl] = dict(n=len(sel), stt=st.mean(p["stt"]["err"] for p in sel), **{m: st.mean(p["met"][m]["latih"]["err"] for p in sel) for m in MET})

# ============ A: praproses per kondisi ============
def snr(path):
    f = V3 / "n2_laporan" / (pathlib.Path(path).stem + ".json")
    j = json.loads(f.read_text(encoding="utf-8"))
    return j["before"]["snr_estimate_db"], j["after"]["snr_estimate_db"], j["before"]["noise_floor_dbfs"], j["after"]["noise_floor_dbfs"]


AK = {}
for k, e in L["entri"].items():
    if e["peserta"] not in PES:
        continue
    err = mu(D[e["peserta"]], e["t0"], e["t0"])["err"]
    c = AK.setdefault(e["kondisi"], dict(n0=[], n2=[], snr0=[], snr2=[], nf0=[], nf2=[]))
    c["n0" if e["n"] == "N0" else "n2"].append(err)
    if e["n"] == "N0":
        s0, s2, f0, f2 = snr(e["file"]); c["snr0"].append(s0); c["snr2"].append(s2); c["nf0"].append(f0); c["nf2"].append(f2)
A = {c: {q: st.mean(v) for q, v in d.items()} | {"n": len(d["n0"])} for c, d in AK.items()}
rt = dict(n0=[], n2=[], snr0=[], snr2=[], nf0=[], nf2=[])
for k, e in ME.items():
    if e["jenis"] != "asli":
        continue
    err = mu(e["ref"], e["t0"], e["t0"])["err"]
    if e["n"] == "N0":
        rt["n0"].append(err)
        pr = MA[e["id"]]["praproses"]
        rt["snr0"].append(pr["before"]["snr_estimate_db"]); rt["snr2"].append(pr["after"]["snr_estimate_db"]); rt["nf0"].append(pr["before"]["noise_floor_dbfs"]); rt["nf2"].append(pr["after"]["noise_floor_dbfs"])
    else:
        rt["n2"].append(err)
A_ruangan = {q: st.mean(v) for q, v in rt.items()} | {"n": len(rt["n0"])}
A_semua = {q: st.mean(sum((AK[c][q] for c in AK), [])) for q in ("n0", "n2", "snr0", "snr2")}
n_kond_total = sum(len(AK[c]["n0"]) for c in AK)
A_gab12 = dict(n0=st.mean(x for c in AK for x in AK[c]["n0"]), n2=st.mean(x for c in AK for x in AK[c]["n2"]),
               snr0=st.mean(x for c in AK for x in AK[c]["snr0"]), snr2=st.mean(x for c in AK for x in AK[c]["snr2"]), n=n_kond_total)
A_ruangan_p = {"n0": A_ruangan["n0"], "n2": A_ruangan["n2"]}

OUT = dict(urut=URUT, peserta={p: PES_OUT[p] for p in URUT}, B=B, A=dict(kondisi=A, gab12=A_gab12, ruangan=A_ruangan), peserta_v3=sorted(PES),
           status_llm_ulang=dict(collections.Counter(x["status"] for v in EX.values() for x in v.values())))
(DC / "analisis_dua_pengujian.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf-8")

if __name__ == "__main__":
    print("B  STT saja word error:", round(B["stt"], 2))
    for m, d in B["metode"].items():
        print(f"  {m:6s} belum={d['belum']:5.2f} latih={d['latih']:5.2f} +{d['fixed']:.0f}/-{d['broken']:.0f} membaik={d['membaik']} sama={d['sama']} memburuk={d['memburuk']}", d.get("runs_belum"), d.get("runs_latih"))
    print("A  gab12:", {k: round(v, 2) for k, v in A_gab12.items()}, "ruangan:", {k: round(v, 2) for k, v in A_ruangan.items()})
    for c in KOND:
        print("  ", c, {k: round(v, 2) for k, v in A[c].items()})
    print(OUT["status_llm_ulang"])
