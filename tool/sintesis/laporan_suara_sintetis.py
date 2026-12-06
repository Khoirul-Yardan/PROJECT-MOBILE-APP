"""Laporan: dataset suara sintetis perawat-pasien, skala dB, uji noise canceling (K-026) -> HTML + PDF.
    python -I tool/sintesis/laporan_suara_sintetis.py
"""
import base64, html, io, json, pathlib, statistics as st, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "tool"))
import analisis as AN  # noqa: E402  (menghitung analisis.json)
import laporan_hasil_uji as L  # noqa: E402
from laporan_inti import CSS  # noqa: E402

DATA = AN.DATA
A = AN.A
D = json.loads((DATA / "dialog.json").read_text(encoding="utf-8"))
E = html.escape

# ---------- berpasangan ----------
M = AN.M
by = {}
for v in AN.H.values():
    by.setdefault(v["file"], {})[v["n"]] = v["wer"] * 100


def grp(f):
    m = M[f]; s = m["derau_spl"]; k = m["kondisi"]
    if k.startswith("jp_"): return k
    if k in ("tenang", "jauh_pelan"): return "lain"
    if m["derau"] == "ac": return "ac<=60" if s <= 60 else "ac>=65"
    return "ramai<=60" if s <= 60 else "ramai>=64"


G = {}
for f, v in by.items():
    G.setdefault(grp(f), []).append(v["N2"] - v["N0"])
P = {g: dict(n=len(d), mean=st.mean(d), up=sum(x < -0.05 for x in d), down=sum(x > 0.05 for x in d), same=sum(abs(x) <= 0.05 for x in d)) for g, d in G.items()}

# ---------- grafik ----------
def fig_b64(fig):
    b = io.BytesIO(); fig.savefig(b, format="png", dpi=170, bbox_inches="tight"); plt.close(fig)
    return base64.b64encode(b.getvalue()).decode()


def grafik_tangga():
    fig, ax = plt.subplots(1, 2, figsize=(8.6, 3.2), sharey=True)
    for a, fam, jud in ((ax[0], "ac", "Kipas/AC (derau stasioner)"), (ax[1], "ramai", "Ruang rawat ramai (babble + monitor)")):
        for n, c, mk in (("N0", "#26417a", "o"), ("N2", "#d9822b", "s")):
            pts = sorted((float(k.split("|")[1]), v["mean"]) for k, v in A["tangga"].items() if k.startswith(fam + "|") and k.endswith("|" + n))
            a.plot([p[0] for p in pts], [p[1] for p in pts], marker=mk, color=c, label={"N0": "N0 asli", "N2": "N2 praproses aplikasi"}[n], lw=1.8, ms=4.5)
        a.set_title(jud, fontsize=9.5); a.set_xlabel("Derau di mikrofon (dB SPL)  |  SNR nominal = 66 - dB", fontsize=8)
        a.axvline(60, color="#999", ls=":", lw=1); a.grid(alpha=.25); a.tick_params(labelsize=8)
    ax[0].set_ylabel("WER (%) rata-rata, 4 dialog", fontsize=8.5); ax[0].legend(fontsize=8, frameon=False)
    fig.tight_layout()
    return fig_b64(fig)


def grafik_delta():
    nama = [("ac<=60", "AC\n<=60 dB"), ("ac>=65", "AC\n>=65 dB"), ("ramai<=60", "Ramai\n<=60 dB"), ("ramai>=64", "Ramai\n>=64 dB"), ("jp_ac50", "Pelan+AC\n50 dB"), ("jp_ac60", "Pelan+AC\n60 dB")]
    fig, a = plt.subplots(figsize=(7.4, 2.9))
    xs = range(len(nama)); ys = [P[k]["mean"] for k, _ in nama]
    a.bar(xs, ys, color=["#2a8f5b" if y < -0.5 else "#c0392b" if y > 0.5 else "#9aa3b5" for y in ys])
    for x, y, (k, _) in zip(xs, ys, nama):
        a.text(x, y + (0.25 if y >= 0 else -0.25), f"{y:+.1f}\n({P[k]['up']}/{P[k]['down']})", ha="center", va="bottom" if y >= 0 else "top", fontsize=7.5)
    a.axhline(0, color="#333", lw=.8); a.set_xticks(list(xs)); a.set_xticklabels([n for _, n in nama], fontsize=8)
    a.set_ylabel("Selisih WER N2 - N0 (poin %)", fontsize=8.5); a.set_ylim(-7.5, 4.5); a.grid(axis="y", alpha=.25); a.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    return fig_b64(fig)


