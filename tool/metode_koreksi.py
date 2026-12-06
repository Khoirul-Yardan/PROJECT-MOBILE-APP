"""Tiga metode koreksi pembanding untuk eksperimen PA (pembanding Fuzzy dan LLM).

    1. regex         aturan pola tulisan tangan                      [Python Software Foundation, Regex HOWTO]
    2. exact         daftar pasangan salah -> benar, cocok persis     [Navarro 2001: pencocokan persis]
    3. csc_proxy     PENGGANTI sederhana untuk neural CSC [Wang dkk. 2021]: noisy-channel,
                     model bahasa n-gram dari naskah LAIN + jarak edit. BUKAN neural CSC.

ATURAN DITULIS SEBELUM MELIHAT HASIL STT REKAMAN 16, 17, 18 lalu dibekukan; hash-nya dicatat di laporan
(RULES_SHA256). Daftar ini contoh yang masuk akal dari kesalahan eja/dengar umum, bukan hasil penyetelan
pada rekaman uji. Kualitas regex/exact bergantung pada penulis aturannya; itu bagian dari hasil.

Semua fungsi murni (tanpa jaringan). Uji: python tool/metode_koreksi_test.py
"""
import hashlib
import html
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORD = re.compile(r"[^\W_]+", re.UNICODE)

# ---------------------------------------------------------------- 2. exact
# Pasangan salah -> benar. Hanya kata yang BUKAN kata sah bahasa Indonesia, agar tidak merusak kata benar.
EXACT_PAIRS = {
    'mutah': 'muntah', 'muntahh': 'muntah', 'muntha': 'muntah', 'muntak': 'muntah',
    'demem': 'demam', 'deman': 'demam', 'demamm': 'demam',
    'sesek': 'sesak', 'sesakk': 'sesak', 'nafas': 'napas', 'napass': 'napas', 'nafass': 'napas',
    'batok': 'batuk', 'batukk': 'batuk', 'batuuk': 'batuk',
    'pusink': 'pusing', 'pusingg': 'pusing', 'pusng': 'pusing',
    'tenggorokkan': 'tenggorokan', 'tenggorokaan': 'tenggorokan', 'tengorokan': 'tenggorokan',
    'berdahag': 'berdahak', 'dahag': 'dahak', 'dahakk': 'dahak',
    'muall': 'mual', 'mwal': 'mual',
    'diarre': 'diare', 'diaree': 'diare', 'diarhea': 'diare',
    'obatt': 'obat', 'obbat': 'obat',
    'merokoq': 'merokok', 'rokoq': 'rokok', 'merokokk': 'merokok',
    'azma': 'asma', 'asmaa': 'asma',
    'alergy': 'alergi', 'alergie': 'alergi', 'alerji': 'alergi',
    'antibiotic': 'antibiotik', 'antibiotika': 'antibiotik',
    'parasetamol': 'paracetamol', 'paracetamool': 'paracetamol',
    'sakitt': 'sakit', 'saket': 'sakit',
    'pileg': 'pilek', 'pilekk': 'pilek',
    'gatel': 'gatal', 'gatall': 'gatal',
    'perieh': 'perih', 'perihh': 'perih',
    'kering': 'kering',  # no-op penjaga: kata sah tidak boleh diubah
}
EXACT_PAIRS = {k: v for k, v in EXACT_PAIRS.items() if k != v}

# ---------------------------------------------------------------- 1. regex
# (pola, pengganti). Dijalankan berurutan pada tiap kata (tanpa huruf besar/kecil).
REGEX_RULES = [
    (r'(\w)\1{2,}', r'\1'),                        # huruf berulang 3x atau lebih: "muntahhh" -> "muntah"
    (r'^(\w*[aiueo][hkt])\1$', r'\1'),             # bunyi akhir ganda utuh: "sakitsakit" (jarang) -> "sakit"
    (r'^(\w+[aiueo])([hkt])\2$', r'\1\2'),         # konsonan akhir ganda: "muntahh", "sakitt", "obatt"
    (r'^nafas(\w*)$', r'napas\1'),                 # f -> p: "nafas", "nafasnya"
    (r'^mutah(an|nya)?$', r'muntah\1'),            # kehilangan n: "mutah", "mutahnya"
    (r'^dem[ei]m$', r'demam'),                     # "demem", "demim"
    (r'^ses[eé]k(\w*)$', r'sesak\1'),              # "sesek", "sesekk"
    (r'^bat[oô]k(\w*)$', r'batuk\1'),              # "batok"
    (r'^tengg?orok+an$', r'tenggorokan'),          # "tengorokan", "tenggorokkan"
    (r'^(ber)?dahag$', r'\1dahak'),                # g -> k di akhir
    (r'^alerg[yi]e?$', r'alergi'),                 # "alergy", "alergie"
    (r'^antibiotic$', r'antibiotik'),
    (r'^(me)?rokoq$', r'\1rokok'),
]


def _keep_case(src, dst):
    if src.isupper() and len(src) > 1:
        return dst.upper()
    if src[:1].isupper():
        return dst[:1].upper() + dst[1:]
    return dst


def _words(text, fn):
    return WORD.sub(lambda m: _keep_case(m.group(0), fn(m.group(0).lower())), text)


def exact_correct(text):
    return _words(text, lambda w: EXACT_PAIRS.get(w, w))


