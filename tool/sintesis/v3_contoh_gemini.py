"""Contoh 2 penutur (perawat + pasien) dengan Gemini TTS untuk didengar dan dibandingkan dengan suara v2. SINTETIS, teks fiktif.

Kunci API: dibaca dari variabel lingkungan GEMINI_API_KEY atau berkas data-penelitian/gemini-key.txt (tidak di-commit,
tidak pernah dicetak). Bentuk request mengikuti dokumentasi Interactions API (v1beta); bila galat, pesan galat dicetak
tanpa kunci.

    python -I tool/sintesis/v3_contoh_gemini.py
"""
import base64, json, os, pathlib, sys
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "data-penelitian/suara-sintetis-v3-uji"
OUT.mkdir(parents=True, exist_ok=True)
MODEL = os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")


def kunci():
    k = os.environ.get("GEMINI_API_KEY", "").strip()
    if not k:
        f = ROOT / "data-penelitian/gemini-key.txt"
        if f.exists():
            k = f.read_text(encoding="utf-8").strip()
    if not k:
        sys.exit("Kunci API tidak ditemukan (GEMINI_API_KEY atau data-penelitian/gemini-key.txt).")
    return k


# Cuplikan dialog (fiktif). Disfluensi ditulis langsung di teks, jeda lewat tag <short pause>.
GILIRAN = [
    ("Perawat", "Selamat siang, Bu. Ada keluhan apa hari ini?", "ramah, tenang, tempo wajar seperti perawat di poli"),
    ("Pasien", "Siang, Sus. Eee... perut saya sakit sekali <short pause> sejak kemarin siang, eh, kemarin sore.",
     "perempuan dewasa, lemas, agak ragu, bicara pelan, kadang berhenti sejenak karena menahan nyeri"),
    ("Perawat", "Nyerinya di bagian mana, Bu?", "ramah, pelan, penuh perhatian"),
    ("Pasien", "Di sini, Sus, ulu hati. <short pause> Kadang pindah ke kanan bawah. Rasanya kayak ditusuk-tusuk.",
     "perempuan dewasa, lemas, menunjuk sambil bicara, napas agak pendek"),
    ("Perawat", "Kalau diberi angka nol sampai sepuluh, nyerinya di angka berapa?", "tenang, jelas"),
    ("Pasien", "Hmm... <short pause> kira-kira delapan, Sus. Tapi kalau habis makan, ya, mungkin sembilan.",
     "perempuan dewasa, berpikir sebentar, lemas"),
]
SUARA = {"Perawat": "Sulafat", "Pasien": "Gacrux"}


def sintesa(giliran, suara, nama):
    body = {
        "model": MODEL,
        "input": [{"type": "user_input", "content": [
            {"type": "text", "text": t, "annotations": [{"type": "speech_metadata", "speaker": p, "style": s}]} for p, t, s in giliran]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": {"speakers": [{"speaker": p, "voice": v} for p, v in suara.items()]}},
    }
    r = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions", json=body,
                      headers={"x-goog-api-key": kunci(), "Content-Type": "application/json"}, timeout=300)
    if r.status_code != 200:
        sys.exit(f"HTTP {r.status_code}: {r.text[:600]}")
    j = r.json()
    data = None
    for st in j.get("steps", []):
        for c in st.get("content", []):
            if isinstance(c, dict) and c.get("data"):
                data = c["data"]; break
    if data is None:
        sys.exit("Respons tanpa audio; bentuk respons: " + json.dumps(j)[:600])
    (OUT / nama).write_bytes(base64.b64decode(data))
    print("tersimpan:", OUT / nama)


if __name__ == "__main__":
    sintesa(GILIRAN, SUARA, "contoh_gemini_dialog.wav")
