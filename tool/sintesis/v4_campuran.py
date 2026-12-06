"""Uji CAMPURAN 25 Nov 2026: rekaman ASLI (pemeran manusia) + SINTETIS pelengkap, memakai 10 naskah di docs/NASKAH-PERCAKAPAN-10-PASIEN.pdf.

Aturan pelabelan (wajib di semua keluaran): jenis = "asli" (rekaman manusia) atau "sintetis" (TTS). Hasil keduanya tidak boleh digabung
tanpa label. Sintetis dipakai hanya untuk naskah yang belum punya rekaman asli (N07-N10) dan sebagai pembanding berpasangan
untuk naskah yang sudah ada rekamannya (N01-N06).

Tahap (urut):
    python -I tool/sintesis/v4_campuran.py asli       # potong pembuka/penutup non-naskah, WAV 16 kHz, rujukan
    python -I tool/sintesis/v4_campuran.py sintetis   # TTS + derau terkalibrasi (kondisi D35/D50/D60 seperti v2)
    python -I tool/sintesis/v4_campuran.py stt        # Whisper lokal N0 (asli) vs N2 (praproses aplikasi), WER vs naskah
    python -I tool/sintesis/v4_campuran.py analisis   # tabel ringkas
"""
import asyncio, json, pathlib, re, subprocess, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parents[1]
DATA = ROOT / "data-penelitian/uji-campuran-20261125"
AUDIO = ROOT / "audio"
EXE = ROOT / "data-penelitian/suara-sintetis-v2/bin/praproses.exe"
PDF = ROOT / "docs/NASKAH-PERCAKAPAN-10-PASIEN.pdf"

TOPIK = {1: "nyeri-haid", 2: "demam", 3: "diare", 4: "cemas-ujian", 5: "batuk-berdahak", 6: "mual-hamil",
         7: "insomnia", 8: "nyeri-lutut", 9: "mudah-lelah", 10: "kontrol-gula"}

# rekaman asli: (kode, berkas sumber, nomor naskah, awal detik, akhir detik, catatan bagian yang dibuang)
ASLI = [
    ("N01", "N01-asli-remaja-pr-nyeri-haid.m4a", 1, 0.0, 89.3, "ucapan penutup 'Oke kak' dibuang"),
    ("N02", "N02-asli-remaja-pr-demam.m4a", 2, 8.6, 84.8, "pembuka 0-8,6 s (kesepakatan peran) dan penutup 'thank you' dibuang"),
    ("N03", "N03-asli-remaja-pr-diare.m4a", 3, 2.4, 61.4, "pembuka 'Fokus, bismillah' dibuang"),
    ("N04", "N04-asli-remaja-pr-cemas-ujian.m4a", 4, 1.9, 83.9, "pembuka 'Let's go' dan penutup 'nice' dibuang"),
    ("N05", "N05-asli-remaja-pr-batuk-berdahak.m4a", 5, 15.4, 82.1, "pembuka 0-15,4 s (hitung mundur, pembagian peran) dan penutup dibuang"),
    ("N06", "N06-asli-dewasa-pr-mual-hamil.m4a", 6, 0.0, 74.9, "penutup 'Oke, thank you' dibuang"),
]
# rekaman asli dari video: naskah LAMA (docs/PAKET-UJI-PA/naskah-v5, no.1 Batuk-Dewasa), BUKAN dari PDF 10 naskah baru
LAMA = ("L01", "L01-asli-dewasa-lk-batuk-dari-video.m4a", 0.0, 104.7)
# rekaman 16 (dulu 16-remaja-batuk-tenang.aac), naskah LAMA v5 no.2 Dialog 1. Jenis kelamin pemeran tidak tercatat; dugaan laki-laki dari F0 median 117 Hz (perlu konfirmasi)
LAMA2 = ("L02", "L02-asli-remaja-lk-batuk-tenang.aac", 0.0, 53.7)


def baca_pdf():
    import pymupdf
    teks = "\n".join(p.get_text() for p in pymupdf.open(PDF))
    teks = re.sub(r"Halaman \d+\n", "", teks)
    out, cur, role = {}, None, None
    for ln in (x.strip() for x in teks.splitlines()):
        m = re.match(r"NASKAH (\d+)\s*\|\s*(\w+) perempuan", ln)
        if m:
            cur = int(m.group(1)); out[cur] = dict(no=cur, kel=m.group(2), dlg=[]); role = None; continue
        if ln in ("Perawat", "Pasien"):
            role = ln; out[cur]["dlg"].append([role, ""]); continue
        if cur and role and ln and not ln.startswith("Naskah Percakapan"):
            d = out[cur]["dlg"][-1]; d[1] = (d[1] + " " + ln).strip()
    return [out[k] for k in sorted(out)]


