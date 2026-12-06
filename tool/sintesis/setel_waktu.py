"""Setel tempo tutur (rate TTS) dan skala jeda tiap dialog agar durasi total mendekati TARGET detik.
    python -I tool/sintesis/setel_waktu.py
"""
import asyncio, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import buat_suara as B, rakit as R

TARGET, TOL = 118.0, 6.0
DATA = B.DATA
ADJ = DATA / "waktu_adj.json"


def ukur(d, k):
    S = sum(len(R.giliran(t["wav"])) / R.SR for t in d["turns"])
    n2p = sum(1 for a, b in zip(d["turns"], d["turns"][1:]) if a["peran"] == "Perawat")
    p2n = len(d["turns"]) - 1 - n2p
    return S, n2p * R.GAP_N2P + p2n * R.GAP_P2N, R.LEAD + R.TAIL


def main():
    adj = json.loads(ADJ.read_text(encoding="utf-8")) if ADJ.exists() else {}
    for it in range(4):
        asyncio.run(B.main())
        D = json.loads((DATA / "dialog.json").read_text(encoding="utf-8"))
        galat = []
        for d in D:
            pid = d["peserta"]["id"]
            a = adj.setdefault(pid, {"rate": 0, "gap": 1.0})
            S, G, fixed = ukur(d, a["gap"])
            tot = fixed + S + G * a["gap"]
            galat.append(abs(tot - TARGET))
            # 1) utamakan jeda wajar (0,8-1,6x): jeda yang dibutuhkan bila tempo tidak diubah
            k = (TARGET - fixed - S) / G
            if 0.8 <= k <= 1.8:
                a["gap"] = round(k, 2)
                continue
            k = min(1.8, max(0.8, k))
            butuh = TARGET - fixed - G * k          # detik tutur yang diinginkan
            f = S / butuh                           # >1 = harus lebih cepat
            a["rate"] = int(round(a["rate"] + (f - 1) * 100 * (0.9 if f > 1 else 1.0)))
            a["rate"] = max(-10, min(8, a["rate"]))
            a["gap"] = round(k, 2)
        ADJ.write_text(json.dumps(adj, indent=1), encoding="utf-8")
        print("iterasi", it, "galat maks %.1f s" % max(galat), flush=True)
        if sorted(galat)[-3] <= TOL and it > 0:  # dua dialog terpendek (naskah 2) boleh menyimpang
            break
    asyncio.run(B.main())

if __name__ == "__main__":
    main()
