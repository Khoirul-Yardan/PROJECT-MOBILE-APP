"""Kondisi tambahan: (a) pasien pelan/jauh + AC 50/60 dB untuk 20 dialog; (b) tangga halus di sekitar tebing (4 dialog)."""
import json, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rakit as R
DATA = R.DATA
D = json.loads((DATA / "dialog.json").read_text(encoding="utf-8"))
adj = json.loads((DATA / "waktu_adj.json").read_text(encoding="utf-8"))
meta = [m for m in json.loads((DATA / "meta.json").read_text(encoding="utf-8")) if not m["file"].startswith("tambahan")]
semua = [t["wav"] for d in D for t in d["turns"]]
(DATA / "wav/tambahan").mkdir(exist_ok=True)
for d in D:
    p = d["peserta"]
    tr, _ = R.lini_waktu(d, adj[p["id"]]["gap"])
    n = len(tr["Perawat"]); rng = np.random.default_rng(1000 + int(p["id"][1:]))
    jobs = [("jauh_pelan", "ac", s) for s in (50.0, 60.0)]
    if p["id"] in ("P01", "P06", "P11", "P16"):
        jobs += [("normal", "ac", s) for s in (65.0, 67.0, 72.0, 75.0)] + [("normal", "ramai", s) for s in (64.0, 66.0, 68.0)]
        lain = [w for w in semua if w not in {t["wav"] for t in d["turns"]}]
    for kond, fam, spl in jobs:
        der = R.derau_ac(n, rng) if fam == "ac" else R.derau_ramai(n, rng, lain)
        x = R.mixing(tr, kond, der, spl)
        tag = ("jp_" if kond == "jauh_pelan" else "") + f"{fam}{int(spl)}"
        nama = f"{p['id']}_{tag}.wav"
        R.simpan(x, DATA / "wav/tambahan" / nama)
        meta.append(dict(file=f"tambahan/{nama}", peserta=p["id"], kel=p["kel"], jk=p["jk"], naskah=p["no"], topik=d["topik"], kondisi=tag,
                         derau_spl=spl, derau=fam, tutur_pasien_spl=54.0 if kond == "jauh_pelan" else 66.0,
                         tutur_perawat_spl=60.0 if kond == "jauh_pelan" else 66.0, durasi=round(n / R.SR, 1)))
(DATA / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(meta), "file di meta")
