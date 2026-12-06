"""Uji 20 peserta BERBEDA (satu skenario per peserta) dengan STT AssemblyAI + diarization, lalu metode koreksi BEKU.

Tahap (dapat diulang; hasil API disimpan sebagai cache):
  python -I tool/sintesis/uji20_aai.py manifest   # daftar peserta, praproses (dB), acuan
  python -I tool/sintesis/uji20_aai.py stt        # AssemblyAI: 20 audio apa adanya + 20 berpraproses + 60 audio latih  (ASSEMBLYAI_API_KEY)
  python -I tool/sintesis/uji20_aai.py latih      # metode dilatih HANYA dari data lama (v3), leave-scenario-out, lalu dibekukan
  python -I tool/sintesis/uji20_aai.py llm [--model M]   # LLM 3 jalan per peserta (GEMINI_API_KEY atau data-penelitian/gemini-key*.txt)
  python -I tool/sintesis/uji20_aai.py analisis   # skor, statistik, dB -> analisis.json (tanpa API; dapat diulang setelah acuan diverifikasi)

Rancangan (menjawab arahan dosen: peserta berbeda semua, skenario apa adanya, tampilkan dB dan word error per metode):
  * Data uji = 20 peserta; TIDAK dipakai untuk melatih/menyetel apa pun. Data latih = dataset lama v3 (1 skenario per pasangan suara, 10 skenario),
    ditranskripsi ulang dengan AssemblyAI agar jenis galat latih = jenis galat uji.
  * Peserta bernaskah lama (L01..L10, rekaman 16/17/18) memakai model yang dilatih TANPA skenarionya sendiri; peserta naskah baru (N01..N10)
    memakai model dari 10 skenario lama (naskahnya tidak ada di data latih).
  * Tanpa penyetelan sesudah melihat hasil uji. Kunci API hanya dari lingkungan/berkas pengguna, tidak dicetak.
"""
import collections, json, os, pathlib, re, statistics as st, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

import jiwer
import numpy as np
import requests

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "tool"))
from skor import norm, KRITIS  # noqa: E402

DX = ROOT / "data-penelitian/uji20-aai-20261202"
V3 = ROOT / "data-penelitian/suara-sintetis-v3"
UC = ROOT / "data-penelitian/uji-campuran-20261125"
PRAPROSES = ROOT / "data-penelitian/suara-sintetis-v2/bin/praproses.exe"
FUZZY_APP = ROOT / "data-penelitian/bin-koreksi-fuzzy.exe"
AAI = "https://api.assemblyai.com/v2"
KOND_LATIH = ("D35", "D50", "D60")
RUNS = 3
SLOT_URUT = ["Remaja-pr", "Remaja-lk", "Dewasa-pr", "Dewasa-lk"]

