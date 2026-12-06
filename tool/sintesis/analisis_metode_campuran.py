"""Skor uji metode koreksi data campuran -> analisis_metode.json (offline). Lihat uji_metode_campuran.py untuk definisi metrik."""
import json, pathlib, statistics as st, sys
from collections import Counter
import jiwer

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from skor import norm, KRITIS  # noqa: E402
from v4_campuran import DATA, isi  # noqa: E402

METODE = ["t0", "regex", "exact", "csc_proxy", "fuzzy_v3", "llm"]
MODEL = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "gemini-3.5-flash"
R = json.loads((DATA / "metode.json").read_text(encoding="utf-8"))
META = R.pop("_meta", None)


def wer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    return jiwer.process_words(" ".join(r), " ".join(h) if h else "x").wer * 100


def kata_diubah(a, b):
    o = jiwer.process_words(" ".join(norm(a)), " ".join(norm(b)) or "x")
    return o.substitutions + o.deletions + o.insertions


def ukur(ref, t0, teks):
    cr, c0, c1 = Counter(isi(ref)), Counter(isi(t0)), Counter(isi(teks))
    m0 = {w: min(c, c0[w]) for w, c in cr.items()}; m1 = {w: min(c, c1[w]) for w, c in cr.items()}
    tot = max(1, sum(cr.values()))
    kr = Counter(w for w in norm(ref) if w in KRITIS); k0 = Counter(norm(t0)); k1 = Counter(norm(teks))
    kt = max(1, sum(kr.values()))
    return dict(wer=wer(ref, teks), isi_recall=100 * sum(m1.values()) / tot,
                isi_fixed=sum(max(0, m1[w] - m0[w]) for w in cr), isi_broken=sum(max(0, m0[w] - m1[w]) for w in cr),
                kritis_recall=100 * sum(min(c, k1[w]) for w, c in kr.items()) / kt,
                kritis_rusak=sum(max(0, min(c, k0[w]) - min(c, k1[w])) for w, c in kr.items()),
                diubah=kata_diubah(t0, teks))


def acuan(id_):
    f = DATA / "acuan-manual" / f"{id_}.txt"
    if f.exists():
        st_, *rest = f.read_text(encoding="utf-8").splitlines()
        if st_.strip() == "STATUS: DIVERIFIKASI":
            return " ".join(rest)
    return None


rows, status, konsis = [], Counter(), []
for k, e in R.items():
    ref = e["ref"]
    base = dict(key=k, id=e["id"], kode=e["kode"], jenis=e["jenis"], peran_data=e["peran_data"], jk=e["jk"], slot=e["slot"], kondisi=e["kondisi"], n=e["n"])
    ac = acuan(e["id"])
    for nm in METODE:
        if nm == "t0":
            teks = [e["t0"]]
        elif nm == "llm":
            pil = [x for x in e["llm"] if x.get("model", "gemini-3.5-flash") == MODEL]
            ok = [x for x in pil if x["status"] == "success"]
            for x in pil: status[x["status"]] += 1
            teks = [x["teks"] for x in ok]
            if len(ok) >= 2:
                konsis.append(st.mean(wer(a["teks"], b["teks"]) for i, a in enumerate(ok) for b in ok[i + 1:]))
        else:
            teks = [e["metode"][nm]["teks"]] if nm in e["metode"] else []
        if not teks:
            continue
        ms = [ukur(ref, e["t0"], t) for t in teks]
        m = {kk: st.mean(a[kk] for a in ms) for kk in ms[0]}
        m["n_run"] = len(teks)
        if ac:
            m["wer_acuan_manual"] = st.mean(wer(ac, t) for t in teks)
        rows.append({**base, "metode": nm, **m})


def agg(sel):
    if not sel:
        return None
    return dict(n=len(sel), wer=st.mean(r["wer"] for r in sel), isi_recall=st.mean(r["isi_recall"] for r in sel), kritis_recall=st.mean(r["kritis_recall"] for r in sel),
                isi_fixed=sum(r["isi_fixed"] for r in sel), isi_broken=sum(r["isi_broken"] for r in sel), kritis_rusak=sum(r["kritis_rusak"] for r in sel),
                diubah=st.mean(r["diubah"] for r in sel))


