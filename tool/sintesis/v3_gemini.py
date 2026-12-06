"""Klien Gemini TTS (dialog 2 penutur) untuk dataset v3. Kunci: GEMINI_API_KEY atau data-penelitian/gemini-key.txt (tidak dicetak)."""
import base64, io, json, os, pathlib, sys, time
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
MODEL = os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
VOICES = ("Zephyr Puck Charon Kore Fenrir Leda Orus Aoede Callirrhoe Autonoe Enceladus Iapetus Umbriel Algieba Despina Erinome Algenib "
          "Rasalgethi Laomedeia Achernar Alnilam Schedar Gacrux Pulcherrima Achird Zubenelgenubi Vindemiatrix Sadachbia Sadaltager Sulafat").split()


_IDX = 0


def daftar_kunci():
    ks = []
    e = os.environ.get("GEMINI_API_KEY", "").strip()
    if e:
        ks.append(e)
    for nm in ("gemini-key.txt", "gemini-key-2.txt", "gemini-key-3.txt", "gemini-key-4.txt"):  # hanya kunci yang diberikan pengguna
        f = ROOT / "data-penelitian" / nm
        if f.exists() and f.read_text(encoding="utf-8").strip():
            ks.append(f.read_text(encoding="utf-8").strip())
    if not ks:
        sys.exit("Kunci API tidak ditemukan.")
    return ks


def kunci():
    return daftar_kunci()[_IDX]


def dialog(giliran, suara, coba=6):
    """giliran: [(penutur, teks, gaya)]; suara: {penutur: nama_voice} (maks 2). Mengembalikan bytes WAV 24 kHz."""
    body = {"model": MODEL,
            "input": [{"type": "user_input", "content": [
                {"type": "text", "text": t, "annotations": [{"type": "speech_metadata", "speaker": p, "style": s}]} for p, t, s in giliran]}],
            "response_format": {"type": "audio"},
            "generation_config": {"speech_config": {"speakers": [{"speaker": p, "voice": v} for p, v in suara.items()]}}}
    for i in range(coba):
        r = requests.post(URL, json=body, headers={"x-goog-api-key": kunci(), "Content-Type": "application/json"}, timeout=400)
        if r.status_code == 200:
            for st in r.json().get("steps", []):
                for c in st.get("content", []):
                    if isinstance(c, dict) and c.get("data"):
                        return base64.b64decode(c["data"])
            err = "tanpa audio"
        else:
            err = f"HTTP {r.status_code}: {r.text[:200]}"
        print("  coba", i + 1, err[:80], flush=True)
        global _IDX
        if "per day" in err:  # kuota harian kunci ini habis: pindah ke kunci lain yang diberikan pengguna, bila ada
            if _IDX + 1 < len(daftar_kunci()):
                _IDX += 1
                continue
            raise RuntimeError("Kuota harian semua kunci habis: " + err)
        time.sleep(min(60, 8 * (i + 1)))
    raise RuntimeError("Gemini TTS gagal: " + err)
