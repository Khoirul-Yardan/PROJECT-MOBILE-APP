"""Paket putar uji HP: 4 dialog x 5 kondisi (mono, satu sumber) + trek terpisah perawat/pasien + derau terpisah + daftar CSV."""
import csv, json, pathlib, shutil, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rakit as R
DATA = R.DATA
OUT = DATA / "wav/putar_hp"; OUT.mkdir(parents=True, exist_ok=True)
(OUT / "dua_sumber").mkdir(exist_ok=True)
M = {m["file"]: m for m in json.loads((DATA / "meta.json").read_text(encoding="utf-8"))}
D = {d["peserta"]["id"]: d for d in json.loads((DATA / "dialog.json").read_text(encoding="utf-8"))}
adj = json.loads((DATA / "waktu_adj.json").read_text(encoding="utf-8"))
KOND = [("tenang", "utama/{p}_tenang.wav"), ("ac50", "utama/{p}_ac.wav"), ("ramai60", "tangga/{p}_ramai60.wav"),
        ("ac65", "tambahan/{p}_ac65.wav"), ("jp_ac60", "tambahan/{p}_jp_ac60.wav")]
rows = []; no = 0
for pid in ("P01", "P06", "P11", "P16"):
    for tag, pat in KOND:
        f = pat.format(p=pid); m = M[f]; no += 1
        nama = f"HP{no:02d}_{pid}_{tag}.wav"
        shutil.copy(DATA / "wav" / f, OUT / nama)
        rows.append(dict(no=no, file=nama, peserta=pid, kelompok=f"{m['kel']}-{m['jk']}", topik=m["topik"], kondisi=tag,
                         derau_db_spl=m["derau_spl"], jenis_derau=m["derau"], tutur_pasien_db_spl=m["tutur_pasien_spl"],
                         tutur_perawat_db_spl=m["tutur_perawat_spl"], snr_nominal_db=round(m["tutur_pasien_spl"] - m["derau_spl"], 1),
                         durasi_detik=m["durasi"], mode_hp="N0 lalu N1 (peredam perangkat); N2/N3 = praproses setelahnya"))
with open(OUT / "daftar-putar-hp.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
# trek terpisah untuk 2 sumber suara (perawat dan pasien dari perangkat berbeda), tingkat sesuai kondisi normal 50 cm
for pid in ("P01", "P06", "P11", "P16"):
    tr, _ = R.lini_waktu(D[pid], adj[pid]["gap"])
    for nm, lvl in (("perawat", 66.0), ("pasien", 66.0)):
        x = R.ke_dbfs(tr[nm.capitalize()], lvl - R.OFFSET)
        sf.write(OUT / "dua_sumber" / f"{pid}_{nm}_saja.wav", resample_poly(x, 2, 3), 16000, subtype="PCM_16")
n = int(125 * R.SR); rng = np.random.default_rng(7)
semua = [t["wav"] for d in D.values() for t in d["turns"]]
for fam, spl in (("ac", 50.0), ("ac", 65.0), ("ramai", 60.0)):
    der = R.derau_ac(n, rng) if fam == "ac" else R.derau_ramai(n, rng, semua)
    x = R.kalibrasi_derau(der, spl)
    sf.write(OUT / "dua_sumber" / f"DERAU_{fam}{int(spl)}dB.wav", resample_poly(x, 2, 3), 16000, subtype="PCM_16")
shutil.copy(DATA / "wav/putar/KALIBRASI_pink_66dBSPL.wav", OUT / "KALIBRASI_pink_66dBSPL.wav")
print(no, "file putar;", len(list((OUT / 'dua_sumber').glob('*.wav'))), "file dua-sumber")
