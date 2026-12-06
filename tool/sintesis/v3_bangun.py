"""Dataset suara sintetis v3: dialog 2 penutur dari Gemini TTS (SINTETIS). Berlanjut bila terhenti (kuota harian).

    python -I tool/sintesis/v3_bangun.py --unduh    # minta dialog ke Gemini sampai kuota habis (aman diulang)
    python -I tool/sintesis/v3_bangun.py --rakit    # pisah trek per peran, akustik, derau dB -> wav utama/tangga/putar

Alur: naskah (+disfluensi tertulis) -> 1 permintaan dialog per peserta -> penyelarasan kata (Whisper) -> trek perawat/pasien
-> gema ruang/jarak + derau terkalibrasi dB (fungsi sama dengan v2).
"""
import difflib, json, os, pathlib, re, sys, time
import numpy as np, soundfile as sf
import torch
os.add_dll_directory(str(pathlib.Path(torch.__file__).parent / "lib"))

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v2_bangun as V2  # noqa: E402  (rencana teks, akustik, derau, render)
import v3_gemini as G  # noqa: E402
from skor import norm, metrik  # noqa: E402

ROOT = HERE.parents[1]
DATA = ROOT / "data-penelitian/suara-sintetis-v3"
RAW = DATA / "mentah"
SR = V2.SR
LEAD, TAIL = 1.5, 1.5

NURSE = {"F": "Sulafat", "M": "Charon"}
PASIEN = {  # urutan = urutan naskah dalam sel (5 per sel); jenis kelamin suara terverifikasi/ diketahui, dicek ulang lewat F0
    ("Dewasa", "F"): ["Gacrux", "Callirrhoe", "Vindemiatrix", "Achernar", "Despina"],
    ("Remaja", "F"): ["Leda", "Aoede", "Zephyr", "Laomedeia", "Autonoe"],
    ("Dewasa", "M"): ["Orus", "Algenib", "Iapetus", "Umbriel", "Alnilam"],
    ("Remaja", "M"): ["Puck", "Achird", "Sadachbia", "Zubenelgenubi", "Fenrir"],
}
GAYA_SEL = {
    ("Dewasa", "F"): "perempuan dewasa sekitar 40 tahun, bicara santai sehari-hari, agak lemas karena sakit",
    ("Dewasa", "M"): "laki-laki dewasa sekitar 45 tahun, bicara apa adanya, agak lelah",
    ("Remaja", "F"): "remaja perempuan sekitar 16 tahun, bicara spontan, sedikit malu-malu",
    ("Remaja", "M"): "remaja laki-laki sekitar 16 tahun, bicara santai, sedikit gugup",
}
GAYA_TOPIK = {"Batuk": "napas agak berat", "Nyeri perut": "menahan nyeri, sesekali menarik napas", "Obat dan rokok": "agak ragu saat menjawab",
              "Menarik diri": "suara pelan dan murung, sering berhenti sejenak", "Jatuh atau cedera": "agak cemas"}
GAYA_NURSE = "perawat ramah dan tenang, ragam baku, tempo wajar seperti di poli"


def tulis(u, rng, topik):
    t = u["teks"]
    if u["peran"] == "Pasien":
        t = re.sub(r"^(Eee|Hmm|Emm|Anu), ", lambda m: m.group(1) + "... ", t)
        t = re.sub(r"\beh,", "<short pause> eh,", t, count=1)
        t = t.replace(", eee,", "... eee,")
        if u.get("napas"):
            t = "<breath> " + t
        if topik == "Batuk" and len(t.split()) >= 10 and rng.random() < 0.3:
            t = "<cough> " + t
    return t


def acuan(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t).replace("...", " ")).strip()


def rencana():
    naskah = json.loads((V2.V1 / "naskah.json").read_text(encoding="utf-8"))
    plans = V2.rencana(naskah)
    out = []
    idx = {}
    for pl in plans:
        p = pl["peserta"]
        k = (p["kel"], p["jk"]); i = idx.get(k, 0); idx[k] = i + 1
        rng = np.random.default_rng(700 + int(p["id"][1:]))
        pv = PASIEN[k][i]
        nv = NURSE["F" if p["jk"] == "M" else "M"]
        tempo = ["tempo agak cepat", "tempo pelan", "tempo sedang", "tempo agak pelan", "tempo agak cepat"][int(p["id"][1:]) % 5]
        gaya_p = f"{GAYA_SEL[k]}, {GAYA_TOPIK[pl['topik']]}, {tempo}"
        turns = []
        for u in pl["units"]:
            t = tulis(u, rng, pl["topik"])
            turns.append(dict(peran=u["peran"], teks=t, acuan=acuan(t), gaya=gaya_p if u["peran"] == "Pasien" else GAYA_NURSE))
        out.append(dict(peserta={**p, "logat": f"Gemini {pv}"}, topik=pl["topik"], sdki=pl["sdki"], voice_pasien=pv, voice_perawat=nv, turns=turns))
    return out


