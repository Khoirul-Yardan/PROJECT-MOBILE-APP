"""Rakit dialog + kebisingan terkalibrasi dB SPL -> WAV 16 kHz mono 16-bit.
Peta kalibrasi digital: dB SPL = dBFS + 96 (0 dBFS = 96 dB SPL, tanpa pembobotan A).
    python -I tool/sintesis/rakit.py
"""
import json, pathlib
import numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "data-penelitian/suara-sintetis"
SR = 24000
OFFSET = 96.0  # dB SPL = dBFS + OFFSET
# tingkat tutur (dB SPL di mikrofon), ANSI S3.5 / ISO 9921: normal 60 dB @1 m (+6 dB di 0,5 m); santai 54 dB @1 m
TUTUR = dict(normal_50cm=66.0, normal_100cm=60.0, pelan_100cm=54.0)
LEAD, TAIL, GAP_N2P, GAP_P2N = 1.5, 1.5, 1.0, 0.7  # detik; kebijakan jeda tetap untuk semua dialog


def rms_aktif(x):
    """RMS (dBFS) hanya pada frame bersuara (> -40 dB dari RMS frame tertinggi)."""
    m = (len(x) // 240) * 240
    fr = x[:m].reshape(-1, 240)
    r = np.sqrt((fr ** 2).mean(1) + 1e-12)
    keep = r > r.max() * 10 ** (-40 / 20)
    if not keep.any():
        return -90.0
    return 10 * np.log10((fr[keep] ** 2).mean() + 1e-20)


def giliran(path):
    x, sr = sf.read(DATA / path)
    assert sr == SR
    x, _ = librosa.effects.trim(x, top_db=38)
    return x.astype(np.float64)


def lini_waktu(d, k=1.0):
    n = int(LEAD * SR)
    segs = []
    prev = None
    for t in d["turns"]:
        x = giliran(t["wav"])
        g = 0 if prev is None else k * (GAP_N2P if prev == "Perawat" else GAP_P2N)
        n += int(g * SR)
        segs.append((t["peran"], n, x, t["teks"]))
        n += len(x)
        prev = t["peran"]
    n += int(TAIL * SR)
    tr = {"Perawat": np.zeros(n), "Pasien": np.zeros(n)}
    waktu = []
    for peran, s, x, teks in segs:
        tr[peran][s:s + len(x)] += x
        waktu.append(dict(peran=peran, mulai=round(s / SR, 2), selesai=round((s + len(x)) / SR, 2), teks=teks))
    return tr, waktu


def ke_dbfs(x, db):
    return x * 10 ** ((db - rms_aktif(x)) / 20)


def merah_muda(n, rng):
    X = np.fft.rfft(rng.standard_normal(n))
    f = np.arange(len(X)); f[0] = 1
    y = np.fft.irfft(X / np.sqrt(f), n)
    return y / np.std(y)


def lp(x, hi, order=4):
    return sosfilt(butter(order, hi, btype="low", fs=SR, output="sos"), x)


def derau_ac(n, rng):
    """Kipas/AC: pink noise lowpass 7 kHz + dengung 100/200 Hz termodulasi lambat."""
    t = np.arange(n) / SR
    x = lp(merah_muda(n, rng), 7000)
    hum = np.sin(2 * np.pi * 100 * t) * (0.25 + 0.05 * np.sin(2 * np.pi * 0.3 * t)) + 0.12 * np.sin(2 * np.pi * 200 * t)
    return x / np.std(x) + hum


def derau_ramai(n, rng, pool, jumlah=6):
    """Ruang rawat ramai: latar bicara banyak orang (babble, bergema) + bunyi monitor + dengung AC ringan."""
    babble = np.zeros(n)
    for _ in range(jumlah):
        pos, parts = 0, []
        while pos < n:
            x = giliran(pool[rng.integers(len(pool))]) * rng.uniform(0.5, 1.0)
            gap = np.zeros(int(rng.uniform(0.2, 1.2) * SR))
            parts += [x, gap]
            pos += len(x) + len(gap)
        v = ke_dbfs(np.concatenate(parts)[:n], -25)
        L = int(0.25 * SR)
        h = np.exp(-np.arange(L) / (0.06 * SR)) * rng.standard_normal(L)
        v = fftconvolve(v, h / np.linalg.norm(h), mode="full")[:n]
        babble += lp(v, 4500)
    babble = babble / np.std(babble)
    beep = np.zeros(n)
    L = int(0.12 * SR)
    tt = np.arange(L) / SR
    for k in np.arange(2.0, n / SR - 0.2, 1.4):
        i = int(k * SR)
        beep[i:i + L] += np.sin(2 * np.pi * 1000 * tt) * np.hanning(L)
    ac = derau_ac(n, rng)
    return babble + 0.35 * beep + 0.25 * ac / np.std(ac)


def kalibrasi_derau(x, spl):
    x = x - x.mean()
    return x * 10 ** (((spl - OFFSET) - 10 * np.log10((x ** 2).mean())) / 20)


def mixing(tr, kondisi, derau, spl_derau):
    if kondisi == "jauh_pelan":
        nur, pas = TUTUR["normal_100cm"], TUTUR["pelan_100cm"]
    else:
        nur = pas = TUTUR["normal_50cm"]
    s = ke_dbfs(tr["Perawat"], nur - OFFSET) + ke_dbfs(tr["Pasien"], pas - OFFSET)
    return s + kalibrasi_derau(derau, spl_derau)


def simpan(x, path):
    y = resample_poly(x, 2, 3)  # 24k -> 16k
    pk = np.abs(y).max()
    if pk > 0.98:
        raise ValueError(f"klip {path.name}: puncak {pk:.2f}")
    sf.write(path, y, 16000, subtype="PCM_16")


def main():
    D = json.loads((DATA / "dialog.json").read_text(encoding="utf-8"))
    for sub in ("bersih", "utama", "tangga", "putar"):
        (DATA / "wav" / sub).mkdir(parents=True, exist_ok=True)
    semua = [t["wav"] for d in D for t in d["turns"]]
    meta = []
    for d in D:
        p = d["peserta"]
        adj = json.loads((DATA / "waktu_adj.json").read_text(encoding="utf-8")) if (DATA / "waktu_adj.json").exists() else {}
        tr, waktu = lini_waktu(d, adj.get(p["id"], {}).get("gap", 1.0))
        n = len(tr["Perawat"])
        rng = np.random.default_rng(int(p["id"][1:]))
        dur = n / SR
        a, b = ke_dbfs(tr["Perawat"], -20), ke_dbfs(tr["Pasien"], -20)
        simpan(a + b, DATA / "wav/bersih" / f"{p['id']}_bersih.wav")
        y = resample_poly(np.stack([a, b], 1), 2, 3, axis=0)
        sf.write(DATA / "wav/putar" / f"{p['id']}_stereo_perawatKiri_pasienKanan.wav", y, 16000, subtype="PCM_16")
        for kond, spl in (("tenang", 35.0), ("ac", 50.0), ("jauh_pelan", 35.0)):
            x = mixing(tr, kond, derau_ac(n, rng), spl)
            nama = f"{p['id']}_{kond}.wav"
            simpan(x, DATA / "wav/utama" / nama)
            meta.append(dict(file=f"utama/{nama}", peserta=p["id"], kel=p["kel"], jk=p["jk"], naskah=p["no"], topik=d["topik"],
                             kondisi=kond, derau_spl=spl, derau="ac",
                             tutur_pasien_spl=TUTUR["pelan_100cm"] if kond == "jauh_pelan" else 66.0,
                             tutur_perawat_spl=60.0 if kond == "jauh_pelan" else 66.0, durasi=round(dur, 1)))
        if p["id"] in ("P01", "P06", "P11", "P16"):
            milik = {t["wav"] for t in d["turns"]}
            lain = [w for w in semua if w not in milik]
            for fam in ("ac", "ramai"):
                for spl in (40.0, 50.0, 60.0, 70.0):
                    der = derau_ac(n, rng) if fam == "ac" else derau_ramai(n, rng, lain)
                    x = mixing(tr, "normal", der, spl)
                    nama = f"{p['id']}_{fam}{int(spl)}.wav"
                    simpan(x, DATA / "wav/tangga" / nama)
                    meta.append(dict(file=f"tangga/{nama}", peserta=p["id"], kel=p["kel"], jk=p["jk"], naskah=p["no"], topik=d["topik"],
                                     kondisi=f"{fam}{int(spl)}", derau_spl=spl, derau=fam, tutur_pasien_spl=66.0,
                                     tutur_perawat_spl=66.0, durasi=round(dur, 1)))
        (DATA / "wav/bersih" / f"{p['id']}_waktu.json").write_text(json.dumps(waktu, ensure_ascii=False, indent=1), encoding="utf-8")
        d["durasi"] = round(dur, 1)
        print(p["id"], "durasi %.0f s" % dur, flush=True)
    (DATA / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (DATA / "dialog.json").write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