# (kode, slot, jk, jenis, sumber audio apa adanya, kondisi sintetis atau None, skenario lama yang dikeluarkan dari data latih)
DAFTAR = [
    ("N01", "Remaja-pr", "pr", "rekaman", "audio/arsip/asli/wav16k/N01-asli-remaja-pr-nyeri-haid.wav", None, ()),
    ("N02", "Remaja-pr", "pr", "rekaman", "audio/arsip/asli/wav16k/N02-asli-remaja-pr-demam.wav", None, ()),
    ("N03", "Remaja-pr", "pr", "rekaman", "audio/arsip/asli/wav16k/N03-asli-remaja-pr-diare.wav", None, ()),
    ("N04", "Remaja-pr", "pr", "rekaman", "audio/arsip/asli/wav16k/N04-asli-remaja-pr-cemas-ujian.wav", None, ()),
    ("N05", "Remaja-pr", "pr", "rekaman", "audio/arsip/asli/wav16k/N05-asli-remaja-pr-batuk-berdahak.wav", None, ()),
    ("L02", "Remaja-lk", "lk", "rekaman", "audio/arsip/asli/wav16k/L02-asli-remaja-lk-batuk-tenang.wav", None, (1, 2)),
    # sintetis: suara Gemini (dataset v3); skenarionya dikeluarkan dari data latih
    ("P17", "Remaja-lk", "lk", "sintetis", "data-penelitian/suara-sintetis-v3/wav/utama/P17_{k}.wav", "D35", (4,)),
    ("P18", "Remaja-lk", "lk", "sintetis", "data-penelitian/suara-sintetis-v3/wav/utama/P18_{k}.wav", "D50", (6,)),
    ("P19", "Remaja-lk", "lk", "sintetis", "data-penelitian/suara-sintetis-v3/wav/utama/P19_{k}.wav", "D60", (8,)),
    ("P20", "Remaja-lk", "lk", "sintetis", "data-penelitian/suara-sintetis-v3/wav/utama/P20_{k}.wav", "D35", (10,)),
    ("N06", "Dewasa-pr", "pr", "rekaman", "audio/arsip/asli/wav16k/N06-asli-dewasa-pr-mual-hamil.wav", None, ()),
    ("P02", "Dewasa-pr", "pr", "sintetis", "data-penelitian/suara-sintetis-v3/wav/utama/P02_{k}.wav", "D50", (3,)),
    ("P03", "Dewasa-pr", "pr", "sintetis", "data-penelitian/suara-sintetis-v3/wav/utama/P03_{k}.wav", "D60", (5,)),
    ("P04", "Dewasa-pr", "pr", "sintetis", "data-penelitian/suara-sintetis-v3/wav/utama/P04_{k}.wav", "D35", (7,)),
    ("P05", "Dewasa-pr", "pr", "sintetis", "data-penelitian/suara-sintetis-v3/wav/utama/P05_{k}.wav", "D50", (9,)),
    ("L01", "Dewasa-lk", "lk", "rekaman", "audio/arsip/asli/wav16k/L01-asli-dewasa-lk-batuk-dari-video.wav", None, (1, 2)),
    ("P07", "Dewasa-lk", "lk", "sintetis", "data-penelitian/suara-sintetis-v3/wav/utama/P07_{k}.wav", "D60", (3,)),
    ("P08", "Dewasa-lk", "lk", "sintetis", "data-penelitian/suara-sintetis-v3/wav/utama/P08_{k}.wav", "D35", (5,)),
    ("P09", "Dewasa-lk", "lk", "sintetis", "data-penelitian/suara-sintetis-v3/wav/utama/P09_{k}.wav", "D50", (7,)),
    ("P10", "Dewasa-lk", "lk", "sintetis", "data-penelitian/suara-sintetis-v3/wav/utama/P10_{k}.wav", "D60", (9,)),
]


def model_tag(ex):
    return "semua" if not ex else "tanpa" + "".join(str(x) for x in ex)


def baca(p, default=None):
    f = DX / p
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else default


def tulis(p, o):
    (DX / p).write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")


# ------------------------------------------------------------------ acuan
def naskah_txt(path):
    out = []
    for ln in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(Perawat|Pasien):\s*(.*)$", ln)
        if m:
            out.append(m.group(2))
    return " ".join(out)


