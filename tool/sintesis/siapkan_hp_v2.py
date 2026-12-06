"""Paket putar HP v2: 4 dialog x 5 kondisi (D35, D50, D60, D65, J50) + trek terpisah + derau campuran terpisah + nada kalibrasi."""
import csv, json, pathlib, shutil, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import v2_bangun as B
DATA = B.DATA
OUT = DATA / "wav/putar_hp"; (OUT / "dua_sumber").mkdir(parents=True, exist_ok=True)
M = {m["file"]: m for m in json.loads((DATA / "meta.json").read_text(encoding="utf-8"))}
rows, no = [], 0
for pid in ("P01", "P06", "P11", "P16"):
    for kd in ("D35", "D50", "D60", "D65", "J50"):
        f = f"utama/{pid}_{kd}.wav"; m = M[f]; no += 1
        nama = f"SINTETIS_HP{no:02d}_{pid}_{kd}.wav"
        shutil.copy(DATA / "wav" / f, OUT / nama)
        rows.append(dict(no=no, file=nama, peserta=pid, kelompok=f"{m['kel']}-{m['jk']}", topik=m["topik"], kondisi=kd,
                         derau_db_spl=m["derau_spl"], tutur_pasien_db_spl=m["tutur_pasien_spl"], tutur_perawat_db_spl=m["tutur_perawat_spl"],
                         snr_nominal_db=round(m["tutur_pasien_spl"] - m["derau_spl"], 1), durasi_detik=m["durasi"], model_hp="", android="", jarak_cm="", mode_hp="N0 lalu N1"))
with open(OUT / "daftar-putar-hp.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for pid in ("P01", "P06", "P11", "P16"):
    for r in ("perawat", "pasien"):
        shutil.copy(DATA / f"wav/putar/{pid}_{r}_saja.wav", OUT / "dua_sumber" / f"SINTETIS_{pid}_{r}_saja.wav")
pool = [sf.read(p)[0].astype(np.float64) for p in sorted((DATA / "cache").glob("*.wav"))[:300]]
pool = [B.trim(x) for x in pool if len(x) > 6000]
rng = np.random.default_rng(11); n = int(125 * B.SR)
for spl in (50.0, 60.0, 65.0):
    x = B.kal(B.derau("campuran", n, rng, pool), spl)
    sf.write(OUT / "dua_sumber" / f"DERAU_campuran_{int(spl)}dB.wav", resample_poly(x, 2, 3), 16000, subtype="PCM_16")
x = B.kal(B.merah_muda(B.SR * 30, rng), 66.0)
sf.write(OUT / "KALIBRASI_pink_66dBSPL.wav", resample_poly(x, 2, 3), 16000, subtype="PCM_16")
print(no, "file putar", len(list((OUT / "dua_sumber").glob("*.wav"))), "file dua-sumber")
