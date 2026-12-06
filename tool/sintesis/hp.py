"""Kontrol HP lewat adb untuk uji rekam (tanpa membaca isi transkrip). Pemakaian: python -I hp.py lihat|ketuk <teks>|gulir|foto <nama>"""
import re, subprocess, sys, time, pathlib
from xml.etree import ElementTree as ET
ADB = r"C:/Users/ACER NITRO/AppData/Local/Android/sdk/platform-tools/adb.exe"
DEV = "121512545R002640"
SCRATCH = pathlib.Path(r"C:/Users/ACERNI~1/AppData/Local/Temp/claude/66936a969618c8ab/ec973c02-617d-409d-9894-0c363d8fff21/scratchpad")


def adb(*a, out=False):
    r = subprocess.run([ADB, "-s", DEV, *a], capture_output=True, timeout=60)
    return r.stdout if out else r.returncode


def dump():
    adb("shell", "uiautomator", "dump", "/sdcard/u.xml")
    return ET.fromstring(adb("exec-out", "cat", "/sdcard/u.xml", out=True))


def nodes():
    res = []
    for n in dump().iter("node"):
        t = " ".join(x for x in (n.get("text", ""), n.get("content-desc", ""), n.get("hint", "")) if x).strip()
        b = list(map(int, re.findall(r"\d+", n.get("bounds", "0 0 0 0"))))
        if len(b) == 4:
            res.append((t, b, n.get("class", ""), n.get("clickable") == "true"))
    return res


def semua():
    """Semua node berguna: (kelas, bounds, teks, checked)."""
    out = []
    for n in dump().iter("node"):
        b = list(map(int, re.findall(r"\d+", n.get("bounds", "0 0 0 0"))))
        t = " ".join(x for x in (n.get("text", ""), n.get("content-desc", "")) if x).strip()
        out.append((n.get("class", "").split(".")[-1], b, t, n.get("checked") == "true", n.get("focused") == "true"))
    return out


def tap_xy(x, y): adb("shell", "input", "tap", str(x), str(y))


def tap_text(sub, idx=-1):
    m = [(t, b) for t, b, c, k in nodes() if sub.lower() in t.lower()]
    if not m:
        raise RuntimeError("tidak ada: " + sub)
    t, b = m[idx]; tap_xy((b[0] + b[2]) // 2, (b[1] + b[3]) // 2); return t


def foto(nama):
    p = SCRATCH / (nama + ".png"); p.write_bytes(adb("exec-out", "screencap", "-p", out=True)); return p


def swipe_up(): adb("shell", "input", "swipe", "540", "1800", "540", "700", "350")


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "lihat":
        for t, b, c, k in nodes():
            if t: print(b, c.split(".")[-1], "K" if k else " ", t[:70])
    elif a == "semua":
        for c, b, t, k, f in semua():
            if c in ("EditText", "Switch", "CheckBox", "Button") or t:
                print(b, c, "ON" if k else "  ", "FOKUS" if f else "", t[:60])
    elif a == "ketuk": print(tap_text(sys.argv[2]))
    elif a == "gulir": swipe_up()
    elif a == "foto": print(foto(sys.argv[2]))


def edits():
    return sorted([(b, t) for c, b, t, k, f in semua() if c == "EditText"], key=lambda e: e[0][1])


def isi_relatif(jangkar, geser, teks):
    """Isi EditText yang berjarak `geser` dari EditText berteks `jangkar` (urutan di layar)."""
    e = edits()
    i = next(i for i, (b, t) in enumerate(e) if t == jangkar)
    b, _ = e[i + geser]
    tap_xy((b[0] + b[2]) // 2, (b[1] + b[3]) // 2); time.sleep(0.6)
    adb("shell", "input", "keycombination", "113", "29"); adb("shell", "input", "keyevent", "67")
    adb("shell", "input", "text", teks.replace(" ", "%s")); time.sleep(0.4)
    adb("shell", "input", "keyevent", "66"); time.sleep(0.6)