def acuan(kode, kond):
    """-> (teks, status). Status: DIVERIFIKASI | DRAF | NASKAH. Berkas acuan-manual berstatus DIVERIFIKASI menimpa sumber lain."""
    am = {"N01": "N01-asli-remaja-pr-nyeri-haid", "N02": "N02-asli-remaja-pr-demam", "N03": "N03-asli-remaja-pr-diare", "N04": "N04-asli-remaja-pr-cemas-ujian",
          "N05": "N05-asli-remaja-pr-batuk-berdahak", "N06": "N06-asli-dewasa-pr-mual-hamil", "L01": "L01-asli-dewasa-lk-batuk-dari-video"}
    mine = {"L02": "16-remaja-batuk-tenang"}
    for nm in (am.get(kode), mine.get(kode)):
        f = DX / "acuan" / f"{kode}.txt"
        if f.exists():  # acuan yang diverifikasi pengguna ditaruh di sini
            ln = f.read_text(encoding="utf-8").splitlines()
            if ln and ln[0].strip().upper().startswith("STATUS: DIVERIFIKASI"):
                return "\n".join(ln[1:]), "DIVERIFIKASI"
    if kode == "L01":
        # draf acuan Whisper L01 tidak sah (117 kata vs 196 kata terucap; diawali "selamat menikmati" hasil halusinasi). Pemeran membaca naskah lama no.1 (K-031).
        for r in json.loads((UC / "meta_asli.json").read_text(encoding="utf-8")):
            if r["id"].startswith("L01-"):
                return r["referensi"], "NASKAH"
    if kode in am:
        f = UC / "acuan-manual" / (am[kode] + ".txt")
        ln = f.read_text(encoding="utf-8").splitlines()
        return "\n".join(ln[1:]), ("DIVERIFIKASI" if ln[0].strip().upper().startswith("STATUS: DIVERIFIKASI") else "DRAF")
    if kode in mine:
        return naskah_txt(ROOT / "docs/PAKET-UJI-PA/naskah-v4" / (mine[kode] + ".txt")), "NASKAH"
    if kode.startswith("P"):  # dataset Gemini v3: acuan = naskah yang diucapkan (dialog.json)
        for dlg in json.loads((V3 / "dialog.json").read_text(encoding="utf-8")):
            if dlg["peserta"]["id"] == kode:
                return dlg["referensi"], "NASKAH"
    for r in json.loads((UC / "meta_sintetis.json").read_text(encoding="utf-8")):
        if r["id"].startswith(kode + "-") and r["kondisi"] == kond:
            return r["referensi"], "NASKAH"
    raise KeyError(kode)


# ------------------------------------------------------------------ manifest
def praproses(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    out = subprocess.run([str(PRAPROSES), str(src), str(dst)], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def tahap_manifest():
    DX.mkdir(exist_ok=True); (DX / "n2").mkdir(exist_ok=True)
    spl = {r["id"].rsplit("-", 1)[0] + "|" + r["kondisi"]: r.get("derau_spl") for r in json.loads((UC / "meta_sintetis.json").read_text(encoding="utf-8"))}
    M = []
    for no, (kode, slot, jk, jenis, src, kond, ex) in enumerate(DAFTAR, 1):
        n0 = ROOT / src.format(k=kond)
        assert n0.exists(), n0
        n2 = DX / "n2" / f"{kode}.wav"
        pr = praproses(n0, n2)
        ref, status = acuan(kode, kond)
        e = dict(no=no, kode=kode, slot=slot, jk=jk, jenis=jenis, n0=str(n0.relative_to(ROOT)), n2=str(n2.relative_to(ROOT)), kondisi=kond, model_latih=model_tag(ex),
                 keluar=list(ex), snr0=pr["before"]["snr_estimate_db"], snr2=pr["after"]["snr_estimate_db"], derau0=pr["before"]["noise_floor_dbfs"],
                 derau2=pr["after"]["noise_floor_dbfs"], level0=pr["before"]["active_rms_dbfs"], level2=pr["after"]["active_rms_dbfs"],
                 durasi=round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(n0)], capture_output=True, text=True).stdout), 1),
                 acuan=ref, status_acuan=status)
        if kond:
            e["derau_spl"] = {"D35": 35, "D50": 50, "D60": 60}[kond]
        M.append(e)
    tulis("manifest.json", M)
    print("manifest:", len(M), "peserta;", collections.Counter(e["status_acuan"] for e in M))


# ------------------------------------------------------------------ STT AssemblyAI
def aai_key():
    k = os.environ.get("ASSEMBLYAI_API_KEY", "").strip()
    if not k:
        sys.exit("ASSEMBLYAI_API_KEY belum diisi.")
    return k


def rq(metode, url, tries=8, **kw):
    """requests dengan ulangan cepat: koneksi ke API kadang diputus sisi jaringan (WinError 10054)."""
    for i in range(tries):
        try:
            return requests.request(metode, url, **kw)
        except requests.RequestException:
            if i == tries - 1:
                raise
            time.sleep(2 + i)


