"""Latih kelima metode koreksi dengan validasi silang per skenario, lalu uji pada skenario yang tidak pernah dilihat.

    python -I tool/sintesis/latih_metode.py              # semua (LLM butuh kunci Gemini; aman diulang)
    python -I tool/sintesis/latih_metode.py --tanpa-llm  # hanya metode offline

Rancangan (adil, tanpa kebocoran):
  * 10 skenario dibagi 5 lipatan (2 skenario uji per lipatan). Tiap lipatan: latih dari 8 skenario lain, uji pada 2 skenario sisanya.
  * Data latih = pasangan (transkrip STT, naskah acuan) dari skenario latih saja (audio asli dan berpraproses).
  * Regex terlatih : aturan penggantian potongan kata dipelajari (gaya Brill); aturan dipakai bila memperbaiki >= 2 kata latih dan merusak 0.
  * Exact terlatih : kamus salah->benar dipelajari; dipakai bila muncul >= 2 kali dan >= 80% kemunculan kata itu memang salah.
  * CSC terlatih   : model kata (n-gram) dilatih dari kalimat skenario latih + bank kalimat; lam dan panjang minimal kata dipilih pada
                     dua skenario latih yang disisihkan (validasi dalam).
  * Fuzzy terlatih : daftar istilah diperluas dengan kosakata acuan skenario latih; ambang kemiripan dipilih pada data latih.
  * LLM terlatih   : pembelajaran dalam-konteks (few-shot): contoh pasangan salah->benar dari data latih ditambahkan ke instruksi.
                     Bobot model TIDAK diubah.
LLM diuji pada audio asli (N0) dan berpraproses (N2).
Keluaran: data-penelitian/suara-sintetis-v3/latih.json
"""
import collections, difflib, json, pathlib, re, statistics as st, subprocess, sys, time
import jiwer

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "tool"))
import metode_koreksi as M  # noqa: E402
import llm_koreksi as LK  # noqa: E402
from skor import norm, KRITIS  # noqa: E402

DATA = ROOT / "data-penelitian/suara-sintetis-v3"
OUT = DATA / "latih.json"
EXE = ROOT / "data-penelitian/bin-koreksi-fuzzy-latih.exe"
FOLDS = [(1, 2), (3, 4), (5, 6), (7, 8), (9, 10)]
TANPA_LLM = "--tanpa-llm" in sys.argv

RAW = json.loads((DATA / "metode.json").read_text(encoding="utf-8"))
DLG = {d["peserta"]["id"]: d for d in json.loads((DATA / "dialog.json").read_text(encoding="utf-8"))}
NASKAH = json.loads((ROOT / "data-penelitian/suara-sintetis/naskah.json").read_text(encoding="utf-8"))
ENT = {k: e for k, e in RAW.items() if k != "_meta" and k.startswith("utama/")}
REF = {p: norm(d["referensi"]) for p, d in DLG.items()}


def wer(ref, hyp):
    return jiwer.process_words(" ".join(ref), " ".join(hyp) if hyp else "x").wer * 100


def selaras(ref, hyp):
    """Daftar (kata_hipotesis, kata_acuan, indeks_acuan) untuk posisi 1:1 (sama atau tukar)."""
    o = jiwer.process_words(" ".join(ref), " ".join(hyp) if hyp else "x")
    out = []
    for c in o.alignments[0]:
        if c.type in ("equal", "substitute") and c.ref_end_idx - c.ref_start_idx == c.hyp_end_idx - c.hyp_start_idx:
            for k in range(c.ref_end_idx - c.ref_start_idx):
                out.append((hyp[c.hyp_start_idx + k], ref[c.ref_start_idx + k], c.ref_start_idx + k, c.hyp_start_idx + k))
    return out


def pasangan_latih(skenario_latih):
    """Semua pasangan (transkrip STT asli dan berpraproses) pada skenario latih."""
    P = []
    for k, e in ENT.items():
        if e["naskah"] in skenario_latih:
            P.append((REF[e["peserta"]], norm(e["t0"]), e["naskah"]))
    return P


def kosakata(skenario):
    """Kata benar yang dikenal: acuan skenario latih + bank kalimat (tanpa skenario uji)."""
    return {w for t in korpus(set(skenario)) for w in M.norm_words(t)}


# ---------------------------------------------------------------- Exact terlatih
def latih_exact(P, vocab):
    """Pagar generalisasi: pasangan harus muncul di >= 2 skenario berbeda dan kata salahnya bukan kosakata benar."""
    sub, occ, sken = collections.Counter(), collections.Counter(), collections.defaultdict(set)
    for ref, hyp, nk in P:
        occ.update(hyp)
        for w, r, _, _ in selaras(ref, hyp):
            if w != r: sub[(w, r)] += 1; sken[(w, r)].add(nk)
    kamus, by = {}, collections.defaultdict(list)
    for (w, r), n in sub.items(): by[w].append((n, r))
    for w, lst in by.items():
        n, r = max(lst)
        if n >= 2 and n / occ[w] >= 0.8 and len(sken[(w, r)]) >= 2 and w not in vocab: kamus[w] = r
    return kamus


