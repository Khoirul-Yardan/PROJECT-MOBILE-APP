"""Uji unit metode pembanding. Contoh kalimat buatan, BUKAN dari rekaman uji."""
import metode_koreksi as M

def test_exact():
    assert M.exact_correct('Pasien mutah sejak pagi, tidak demem.') == 'Pasien muntah sejak pagi, tidak demam.'
    assert M.exact_correct('muntahh') == 'muntah'
    assert M.exact_correct('kering dan gatal') == 'kering dan gatal'   # kata sah tidak berubah
    assert M.exact_correct('Obatt') == 'Obat'                           # huruf besar dipertahankan

def test_regex():
    assert M.regex_correct('muntahhh') == 'muntah'
    assert M.regex_correct('sakitt sekali') == 'sakit sekali'
    assert M.regex_correct('nafasnya sesek') == 'napasnya sesak'
    assert M.regex_correct('mutahnya banyak') == 'muntahnya banyak'
    # kata sah tidak boleh rusak
    for w in ['batuk', 'demam', 'napas', 'sesak', 'muntah', 'asma', 'obat', 'sakit', 'dahak', 'kemarin', 'tidak', 'belum', 'lima', 'enam']:
        assert M.regex_correct(w) == w, w

def test_angka_negasi_utuh():
    s = 'Tidak ada demam, sudah lima hari, eh, enam hari. 10 batang.'
    assert M.regex_correct(s) == s and M.exact_correct(s) == s

def test_csc_proxy():
    sents = ['pasien batuk sejak lima hari', 'pasien muntah sejak pagi', 'tidak ada demam sejak kemarin', 'batuk berdahak sejak pagi']
    c = M.CscProxy(sents)
    assert c.correct('pasien batuk sejak lima hari') == 'pasien batuk sejak lima hari'   # kata dalam kosakata tidak berubah
    assert c.correct('pasien muntag sejak pagi') == 'pasien muntah sejak pagi'
    assert c.correct('Dua 12 angka') == 'Dua 12 angka'                                   # angka dan kata asing tidak diubah

def test_korpus_tanpa_naskah_uji():
    import glob, re
    refs = [re.sub(r'^(Perawat|Pasien): ', '', l) for f in glob.glob(str(M.ROOT / 'docs/PAKET-UJI-PA/naskah-v4/*.txt'))
            for l in open(f, encoding='utf-8').read().split('\n') if l.startswith(('Perawat:', 'Pasien:'))]
    sents = M.corpus_sentences([' '.join(refs)] + refs)
    assert len(sents) > 100, len(sents)
    banned = {' '.join(M.norm_words(r)) for r in refs}
    assert not any(' '.join(M.norm_words(s)) in banned for s in sents)

if __name__ == '__main__':
    for k, v in list(globals().items()):
        if k.startswith('test_'):
            v(); print('ok', k)
    print('rules sha256', M.rules_sha256())
