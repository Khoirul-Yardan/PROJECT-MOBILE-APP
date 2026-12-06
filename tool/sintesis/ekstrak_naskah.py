"""Ekstrak 10 naskah dari buat_naskah.py ke JSON (tanpa membuat PDF)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
src = (ROOT / "docs/PAKET-UJI-PA/naskah-v5/buat_naskah.py").read_text(encoding="utf-8").split("\nKOND = ")[0]
g = {"__file__": str(ROOT / "docs/PAKET-UJI-PA/naskah-v5/buat_naskah.py")}
src = src.replace("HERE = pathlib.Path(__file__).parent", f"HERE = pathlib.Path(r'{ROOT}/docs/PAKET-UJI-PA/naskah-v5')")
exec(src, g)
out = [{k: n[k] for k in ("no", "topik", "kel", "sdki", "dlg")} for n in g["N"]]
(ROOT / "data-penelitian/suara-sintetis/naskah.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
for n in out:
    w = sum(len(t.split()) for _, t in n["dlg"]); print(n["no"], n["topik"], n["kel"], len(n["dlg"]), "giliran", w, "kata")