def pakai_exact(kamus, teks):
    return " ".join(kamus.get(w, w) for w in norm(teks))


# ---------------------------------------------------------------- Regex terlatih (aturan potongan kata)
def calon_aturan(w, r):
    ops = [o for o in difflib.SequenceMatcher(None, w, r, autojunk=False).get_opcodes() if o[0] != "equal"]
    if len(ops) != 1: return None
    _, i1, i2, j1, j2 = ops[0]
    a, b = "<" + w + ">", "<" + r + ">"
    i1, i2, j1, j2 = i1 + 1, i2 + 1, j1 + 1, j2 + 1  # geser karena penanda "<"
    return a[i1 - 1:i2 + 1], b[j1 - 1:j2 + 1]


def latih_regex(P, vocab):
    """Pagar generalisasi: aturan didukung >= 2 skenario, memperbaiki >= 2 kata, dan tidak mengubah SATU PUN kata kosakata benar."""
    aligned, cands, sken = [], collections.Counter(), collections.defaultdict(set)
    for ref, hyp, nk in P:
        for w, r, _, _ in selaras(ref, hyp):
            aligned.append((w, r))
            if w != r:
                c = calon_aturan(w, r)
                if c: cands[c] += 1; sken[c].add(nk)
    tokens = collections.Counter(aligned)
    terpilih = []
    for (pat, rep), n in cands.most_common():
        if n < 2 or len(sken[(pat, rep)]) < 2: continue
        if any(pat in "<" + v + ">" for v in vocab): continue
        fix = brk = 0
        for (w, r), c in tokens.items():
            s = "<" + w + ">"
            if pat in s:
                t = s.replace(pat, rep).strip("<>")
                if t == r and w != r: fix += c
                elif w == r and t != w: brk += c
        if fix >= 2 and brk == 0: terpilih.append((pat, rep, fix))
    return sorted(terpilih, key=lambda x: -x[2])


def pakai_regex(rules, teks):
    out = []
    for w in norm(teks):
        s = "<" + w + ">"
        for pat, rep, _ in rules:
            if pat in s: s = s.replace(pat, rep)
        out.append(s.strip("<>"))
    return " ".join(out)


# ---------------------------------------------------------------- CSC terlatih
def korpus(skenario):
    sents = []
    for n in NASKAH:
        if n["no"] in skenario:
            for _, t in n["dlg"]: sents += [s for s in re.split(r"(?<=[.?!])\s+", t) if s.strip()]
    bank = ROOT / "docs/PAKET-UJI-PA/UJI-PER-KALIMAT/bank-kalimat.csv"
    if bank.exists():
        import csv
        for row in csv.DictReader(bank.open(encoding="utf-8")):
            if row.get("naskah_id_baku"): sents.append(row["naskah_id_baku"])
    return sents


def latih_csc(latih_sk):
    sk = sorted(latih_sk); dalam = set(sk[-2:]); sisa = set(sk[:-2])
    uji = [e for e in ENT.values() if e["naskah"] in dalam and e["n"] == "N0"]
    best = None
    for lam in (1.0, 2.0, 4.0, 8.0, 16.0):
        for ml in (6, 8, 10, 12):
            m = M.CscProxy(korpus(sisa), lam=lam, min_len=ml)
            w = st.mean(wer(REF[e["peserta"]], norm(m.correct(e["t0"]))) for e in uji)
            if best is None or w < best[0] - 1e-9: best = (w, lam, ml)
    w, lam, ml = best
    return M.CscProxy(korpus(set(latih_sk)), lam=lam, min_len=ml), {"lam": lam, "min_len": ml, "wer_validasi_dalam": round(w, 2)}


# ---------------------------------------------------------------- Fuzzy terlatih
def jalankan_fuzzy(inp, cfg, tag):
    fin, fout, fc = DATA / f"_fz_in_{tag}.json", DATA / f"_fz_out_{tag}.json", DATA / f"_fz_cfg_{tag}.json"
    fin.write_text(json.dumps(inp, ensure_ascii=False), encoding="utf-8")
    fc.write_text(json.dumps(cfg), encoding="utf-8")
    subprocess.run([str(EXE), str(fin), str(fout), str(fc)], check=True, capture_output=True)
    o = json.loads(fout.read_text(encoding="utf-8"))
    for f in (fin, fout, fc): f.unlink()
    return o


