"""Dataset suara sintetis v2 (lebih natural untuk validitas uji STT). SELALU berlabel SINTETIS.

Perbaikan dari v1: logat dasar Jawa/Sunda untuk pasien + variasi formant/nada (Praat), kalimat dipecah dengan jeda wajar,
disfluensi ("eee/hmm"), sela perawat pendek ("iya"), jeda antar-giliran acak, napas, akustik ruangan (gema bergantung jarak),
derau latar dinyatakan dalam dB (campuran stasioner + latar bicara; tanpa dengung/tonal).

    python -I tool/sintesis/v2_bangun.py
"""
import asyncio, hashlib, json, pathlib, re, subprocess, sys
import numpy as np, soundfile as sf
import edge_tts, parselmouth
from parselmouth.praat import call
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import profil as P  # noqa: E402

ROOT = HERE.parents[1]
V1 = ROOT / "data-penelitian/suara-sintetis"
DATA = ROOT / "data-penelitian/suara-sintetis-v2"
CACHE = DATA / "cache"
SR = 24000
OFFSET = 96.0
TUTUR = dict(normal_50cm=66.0, normal_100cm=60.0, pelan_100cm=54.0)
TARGET = 110.0
LEAD, TAIL = 1.5, 1.5

# --- peserta v2: logat dasar pasien (jv/su) + variasi formant/nada; perawat tetap ragam baku (id-ID) dan konsisten ---
PERAWAT = {"M": "id-ID-ArdiNeural", "F": "id-ID-GadisNeural"}
VAR = {
    ("Dewasa", "F"): [("jv-ID-SitiNeural", .97, -1.5, 1.15), ("su-ID-TutiNeural", 1.0, 0, 1.2), ("jv-ID-SitiNeural", 1.02, -.5, 1.1),
                      ("su-ID-TutiNeural", .95, -2, 1.25), ("jv-ID-SitiNeural", 1.0, .5, 1.2)],
    ("Remaja", "F"): [("jv-ID-SitiNeural", 1.05, 2, 1.2), ("su-ID-TutiNeural", 1.08, 3, 1.25), ("jv-ID-SitiNeural", 1.03, 1.5, 1.15),
                      ("su-ID-TutiNeural", 1.1, 3.5, 1.3), ("jv-ID-SitiNeural", 1.06, 2.5, 1.2)],
    ("Dewasa", "M"): [("jv-ID-DimasNeural", .97, -1, 1.15), ("su-ID-JajangNeural", 1.0, 0, 1.2), ("jv-ID-DimasNeural", .94, -2, 1.1),
                      ("su-ID-JajangNeural", 1.02, .5, 1.25), ("jv-ID-DimasNeural", .98, -1.5, 1.2)],
    ("Remaja", "M"): [("jv-ID-DimasNeural", 1.06, 2, 1.2), ("su-ID-JajangNeural", 1.1, 3, 1.25), ("jv-ID-DimasNeural", 1.04, 1, 1.15),
                      ("su-ID-JajangNeural", 1.12, 3.5, 1.3), ("jv-ID-DimasNeural", 1.08, 2.5, 1.2)],
}
LOGAT = {"jv": "Jawa", "su": "Sunda"}
FILLER = ["Eee, ", "Hmm, ", "Emm, ", "Anu, "]
BACK = ["Iya.", "Hmm.", "Begitu ya."]


def peserta(naskah):
    out = []
    for kel, jk in P.URUT:
        for i, no in enumerate(sorted(n["no"] for n in naskah if n["kel"] == kel)):
            v, f, st, rg = VAR[(kel, jk)][i]
            out.append(dict(id=f"P{len(out)+1:02d}", no=no, kel=kel, jk=jk, voice=v, formant=f, st=st, rng=rg, logat=LOGAT[v[:2]]))
    return out


def pecah(teks):
    """Kalimat -> potongan; 'eh,' (koreksi diri) diberi jeda sendiri."""
    out = []
    for s in re.split(r"(?<=[.?!])\s+", teks.strip()):
        for j, c in enumerate(re.split(r"(?=\beh,)", s)):
            c = c.strip()
            if c:
                out.append((c, j > 0))
    return out


