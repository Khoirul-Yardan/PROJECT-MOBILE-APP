"""Koreksi LLM (prompt koreksi_llm_v1 dari app/lib/services/bpjs_service.dart) lewat Gemini generateContent. Kunci tidak dicetak."""
import hashlib, pathlib, re, sys, time
import requests

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v3_gemini as G  # noqa: E402

ROOT = HERE.parents[1]
MODEL = "gemini-3.1-flash-lite"  # model yang sama dengan uji 10 November, agar sebanding


def prompt():
    dart = (ROOT / "app/lib/services/bpjs_service.dart").read_text(encoding="utf-8")
    blk = dart[dart.index("static const correctionPrompt ="):dart.index("static const correctionPromptVersion")]
    return "".join(re.findall(r"'((?:[^'\\]|\\.)*)'", blk)).replace("\\'", "'")


PROMPT = prompt()
PROMPT_SHA = hashlib.sha256(PROMPT.encode("utf-8")).hexdigest()
_IDX = [0]


def sane(src, out):
    """Pagar kewarasan sama dengan BpjsAiService.correctTranscript (0,7 s.d. 1,3 kali jumlah kata)."""
    out = re.sub(r"^```[a-zA-Z]*\n([\s\S]*?)\n?```$", r"\1", out.strip()).strip()
    b, a = len(src.split()), len(out.split())
    return out if out and 0.7 * b <= a <= 1.3 * b else None


def koreksi(teks, model=MODEL, coba=5, prompt_sistem=None):
    """-> (teks_terkoreksi | None, status, ms). Berpindah ke kunci berikutnya bila kuota harian habis."""
    ks = G.daftar_kunci()
    body = {"systemInstruction": {"parts": [{"text": prompt_sistem or PROMPT}]}, "contents": [{"role": "user", "parts": [{"text": teks}]}],
            "generationConfig": {"temperature": 0.2}}
    err = ""
    for i in range(coba):
        t = time.perf_counter()
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                              headers={"x-goog-api-key": ks[_IDX[0] % len(ks)]}, json=body, timeout=180)
        except requests.RequestException as ex:  # timeout/koneksi: coba lagi, jangan matikan seluruh uji
            err = type(ex).__name__
            time.sleep(6 * (i + 1)); continue
        ms = round((time.perf_counter() - t) * 1000)
        if r.status_code == 200:
            try:
                parts = r.json()["candidates"][0]["content"]["parts"]
            except Exception:
                return None, "respons_kosong", ms
            raw = "".join(p.get("text", "") for p in parts if not p.get("thought"))
            out = sane(teks, raw)
            return (out, "success", ms) if out else (None, "ditolak_pagar_kewarasan", ms)
        err = f"HTTP {r.status_code}"
        if r.status_code == 429:
            if "per day" in r.text.lower() or "daily" in r.text.lower():
                _IDX[0] += 1
                if _IDX[0] >= len(ks) * 1:
                    return None, "kuota_harian_habis", ms
                continue
            time.sleep(15 * (i + 1)); continue
        if r.status_code in (500, 503):
            time.sleep(6 * (i + 1)); continue
        break
    return None, "gagal_" + err, 0


if __name__ == "__main__":
    import json
    H = json.loads((ROOT / "data-penelitian/suara-sintetis-v3/hasil_stt.json").read_text(encoding="utf-8"))
    t0 = H["utama/P01_D50.wav|N0"]["hyp"]
    out, st, ms = koreksi(t0)
    print(st, ms, "ms", len(t0.split()), "->", len((out or "").split()), "kata")
    print((out or "")[:200])
