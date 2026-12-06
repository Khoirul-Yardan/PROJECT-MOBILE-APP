"""Penilaian WER leksikal + recall kata kritis; angka dinormalkan ke kata (Whisper menulis '12', naskah 'dua belas')."""
import re
from collections import Counter
import jiwer

SATUAN = "nol satu dua tiga empat lima enam tujuh delapan sembilan".split()
KRITIS = set("nol satu dua tiga empat lima enam tujuh delapan sembilan sepuluh sebelas belas puluh tidak belum bukan tanpa kurang".split())


def angka_kata(n):
    if n < 10: return SATUAN[n]
    if n == 10: return "sepuluh"
    if n == 11: return "sebelas"
    if n < 20: return SATUAN[n - 10] + " belas"
    if n < 100:
        s = SATUAN[n // 10] + " puluh"
        return s + (" " + SATUAN[n % 10] if n % 10 else "")
    if n < 1000:
        s = "seratus" if n // 100 == 1 else SATUAN[n // 100] + " ratus"
        return s + (" " + angka_kata(n % 100) if n % 100 else "")
    return " ".join(SATUAN[int(c)] for c in str(n))


ISIAN = {"eee", "ee", "eeee", "emm", "em", "hmm", "hm", "mm", "mmm", "eh", "uh", "um"}  # disfluensi tanpa isi leksikal: dibuang di acuan dan hipotesis


def norm(t):
    t = re.sub(r"\d+", lambda m: " " + angka_kata(int(m.group())) + " ", t.lower())
    return [w for w in re.findall(r"[^\W_]+", t) if w not in ISIAN]


def metrik(ref, hyp):
    r, h = norm(ref), norm(hyp)
    o = jiwer.process_words(" ".join(r), " ".join(h) if h else "x")
    kr = [w for w in r if w in KRITIS]
    ch, cr = Counter(h), Counter(kr)
    rec = sum(min(c, ch[w]) for w, c in cr.items()) / max(1, len(kr))
    return dict(wer=o.wer, sub=o.substitutions, hapus=o.deletions, sisip=o.insertions, n_ref=len(r), recall_kritis=rec)