def rencana(naskah):
    by = {n["no"]: n for n in naskah}
    plans = []
    for p in peserta(naskah):
        rng = np.random.default_rng(500 + int(p["id"][1:]))
        dlg = P.sesuaikan([tuple(x) for x in by[p["no"]]["dlg"]], p["jk"])
        nur_jk = "F" if p["jk"] == "M" else "M"
        units, prev = [], None
        for i, (r, t) in enumerate(dlg):
            if r == "Pasien" and len(t.split()) >= 5 and rng.random() < 0.35 and not re.match(r"(Tidak|Belum)\b", t):
                t = FILLER[rng.integers(len(FILLER))] + t[0].lower() + t[1:] if not t[:2] in ("Ya", "Iy") else t
            if r == "Pasien" and rng.random() < 0.12:
                m = re.search(r"(\w+), (?=\w)", t)
                if m and len(t.split()) >= 10 and "eh," not in t:
                    t = t[:m.end()] + "eee, " + t[m.end():]
            if prev is None:
                gap = 0.0
            elif prev == "Perawat":
                gap = float(np.clip(rng.lognormal(np.log(0.5), 0.45), 0.2, 2.0)) + (rng.uniform(1.0, 1.8) if rng.random() < 0.10 else 0)
            else:
                gap = float(np.clip(rng.lognormal(np.log(0.35), 0.4), 0.12, 1.2))
            ch = pecah(t)
            units.append(dict(peran=r, teks=t, gap=gap, napas=bool(r == "Pasien" and len(t.split()) >= 12 and rng.random() < 0.4),
                              chunks=[dict(teks=c, jeda=float(rng.uniform(0.18, 0.4) if eh else rng.uniform(0.25, 0.55)) if k else 0.0)
                                      for k, (c, eh) in enumerate(ch)]))
            prev = r
        # sela perawat (maks 3) pada giliran pasien panjang
        elig = [i for i, u in enumerate(units) if u["peran"] == "Pasien" and len(u["teks"].split()) >= 15 and i + 1 < len(units)]
        for i in (rng.choice(elig, size=min(3, len(elig)), replace=False).tolist() if elig else []):
            units[i]["sela"] = BACK[rng.integers(len(BACK))]
            units[i + 1]["gap"] = max(units[i + 1]["gap"], 0.5)
        plans.append(dict(peserta=p, topik=by[p["no"]]["topik"], sdki=by[p["no"]]["sdki"], nurse_voice=PERAWAT[nur_jk], units=units))
    return plans


# ---------------- TTS ----------------
def kunci(*a):
    return hashlib.sha1("|".join(map(str, a)).encode()).hexdigest()[:16]


async def tts(sem, teks, voice, rate, pitch):
    wav = CACHE / (kunci(teks, voice, rate, pitch) + ".wav")
    if wav.exists():
        return wav
    mp3 = wav.with_suffix(".mp3")
    async with sem:
        for c in range(5):
            try:
                await edge_tts.Communicate(teks, voice, rate=f"{rate:+d}%", pitch=f"{pitch:+d}Hz").save(str(mp3))
                break
            except Exception:
                if c == 4:
                    raise
                await asyncio.sleep(2 * (c + 1))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-ar", str(SR), "-ac", "1", str(wav)], check=True)
    mp3.unlink()
    return wav


def praat(x, jk, formant, st, rng_):
    snd = parselmouth.Sound(x, SR)
    lo, hi = (75, 300) if jk == "M" else (100, 500)
    pit = snd.to_pitch(time_step=0.01, pitch_floor=lo, pitch_ceiling=hi)
    med = call(pit, "Get quantile", 0, 0, 0.5, "Hertz")
    if not med or np.isnan(med):
        return x
    out = call(snd, "Change gender", lo, hi, formant, float(med * 2 ** (st / 12)), rng_, 1.0)
    return np.asarray(out.values[0], dtype=np.float64)


def trim(x):
    import librosa
    y, _ = librosa.effects.trim(x, top_db=38)
    return y


