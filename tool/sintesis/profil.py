"""Profil 20 peserta sintetis (usia x jenis kelamin, 5 per sel) dan aturan sapaan.
Usia hanya dimodelkan lewat prosodi (pitch/tempo) pada 2 suara neural Indonesia; BUKAN model usia sungguhan."""
import re

PERAWAT = {  # perawat selalu lawan jenis pasien agar dua suara berbeda terdengar jelas
    "M": dict(voice="id-ID-ArdiNeural", pitch=0, rate=-5),
    "F": dict(voice="id-ID-GadisNeural", pitch=0, rate=-5),
}
# (kelompok, jenis kelamin pasien) -> 5 varian (pitch Hz, tempo %)
VARIAN = {
    ("Dewasa", "F"): [(-8, -12), (-4, -10), (0, -8), (3, -14), (-6, -6)],
    ("Dewasa", "M"): [(-10, -12), (-5, -10), (0, -8), (4, -14), (-7, -6)],
    ("Remaja", "F"): [(14, -2), (18, 2), (22, 0), (12, 4), (16, -4)],
    ("Remaja", "M"): [(22, -2), (28, 2), (18, 0), (32, 4), (25, -4)],
}
SUARA = {"M": "id-ID-ArdiNeural", "F": "id-ID-GadisNeural"}
URUT = [("Dewasa", "F"), ("Dewasa", "M"), ("Remaja", "F"), ("Remaja", "M")]


def peserta(naskah):
    """-> list 20 dict: id, naskah_no, kelompok, jk, voice, pitch, rate (urut P01..P20)."""
    out = []
    for (kel, jk) in URUT:
        topik = sorted(n["no"] for n in naskah if n["kel"] == kel)
        for i, no in enumerate(topik):
            p, r = VARIAN[(kel, jk)][i]
            out.append(dict(id=f"P{len(out)+1:02d}", no=no, kel=kel, jk=jk, voice=SUARA[jk], pitch=p, rate=r))
    return out


def jk_asli(dlg):
    t = " ".join(x for r, x in dlg if r == "Perawat")
    if re.search(r"\b(Ibu|Bu)\b", t):
        return "F"
    if re.search(r"\b(Bapak|Pak)\b", t):
        return "M"
    return "F" if re.search(r"\bMbak\b", t) else "M"


SW = {"Pak": "Bu", "Bapak": "Ibu", "Bu": "Pak", "Ibu": "Bapak", "Mas": "Mbak", "Mbak": "Mas"}


def _swap(t):
    return re.sub(r"\b(Pak|Bapak|Bu|Ibu|Mas|Mbak)\b", lambda m: SW[m.group(1)], t)


def sesuaikan(dlg, jk_pasien):
    """Sesuaikan sapaan: perawat lawan jenis pasien. Naskah asli: perawat laki-laki (pasien memanggil 'Mas')."""
    asli = jk_asli(dlg)
    out = []
    for r, t in dlg:
        if jk_pasien == asli:
            if jk_pasien == "M":  # perawat jadi perempuan: pasien memanggil 'Mbak'
                if r == "Pasien":
                    t = re.sub(r"\bMas\b", "Mbak", t)
        else:
            if r == "Perawat":
                t = _swap(t)
            else:
                if jk_pasien == "M":
                    t = re.sub(r"\bMas\b", "Mbak", t)
                t = t.replace("suami", "istri") if jk_pasien == "M" else t.replace("istri", "suami")
        out.append((r, t))
    return out