def aai(path):
    h = {"authorization": aai_key()}
    data = pathlib.Path(path).read_bytes()  # unggah utuh (bukan stream) agar tidak diputus server
    up = rq("POST", AAI + "/upload", headers={**h, "content-type": "application/octet-stream"}, data=data, timeout=600).json()["upload_url"]
    # opsi sama dengan produksi (AssemblyAiService.transcriptionOptions)
    body = {"audio_url": up, "speaker_labels": True, "speakers_expected": 2, "language_code": "id", "punctuate": True, "format_text": True}
    t0 = time.perf_counter()
    r = rq("POST", AAI + "/transcript", headers=h, json=body, timeout=60)
    if r.status_code >= 300:
        raise RuntimeError(f"AssemblyAI {r.status_code}: {r.text[:200]}")
    tid = r.json()["id"]
    while True:
        time.sleep(3)
        j = rq("GET", f"{AAI}/transcript/{tid}", headers=h, timeout=60).json()
        if j["status"] == "completed":
            u = [dict(speaker=x["speaker"], text=x["text"], start=x["start"], end=x["end"]) for x in (j.get("utterances") or [])]
            return dict(id=tid, text=j.get("text") or "", utterances=u, detik=round(time.perf_counter() - t0, 1), audio_duration=j.get("audio_duration"),
                        speech_model_used=j.get("speech_model_used") or j.get("speech_model"), speakers=len({x["speaker"] for x in u}))
        if j["status"] == "error":
            raise RuntimeError(j.get("error"))


def tahap_stt():
    M = baca("manifest.json")
    jobs = {}
    for e in M:
        jobs[f"uji/{e['kode']}|N0"] = ROOT / e["n0"]
        jobs[f"uji/{e['kode']}|N2"] = ROOT / e["n2"]
    meta = json.loads((V3 / "meta.json").read_text(encoding="utf-8"))
    for m in meta:
        if m["file"].startswith("utama/") and m["kondisi"] in KOND_LATIH:
            jobs[f"latih/{m['peserta']}_{m['kondisi']}|N0"] = V3 / "wav" / m["file"]
    S = baca("stt.json", {})
    todo = [k for k in jobs if k not in S]
    print("STT:", len(jobs), "total,", len(todo), "dikerjakan", flush=True)

    def kerja(k):
        for i in range(3):
            try:
                return k, aai(jobs[k])
            except Exception as ex:  # jaringan/batas laju: coba lagi
                err = str(ex)[:150]; time.sleep(10 * (i + 1))
        return k, dict(error=err)

    n = 0
    with ThreadPoolExecutor(3) as ex:
        for k, r in ex.map(kerja, todo):
            if "error" not in r:
                S[k] = r
            else:
                print("GAGAL", k, r["error"])
            n += 1
            if n % 5 == 0:
                tulis("stt.json", S); print("STT", n, "/", len(todo), flush=True)
    tulis("stt.json", S)
    print("STT selesai:", len(S), "/", len(jobs))


# ------------------------------------------------------------------ latih (beku)
def ent_latih(S):
    meta = {m["file"]: m for m in json.loads((V3 / "meta.json").read_text(encoding="utf-8"))}
    ent = {}
    for k, r in S.items():
        if not k.startswith("latih/"):
            continue
        pes, kond = k.split("/")[1].split("|")[0].split("_")
        f = f"utama/{pes}_{kond}.wav"
        ent[f"utama/{pes}_{kond}.wav|N0"] = dict(file=f, n="N0", peserta=pes, naskah=meta[f]["naskah"], kondisi=kond, t0=r["text"])
    return ent