def kel(r):
    """asli-improv = N01-N06 (WER vs naskah tidak valid); asli-naskah = L01,L02 (pemeran mengikuti naskah); pengganti = sintetis pengisi slot; pasangan = sintetis N01-N06."""
    if r["peran_data"] == "asli":
        return "asli-improv" if r["kode"].startswith("N") else "asli-naskah"
    return r["peran_data"]


A = {"status_llm": dict(status), "konsistensi_llm_wer": st.mean(konsis) if konsis else None, "meta": dict(META or {}, model_llm_dianalisis=MODEL), "jumlah_masukan": len(R), "kelompok": {}}
grup = {}
for r in rows:
    kk = kel(r)
    for kond in ([r["kondisi"], "semua"] if r["jenis"] == "sintetis" else ["-"]):
        grup.setdefault(f"{kk}|{kond}|{r['n']}", {}).setdefault(r["metode"], []).append(r)
for gk, d in grup.items():
    A["kelompok"][gk] = {m: agg(v) for m, v in d.items()}
# susunan 20 peserta: satu baris per peserta (asli: N0; sintetis pengganti: D35 N0), nilai T0 dan LLM
slot = {}
for r in rows:
    if r["n"] != "N0" or r["metode"] not in ("t0", "llm", "fuzzy_v3"):
        continue
    if r["peran_data"] == "asli" or (r["peran_data"] == "pengganti" and r["kondisi"] == "D35"):
        slot.setdefault(r["kode"], dict(kode=r["kode"], id=r["id"], slot=r["slot"], peran=r["peran_data"], jenis=r["jenis"]))[r["metode"]] = dict(wer=r["wer"], isi=r["isi_recall"], n_run=r.get("n_run", 1))
A["peserta"] = sorted(slot.values(), key=lambda x: (x["slot"], x["peran"], x["kode"]))
A["pasang"] = {}
for kk in ("asli-improv", "asli-naskah", "pengganti", "pasangan"):
    for n in ("N0", "N2"):
        sel = [r for r in rows if kel(r) == kk and r["n"] == n]
        t0 = {r["id"]: r for r in sel if r["metode"] == "t0"}
        wer_dasar = kk in ("pengganti", "pasangan", "asli-naskah")
        for m in METODE[1:]:
            ds = [((r["wer"] - t0[r["id"]]["wer"]) if wer_dasar else (r["isi_recall"] - t0[r["id"]]["isi_recall"])) for r in sel if r["metode"] == m and r["id"] in t0]
            if ds:
                baik = (lambda x: x < -0.05) if wer_dasar else (lambda x: x > 0.05)
                buruk = (lambda x: x > 0.05) if wer_dasar else (lambda x: x < -0.05)
                A["pasang"][f"{kk}|{n}|{m}"] = dict(n=len(ds), mean=st.mean(ds), membaik=sum(map(baik, ds)), memburuk=sum(map(buruk, ds)), sama=sum(1 for x in ds if abs(x) <= 0.05))
(DATA / "analisis_metode.json").write_text(json.dumps(dict(baris=rows, ringkasan=A), ensure_ascii=False, indent=1), encoding="utf-8")

if __name__ == "__main__":
    for gk in sorted(A["kelompok"]):
        if gk.split("|")[1] in ("-", "semua"):
            print("==", gk)
            for m in METODE:
                a = A["kelompok"][gk].get(m)
                if a:
                    print(f"  {m:10s} n={a['n']:3d} WER={a['wer']:5.1f} isi={a['isi_recall']:5.1f} kritis={a['kritis_recall']:5.1f} +{a['isi_fixed']:.0f}/-{a['isi_broken']:.0f} krit_rusak={a['kritis_rusak']:.0f} diubah={a['diubah']:.1f}")
    print(A["status_llm"], A["konsistensi_llm_wer"])