def unduh():
    RAW.mkdir(parents=True, exist_ok=True)
    R = rencana()
    (DATA / "rencana.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
    n = 0
    prio = ["P01", "P06", "P11", "P16", "P02", "P07", "P12", "P17", "P03", "P08", "P13", "P18", "P04", "P09", "P14", "P19", "P05", "P10", "P15", "P20"]
    for d in sorted(R, key=lambda d: prio.index(d["peserta"]["id"])):
        pid = d["peserta"]["id"]; f = RAW / f"{pid}.wav"
        if f.exists():
            continue
        if n:
            time.sleep(21)  # batas 3 permintaan/menit
        try:
            w = G.dialog([(t["peran"], t["teks"], t["gaya"]) for t in d["turns"]],
                         {"Perawat": d["voice_perawat"], "Pasien": d["voice_pasien"]}, coba=3)
        except RuntimeError as e:
            print("berhenti:", str(e)[:200]); break
        f.write_bytes(w); n += 1
        print(pid, "tersimpan", flush=True)
    print("selesai unduh;", len(list(RAW.glob('P*.wav'))), "dari 20 dialog tersedia")


# ---------------- penyelarasan ----------------
_WH = None


def whisper():
    global _WH
    if _WH is None:
        from faster_whisper import WhisperModel
        _WH = WhisperModel("large-v3-turbo", device="cuda", compute_type="int8_float16")
    return _WH


def selaraskan(x, turns_acuan):
    """x: audio mono 24 kHz; mengembalikan [(mulai, selesai)] per giliran (detik) + WER bersih + hipotesis."""
    import soundfile as _sf, tempfile
    with tempfile.TemporaryDirectory() as td:
        pth = pathlib.Path(td) / "a.wav"; _sf.write(pth, x, SR)
        segs, _ = whisper().transcribe(str(pth), language="id", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
        words = [w for s in segs for w in s.words]
    hyp, hts = [], []
    for w in words:
        for tk in norm(w.word):
            hyp.append(tk); hts.append((w.start, w.end))
    ref, rt = [], []
    for i, a in enumerate(turns_acuan):
        for tk in norm(a):
            ref.append(tk); rt.append(i)
    sm = difflib.SequenceMatcher(None, ref, hyp, autojunk=False)
    st = [None] * len(turns_acuan); en = [None] * len(turns_acuan)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            i = rt[a + k]; s, e = hts[b + k]
            st[i] = s if st[i] is None else min(st[i], s); en[i] = e if en[i] is None else max(en[i], e)
    dur = len(x) / SR
    for i in range(len(st)):  # giliran tanpa kecocokan: interpolasi
        if st[i] is None:
            st[i] = en[i - 1] if i and en[i - 1] is not None else (0 if not i else st[i - 1])
            en[i] = st[i] + 0.5
    # batas antar-giliran = titik terendah energi di jeda
    fr = 240
    e_ = np.sqrt(np.convolve(x ** 2, np.ones(fr) / fr, mode="same"))
    bounds = [0.0]
    for i in range(len(st) - 1):
        a, b = en[i] + 0.02, st[i + 1] - 0.02
        if b <= a:
            m = (en[i] + st[i + 1]) / 2
        else:
            seg = e_[int(a * SR):int(b * SR)]
            m = a + (np.argmin(seg) / SR if len(seg) else (b - a) / 2)
        bounds.append(max(bounds[-1], m))
    bounds.append(dur)
    wer = metrik(" ".join(turns_acuan), " ".join(w.word for w in words))
    return [(st[i], en[i]) for i in range(len(st))], bounds, wer


def pisah(x, bounds, perans):
    tr = {"Perawat": np.zeros(len(x)), "Pasien": np.zeros(len(x))}
    for i, r in enumerate(perans):
        a, b = int(bounds[i] * SR), int(bounds[i + 1] * SR)
        tr[r][a:b] = x[a:b]
    return tr


def f0_median(x):
    import parselmouth
    p = parselmouth.Sound(x, SR).to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=450).selected_array["frequency"]
    p = p[p > 0]
    return float(np.median(p)) if len(p) else float("nan")


def rakit():
    R = json.loads((DATA / "rencana.json").read_text(encoding="utf-8")) if (DATA / "rencana.json").exists() else rencana()
    for sub in ("utama", "tangga", "bersih", "putar"):
        (DATA / "wav" / sub).mkdir(parents=True, exist_ok=True)
    siap = [d for d in R if (RAW / f"{d['peserta']['id']}.wav").exists()]
    print(len(siap), "dialog tersedia")
    data = {}
    for d in siap:
        pid = d["peserta"]["id"]
        x, sr = sf.read(RAW / f"{pid}.wav"); x = x if x.ndim == 1 else x[:, 0]
        assert sr == SR, sr
        ts, bounds, wer = selaraskan(x, [t["acuan"] for t in d["turns"]])
        tr = pisah(x, bounds, [t["peran"] for t in d["turns"]])
        data[pid] = (d, x, ts, bounds, tr, wer)
        print(pid, "WER bersih %.1f%%" % (wer["wer"] * 100), "durasi %.0f s" % (len(x) / SR), flush=True)
    pool = []
    for pid, (d, x, ts, bounds, tr, wer) in data.items():
        for i, t in enumerate(d["turns"][:8]):
            a, b = int(bounds[i] * SR), int(bounds[i + 1] * SR)
            if b - a > 8000:
                pool.append(V2.trim(x[a:b]))
    meta, dialogs = [], []
    ladder = ("P01", "P06", "P11", "P16")
    for pid, (d, x, ts, bounds, tr, wer) in data.items():
        p = d["peserta"]
        rng = np.random.default_rng(3000 + int(pid[1:]))
        pad = lambda a: np.concatenate([np.zeros(int(LEAD * SR)), a, np.zeros(int(TAIL * SR))])
        tr = {k: pad(v) for k, v in tr.items()}
        n = len(tr["Perawat"]); dur = n / SR
        rt60 = float(rng.uniform(0.3, 0.5))
        ND = {j: V2.derau(j, n, rng, pool) for j in (("campuran", "stasioner", "bicara") if pid in ladder else ("campuran",))}
        V2.simpan(V2.ke_dbfs(tr["Perawat"], -20) + V2.ke_dbfs(tr["Pasien"], -20), DATA / "wav/bersih" / f"{pid}_bersih.wav")
        for r in ("Perawat", "Pasien"):
            V2.simpan(V2.ke_dbfs(tr[r], -20), DATA / "wav/putar" / f"{pid}_{r.lower()}_saja.wav")
        grid = [("D", s, "campuran") for s in (35.0, 50.0, 60.0, 65.0)] + [("J", s, "campuran") for s in (35.0, 50.0, 60.0)]
        for kond, spl, jenis in grid:
            y, (nur, pas) = V2.render(None, tr, kond, spl, ND[jenis], rng, rt60)
            nama = f"{pid}_{kond}{int(spl)}.wav"
            V2.simpan(y, DATA / "wav/utama" / nama)
            meta.append(dict(file=f"utama/{nama}", peserta=pid, kel=p["kel"], jk=p["jk"], naskah=p["no"], topik=d["topik"], logat=p["logat"],
                             kondisi=f"{kond}{int(spl)}", derau_spl=spl, derau=jenis, tutur_pasien_spl=pas, tutur_perawat_spl=nur, durasi=round(dur, 1)))
        if pid in ladder:
            for jenis in ("stasioner", "bicara"):
                for spl in (40.0, 50.0, 60.0, 64.0, 66.0, 68.0, 70.0, 75.0):
                    y, (nur, pas) = V2.render(None, tr, "D", spl, ND[jenis], rng, rt60)
                    nama = f"{pid}_{jenis[0].upper()}{int(spl)}.wav"
                    V2.simpan(y, DATA / "wav/tangga" / nama)
                    meta.append(dict(file=f"tangga/{nama}", peserta=pid, kel=p["kel"], jk=p["jk"], naskah=p["no"], topik=d["topik"], logat=p["logat"],
                                     kondisi=f"{jenis[0].upper()}{int(spl)}", derau_spl=spl, derau=jenis, tutur_pasien_spl=pas, tutur_perawat_spl=nur, durasi=round(dur, 1)))
        waktu = [dict(peran=t["peran"], mulai=round(ts[i][0] + LEAD, 2), selesai=round(ts[i][1] + LEAD, 2), teks=t["acuan"]) for i, t in enumerate(d["turns"])]
        fp = f0_median(tr["Pasien"]); fn = f0_median(tr["Perawat"])
        dialogs.append(dict(peserta=p, topik=d["topik"], sdki=d["sdki"], durasi=round(dur, 1), rt60=round(rt60, 2), waktu=waktu,
                            referensi=" ".join(t["acuan"] for t in d["turns"]), n_sela=0,
                            n_isian=sum(len(re.findall(r"\b(eee|emm|hmm|anu|eh)\b", t["acuan"].lower())) for t in d["turns"]),
                            voice_pasien=d["voice_pasien"], voice_perawat=d["voice_perawat"], wer_bersih=round(wer["wer"] * 100, 1),
                            f0_pasien=round(fp), f0_perawat=round(fn)))
    (DATA / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (DATA / "dialog.json").write_text(json.dumps(dialogs, ensure_ascii=False, indent=1), encoding="utf-8")
    print("meta:", len(meta), "file")


if __name__ == "__main__":
    DATA.mkdir(parents=True, exist_ok=True)
    {"--unduh": unduh, "--rakit": rakit}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