def tahap_latih():
    import latih_metode as LM
    import metode_koreksi as MK
    S = baca("stt.json")
    LM.ENT = ent_latih(S)
    print("pasangan latih (AssemblyAI):", len(LM.ENT), flush=True)
    M = baca("manifest.json")
    tags = {}
    for e in M:
        tags.setdefault(e["model_latih"], set(range(1, 11)) - set(e["keluar"]))
    model, hasil = {}, baca("metode.json", {"model": {}, "entri": {}})
    for tag, sk in tags.items():
        P = LM.pasangan_latih(sk); vocab = LM.kosakata(sk)
        kamus, rules = LM.latih_exact(P, vocab), LM.latih_regex(P, vocab)
        csc, ic = LM.latih_csc(sk)
        fz, ifz = LM.latih_fuzzy(sk, "u20_" + tag)
        pr, nex = LM.prompt_terlatih(P)
        model[tag] = dict(kamus=kamus, rules=rules, csc=csc, fz=fz, prompt=pr)
        hasil["model"][tag] = dict(skenario_latih=sorted(sk), pasangan_latih=len(P), exact_kamus=len(kamus), exact_contoh=list(kamus.items())[:10], regex_aturan=len(rules),
                                   regex_contoh=[(a, b, n) for a, b, n in rules[:10]], csc=ic, fuzzy=ifz, llm_contoh=nex, llm_prompt=pr)
        print(tag, len(kamus), "kamus,", len(rules), "aturan,", ic, ifz, flush=True)
    sem = set(range(1, 11))
    for e in M:
        t0 = S[f"uji/{e['kode']}|N0"]["text"]
        m = model[e["model_latih"]]
        r = hasil["entri"].setdefault(e["kode"], dict(metode={}, llm_l=[], llm_b=[]))
        r["t0"] = t0
        csc_b = MK.CscProxy(LM.korpus(sem - set(e["keluar"])))
        for nama, fn in (("regex_l", lambda t: LM.pakai_regex(m["rules"], t)), ("exact_l", lambda t: LM.pakai_exact(m["kamus"], t)), ("csc_l", m["csc"].correct),
                         ("regex_b", MK.regex_correct), ("exact_b", MK.exact_correct), ("csc_b", csc_b.correct)):
            a = time.perf_counter(); txt = fn(t0); r["metode"][nama] = dict(teks=txt, ms=round((time.perf_counter() - a) * 1000, 3))
    for tag in tags:
        ks = [e["kode"] for e in M if e["model_latih"] == tag]
        o = LM.jalankan_fuzzy({k: hasil["entri"][k]["t0"] for k in ks}, model[tag]["fz"], "u20_" + tag)
        for k, v in o.items():
            hasil["entri"][k]["metode"]["fuzzy_l"] = dict(teks=v["teks"], ms=round(v["ms"], 3))
    fin, fout = DX / "_fz_in.json", DX / "_fz_out.json"
    fin.write_text(json.dumps({k: r["t0"] for k, r in hasil["entri"].items()}, ensure_ascii=False), encoding="utf-8")
    subprocess.run([str(FUZZY_APP), str(fin), str(fout)], check=True, capture_output=True)
    for k, v in json.loads(fout.read_text(encoding="utf-8")).items():
        hasil["entri"][k]["metode"]["fuzzy_b"] = dict(teks=v["teks"], ms=round(v["ms"], 3))
    fin.unlink(); fout.unlink()
    tulis("metode.json", hasil)
    print("metode beku selesai")


# ------------------------------------------------------------------ LLM
def tahap_llm():
    import llm_koreksi as LK
    args = sys.argv[2:]
    model = args[args.index("--model") + 1] if "--model" in args else LK.MODEL
    H = baca("metode.json")
    M = baca("manifest.json")
    jobs = []
    for e in M:
        r = H["entri"][e["kode"]]
        for run in range(1, RUNS + 1):
            if not any(x["run"] == run and x.get("model") == model and x["status"] in ("success", "ditolak_pagar_kewarasan") for x in r["llm_l"]):
                jobs.append((e["kode"], e["model_latih"], run))
    print("LLM", model, ":", len(jobs), "panggilan", flush=True)

    def kerja(j):
        kode, tag, run = j
        txt, st_, ms = LK.koreksi(H["entri"][kode]["t0"], model=model, prompt_sistem=H["model"][tag]["llm_prompt"], coba=4)
        return kode, run, txt, st_, ms

    n = 0
    from concurrent.futures import as_completed
    with ThreadPoolExecutor(3) as ex:
        for fut in as_completed([ex.submit(kerja, j) for j in jobs]):
            kode, run, txt, st_, ms = fut.result()
            r = H["entri"][kode]
            r["llm_l"] = [x for x in r["llm_l"] if not (x["run"] == run and x.get("model") == model)] + [dict(run=run, status=st_, ms=ms, model=model, **({"teks": txt} if txt else {}))]
            n += 1
            if n % 5 == 0:
                tulis("metode.json", H); print("LLM", n, "/", len(jobs), flush=True)
    H["_llm"] = dict(model=model, prompt_sha256=LK.PROMPT_SHA, runs=RUNS, suhu=0.2)
    tulis("metode.json", H)
    print("LLM selesai:", collections.Counter(x["status"] for r in H["entri"].values() for x in r["llm_l"] if x.get("model") == model))