async def sintesa(plans, adj):
    CACHE.mkdir(parents=True, exist_ok=True)
    sem = asyncio.Semaphore(4)
    jobs = []
    for pl in plans:
        p = pl["peserta"]; rng = np.random.default_rng(900 + int(p["id"][1:])); da = adj.get(p["id"], {}).get("rate", 0)
        for u in pl["units"]:
            for c in u["chunks"]:
                jit_r, jit_p, jit_g = int(np.clip(rng.normal(0, 3), -6, 6)), int(np.clip(rng.normal(0, 3), -6, 6)), float(np.clip(rng.normal(0, 1.2), -2.5, 2.5))
                if u["peran"] == "Pasien":
                    c.update(voice=p["voice"], rate=-6 + da + jit_r, pitch=jit_p)
                else:
                    c.update(voice=pl["nurse_voice"], rate=-3 + da + jit_r, pitch=jit_p // 2)
                c["gain_db"] = jit_g
                jobs.append((c, tts(sem, c["teks"], c["voice"], c["rate"], c["pitch"])))
        for u in pl["units"]:
            if u.get("sela"):
                u["sela_c"] = dict(teks=u["sela"], voice=pl["nurse_voice"], rate=-3 + da, pitch=0, gain_db=-4.0)
                jobs.append((u["sela_c"], tts(sem, u["sela"], pl["nurse_voice"], -3 + da, 0)))
    uniq = {}
    for c, coro in jobs:
        k = kunci(c["teks"], c["voice"], c["rate"], c["pitch"])
        if k in uniq:
            coro.close()
        else:
            uniq[k] = coro
    hasil = dict(zip(uniq, await asyncio.gather(*uniq.values())))
    for c, _ in jobs:
        c["wav"] = hasil[kunci(c["teks"], c["voice"], c["rate"], c["pitch"])]


_MEM = {}


def muat(c, p, nurse):
    key = (str(c["wav"]), nurse, p["formant"], p["st"], p["rng"], p["jk"])
    if key not in _MEM:
        x = trim(sf.read(c["wav"])[0].astype(np.float64))
        if not nurse:
            try:
                x = praat(x, p["jk"], p["formant"], p["st"], p["rng"])
            except Exception:
                pass
        _MEM[key] = x
    return _MEM[key] * 10 ** (c["gain_db"] / 20)


def susun(pl, k, rng):
    """Jalur perawat/pasien (24 kHz) + catatan waktu; k = skala jeda antar-giliran."""
    p = pl["peserta"]
    S = {"Perawat": [], "Pasien": []}
    waktu, t = [], LEAD
    for u in pl["units"]:
        t += u["gap"] * k
        cur = t
        arr = []
        for c in u["chunks"]:
            cur += c["jeda"]
            x = muat(c, p, u["peran"] == "Perawat")
            arr.append((cur, x)); cur += len(x) / SR
        if u["napas"] and u["gap"] * k >= 0.45:
            L = int(rng.uniform(0.2, 0.35) * SR)
            b = sosfilt(butter(2, [600, 4000], btype="band", fs=SR, output="sos"), rng.standard_normal(L)) * np.hanning(L) * 0.04
            S["Pasien"].append((arr[0][0] - L / SR - 0.04, b))
        S[u["peran"]] += arr
        waktu.append(dict(peran=u["peran"], mulai=round(t, 2), selesai=round(cur, 2), teks=u["teks"]))
        if u.get("sela_c"):
            x = muat(u["sela_c"], p, True); s0 = cur - 0.15
            S["Perawat"].append((s0, x))
            waktu.append(dict(peran="Perawat", mulai=round(s0, 2), selesai=round(s0 + len(x) / SR, 2), teks=u["sela"], sela=True))
        t = cur
    n = int((t + TAIL) * SR)
    tr = {}
    for r, lst in S.items():
        a = np.zeros(n + SR)
        for s0, x in lst:
            i = max(0, int(s0 * SR)); a[i:i + len(x)] += x
        tr[r] = a[:n]
    waktu.sort(key=lambda w: w["selesai"])  # urutan acuan = urutan selesai (sela menempel di akhir giliran pasien)
    return tr, waktu, n / SR


# ---------------- akustik & derau ----------------
def rms_aktif(x):
    m = (len(x) // 240) * 240
    fr = x[:m].reshape(-1, 240)
    r = np.sqrt((fr ** 2).mean(1) + 1e-12)
    keep = r > r.max() * 10 ** (-40 / 20)
    return 10 * np.log10((fr[keep] ** 2).mean() + 1e-20) if keep.any() else -90.0


def ke_dbfs(x, db):
    return x * 10 ** ((db - rms_aktif(x)) / 20)


def lp(x, hi, o=4): return sosfilt(butter(o, hi, btype="low", fs=SR, output="sos"), x)
def hp(x, lo, o=2): return sosfilt(butter(o, lo, btype="high", fs=SR, output="sos"), x)


def ruang(x, jarak, rt60, rng):
    """Gema ruang: rasio langsung/gema bergantung jarak (jarak kritis 0,9 m)."""
    drr = 20 * np.log10(0.9 / jarak)
    L = int(rt60 * 1.2 * SR); t = np.arange(L) / SR
    tail = rng.standard_normal(L) * np.exp(-6.9 * t / rt60)
    tail[: int(0.008 * SR)] = 0
    tail = lp(tail, 5500, 2)
    tail *= np.sqrt(10 ** (-drr / 10) / np.sum(tail ** 2))
    h = tail.copy(); h[0] += 1.0
    y = fftconvolve(x, h, mode="full")[: len(x)]
    return hp(lp(y, 7200, 2), 100, 2)  # warna mikrofon HP


def merah_muda(n, rng):
    X = np.fft.rfft(rng.standard_normal(n)); f = np.arange(len(X)); f[0] = 1
    y = np.fft.irfft(X / np.sqrt(f), n)
    return y / np.std(y)


def derau_stasioner(n, rng):
    t = np.arange(n) / SR
    x = lp(merah_muda(n, rng), 6500)
    mod = 1 + 0.12 * np.sin(2 * np.pi * rng.uniform(0.1, 0.4) * t + rng.uniform(0, 6.28)) + 0.06 * np.sin(2 * np.pi * rng.uniform(0.5, 1.3) * t)
    return x * mod / np.std(x)


def derau_bicara(n, rng, pool, jumlah=7):
    babble = np.zeros(n)
    for _ in range(jumlah):
        parts, pos = [], 0
        while pos < n:
            x = pool[rng.integers(len(pool))] * rng.uniform(0.4, 1.0)
            g = np.zeros(int(rng.uniform(0.2, 1.4) * SR)); parts += [x, g]; pos += len(x) + len(g)
        v = ke_dbfs(np.concatenate(parts)[:n], -25)
        v = ruang(v, rng.uniform(2.5, 6.0), rng.uniform(0.4, 0.7), rng)
        babble += lp(v, 4200)
    babble /= np.std(babble)
    tr = np.zeros(n)
    for s in np.cumsum(rng.exponential(6.0, size=int(n / SR / 4) + 2)):
        if s * SR + 0.2 * SR >= n: break
        L = int(rng.uniform(0.04, 0.14) * SR)
        b = sosfilt(butter(2, [800, 5000], btype="band", fs=SR, output="sos"), rng.standard_normal(L)) * np.exp(-np.arange(L) / (0.3 * L))
        tr[int(s * SR):int(s * SR) + L] += b * rng.uniform(0.3, 0.9)
    return babble + 0.5 * tr / (np.std(tr) + 1e-9) * 0.25


def derau(jenis, n, rng, pool):
    st_ = derau_stasioner(n, rng)
    if jenis == "stasioner":
        return st_
    bc = derau_bicara(n, rng, pool)
    bc /= np.std(bc)
    return bc if jenis == "bicara" else np.sqrt(0.7) * st_ + np.sqrt(0.3) * bc


def kal(x, spl):
    x = x - x.mean()
    return x * 10 ** (((spl - OFFSET) - 10 * np.log10((x ** 2).mean())) / 20)


def simpan(x, path):
    y = resample_poly(x, 2, 3)
    if np.abs(y).max() > 0.9:  # limiter lembut (AGC mikrofon) untuk puncak derau keras
        y = 0.9 * np.tanh(y / 0.9)
    sf.write(path, y, 16000, subtype="PCM_16")


def drift(n, rng):
    t = np.arange(n) / SR
    return 10 ** ((0.8 * np.sin(2 * np.pi * rng.uniform(0.05, 0.15) * t + rng.uniform(0, 6.28)) + 0.4 * np.sin(2 * np.pi * rng.uniform(0.2, 0.4) * t)) / 20)


def render(pl, tr, kond, spl, ndata, rng, rt60):
    jauh = kond == "J"
    d_p = 1.0 if jauh else 0.5
    nur, pas = (TUTUR["normal_100cm"], TUTUR["pelan_100cm"]) if jauh else (TUTUR["normal_50cm"], TUTUR["normal_50cm"])
    a = ke_dbfs(ruang(tr["Perawat"], 1.0 if jauh else 0.5, rt60, rng) * drift(len(tr["Perawat"]), rng), nur - OFFSET)
    b = ke_dbfs(ruang(tr["Pasien"], d_p, rt60, rng) * drift(len(tr["Pasien"]), rng), pas - OFFSET)
    return a + b + kal(ndata, spl), (nur, pas)


# ---------------- penyetelan waktu ----------------
def hitung_k(plans, rng_seed=0):
    ks, tot = {}, {}
    for pl in plans:
        rng = np.random.default_rng(rng_seed + int(pl["peserta"]["id"][1:]))
        tr, w, dur = susun(pl, 1.0, rng)
        G = sum(u["gap"] for u in pl["units"])
        fixed = dur - G
        k = (TARGET - fixed) / max(G, 1e-6)
        ks[pl["peserta"]["id"]] = (k, dur)
    return ks


def main():
    naskah = json.loads((V1 / "naskah.json").read_text(encoding="utf-8"))
    plans = rencana(naskah)
    DATA.mkdir(parents=True, exist_ok=True)
    adjf = DATA / "waktu_adj.json"
    # tempo tutur alami dipertahankan (tanpa perlambatan paksa); hanya skala jeda antar-giliran 0,8-1,6x menuju TARGET
    adj = {pl["peserta"]["id"]: {"rate": 0, "gap": 1.0} for pl in plans}
    asyncio.run(sintesa(plans, adj))
    for pid, (k, dur) in hitung_k(plans).items():
        adj[pid]["gap"] = round(float(np.clip(k, 0.8, 1.6)), 3)
    adjf.write_text(json.dumps(adj, indent=1), encoding="utf-8")
    # kolam babble: potongan kering semua dialog
    pool = []
    for pl in plans:
        for u in pl["units"][:6]:
            for c in u["chunks"][:1]:
                pool.append(muat(c, pl["peserta"], u["peran"] == "Perawat"))
    for sub in ("utama", "tangga", "bersih", "putar"):
        (DATA / "wav" / sub).mkdir(parents=True, exist_ok=True)
    meta, dialogs = [], []
    ladder_ids = ("P01", "P06", "P11", "P16")
    for pl in plans:
        p = pl["peserta"]
        rng = np.random.default_rng(3000 + int(p["id"][1:]))
        k = adj[p["id"]]["gap"]
        tr, waktu, dur = susun(pl, k, np.random.default_rng(int(p["id"][1:])))
        rt60 = float(rng.uniform(0.3, 0.5))
        n = len(tr["Perawat"])
        ND = {j: derau(j, n, rng, pool) for j in (("campuran", "stasioner", "bicara") if p["id"] in ladder_ids else ("campuran",))}
        # dialog bersih (tanpa derau) mono + trek terpisah
        bers = ke_dbfs(tr["Perawat"], -20) + ke_dbfs(tr["Pasien"], -20)
        simpan(bers, DATA / "wav/bersih" / f"{p['id']}_bersih.wav")
        for r in ("Perawat", "Pasien"):
            simpan(ke_dbfs(tr[r], -20), DATA / "wav/putar" / f"{p['id']}_{r.lower()}_saja.wav")
        grid = [("D", s, "campuran") for s in (35.0, 50.0, 60.0, 65.0)] + [("J", s, "campuran") for s in (35.0, 50.0, 60.0)]
        for kond, spl, jenis in grid:
            x, (nur, pas) = render(pl, tr, kond, spl, ND[jenis], rng, rt60)
            nama = f"{p['id']}_{kond}{int(spl)}.wav"
            simpan(x, DATA / "wav/utama" / nama)
            meta.append(dict(file=f"utama/{nama}", peserta=p["id"], kel=p["kel"], jk=p["jk"], naskah=p["no"], topik=pl["topik"], logat=p["logat"],
                             kondisi=f"{kond}{int(spl)}", derau_spl=spl, derau=jenis, tutur_pasien_spl=pas, tutur_perawat_spl=nur, durasi=round(dur, 1)))
        if p["id"] in ladder_ids:
            for jenis in ("stasioner", "bicara"):
                for spl in (40.0, 50.0, 60.0, 64.0, 66.0, 68.0, 70.0, 75.0):
                    x, (nur, pas) = render(pl, tr, "D", spl, ND[jenis], rng, rt60)
                    nama = f"{p['id']}_{jenis[0].upper()}{int(spl)}.wav"
                    simpan(x, DATA / "wav/tangga" / nama)
                    meta.append(dict(file=f"tangga/{nama}", peserta=p["id"], kel=p["kel"], jk=p["jk"], naskah=p["no"], topik=pl["topik"], logat=p["logat"],
                                     kondisi=f"{jenis[0].upper()}{int(spl)}", derau_spl=spl, derau=jenis, tutur_pasien_spl=pas, tutur_perawat_spl=nur, durasi=round(dur, 1)))
        dialogs.append(dict(peserta=p, topik=pl["topik"], sdki=pl["sdki"], durasi=round(dur, 1), rt60=round(rt60, 2), waktu=waktu,
                            referensi=" ".join(w["teks"] for w in waktu), n_sela=sum(1 for w in waktu if w.get("sela")),
                            n_isian=sum(len(re.findall(r"\b(eee|emm|hmm|anu)\b", u["teks"].lower())) for u in pl["units"])))
        print(p["id"], "durasi %.0f s" % dur, "k=%.2f" % k, "rate", adj[p["id"]]["rate"], flush=True)
    (DATA / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (DATA / "dialog.json").write_text(json.dumps(dialogs, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