def latih_fuzzy(latih_sk, tag):
    sken = collections.defaultdict(set)  # kata benar yang terbukti salah dengar, didukung >= 2 skenario
    for ref, hyp, nk in pasangan_latih(latih_sk):
        for w, r, _, _ in selaras(ref, hyp):
            if w != r and len(r) >= 5: sken[r].add(nk)
    kata = sorted(r for r, v in sken.items() if len(v) >= 2)
    uji = {k: e["t0"] for k, e in ENT.items() if e["naskah"] in latih_sk and e["n"] == "N0"}
    best = None
    for th in (0.74, 0.78, 0.82, 0.86, 0.90):
        o = jalankan_fuzzy(uji, {"threshold": th, "lexicon_tambahan": kata}, tag)
        w = st.mean(wer(REF[ENT[k]["peserta"]], norm(v["teks"])) for k, v in o.items())
        if best is None or w < best[0] - 1e-9 or (abs(w - best[0]) < 1e-9 and th > best[1]): best = (w, th)
    return {"threshold": best[1], "lexicon_tambahan": kata}, {"threshold": best[1], "kata_tambahan": len(kata), "wer_latih": round(best[0], 2)}


# ---------------------------------------------------------------- LLM terlatih (few-shot)
def contoh_llm(P, maks=20):
    ev, sken = collections.defaultdict(list), collections.defaultdict(set)
    for ref, hyp, nk in P:
        for w, r, ri, hi in selaras(ref, hyp):
            if w != r:
                sken[(w, r)].add(nk)
                kiri, kanan = hyp[max(0, hi - 3):hi], hyp[hi + 1:hi + 4]
                ev[(w, r)].append((" ".join(kiri + [w] + kanan), " ".join(ref[max(0, ri - 3):ri] + [r] + ref[ri + 1:ri + 4])))
    pilih = sorted(((len(v), k, v[0]) for k, v in ev.items() if len(v) >= 2 and len(sken[k]) >= 2), reverse=True)[:maks]
    return [(a, b) for _, _, (a, b) in pilih]


def prompt_terlatih(P):
    ex = contoh_llm(P)
    baris = "\n".join(f'- "{a}" -> "{b}"' for a, b in ex)
    return LK.PROMPT + "\n\nContoh pola salah dengar dari data latih (hanya sebagai petunjuk pola, bukan daftar wajib; tetap patuhi aturan di atas):\n" + baris, len(ex)


# ---------------------------------------------------------------- utama
def main():
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"entri": {}, "model": {}}
    for fi, uji_sk in enumerate(FOLDS):
        latih_sk = set(range(1, 11)) - set(uji_sk)
        tag = f"f{fi}"
        keys = [k for k, e in ENT.items() if e["naskah"] in uji_sk]
        if tag not in res["model"]:
            P = pasangan_latih(latih_sk)
            vocab = kosakata(latih_sk); kamus = latih_exact(P, vocab); rules = latih_regex(P, vocab)
            csc, info_csc = latih_csc(latih_sk)
            fz_cfg, info_fz = latih_fuzzy(latih_sk, tag)
            res["model"][tag] = {"uji": list(uji_sk), "pasangan_latih": len(P), "exact_kamus": len(kamus), "exact_contoh": list(kamus.items())[:8],
                                 "regex_aturan": len(rules), "regex_contoh": [(a, b, n) for a, b, n in rules[:8]], "csc": info_csc, "fuzzy": info_fz}
            for k in keys:
                e = ENT[k]; t0 = e["t0"]; r = res["entri"].setdefault(k, {"file": e["file"], "n": e["n"], "peserta": e["peserta"], "naskah": e["naskah"], "kondisi": e["kondisi"], "t0": t0, "metode": {}})
                for nama, fn in (("exact_l", lambda t: pakai_exact(kamus, t)), ("regex_l", lambda t: pakai_regex(rules, t)), ("csc_l", csc.correct)):
                    a = time.perf_counter(); txt = fn(t0); r["metode"][nama] = {"teks": txt, "ms": round((time.perf_counter() - a) * 1000, 3)}
            o = jalankan_fuzzy({k: ENT[k]["t0"] for k in keys}, fz_cfg, tag)
            for k, v in o.items(): res["entri"][k]["metode"]["fuzzy_l"] = {"teks": v["teks"], "ms": round(v["ms"], 3)}
            OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
            print(tag, "offline selesai:", res["model"][tag]["exact_kamus"], "kamus,", res["model"][tag]["regex_aturan"], "aturan,", info_csc, info_fz, flush=True)
        if TANPA_LLM: continue
        pr, nex = prompt_terlatih(pasangan_latih(latih_sk))
        res["model"][tag]["llm_contoh"] = nex
        n = 0
        for k in keys:
            e = ENT[k]
            r = res["entri"][k]
            if "llm_l" in r and r["llm_l"]["status"] == "success": continue
            txt, stt, ms = LK.koreksi(e["t0"], prompt_sistem=pr)
            r["llm_l"] = {"status": stt, "ms": ms, **({"teks": txt} if txt else {})}
            n += 1
            if n % 10 == 0:
                OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8"); print(tag, "LLM", n, flush=True)
            if stt == "kuota_harian_habis":
                OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8"); print("berhenti: kuota habis"); return
            time.sleep(0.5)
        OUT.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    print("selesai")


if __name__ == "__main__":
    main()