# ------------------------------------------------------------------ analisis
def skor_kata(ref, hyp):
    h = norm(hyp)
    o = jiwer.process_words(" ".join(ref), " ".join(h) if h else "x")
    ok = [False] * len(ref)
    for c in o.alignments[0]:
        if c.type == "equal":
            for i in range(c.ref_start_idx, c.ref_end_idx):
                ok[i] = True
    return o.wer * 100, ok


def ukur(ref, ok0, teks):
    w, ok = skor_kata(ref, teks)
    kr = [i for i, x in enumerate(ref) if x in KRITIS]
    NEG = {"tidak", "belum", "bukan", "tanpa", "kurang"}
    kn = [i for i in kr if ref[i] in NEG]
    ka = [i for i in kr if ref[i] not in NEG]
    return dict(wer=w, dibetulkan=sum(1 for i in range(len(ref)) if not ok0[i] and ok[i]), dirusak=sum(1 for i in range(len(ref)) if ok0[i] and not ok[i]),
                kritis_rusak=sum(1 for i in kr if ok0[i] and not ok[i]), kritis_n=len(kr), kritis_benar=sum(1 for i in kr if ok[i]),
                neg_n=len(kn), neg_benar=sum(1 for i in kn if ok[i]), ang_n=len(ka), ang_benar=sum(1 for i in ka if ok[i]))


def boot(x, B=10000, seed=2026):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    m = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5)), m


def holm(ps):
    o = sorted(range(len(ps)), key=lambda i: ps[i])
    out, mx = [0] * len(ps), 0
    for r, i in enumerate(o):
        mx = max(mx, min(1.0, (len(ps) - r) * ps[i])); out[i] = mx
    return out