IMG1, IMG2 = grafik_tangga(), grafik_delta()

# ---------- tabel ----------
def f1(x): return f"{x:.1f}".replace(".", ",")


def tr_peserta():
    out = []
    adj = json.loads((DATA / "waktu_adj.json").read_text(encoding="utf-8"))
    for d in D:
        p = d["peserta"]; kata = sum(len(t["teks"].split()) for t in d["turns"])
        suara = "Ardi" if p["voice"].endswith("ArdiNeural") else "Gadis"
        out.append(f"<tr><td class='k'>{p['id']}</td><td>{p['kel']} {'perempuan' if p['jk']=='F' else 'laki-laki'}</td><td>{p['no']} · {E(d['topik'])}</td>"
                   f"<td>{suara} {p['pitch']:+d} Hz, {p['rate']+adj[p['id']]['rate']:+d}%</td><td>{len(d['turns'])}</td><td>{kata}</td><td>{f1(d['durasi'])}</td></tr>")
    return "\n".join(out)


def tr_kondisi():
    nm = {"tenang": "Tenang (35 dB)", "ac": "Kipas/AC (50 dB)", "jauh_pelan": "Jauh &amp; pelan (35 dB; pasien 54 dB)"}
    out = []
    for k in ("tenang", "ac", "jauh_pelan"):
        a0, a2 = A["kondisi"][f"{k}|N0"], A["kondisi"][f"{k}|N2"]
        out.append(f"<tr><td class='k'>{nm[k]}</td><td>{f1(a0['mean'])} ± {f1(a0['sd'])}</td><td>{f1(a2['mean'])} ± {f1(a2['sd'])}</td>"
                   f"<td>{f1(a2['snr_sebelum'])} → {f1(a2['snr_sesudah'])}</td></tr>")
    for k, n in (("jp_ac50", "Pasien pelan + AC 50 dB (SNR −2)"), ("jp_ac60", "Pasien pelan + AC 60 dB (SNR −6)")):
        a0, a2 = A["jp_ac"][f"{k}|N0"], A["jp_ac"][f"{k}|N2"]
        out.append(f"<tr><td class='k'>{n}</td><td>{f1(a0['mean'])} ± {f1(a0['sd'])}</td><td>{f1(a2['mean'])} ± {f1(a2['sd'])}</td>"
                   f"<td>{f1(a2['snr_sebelum'])} → {f1(a2['snr_sesudah'])}</td></tr>")
    return "\n".join(out)


def tr_sel():
    nm = {"Dewasa-F": "Dewasa perempuan", "Dewasa-M": "Dewasa laki-laki", "Remaja-F": "Remaja perempuan", "Remaja-M": "Remaja laki-laki"}
    return "\n".join(f"<tr><td class='k'>{nm[k]}</td><td>{A['sel'][k+'|N0']['n']}</td><td>{f1(A['sel'][k+'|N0']['mean'])} ± {f1(A['sel'][k+'|N0']['sd'])}</td>"
                     f"<td>{f1(A['sel'][k+'|N2']['mean'])} ± {f1(A['sel'][k+'|N2']['sd'])}</td></tr>" for k in nm)


def tr_tangga():
    out = []
    for fam, nm in (("ac", "Kipas/AC"), ("ramai", "Ruang ramai")):
        for k in sorted((k for k in A["tangga"] if k.startswith(fam + "|") and k.endswith("|N0")), key=lambda k: float(k.split("|")[1])):
            s = float(k.split("|")[1]); a0 = A["tangga"][k]; a2 = A["tangga"][k.replace("N0", "N2")]
            out.append(f"<tr><td class='k'>{nm}</td><td>{int(s)}</td><td>{int(66 - s):+d}</td><td>{a0['n']}</td><td>{f1(a0['mean'])}</td><td>{f1(a2['mean'])}</td>"
                       f"<td>{f1(a0['kritis'])}</td><td>{f1(a2['snr_sebelum'])} → {f1(a2['snr_sesudah'])}</td></tr>")
    return "\n".join(out)