def nama(kode, jenis):
    n = int(kode[1:])
    kel = "remaja" if n <= 5 else "dewasa"
    return f"{kode}-{jenis}-{kel}-{TOPIK[n]}"


def ffm(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def praproses(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    out = subprocess.run([str(EXE), str(src), str(dst)], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def tahap_asli():
    nas = {n["no"]: n for n in baca_pdf()}
    old = {n["no"]: n for n in json.loads((ROOT / "data-penelitian/suara-sintetis/naskah.json").read_text(encoding="utf-8"))}
    (AUDIO / "asli/wav16k").mkdir(parents=True, exist_ok=True); (AUDIO / "asli/praproses").mkdir(parents=True, exist_ok=True); DATA.mkdir(exist_ok=True)
    meta = []
    jobs = [(k, f, nas[no]["dlg"], a, b, c, "Remaja" if no <= 5 else "Dewasa", TOPIK[no], f"PDF-N{no:02d}") for k, f, no, a, b, c in ASLI]
    jobs.append((LAMA[0], LAMA[1], [tuple(x) for x in old[1]["dlg"]], LAMA[2], LAMA[3], "bagian setelah 104,7 s (obrolan kru) tidak diambil; kalimat pembuka perawat nyaris tak terdengar",
                 "Dewasa", "batuk", "NASKAH-LAMA-v5-no1"))
    dlg2 = []
    for ln in (ROOT / "docs/PAKET-UJI-PA/naskah-v4/16-remaja-batuk-tenang.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"(Perawat|Pasien):\s*(.+)", ln)
        if m:
            dlg2.append((m.group(1), m.group(2)))
    jobs.append((LAMA2[0], LAMA2[1], dlg2, LAMA2[2], LAMA2[3], "utuh; tanpa pembuka/penutup non-naskah; berasal dari WhatsApp (dikompres ulang)", "Remaja", "batuk", "NASKAH-LAMA-v5-no2"))
    JK = {"L01": "lk", "L02": "lk"}
    for kode, f, dlg, a, b, cat, kel, topik, sumber in jobs:
        stem = pathlib.Path(f).stem
        w0 = AUDIO / "asli/wav16k" / f"{stem}.wav"
        w2 = AUDIO / "asli/praproses" / f"{stem}__2-praproses.wav"
        ffm("-i", str(AUDIO / "asli" / f), "-ss", str(a), "-to", str(b), "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(w0))
        rep = praproses(w0, w2)
        ref = " ".join(t for _, t in dlg)
        meta.append(dict(id=stem, kode=kode, jenis="asli", peran_data="asli", jk=JK.get(kode, "pr"), slot=f"{kel}-{JK.get(kode, 'pr')}", sumber_naskah=sumber, kel=kel, topik=topik, kondisi="ruangan-nyata (tak terkalibrasi)",
                         file_n0=str(w0.relative_to(ROOT)).replace("\\", "/"), file_n2=str(w2.relative_to(ROOT)).replace("\\", "/"),
                         potong=[a, b], catatan_potong=cat, durasi=round(b - a, 1), referensi=ref, praproses=rep))
        print(kode, "ok", round(b - a, 1), "s")
    (DATA / "meta_asli.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (DATA / "naskah_pdf.json").write_text(json.dumps(list(nas.values()), ensure_ascii=False, indent=1), encoding="utf-8")


# ---------------- sintetis (memakai mesin v2_bangun) ----------------
def tahap_sintetis():
    import v2_bangun as v2
    import soundfile as sf  # noqa: F401
    v2.CACHE = DATA / "cache"
    nas = baca_pdf()
    VAR = {"Remaja": v2.VAR[("Remaja", "F")], "Dewasa": v2.VAR[("Dewasa", "F")]}
    plans = []
    for n in nas:
        no = n["no"]; idx = (no - 1) % 5
        voice, f, st, rg = VAR[n["kel"]][idx]
        p = dict(id=f"S{no:02d}", no=no, kel=n["kel"], jk="F", voice=voice, formant=f, st=st, rng=rg, logat=v2.LOGAT[voice[:2]])
        rng = np.random.default_rng(700 + no)
        units, prev = [], None
        for r, t in n["dlg"]:
            if r == "Pasien" and len(t.split()) >= 5 and rng.random() < 0.35 and not re.match(r"(Tidak|Belum|Nggak)\b", t):
                t = v2.FILLER[rng.integers(len(v2.FILLER))] + t[0].lower() + t[1:] if t[:2] not in ("Ya", "Iy") else t
            if prev is None:
                gap = 0.0
            elif prev == "Perawat":
                gap = float(np.clip(rng.lognormal(np.log(0.5), 0.45), 0.2, 2.0)) + (rng.uniform(1.0, 1.8) if rng.random() < 0.10 else 0)
            else:
                gap = float(np.clip(rng.lognormal(np.log(0.35), 0.4), 0.12, 1.2))
            ch = v2.pecah(t)
            units.append(dict(peran=r, teks=t, gap=gap, napas=bool(r == "Pasien" and len(t.split()) >= 12 and rng.random() < 0.4),
                              chunks=[dict(teks=c, jeda=float(rng.uniform(0.18, 0.4) if eh else rng.uniform(0.25, 0.55)) if k else 0.0)
                                      for k, (c, eh) in enumerate(ch)]))
            prev = r
        plans.append(dict(peserta=p, topik=TOPIK[no], nurse_voice="id-ID-GadisNeural", units=units))
    asyncio.run(v2.sintesa(plans, {pl["peserta"]["id"]: {"rate": 0} for pl in plans}))
    pool = [v2.muat(c, pl["peserta"], u["peran"] == "Perawat") for pl in plans for u in pl["units"][:6] for c in u["chunks"][:1]]
    out = AUDIO / "sintetis/wav"; out.mkdir(parents=True, exist_ok=True)
    meta = []
    for pl in plans:
        p = pl["peserta"]; no = p["no"]
        rng = np.random.default_rng(3700 + no)
        tr, waktu, dur = v2.susun(pl, 1.0, np.random.default_rng(no))
        rt60 = float(rng.uniform(0.3, 0.5))
        ND = v2.derau("campuran", len(tr["Perawat"]), rng, pool)
        ref = " ".join(w["teks"] for w in waktu)
        for spl in (35.0, 50.0, 60.0):
            x, (nur, pas) = v2.render(pl, tr, "D", spl, ND, rng, rt60)
            stem = f"N{no:02d}-sintetis-{'remaja' if no <= 5 else 'dewasa'}-{TOPIK[no]}-D{int(spl)}"
            v2.simpan(x, out / f"{stem}.wav")
            meta.append(dict(id=stem, kode=f"N{no:02d}", jenis="sintetis", peran_data="pengganti" if no >= 7 else "pasangan", jk="pr", slot=f"{p['kel']}-pr", sumber_naskah=f"PDF-N{no:02d}", kel=p["kel"], topik=TOPIK[no],
                             kondisi=f"D{int(spl)}", derau_spl=spl, logat=p["logat"], file_n0=f"audio/sintetis/wav/{stem}.wav", file_n2=f"audio/sintetis/praproses/{stem}__2-praproses.wav", durasi=round(dur, 1),
                             referensi=ref, pengisi_disfluensi=True))
        print(f"N{no:02d}", "sintetis", round(dur, 1), "s", flush=True)
    (DATA / "meta_sintetis.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")


# ---------------- sintetis pengganti laki-laki (dipakai ulang dari v2, naskah lama v5) ----------------
PENGGANTI = {"P07": ("L03", "Dewasa", "nyeri-perut"), "P08": ("L05", "Dewasa", "obat-rokok"), "P09": ("L07", "Dewasa", "menarik-diri"), "P10": ("L09", "Dewasa", "jatuh-cedera"),
             "P17": ("L04", "Remaja", "nyeri-perut"), "P18": ("L06", "Remaja", "obat-rokok"), "P19": ("L08", "Remaja", "menarik-diri"), "P20": ("L10", "Remaja", "jatuh-cedera")}


def tahap_pengganti():
    """Slot laki-laki yang belum punya rekaman asli diisi sintetis v2 (kondisi D35/D50/D60), disalin ke audio/sintetis/ dengan nama baru."""
    import shutil
    V2 = ROOT / "data-penelitian/suara-sintetis-v2"
    dl = {d["peserta"]["id"]: d for d in json.loads((V2 / "dialog.json").read_text(encoding="utf-8"))}
    meta = json.loads((DATA / "meta_sintetis.json").read_text(encoding="utf-8"))
    meta = [m for m in meta if m["kode"] in {f"N{i:02d}" for i in range(1, 11)}]
    for pid, (kode, kel, slug) in PENGGANTI.items():
        for spl in (35, 50, 60):
            src = f"{pid}_D{spl}.wav"
            stem = f"{kode}-sintetis-{kel.lower()}-lk-{slug}-D{spl}"
            n0 = AUDIO / "sintetis/wav" / f"{stem}.wav"; n2 = AUDIO / "sintetis/praproses" / f"{stem}__2-praproses.wav"
            shutil.copyfile(V2 / "wav/utama" / src, n0); shutil.copyfile(V2 / "wav_n2/utama" / src, n2)
            meta.append(dict(id=stem, kode=kode, jenis="sintetis", peran_data="pengganti", jk="lk", slot=f"{kel}-lk", sumber_naskah=f"NASKAH-LAMA-v5-no{int(kode[1:])}", kel=kel, topik=slug,
                             kondisi=f"D{spl}", derau_spl=float(spl), logat=dl[pid]["peserta"]["logat"], file_n0=str(n0.relative_to(ROOT)).replace("\\", "/"),
                             file_n2=str(n2.relative_to(ROOT)).replace("\\", "/"), durasi=dl[pid]["durasi"], referensi=dl[pid]["referensi"], pengisi_disfluensi=True, sumber_v2=pid))
    (DATA / "meta_sintetis.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print("pengganti:", len(PENGGANTI) * 3, "berkas")


# ---------------- STT ----------------
def tahap_stt(model="large-v3-turbo"):
    import os, torch, time
    os.add_dll_directory(str(pathlib.Path(torch.__file__).parent / "lib"))
    from faster_whisper import WhisperModel
    from skor import metrik
    meta = json.loads((DATA / "meta_asli.json").read_text(encoding="utf-8")) + json.loads((DATA / "meta_sintetis.json").read_text(encoding="utf-8"))
    outp = DATA / "hasil_stt.json"
    hasil = json.loads(outp.read_text(encoding="utf-8")) if outp.exists() else {}
    m = WhisperModel(model, device="cuda", compute_type="int8_float16")
    for r in meta:
        n0, n2 = ROOT / r["file_n0"], ROOT / r["file_n2"]
        if not n2.exists():
            praproses(n0, n2)
        varian = [("N0", n0, False), ("N2", n2, False)]
        if r["kode"] == "L01":  # rekaman video: suara pasien pelan + latar; tambah varian dengan VAD (tidak dipakai di ringkasan utama)
            varian += [("N0-VAD", n0, True), ("N2-VAD", n2, True)]
        for nn, path, vad in varian:
            key = f"{r['id']}|{nn}"
            if key in hasil:
                continue
            t1 = time.time()
            segs, _ = m.transcribe(str(path), language="id", beam_size=5, vad_filter=vad, condition_on_previous_text=False)
            hyp = " ".join(s.text.strip() for s in segs)
            hasil[key] = dict(id=r["id"], kode=r["kode"], jenis=r["jenis"], kondisi=r["kondisi"], n=nn, model=model, detik_stt=round(time.time() - t1, 1),
                              hyp=hyp, **metrik(r["referensi"], hyp))
            outp.write_text(json.dumps(hasil, ensure_ascii=False), encoding="utf-8")
            print(key, f"WER={hasil[key]['wer']*100:.1f}%", flush=True)


STOP = set("yang dan di ke dari itu ini ya iya nggak enggak gak tidak dengan untuk apa kok sih dong nih deh aja saja udah sudah kak sus bu pak mas mbak dik dulu lagi juga jadi kalau terus atau ada saya aku kamu anda ibu bapak nya pun lah kah".split())


def isi(t):
    from skor import norm
    return [w for w in norm(t) if w not in STOP and len(w) > 2]


def recall_isi(ref, hyp):
    from collections import Counter
    cr, ch = Counter(isi(ref)), Counter(isi(hyp))
    return sum(min(c, ch[w]) for w, c in cr.items()) / max(1, sum(cr.values()))


def rerata(x):
    return sum(x) / len(x) if x else float("nan")


def tahap_analisis():
    from skor import norm, metrik
    h = json.loads((DATA / "hasil_stt.json").read_text(encoding="utf-8"))
    meta = {r["id"]: r for r in json.loads((DATA / "meta_asli.json").read_text(encoding="utf-8")) + json.loads((DATA / "meta_sintetis.json").read_text(encoding="utf-8"))}
    rows = []
    for r in h.values():
        ref = meta[r["id"]]["referensi"]
        n_h = len(norm(r["hyp"]))
        rows.append(dict(r, recall_isi=recall_isi(ref, r["hyp"]), n_hyp=n_h, rasio_panjang=n_h / max(1, r["n_ref"]), durasi=meta[r["id"]]["durasi"]))
    rows.sort(key=lambda x: (x["kode"], x["jenis"], x["kondisi"], x["n"]))
    # N0 vs N2 pada hipotesis yang sama sumbernya: selisih leksikal antar-keluaran (tidak butuh acuan)
    for r in rows:
        if r["n"] == "N2":
            r["wer_antar_n0_n2"] = metrik(h[f"{r['id']}|N0"]["hyp"], r["hyp"])["wer"]
    ring = {}
    for jenis, kond in (("asli", None), ("sintetis", "D35"), ("sintetis", "D50"), ("sintetis", "D60")):
        for n in ("N0", "N2"):
            sel = [r for r in rows if r["jenis"] == jenis and r["n"] == n and (kond is None or r["kondisi"] == kond) and r["kode"] != "L01"]
            ring[f"{jenis}{'-' + kond if kond else ''}|{n}"] = dict(n=len(sel), wer=rerata([r["wer"] for r in sel]), recall_isi=rerata([r["recall_isi"] for r in sel]),
                                                                    recall_kritis=rerata([r["recall_kritis"] for r in sel]), rasio_panjang=rerata([r["rasio_panjang"] for r in sel]))
    out = dict(baris=rows, ringkasan=ring)
    (DATA / "analisis.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{'id':44s} {'n':2s} {'WER':>6s} {'isi':>6s} {'kritis':>6s} {'panjang':>7s}")
    for r in rows:
        print(f"{r['id']:44s} {r['n']:2s} {r['wer']*100:5.1f}% {r['recall_isi']*100:5.1f}% {r['recall_kritis']*100:5.1f}% {r['rasio_panjang']:7.2f}")
    print()
    for k, v in ring.items():
        print(f"{k:22s} n={v['n']:2d} WER={v['wer']*100:5.1f}% isi={v['recall_isi']*100:5.1f}% kritis={v['recall_kritis']*100:5.1f}% panjang={v['rasio_panjang']:.2f}")


def tahap_acuan():
    """Buat draf acuan manual (dari hipotesis N0) untuk dikoreksi telinga manusia: acuan-manual/<id>.txt.
    Setelah SELESAI diperiksa, ubah baris pertama menjadi 'STATUS: DIVERIFIKASI' lalu jalankan 'wer-acuan'."""
    h = json.loads((DATA / "hasil_stt.json").read_text(encoding="utf-8"))
    d = DATA / "acuan-manual"; d.mkdir(exist_ok=True)
    for key, r in h.items():
        if r["n"] == "N0" and r["jenis"] == "asli":
            f = d / f"{r['id']}.txt"
            if not f.exists():
                f.write_text("STATUS: DRAF-BELUM-DIVERIFIKASI\n" + r["hyp"] + "\n", encoding="utf-8")


def tahap_wer_acuan():
    from skor import metrik
    h = json.loads((DATA / "hasil_stt.json").read_text(encoding="utf-8"))
    for f in sorted((DATA / "acuan-manual").glob("*.txt")):
        st, *rest = f.read_text(encoding="utf-8").splitlines()
        if st.strip() != "STATUS: DIVERIFIKASI":
            print(f.stem, "dilewati (belum diverifikasi)"); continue
        ref = " ".join(rest)
        for n in ("N0", "N2"):
            m = metrik(ref, h[f"{f.stem}|{n}"]["hyp"]); print(f.stem, n, f"WER terhadap acuan manual = {m['wer']*100:.1f}%")


if __name__ == "__main__":
    {"asli": tahap_asli, "sintetis": tahap_sintetis, "pengganti": tahap_pengganti, "stt": tahap_stt, "analisis": tahap_analisis, "acuan": tahap_acuan, "wer-acuan": tahap_wer_acuan}[sys.argv[1]]()