def regex_correct(text):
    def fn(w):
        for pat, rep in REGEX_RULES:
            w = re.sub(pat, rep, w)
        return w
    return _words(text, fn)


def rules_sha256():
    blob = json.dumps({'exact': EXACT_PAIRS, 'regex': REGEX_RULES}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blob.encode('utf-8')).hexdigest()


# ---------------------------------------------------------------- 3. CSC proxy
def norm_words(text):
    return [w.lower() for w in WORD.findall(text)]


def corpus_sentences(exclude_texts=()):
    """Kalimat dari naskah LAIN (9 skenario) + bank kalimat, tanpa naskah uji.

    exclude_texts: teks acuan rekaman uji; kalimat yang sama persis dibuang sebagai pengaman.
    Skenario 2 (batuk remaja = rekaman 16-18) dibuang seluruhnya."""
    raw = (ROOT / 'docs/PAKET-UJI-PA/naskah-v5/Naskah-Dialog-10-Skenario.html').read_text(encoding='utf-8')
    lines = [l.strip() for l in html.unescape(re.sub(r'<[^>]+>', '\n', raw)).split('\n') if l.strip()]
    sents, scen, role, cur = [], None, None, []
    for i, l in enumerate(lines):
        if re.fullmatch(r'\d{1,2}', l) and i + 1 < len(lines) and re.match(r'(Dewasa|Remaja)\W+\S', lines[i + 1]):
            scen = int(l)
            continue
        if l in ('Perawat', 'Pasien'):
            if cur and scen not in (None, 2):
                sents.append(' '.join(cur))
            cur, role = [], l
            continue
        if role and scen is not None and scen != 2:
            if re.match(r'(Kondisi|Ruangan|Sudah|Baru|SDKI|Pemeran|Rekaman|\d+ kata)', l):
                role = None
                if cur:
                    sents.append(' '.join(cur))
                cur = []
                continue
            cur.append(l)
    if cur and scen not in (None, 2):
        sents.append(' '.join(cur))
    bank = ROOT / 'docs/PAKET-UJI-PA/UJI-PER-KALIMAT/bank-kalimat.csv'
    if bank.exists():
        import csv
        for row in csv.DictReader(bank.open(encoding='utf-8')):
            if row.get('naskah_id_baku'):
                sents.append(row['naskah_id_baku'])
    banned = {' '.join(norm_words(t)) for t in exclude_texts}
    ban_sents = set()
    for t in exclude_texts:
        for s in re.split(r'(?<=[.?!])\s+', t):
            ban_sents.add(' '.join(norm_words(s)))
    out = []
    for s in sents:
        key = ' '.join(norm_words(s))
        if key and key not in banned and key not in ban_sents:
            out.append(s)
    return out


def edit_distance(a, b, cap=3):
    if abs(len(a) - len(b)) > cap:
        return cap + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


class CscProxy:
    """Koreksi ejaan kontekstual sederhana: kata di luar kosakata dilihat kandidat terdekat (jarak edit),
    dipilih dengan skor noisy-channel: log P(kata | kata sebelumnya) + log P(kata berikutnya | kandidat)
    - lambda * jarak. Hanya mengubah kata di luar kosakata korpus. Tanpa pelatihan pada pasangan STT-acuan."""

    def __init__(self, sentences, lam=2.0, min_len=4):
        self.uni, self.bi = Counter(), defaultdict(Counter)
        for s in sentences:
            ws = ['<s>'] + norm_words(s)
            self.uni.update(ws[1:])
            for a, b in zip(ws, ws[1:]):
                self.bi[a][b] += 1
        self.vocab = set(self.uni)
        self.total = sum(self.uni.values())
        self.lam, self.min_len = lam, min_len
        self.by_len = defaultdict(list)
        for w in self.vocab:
            self.by_len[len(w)].append(w)

    def _lp(self, prev, w):
        c = self.bi[prev][w]
        n = sum(self.bi[prev].values())
        # interpolasi bigram-unigram dengan penghalusan
        pu = (self.uni[w] + 0.1) / (self.total + 0.1 * (len(self.vocab) + 1))
        pb = c / n if n else 0.0
        return math.log(0.6 * pb + 0.4 * pu)

    def _candidates(self, w):
        cap = 1 if len(w) < 6 else 2
        out = []
        for L in range(len(w) - cap, len(w) + cap + 1):
            for v in self.by_len.get(L, ()):
                d = edit_distance(w, v, cap)
                if 0 < d <= cap:
                    out.append((v, d))
        return out

    def correct(self, text):
        toks = list(WORD.finditer(text))
        words = [m.group(0).lower() for m in toks]
        res = list(words)
        for i, w in enumerate(words):
            if w in self.vocab or len(w) < self.min_len or w.isdigit():
                continue
            prev = res[i - 1] if i else '<s>'
            nxt = words[i + 1] if i + 1 < len(words) else None
            best, best_s = None, -1e9
            for v, d in self._candidates(w):
                s = self._lp(prev, v) + (self._lp(v, nxt) if nxt else 0.0) - self.lam * d
                if s > best_s:
                    best, best_s = v, s
            if best is not None:
                res[i] = best
        pieces, last = [], 0
        for m, new in zip(toks, res):
            pieces.append(text[last:m.start()])
            pieces.append(_keep_case(m.group(0), new))
            last = m.end()
        pieces.append(text[last:])
        return ''.join(pieces)