def tr_pasang():
    nm = {"ac<=60": "Kipas/AC ≤ 60 dB", "ac>=65": "Kipas/AC ≥ 65 dB", "ramai<=60": "Ruang ramai ≤ 60 dB", "ramai>=64": "Ruang ramai ≥ 64 dB",
          "jp_ac50": "Pasien pelan + AC 50 dB", "jp_ac60": "Pasien pelan + AC 60 dB", "lain": "Tenang dan jauh-pelan tanpa derau tambahan"}
    return "\n".join(f"<tr><td class='k'>{nm[k]}</td><td>{P[k]['n']}</td><td>{P[k]['mean']:+.1f}</td><td>{P[k]['up']}</td><td>{P[k]['down']}</td><td>{P[k]['same']}</td></tr>".replace(".", ",") for k in nm)


ds = list(A["durasi"].values())
dm = A["delta_n2"]
CAR = f"""
<div class="cards">
 <div class="card"><b>20</b><span>peserta sintetis (remaja/dewasa × L/P, 5 per sel)</span></div>
 <div class="card"><b>160</b><span>file audio · 320 transkripsi (N0 &amp; N2)</span></div>
 <div class="card"><b>{f1(st.mean(ds))} dtk</b><span>rata-rata durasi dialog (rentang {f1(min(ds))}–{f1(max(ds))})</span></div>
 <div class="card"><b>≈ 62 dB</b><span>batas derau sebelum WER melonjak (SNR ≈ 4 dB)</span></div>
</div>"""