def tahap_analisis():
    from scipy.stats import wilcoxon
    M, S, H = baca("manifest.json"), baca("stt.json"), baca("metode.json")
    model = H["_llm"]["model"] if "_llm" in H else None
    # acuan dibaca ulang agar berkas acuan terverifikasi yang baru ikut terpakai
    for e in M:
        e["acuan"], e["status_acuan"] = acuan(e["kode"], e["kondisi"])
    NAMA = ["regex", "exact", "csc", "fuzzy", "llm"]
    SUF = {"regex": "regex_l", "exact": "exact_l", "csc": "csc_l", "fuzzy": "fuzzy_l"}
    P = []
    for e in M:
        ref = norm(e["acuan"])
        t0 = S[f"uji/{e['kode']}|N0"]; t2 = S.get(f"uji/{e['kode']}|N2")
        w0, ok0 = skor_kata(ref, t0["text"])
        d = dict(no=e["no"], kode=e["kode"], slot=e["slot"], jk=e["jk"], jenis=e["jenis"], kondisi=e["kondisi"], status_acuan=e["status_acuan"], durasi=e["durasi"], n_kata_acuan=len(ref),
                 snr0=e["snr0"], snr2=e["snr2"], derau0=e["derau0"], derau2=e["derau2"], level0=e["level0"], derau_spl=e.get("derau_spl"), pembicara=t0["speakers"],
                 stt=dict(wer=w0, detik=t0["detik"], **{k: v for k, v in ukur(ref, ok0, t0["text"]).items() if k in ("kritis_benar", "kritis_n", "neg_n", "neg_benar", "ang_n", "ang_benar")}), met={}, model_latih=e["model_latih"])
        if t2:
            d["wer_n2"] = skor_kata(ref, t2["text"])[0]; d["pembicara_n2"] = t2["speakers"]
        r = H["entri"][e["kode"]]
        for m, k in SUF.items():
            d["met"][m] = ukur(ref, ok0, r["metode"][k]["teks"]); d["met"][m]["ms"] = r["metode"][k]["ms"]
        for m, k in (("regex", "regex_b"), ("exact", "exact_b"), ("csc", "csc_b"), ("fuzzy", "fuzzy_b")):
            d["met"][m + "_b"] = ukur(ref, ok0, r["metode"][k]["teks"])
        if model:
            runs = [x for x in r["llm_l"] if x.get("model") == model and x["status"] == "success"]
            if runs:
                us = [ukur(ref, ok0, x["teks"]) for x in runs]
                d["met"]["llm"] = {q: st.mean(u[q] for u in us) for q in ("wer", "dibetulkan", "dirusak", "kritis_rusak", "kritis_n", "kritis_benar", "neg_n", "neg_benar", "ang_n", "ang_benar")}
                d["met"]["llm"]["ms"] = st.mean(x["ms"] for x in runs); d["met"]["llm"]["runs"] = len(runs); d["met"]["llm"]["wer_runs"] = [u["wer"] for u in us]
        P.append(d)
    rng = np.random.default_rng(1)
    Ringkas = {}
    for himp, nm in (("semua", lambda d: True), ("rekaman", lambda d: d["jenis"] == "rekaman"), ("sintetis", lambda d: d["jenis"] == "sintetis")):
        sub = [d for d in P if nm(d)]
        base = [d["stt"]["wer"] for d in sub]
        lo, hi, _ = boot(base)
        R = dict(n=len(sub), stt=dict(rata=float(np.mean(base)), lo=lo, hi=hi, kritis_benar=sum(d["stt"]["kritis_benar"] for d in sub), neg_benar=sum(d["stt"]["neg_benar"] for d in sub), ang_benar=sum(d["stt"]["ang_benar"] for d in sub), kritis_n=sum(d["stt"]["kritis_n"] for d in sub), neg_n=sum(d["stt"]["neg_n"] for d in sub), ang_n=sum(d["stt"]["ang_n"] for d in sub)), met={})
        ps = []
        for m in NAMA:
            ok = [d for d in sub if m in d["met"]]
            if len(ok) != len(sub):
                continue
            v = [d["met"][m]["wer"] for d in sub]; df = np.array(v) - np.array(base)
            lo, hi, bm = boot(v); dlo, dhi, bd = boot(df)
            try:
                p = float(wilcoxon(df).pvalue) if np.any(df != 0) else 1.0
            except ValueError:
                p = 1.0
            R["met"][m] = dict(rata=float(np.mean(v)), lo=lo, hi=hi, selisih=float(df.mean()), s_lo=dlo, s_hi=dhi, p=p, membaik=int((df < -0.05).sum()), sama=int((np.abs(df) <= 0.05).sum()),
                               memburuk=int((df > 0.05).sum()), dibetulkan=sum(d["met"][m]["dibetulkan"] for d in sub), dirusak=sum(d["met"][m]["dirusak"] for d in sub),
                               kritis_rusak=sum(d["met"][m]["kritis_rusak"] for d in sub), ms=float(np.mean([d["met"][m]["ms"] for d in sub])),
                               kritis_benar=sum(d["met"][m]["kritis_benar"] for d in sub), neg_benar=sum(d["met"][m]["neg_benar"] for d in sub), ang_benar=sum(d["met"][m]["ang_benar"] for d in sub))
            ps.append(m)
        for m, ph in zip(ps, holm([R["met"][m]["p"] for m in ps])):
            R["met"][m]["p_holm"] = ph
        # sesama metode koreksi: LLM lawan tiap metode lain pada peserta yang sama (STT tanpa koreksi hanya titik acuan)
        if all("llm" in d["met"] for d in sub):
            PS = []
            for m in ("regex", "exact", "csc", "fuzzy"):
                dif = np.array([d["met"]["llm"]["wer"] - d["met"][m]["wer"] for d in sub])
                lo_, hi_, _ = boot(dif)
                try:
                    pw = float(wilcoxon(dif).pvalue) if np.any(dif != 0) else 1.0
                except ValueError:
                    pw = 1.0
                PS.append(dict(m=m, pembanding=float(np.mean([d["met"][m]["wer"] for d in sub])), llm=float(np.mean([d["met"]["llm"]["wer"] for d in sub])), selisih=float(dif.mean()), s_lo=lo_, s_hi=hi_, p=pw,
                               llm_baik=int((dif < -0.05).sum()), sama=int((np.abs(dif) <= 0.05).sum()), llm_buruk=int((dif > 0.05).sum())))
            for x, ph in zip(PS, holm([x["p"] for x in PS])):
                x["p_holm"] = ph
            R["pasangan"] = PS
        Ringkas[himp] = R
    # sebelum dilatih (aturan dasar)
    SB = {}
    for m in ("regex", "exact", "csc", "fuzzy"):
        v = [d["met"][m + "_b"]["wer"] for d in P]
        SB[m] = dict(rata=float(np.mean(v)), dibetulkan=sum(d["met"][m + "_b"]["dibetulkan"] for d in P), dirusak=sum(d["met"][m + "_b"]["dirusak"] for d in P))
    # praproses (STT saja)
    PN = [d for d in P if "wer_n2" in d]
    pr = dict(n=len(PN), wer0=float(np.mean([d["stt"]["wer"] for d in PN])), wer2=float(np.mean([d["wer_n2"] for d in PN])), snr0=float(np.mean([d["snr0"] for d in PN])), snr2=float(np.mean([d["snr2"] for d in PN])),
              membaik=sum(1 for d in PN if d["wer_n2"] < d["stt"]["wer"] - 0.05), memburuk=sum(1 for d in PN if d["wer_n2"] > d["stt"]["wer"] + 0.05))
    d0 = np.array([d["wer_n2"] - d["stt"]["wer"] for d in PN]); pr["selisih"] = float(d0.mean()); pr["s_lo"], pr["s_hi"], _ = boot(d0)
    try:
        pr["p"] = float(wilcoxon(d0).pvalue)
    except ValueError:
        pr["p"] = 1.0
    # WER menurut kejernihan (SNR)
    x = np.array([d["snr0"] for d in P]); y = np.array([d["stt"]["wer"] for d in P])
    from scipy.stats import spearmanr
    rho, prho = spearmanr(x, y)
    ths = [(-1e9, 15, "di bawah 15 dB"), (15, 25, "15 sampai 25 dB"), (25, 1e9, "di atas 25 dB")]
    BIN = []
    for lo_, hi_, nm in ths:
        sub = [d for d in P if lo_ <= d["snr0"] < hi_]
        if sub:
            BIN.append(dict(nama=nm, n=len(sub), stt=float(np.mean([d["stt"]["wer"] for d in sub])), **{m: float(np.mean([d["met"][m]["wer"] for d in sub])) for m in NAMA if m in sub[0]["met"]}))
    out = dict(peserta=P, ringkas=Ringkas, sebelum_dilatih=SB, praproses=pr, spearman=dict(rho=float(rho), p=float(prho)), bin_snr=BIN,
               model=model, model_latih={k: {q: v[q] for q in v if q != "llm_prompt"} for k, v in H["model"].items()}, llm=H.get("_llm"),
               aai_model=sorted({r.get("speech_model_used") for r in S.values() if r.get("speech_model_used")}),
               pembicara=dict(dua=sum(1 for d in P if d["pembicara"] == 2), satu=sum(1 for d in P if d["pembicara"] == 1), lain=sum(1 for d in P if d["pembicara"] not in (1, 2))),
               status_acuan=dict(collections.Counter(d["status_acuan"] for d in P)))
    tulis("analisis.json", out)
    print("analisis selesai")
    for himp, R in Ringkas.items():
        print(himp, "n=%d" % R["n"], "STT %.1f" % R["stt"]["rata"], {m: round(v["rata"], 1) for m, v in R["met"].items()})


if __name__ == "__main__":
    {"manifest": tahap_manifest, "stt": tahap_stt, "latih": tahap_latih, "llm": tahap_llm, "analisis": tahap_analisis}[sys.argv[1]]()
