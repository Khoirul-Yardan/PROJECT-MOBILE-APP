"""Sintesis tiap giliran bicara (edge-tts, suara neural id-ID) -> WAV 24 kHz di cache. Teks FIKTIF saja.
    python -I tool/sintesis/buat_suara.py
"""
import asyncio, hashlib, json, pathlib, subprocess, sys
import edge_tts
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import profil as P

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "data-penelitian/suara-sintetis"
CACHE = DATA / "cache"
CACHE.mkdir(parents=True, exist_ok=True)
FFMPEG = "ffmpeg"


def kunci(teks, voice, pitch, rate):
    return hashlib.sha1(f"{teks}|{voice}|{pitch}|{rate}".encode()).hexdigest()[:16]


async def satu(sem, teks, voice, pitch, rate):
    wav = CACHE / (kunci(teks, voice, pitch, rate) + ".wav")
    if wav.exists():
        return wav
    mp3 = wav.with_suffix(".mp3")
    async with sem:
        for coba in range(5):
            try:
                c = edge_tts.Communicate(teks, voice, rate=f"{rate:+d}%", pitch=f"{pitch:+d}Hz")
                await c.save(str(mp3))
                break
            except Exception as e:  # jaringan
                if coba == 4:
                    raise
                await asyncio.sleep(2 * (coba + 1))
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "24000", "-ac", "1", str(wav)], check=True)
    mp3.unlink()
    return wav


def jadwal():
    """Semua (teks, voice, pitch, rate) yang dibutuhkan: 20 dialog peserta + perawat."""
    naskah = json.loads((DATA / "naskah.json").read_text(encoding="utf-8"))
    by = {n["no"]: n for n in naskah}
    adj = json.loads((DATA / "waktu_adj.json").read_text(encoding="utf-8")) if (DATA / "waktu_adj.json").exists() else {}
    dialogs = []
    for p in P.peserta(naskah):
        da = adj.get(p["id"], {}).get("rate", 0)
        dlg = P.sesuaikan([tuple(x) for x in by[p["no"]]["dlg"]], p["jk"])
        nur = dict(P.PERAWAT["F" if p["jk"] == "M" else "M"]); nur["rate"] += da
        turns = []
        for r, t in dlg:
            if r == "Perawat":
                turns.append(dict(peran=r, teks=t, **nur))
            else:
                turns.append(dict(peran=r, teks=t, voice=p["voice"], pitch=p["pitch"], rate=p["rate"] + da))
        dialogs.append(dict(peserta=p, topik=by[p["no"]]["topik"], sdki=by[p["no"]]["sdki"], turns=turns))
    return dialogs


async def main():
    dialogs = jadwal()
    sem = asyncio.Semaphore(4)
    tugas = []
    for d in dialogs:
        for t in d["turns"]:
            tugas.append(satu(sem, t["teks"], t["voice"], t["pitch"], t["rate"]))
    hasil = await asyncio.gather(*tugas)
    i = 0
    for d in dialogs:
        for t in d["turns"]:
            t["wav"] = str(hasil[i].relative_to(DATA)).replace("\\", "/")
            i += 1
    (DATA / "dialog.json").write_text(json.dumps(dialogs, ensure_ascii=False, indent=1), encoding="utf-8")
    print("giliran:", len(tugas))

if __name__ == "__main__":
    asyncio.run(main())