BODY = f"""
<h1>Suara Sintetis untuk Simulasi Dataset, Skala dB, dan Uji Noise Canceling</h1>
<div class="sub">NAWALA · Proyek Akhir D3 PENS · 21 November 2026 · keputusan K-026 · semua tokoh dan data fiktif</div>
{CAR}
<div class="warn"><b>Status jujur:</b> semua angka WER di laporan ini berasal dari <b>suara sintetis</b> yang ditranskripsi oleh <b>Whisper large-v3-turbo lokal</b> (pengganti uji, bukan AssemblyAI yang dipakai aplikasi) dan hanya mensimulasikan peredam <i>praproses aplikasi</i> (N2). Peredam bawaan HP (N1/N3) <b>belum bisa diuji</b> sampai audio diputar ke HP. Hasil ini bukan pengganti rekaman manusia sungguhan; ia berfungsi sebagai uji tekanan terkontrol dan alat latihan protokol.</div>

<h2>1. Ringkasan jawaban</h2>
<table><thead><tr><th>Pertanyaan</th><th>Jawaban</th></tr></thead><tbody>
<tr><td class="k">AI/sistem apa yang membuat suara manusia?</td><td>Suara neural Microsoft (via <code>edge-tts</code>): <b>id-ID Ardi</b> (laki-laki) dan <b>id-ID Gadis</b> (perempuan). Gratis, tanpa kunci API, mendukung pengaturan tempo dan nada. Usia dibedakan lewat nada dan tempo (bukan model usia sungguhan).</td></tr>
<tr><td class="k">Apakah dialog konsisten dan sesuai SDKI?</td><td>Isi: 10 naskah SDKI yang sama dengan protokol (D.0001, D.0077, D.0111, D.0118, D.0143). Waktu: 16 dari 20 dialog berdurasi ≈ 118 detik; dialog naskah 2 hanya 128 kata sehingga lebih pendek ({f1(min(ds))}–{f1(A['durasi']['P11'])} dtk).</td></tr>
<tr><td class="k">Skenario ↔ dB?</td><td>Tenang 35 dB · kipas/AC 50 dB · ruang rawat ramai 60 dB · batas rusak 62–66 dB. Ucapan normal 66 dB di jarak 50 cm. Tabel di bagian 3.</td></tr>
<tr><td class="k">Apakah noise canceling bagus?</td><td><b>Tergantung jenis derau.</b> Praproses aplikasi (N2): netral saat derau ≤ 60 dB, <b>membantu</b> pada derau AC/kipas keras (WER turun ≈ 5 poin, 14 dari 20 file membaik), <b>memperburuk</b> pada latar orang bicara (WER naik ≈ 2,5 poin, 13 dari 16 file memburuk). Kenaikan SNR estimasi (+11 s.d. +16 dB) tidak otomatis menurunkan WER.</td></tr>
<tr><td class="k">Pengujian HP?</td><td>Paket putar siap (20 file + trek dua sumber + nada kalibrasi). Tinggal diputar di laptop dan direkam HP; lihat bagian 6.</td></tr>
</tbody></table>

<h2>2. Pilihan AI suara dan keputusan</h2>
<table><thead><tr><th>Opsi</th><th>Suara Indonesia</th><th>Kelebihan / batas</th><th>Keputusan</th></tr></thead><tbody>
<tr><td class="k">Microsoft neural TTS lewat <code>edge-tts</code></td><td>Ardi, Gadis (+ Jawa: Dimas, Siti; Sunda: Jajang, Tuti)</td><td>Terdengar natural, tanpa kunci, SSML (tempo, nada). Hanya 2 suara Indonesia; butuh internet; teks dikirim ke layanan Microsoft (aman: semua teks fiktif).</td><td><b>Dipakai</b></td></tr>
<tr><td class="k">Google Cloud TTS (WaveNet/Standard)</td><td>±14 suara id-ID (menurut katalog pihak ketiga)</td><td>Lebih banyak suara; perlu akun dan kunci berbayar. Daftar suara perlu dicek di dokumentasi resmi.</td><td>Cadangan bila butuh lebih dari 2 suara dasar</td></tr>
<tr><td class="k">Voice conversion (mis. Seed-VC, RVC)</td><td>Mengubah timbre suara dasar</td><td>Menambah keragaman penutur dari 2 suara dasar; butuh GPU dan penyetelan; belum dicoba. Studi pelatihan ASR menunjukkan VC lebih baik daripada TTS murni untuk keragaman.</td><td>Opsi tahap lanjut</td></tr>
<tr><td class="k">Model sumber terbuka offline (mis. MMS-TTS ind, VITS)</td><td>Umumnya 1 suara</td><td>Offline dan privat, tetapi kurang natural dan variasi kecil; belum dicoba di sini. Piper terpasang di komputer ini tetapi tidak ada model Indonesia yang saya verifikasi.</td><td>Tidak dipakai</td></tr>
<tr><td class="k">ElevenLabs</td><td>Dukungan Indonesia tidak terverifikasi dari pencarian</td><td>Berbayar; tidak diverifikasi.</td><td>Tidak dipakai</td></tr>
</tbody></table>
<p><b>Batasan penting suara sintetis.</b> Pengenal ucapan cenderung lebih mudah pada suara sintetis daripada suara manusia spontan: tidak ada gagap, tarikan napas, emosi, tumpang-tindih, atau variasi akustik mikrofon nyata. Literatur menunjukkan skor kejelasan sintetis dan kegunaan data sintetis adalah dua hal berbeda, dan celah terhadap suara nyata belum tertutup (lihat Referensi 4–5). Karena itu WER di sini <b>batas bawah kesulitan</b> (optimistis), bukan estimasi performa lapangan.</p>

<h2>3. Dataset: rancangan, peserta, dan waktu</h2>
<p>Naskah 10 skenario (5 topik SDKI × remaja/dewasa) diucapkan dua kali: sekali dengan pasien perempuan dan sekali laki-laki. Sapaan (Pak/Bu/Mas/Mbak, suami/istri) disesuaikan otomatis dan <b>perawat selalu lawan jenis pasien</b> agar dua suara jelas berbeda. Hasilnya 20 peserta anonim (P01–P20), tepat 5 per sel usia × jenis kelamin.</p>
<table><thead><tr><th>ID</th><th>Sel</th><th>Naskah · topik SDKI</th><th>Suara pasien · nada · tempo</th><th>Giliran</th><th>Kata</th><th>Durasi (dtk)</th></tr></thead><tbody>
{tr_peserta()}
</tbody></table>
<p><b>Kebijakan waktu (konsisten untuk semua dialog):</b> jeda awal 1,5 dtk dan akhir 1,5 dtk; jeda antar-giliran dasar 1,0 dtk (pasien berpikir) dan 0,7 dtk (perawat menyambung), diskalakan 0,8–1,8×; tempo tutur disetel −10…+8% agar total mendekati 118 dtk (target ±2 menit di protokol). <i>Catatan tafsir:</i> SDKI (PPNI) mengatur isi data pengkajian, bukan durasi; "sesuai SDKI" di sini = isi dialog memuat data pengkajian SDKI yang sama dengan naskah protokol. Naskah 2 (128 kata) perlu diperpanjang ≥ 165 kata bila ingin 2 menit penuh.</p>

<h2>4. Skala dB: skenario setara apa</h2>
<p>Kalibrasi: ucapan normal 60 dB SPL pada jarak 1 m (ANSI S3.5), sehingga 66 dB pada 50 cm dan 54 dB bila pasien berbicara pelan (santai) pada 1 m. Peta digital: <b>dB SPL = dBFS + 96</b> (tanpa pembobotan A). SNR nominal = 66 − dB derau.</p>
<table><thead><tr><th>Kondisi</th><th>dB di mikrofon</th><th>Setara kira-kira</th><th>SNR nominal</th><th>WER Whisper</th></tr></thead><tbody>
<tr><td class="k">Tenang</td><td>35</td><td>perpustakaan/ruang sepi (30–40 dB)</td><td>+31</td><td>{f1(A['kondisi']['tenang|N0']['mean'])}%</td></tr>
<tr><td class="k">Kipas/AC</td><td>50</td><td>AC atau kipas ruangan (±50–60 dB)</td><td>+16</td><td>{f1(A['kondisi']['ac|N0']['mean'])}%</td></tr>
<tr><td class="k">Ruang rawat ramai</td><td>60</td><td>percakapan banyak orang + monitor (±55–65 dB)</td><td>+6</td><td>{f1(A['tangga']['ramai|60|N0']['mean'])}%</td></tr>
<tr><td class="k">Batas rusak</td><td>64–66</td><td>suara percakapan keras, ruang sangat ramai</td><td>+2 … 0</td><td>{f1(A['tangga']['ramai|64|N0']['mean'])}–{f1(A['tangga']['ramai|66|N0']['mean'])}%</td></tr>
<tr><td class="k">Sangat bising</td><td>70</td><td>kantor ramai/lalu lintas (±70 dB)</td><td>−4</td><td>{f1(A['tangga']['ac|70|N0']['mean'])}% (AC) · {f1(A['tangga']['ramai|70|N0']['mean'])}% (ramai)</td></tr>
<tr><td class="k">Pasien pelan + AC 60</td><td>54 (tutur) vs 60</td><td>pasien lemas, AC keras</td><td>−6</td><td>{f1(A['jp_ac']['jp_ac60|N0']['mean'])}%</td></tr>
</tbody></table>
<p>Sebagai pembanding regulasi, angka yang sering dikutip untuk ruang rawat inap adalah 45 dB(A) (Kepmenkes 1204/2004), sedangkan WHO 30–40 dB(A). Angka ini perlu diverifikasi pada lampiran resmi sebelum masuk naskah PA. Ruang rawat nyata yang memenuhi baku mutu berada di zona "tenang–kipas/AC" pada tabel di atas.</p>

<h2>5. Hasil uji STT (Whisper large-v3-turbo, bahasa id)</h2>
<p>Acuan WER = naskah yang diucapkan (tepat, karena suara dihasilkan dari teks). Angka dinormalkan ke kata ("12" → "dua belas") sebelum dihitung. N0 = audio apa adanya; N2 = praproses aplikasi (high-pass + spectral gating + AGC, algoritma sama dengan <code>audio_preprocess.dart</code>). Nilai: rata-rata ± simpangan baku WER (%), n = 20 dialog per baris.</p>
<table><thead><tr><th>Kondisi</th><th>WER N0</th><th>WER N2</th><th>SNR estimasi aplikasi (dB), N0 → N2</th></tr></thead><tbody>
{tr_kondisi()}
</tbody></table>
<p><b>Temuan 1.</b> Tiga kondisi utama (tenang, AC 50 dB, jauh-pelan) <b>tidak dapat dibedakan</b> pada WER (≈ 1,4%). Untuk pengenal sekuat ini, derau nominal 50 dB dan jarak 1 m terlalu ringan; perbedaan baru muncul bila SNR mendekati 0 dB. Ini juga petunjuk bahwa kondisi protokol (kipas/AC, jauh-pelan) mungkin kurang menekan pada rekaman nyata kecuali derau/jarak lebih ekstrem.</p>
<h3>WER menurut sel usia dan jenis kelamin (4 sel × 3 kondisi = 15 file)</h3>
<table><thead><tr><th>Sel</th><th>n</th><th>WER N0</th><th>WER N2</th></tr></thead><tbody>
{tr_sel()}
</tbody></table>
<p>Perbedaan antar-sel kecil (1,0–1,7%) dan sebagian besar mencerminkan perbedaan naskah dan suara dasar, bukan efek usia nyata, karena usia hanya disimulasi lewat nada/tempo. Jangan dikutip sebagai temuan usia.</p>

<h3>Tangga dB: di mana WER mulai rusak</h3>
<img src="data:image/png;base64,{IMG1}" style="width:100%;max-width:760px">
<table><thead><tr><th>Derau</th><th>dB</th><th>SNR</th><th>n</th><th>WER N0</th><th>WER N2</th><th>Kata kritis tertangkap N0 (%)</th><th>SNR estimasi N0 → N2</th></tr></thead><tbody>
{tr_tangga()}
</tbody></table>
<p><b>Temuan 2.</b> WER stabil (≈ 1–3%) sampai derau 60 dB (SNR +6), melonjak mulai 64–65 dB, dan runtuh pada ≥ 70 dB. Derau orang-bicara (ramai) lebih merusak daripada AC pada tingkat sama. Pada kerusakan berat, kata kritis (angka dan penyangkalan) ikut hilang: pada AC 75 dB hanya ≈ 27% tertangkap pada N0.</p>

<h2>6. Apakah noise canceling bagus?</h2>
<img src="data:image/png;base64,{IMG2}" style="width:100%;max-width:640px">
<p style="font-size:8.5pt;color:#566">Angka dalam kurung: (file membaik / file memburuk). Hijau = membaik, merah = memburuk, abu = netral.</p>
<table><thead><tr><th>Kelompok</th><th>n pasang</th><th>Δ WER rata-rata (poin)</th><th>Membaik</th><th>Memburuk</th><th>Sama</th></tr></thead><tbody>
{tr_pasang()}
</tbody></table>
<ul>
<li><b>Derau rendah–sedang (≤ 60 dB):</b> praproses N2 tidak menolong dan tidak merugikan berarti (≈ +0,3 poin; kebanyakan sama). Tidak ada alasan menyalakannya.</li>
<li><b>AC/kipas keras (≥ 65 dB) dan pasien pelan + AC:</b> N2 menolong (−5,4 poin; 14/20 membaik; pelan+AC 60: −1,9 poin, 15/20 membaik). Derau stasioner sesuai asumsi spectral gating.</li>
<li><b>Latar orang bicara (≥ 64 dB):</b> N2 <b>merugikan</b> (+2,5 poin; 13/16 memburuk). Spectral gating tidak memisahkan suara dari suara; ini sejalan dengan catatan di kode dan literatur bahwa penghilang derau dapat menurunkan akurasi ASR modern.</li>
<li><b>SNR estimasi naik 11–16 dB di semua kondisi,</b> tetapi WER tidak mengikuti. Jangan memakai "SNR naik" sebagai bukti peredam bagus; ukur WER.</li>
</ul>
<div class="warn"><b>Rekomendasi sementara:</b> biarkan N2 mati secara bawaan; tawarkan sebagai opsi hanya bila lingkungan didominasi derau stasioner keras (AC/kipas) dan pasien berbicara pelan. Peredam perangkat (N1, N3) tetap harus diuji di HP: efeknya bergantung merek HP dan tidak dapat disimulasikan di sini. Kesimpulan ini berlaku untuk Whisper pada suara sintetis; ulangi pada AssemblyAI lewat jalur impor audio di mode penelitian aplikasi sebelum dipakai di naskah PA.</div>

<h2>7. Uji HP dengan suara AI diputar di laptop</h2>
<p>Gagasan Anda tepat: dengan memutar audio dari laptop, rekaman HP lewat mikrofon asli dan dengan peredam perangkat yang sebenarnya, tanpa melibatkan data manusia. Paket ada di <code>data-penelitian/suara-sintetis/wav/putar_hp/</code>.</p>
<table><thead><tr><th>Berkas</th><th>Isi</th></tr></thead><tbody>
<tr><td class="k">KALIBRASI_pink_66dBSPL.wav</td><td>Noise merah muda 30 dtk setara 66 dB SPL. Putar dulu; atur volume laptop hingga alat ukur dB (aplikasi dB HP atau sound level meter) menunjukkan 66 dB di posisi mikrofon HP. Jangan ubah volume setelahnya.</td></tr>
<tr><td class="k">HP01–HP20 *.wav</td><td>4 dialog (P01, P06, P11, P16; satu per sel) × 5 kondisi: tenang 35 dB, AC 50 dB, ramai 60 dB, AC 65 dB, pasien pelan + AC 60 dB. Mono satu sumber (paling mudah).</td></tr>
<tr><td class="k">daftar-putar-hp.csv</td><td>Urutan putar, dB derau, dB tutur, SNR nominal, durasi; isi kolom model HP, versi Android, jarak, hasil.</td></tr>
<tr><td class="k">dua_sumber/</td><td>Opsi "dua orang beda": <code>Pxx_perawat_saja.wav</code> dan <code>Pxx_pasien_saja.wav</code> diputar dari dua perangkat berbeda (laptop dan ponsel/speaker lain), ditambah <code>DERAU_*.wav</code> dari sumber ketiga. Lebih realistis secara spasial, tetapi level tiap sumber harus dikalibrasi sendiri.</td></tr>
</tbody></table>
<h3>Prosedur ringkas</h3>
<ol>
<li>Ruangan tenang; laptop dan HP di meja, jarak speaker ke mikrofon HP 50 cm (pasien pelan: 100 cm). Catat model HP, versi Android, posisi.</li>
<li>Putar berkas kalibrasi, setel volume sampai 66 dB; tandai posisi.</li>
<li>Buka mode penelitian aplikasi, pilih nomor skenario, atur kondisi peredam: <b>N0</b> (mati) lalu <b>N1</b> (noiseSuppress + echoCancel). Tekan tombol ukur dB lingkungan sebelum tiap rekaman dan catat dBFS/dB SPL.</li>
<li>Putar tiap berkas HP dari awal, rekam penuh, simpan. Urutan kondisi diacak; ulangi N0 vs N1 pada berkas yang sama. N2/N3 dibuat dari rekaman yang sama lewat praproses.</li>
<li>Skenario minimal (uji coba): 1 dialog × 5 kondisi × 2 mode = 10 rekaman ≈ 25 menit. Penuh: 4 dialog × 5 kondisi × 2 mode = 40 rekaman ≈ 100 menit.</li>
</ol>
<p><b>Keterbatasan uji laptop-ke-HP:</b> speaker laptop tidak mereproduksi lantai 35 dB dan dengung 100 Hz dengan baik, ada derau ruang dan gema sungguhan, dan responsnya sempit. Karena itu uji ini mengukur <i>selisih peredam perangkat</i> (N0 vs N1) pada audio yang sama, bukan nilai WER absolut. Untuk kondisi berderau, lebih andal memutar berkas yang sudah mengandung derau (HP*.wav) daripada menyalakan kipas sungguhan di sebelah speaker.</p>

<h2>8. Pagar akademik dan batas</h2>
<ul>
<li>Hanya percakapan perawat–pasien (tidak ada suara dokter); semua teks fiktif; tidak ada diagnosis ditetapkan; transkrip acuan tetap berdampingan.</li>
<li>Suara sintetis ≠ rekaman manusia; WER optimistis. Laporan PA tetap membutuhkan rekaman peserta sungguhan (persetujuan dan izin etik).</li>
<li>STT yang dipakai di sini Whisper lokal, bukan AssemblyAI; model berbeda dapat menghasilkan kurva berbeda.</li>
<li>Derau disintesis (AC: noise merah muda + dengung; ramai: gabungan 6 suara sintetis + bunyi monitor), bukan rekaman RS. dB tanpa pembobotan A.</li>
<li>n kecil (4 dialog pada tangga dB); gunakan sebagai deskriptif, bukan uji hipotesis.</li>
<li>Prompt/pipeline Bot BPJS tidak diubah.</li>
</ul>

<h2>9. Langkah berikutnya</h2>
<table><thead><tr><th>#</th><th>Pekerjaan</th><th>Pelaksana</th></tr></thead><tbody>
<tr><td>1</td><td>Kalibrasi volume laptop dengan nada 66 dB; putar paket HP dan rekam (N0, N1)</td><td>Pengguna</td></tr>
<tr><td>2</td><td>Impor 160 file ke mode penelitian untuk uji AssemblyAI (pipeline asli); bandingkan dengan kurva Whisper</td><td>Pengguna + Claude</td></tr>
<tr><td>3</td><td>Perpanjang naskah 2 (≥ 165 kata) agar durasi seragam</td><td>Claude / perawat peninjau</td></tr>
<tr><td>4</td><td>Verifikasi baku mutu kebisingan rumah sakit pada lampiran resmi</td><td>Claude / pembimbing</td></tr>
<tr><td>5</td><td>Putuskan opsi ke depan: lebih banyak suara dasar (Google TTS / voice conversion)</td><td>Pengguna</td></tr>
</tbody></table>

<h2>Referensi</h2>
<ol style="font-size:8.8pt">
<li>Merck Manual — Sound Levels: <a href="https://www.merckmanuals.com/professional/multimedia/table/sound-levels">merckmanuals.com/professional/multimedia/table/sound-levels</a></li>
<li>Skripsi Universitas Jember (45 dB untuk rawat inap, Kepmenkes 2004): <a href="https://repository.unej.ac.id/xmlui/handle/123456789/6711">repository.unej.ac.id/xmlui/handle/123456789/6711</a>. Lampiran resmi Kepmenkes 1204/2004: <a href="https://regulasi.bkpk.kemkes.go.id">regulasi.bkpk.kemkes.go.id</a> (perlu diperiksa).</li>
<li>Katalog suara Azure id-ID Ardi/Gadis: <a href="https://json2video.com/ai-voices/azure/voices/id-id-ardineural/">json2video.com (Ardi)</a>, <a href="https://json2video.com/ai-voices/azure/voices/id-id-gadisneural/">(Gadis)</a> (katalog pihak ketiga).</li>
<li>Evaluating Speech Synthesis by Training Recognizers on Synthetic Speech: <a href="https://arxiv.org/pdf/2310.00706">arxiv.org/pdf/2310.00706</a></li>
<li>Enhancing Speech Recognition through TTS and Voice Conversion Augmentation: <a href="https://arxiv.org/pdf/2610.13662">arxiv.org/pdf/2610.13662</a></li>
<li>When De-noising Hurts (ASR): <a href="https://arxiv.org/html/2512.17562v1">arxiv.org/html/2512.17562v1</a> (disitir di <code>docs/PENGUJIAN-SPEECH-REALISTIS.md</code>; verifikasi ulang sebelum dikutip).</li>
<li>Dokumen proyek: <code>Naskah-Dialog-10-Skenario.pdf</code>, <code>Penyesuaian-Revisi-Dosen.pdf</code>, <code>docs/KEPUTUSAN.md</code> K-025 dan K-026.</li>
</ol>
"""


def main():
    out = ROOT / "Dokumentasi/Suara-Sintetis-Simulasi-dan-Uji-Noise-Canceling"
    h = out.with_suffix(".html")
    h.write_text(f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Suara Sintetis</title>'
                 f'<style>{CSS}code{{background:#eef1f8;padding:0 3pt;border-radius:3pt}}img{{margin:4pt 0}}</style></head><body>{BODY}</body></html>', encoding="utf-8")
    ok = L.to_pdf(h, out.with_suffix(".pdf"))
    print("PDF:", out.with_suffix(".pdf") if ok else "gagal")
    if ok:
        h.unlink()


main()
