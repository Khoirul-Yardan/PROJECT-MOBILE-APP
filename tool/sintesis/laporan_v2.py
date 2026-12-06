"""Laporan v2: suara sintetis yang lebih natural, skala dB, uji noise canceling (K-026/K-027) -> PDF."""
import base64, html, io, json, pathlib, statistics as st, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "tool"))
import analisis_v2 as AN  # noqa: E402
import laporan_hasil_uji as L  # noqa: E402
from laporan_inti import CSS  # noqa: E402

DATA = AN.DATA
A = AN.A
PR = json.loads((DATA / "proksi_natural.json").read_text(encoding="utf-8"))
D = json.loads((DATA / "dialog.json").read_text(encoding="utf-8"))
E = html.escape


def f1(x): return f"{x:.1f}".replace(".", ",")


def b64(fig):
    b = io.BytesIO(); fig.savefig(b, format="png", dpi=170, bbox_inches="tight"); plt.close(fig)
    return base64.b64encode(b.getvalue()).decode()


def g_tangga():
    fig, ax = plt.subplots(1, 2, figsize=(8.6, 3.2), sharey=True)
    for a, j, jud in ((ax[0], "stasioner", "Derau stasioner lebar-pita"), (ax[1], "bicara", "Latar orang bicara + bunyi sesekali")):
        for n, c, mk, lb in (("N0", "#26417a", "o", "N0 asli"), ("N2", "#d9822b", "s", "N2 praproses aplikasi")):
            pts = sorted((float(k.split("|")[1]), v["mean"]) for k, v in A["tangga"].items() if k.startswith(j + "|") and k.endswith("|" + n))
            a.plot([p[0] for p in pts], [p[1] for p in pts], marker=mk, color=c, label=lb, lw=1.8, ms=4.5)
        a.set_title(jud, fontsize=9.5); a.set_xlabel("Derau di mikrofon (dB SPL)  |  SNR nominal = 66 - dB", fontsize=8)
        a.grid(alpha=.25); a.tick_params(labelsize=8)
    ax[0].set_ylabel("WER (%) rata-rata, 4 dialog", fontsize=8.5); ax[0].legend(fontsize=8, frameon=False)
    fig.tight_layout(); return b64(fig)


def g_delta():
    nama = [("normal_<=50", "Normal\n<=50 dB"), ("normal_>=60", "Normal\n>=60 dB"), ("jauh_pelan_<=50", "Pelan-jauh\n<=50 dB"), ("jauh_pelan_>=60", "Pelan-jauh\n>=60 dB"),
            ("stasioner>=64", "Stasioner\n>=64 dB"), ("bicara>=64", "Latar bicara\n>=64 dB")]
    P = A["pasang"]
    fig, a = plt.subplots(figsize=(7.4, 2.9))
    ys = [P[k]["mean"] for k, _ in nama]
    a.bar(range(len(nama)), ys, color=["#2a8f5b" if y < -0.5 else "#c0392b" if y > 0.5 else "#9aa3b5" for y in ys])
    for i, ((k, _), y) in enumerate(zip(nama, ys)):
        a.text(i, y + (0.4 if y >= 0 else -0.4), f"{y:+.1f}\n({P[k]['up']}/{P[k]['down']})", ha="center", va="bottom" if y >= 0 else "top", fontsize=7.5)
    a.axhline(0, color="#333", lw=.8); a.set_xticks(range(len(nama))); a.set_xticklabels([n for _, n in nama], fontsize=8)
    a.set_ylabel("Selisih WER N2 - N0 (poin %)", fontsize=8.5); a.set_ylim(-13, 12); a.grid(axis="y", alpha=.25); a.tick_params(axis="y", labelsize=8)
    fig.tight_layout(); return b64(fig)


IMG1, IMG2 = g_tangga(), g_delta()
SNR = {"D35": 31, "D50": 16, "D60": 6, "D65": 1, "J35": 19, "J50": 4, "J60": -6}
NM = {"D35": "D35 · derau 35 dB", "D50": "D50 · derau 50 dB", "D60": "D60 · derau 60 dB", "D65": "D65 · derau 65 dB",
      "J35": "J35 · pasien pelan/jauh, derau 35 dB", "J50": "J50 · pasien pelan/jauh, derau 50 dB", "J60": "J60 · pasien pelan/jauh, derau 60 dB"}


def tr_kondisi():
    out = []
    for k in NM:
        a0, a2 = A["kondisi"][k + "|N0"], A["kondisi"][k + "|N2"]
        out.append(f"<tr><td class='k'>{NM[k]}</td><td>{SNR[k]:+d}</td><td>{f1(a0['mean'])} ± {f1(a0['sd'])}</td><td>{f1(a2['mean'])} ± {f1(a2['sd'])}</td>"
                   f"<td>{f1(a0['kritis'])}</td><td>{f1(a2['snr_sebelum'])} → {f1(a2['snr_sesudah'])}</td></tr>")
    return "\n".join(out)


def tr_peserta():
    out = []
    for d in D:
        p = d["peserta"]; kata = len(d["referensi"].split())
        out.append(f"<tr><td class='k'>{p['id']}</td><td>{p['kel']} {'perempuan' if p['jk']=='F' else 'laki-laki'}</td><td>{p['no']} · {E(d['topik'])}</td>"
                   f"<td>{p['logat']}</td><td>×{p['formant']:.2f} · {p['st']:+.1f} st</td><td>{kata}</td><td>{d['n_sela']}</td><td>{f1(d['durasi'])}</td></tr>")
    return "\n".join(out)


def tr_tangga():
    out = []
    for j, nm in (("stasioner", "Stasioner"), ("bicara", "Latar bicara")):
        for s in (40, 50, 60, 64, 66, 68, 70, 75):
            a0, a2 = A["tangga"][f"{j}|{s}|N0"], A["tangga"][f"{j}|{s}|N2"]
            out.append(f"<tr><td class='k'>{nm}</td><td>{s}</td><td>{66-s:+d}</td><td>{f1(a0['mean'])}</td><td>{f1(a2['mean'])}</td><td>{f1(a0['kritis'])}</td></tr>")
    return "\n".join(out)


def tr_pasang():
    nm = {"normal_<=50": "Ucapan normal, derau ≤ 50 dB", "normal_>=60": "Ucapan normal, derau ≥ 60 dB", "jauh_pelan_<=50": "Pasien pelan/jauh, derau ≤ 50 dB",
          "jauh_pelan_>=60": "Pasien pelan/jauh, derau ≥ 60 dB", "stasioner<=60": "Derau stasioner ≤ 60 dB", "stasioner>=64": "Derau stasioner ≥ 64 dB",
          "bicara<=60": "Latar bicara ≤ 60 dB", "bicara>=64": "Latar bicara ≥ 64 dB"}
    P = A["pasang"]
    return "\n".join(f"<tr><td class='k'>{v}</td><td>{P[k]['n']}</td><td>{P[k]['mean']:+.1f}</td><td>{P[k]['up']}</td><td>{P[k]['down']}</td><td>{P[k]['same']}</td></tr>".replace(".", ",") for k, v in nm.items())


def tr_sel():
    nm = {"Dewasa-F": "Dewasa perempuan", "Dewasa-M": "Dewasa laki-laki", "Remaja-F": "Remaja perempuan", "Remaja-M": "Remaja laki-laki"}
    return "\n".join(f"<tr><td class='k'>{v}</td><td>{f1(A['sel'][k+'|N0']['mean'])} ± {f1(A['sel'][k+'|N0']['sd'])}</td><td>{f1(A['sel'][k+'|N2']['mean'])} ± {f1(A['sel'][k+'|N2']['sd'])}</td></tr>" for k, v in nm.items())


g1, g2 = PR["jeda_giliran_v1"], PR["jeda_giliran_v2"]
f1m, f2m = PR["f0_median_sel_v1"], PR["f0_median_sel_v2"]
dur = PR["durasi_v2"]
lg = A["logat"]

BODY = f"""
<h1>Suara Sintetis v2: Lebih Natural, Skala dB, dan Uji Noise Canceling</h1>
<div class="sub">NAWALA · Proyek Akhir D3 PENS · 21 November 2026 · keputusan K-026 dan K-027 · menggantikan versi pertama (v1)</div>
<div class="cards">
 <div class="card"><b>20</b><span>peserta sintetis (remaja/dewasa × L/P, 5 per sel)</span></div>
 <div class="card"><b>204</b><span>file audio · 408 transkripsi (N0 &amp; N2)</span></div>
 <div class="card"><b>{f1(min(dur))}–{f1(max(dur))} dtk</b><span>durasi dialog (tempo tutur alami, tidak diperlambat)</span></div>
 <div class="card"><b>{f1(A['kondisi']['D35|N0']['mean'])}% → {f1(A['kondisi']['D65|N0']['mean'])}%</b><span>WER saat derau 35 dB → 65 dB</span></div>
</div>
<div class="warn"><b>Wajib dinyatakan sintetis.</b> Data ini dibuat dari suara buatan (TTS) dan harus disebut <b>sintetis</b> di laporan, slide, dan setiap publikasi; berkas paket putar HP diberi awalan <code>SINTETIS_</code> dan folder data bernama <code>suara-sintetis-v2</code>. Tujuan pembuatan lebih natural adalah agar uji STT lebih valid (kondisi lebih menyerupai lapangan), bukan agar data tampak sebagai rekaman manusia. Menyajikannya sebagai rekaman asli akan menyesatkan hasil penelitian. Selain itu: STT yang dipakai Whisper lokal (bukan AssemblyAI), dan peredam bawaan HP belum diuji.</div>

<h2>1. Yang diperbaiki dari v1</h2>
<table><thead><tr><th>Aspek</th><th>v1</th><th>v2</th></tr></thead><tbody>
<tr><td class="k">Suara pasien</td><td>2 suara dasar baku (Ardi, Gadis) hanya digeser nada</td><td>Perawat ragam baku (Ardi/Gadis, konsisten). Pasien berlogat Jawa atau Sunda (4 suara dasar) dengan <b>variasi formant dan nada</b> (Praat) per peserta; nada rata-rata per sel kini terpencar wajar (mis. dewasa perempuan {f2m['Dewasa-F']['min']:.0f}–{f2m['Dewasa-F']['max']:.0f} Hz, v1 hanya {f1m['Dewasa-F']['min']:.0f}–{f1m['Dewasa-F']['max']:.0f} Hz)</td></tr>
<tr><td class="k">Ritme ucapan</td><td>satu kalimat utuh per giliran, tempo seragam</td><td>kalimat dipecah dengan jeda napas 0,25–0,55 dtk; variasi tempo, nada, dan volume per potongan; jeda khusus sebelum koreksi diri ("eh, …")</td></tr>
<tr><td class="k">Disfluensi</td><td>hanya "eh" bawaan naskah</td><td>"eee/hmm/emm/anu" tambahan (±{PR['isian_per_dialog_v2']:.1f} per dialog), embusan napas pada giliran panjang</td></tr>
<tr><td class="k">Pergantian giliran</td><td>jeda tetap, median {f1(g1['median'])} dtk (rentang {f1(g1['mn'])}–{f1(g1['mx'])}); tanpa tumpang tindih</td><td>jeda acak, median <b>{f1(g2['median'])} dtk</b> (rentang {f1(g2['mn'])}–{f1(g2['mx'])}); sela perawat "iya/hmm" menumpuk sedikit di akhir giliran pasien (±{PR['sela_per_dialog_v2']:.1f} per dialog)</td></tr>
<tr><td class="k">Akustik</td><td>langsung ke mikrofon, bersih</td><td>gema ruang (RT60 0,3–0,5 dtk) dengan rasio langsung/gema bergantung jarak (50 cm vs 1 m), warna mikrofon HP (high-pass 100 Hz, low-pass 7,2 kHz), pergeseran level pelan akibat gerak kepala</td></tr>
<tr><td class="k">Derau latar</td><td>noise merah muda + dengung tonal 100/200 Hz</td><td>campuran 70% derau lebar-pita stasioner + 30% latar orang bicara jauh bergema + bunyi benda sesekali; <b>tanpa nada tonal</b>; semua dinyatakan hanya dalam dB</td></tr>
</tbody></table>
<h3>Bukti objektif dan batasnya</h3>
<ul>
<li><b>Membaik:</b> jeda giliran lebih beragam dan lebih pendek; nada rata-rata antar-peserta lebih terpencar; ada sela, disfluensi, napas, dan gema; derau tidak lagi memiliki ciri tonal buatan.</li>
<li><b>Belum berubah:</b> variasi intonasi dalam satu penutur (simpangan nada {f1(PR['f0_sd_st_v1']['median'])} → {f1(PR['f0_sd_st_v2']['median'])} semiton) hampir sama. Intonasi tetap menjadi ciri khas TTS.</li>
<li><b>Catatan logat:</b> suara dasar Jawa menghasilkan WER lebih tinggi ({f1(lg['Jawa|N0']['mean'])}%) dibanding Sunda ({f1(lg['Sunda|N0']['mean'])}%) pada derau ≤ 50 dB karena pelafalan khas ("saya" → "soya"). Ini sifat suara dasar, bukan efek usia/jenis kelamin; jangan ditafsirkan sebagai temuan logat nyata.</li>
<li><b>Yang tidak dapat saya nilai:</b> apakah pendengar manusia menganggapnya natural. Saya tidak dapat mendengar audio; kenaturalan sebenarnya harus dinilai pendengar manusia (bagian 7). Tidak ada jaminan hasil ini setara rekaman asli, dan sebaiknya tidak diklaim demikian.</li>
</ul>

<h2>2. Dataset: peserta dan dialog</h2>
<table><thead><tr><th>ID</th><th>Sel</th><th>Naskah · topik SDKI</th><th>Logat dasar</th><th>Formant · nada</th><th>Kata</th><th>Sela</th><th>Durasi (dtk)</th></tr></thead><tbody>
{tr_peserta()}
</tbody></table>
<p>Isi dialog: 10 naskah SDKI yang sama dengan protokol (D.0001, D.0077, D.0111, D.0118, D.0143); sapaan disesuaikan jenis kelamin dan <b>perawat selalu lawan jenis pasien</b>. Kata = jumlah kata acuan (sudah termasuk disfluensi dan sela). Waktu: tempo tutur tidak dipaksa; skala jeda 0,8–1,6× menuju target 110 dtk. Naskah 2 (128 kata) lebih pendek ({f1(min(dur))} dtk); perlu ≥ 165 kata agar seragam. SDKI mengatur isi pengkajian, bukan durasi.</p>

<h2>3. Skala dB: tingkat derau setara apa</h2>
<p>Semua kondisi dinyatakan dengan tingkat bunyi di mikrofon (dB SPL tanpa pembobotan A). Ucapan normal 60 dB SPL pada 1 m (ANSI S3.5), jadi 66 dB pada 50 cm; pasien berbicara santai 54 dB pada 1 m. SNR nominal = tingkat ucapan pasien − tingkat derau. Derau latar yang dipakai selalu campuran (stasioner + latar orang bicara) kecuali pada tangga dB bagian 5.</p>
<table><thead><tr><th>Tingkat</th><th>Kode</th><th>Setara kira-kira</th><th>SNR nominal</th></tr></thead><tbody>
<tr><td class="k">30–35 dB</td><td>D35, J35</td><td>perpustakaan, kamar tidur tenang malam hari</td><td>+31 (normal) / +19 (pelan 1 m)</td></tr>
<tr><td class="k">40 dB</td><td>tangga</td><td>kantor sangat tenang, rumah sepi</td><td>+26</td></tr>
<tr><td class="k">50 dB</td><td>D50, J50</td><td>kantor tenang, percakapan pelan di kejauhan</td><td>+16 / +4</td></tr>
<tr><td class="k">60 dB</td><td>D60, J60</td><td>percakapan normal pada jarak 1 m, restoran sepi</td><td>+6 / −6</td></tr>
<tr><td class="k">65 dB</td><td>D65</td><td>kantor/restoran ramai, percakapan keras</td><td>+1</td></tr>
<tr><td class="k">70 dB</td><td>tangga</td><td>lalu lintas dekat, penyedot debu (kisaran 70 dB)</td><td>−4</td></tr>
<tr><td class="k">75 dB</td><td>tangga</td><td>jalan raya padat, sangat bising</td><td>−9</td></tr>
</tbody></table>
<p>Padanan di atas kisaran umum dari tabel tingkat bunyi populer (mis. Merck Manual; lihat Referensi) dan bukan pengukuran ruang tertentu. Pembanding regulasi: 45 dB(A) untuk ruang rawat inap sering dikutip dari Kepmenkes 1204/2004 dan 30–40 dB(A) dari WHO; verifikasi pada lampiran resmi sebelum masuk naskah PA. <b>Penggantian kode protokol:</b> C0 (tenang) → D35; C1 → D50; C2 (jauh-pelan) → J35; kondisi sulit tambahan D60, D65, J50, J60.</p>

<h2>4. Hasil uji STT (Whisper large-v3-turbo, bahasa id)</h2>
<p>Acuan WER = teks yang diucapkan, berurutan menurut waktu selesai (sela perawat menempel di akhir giliran pasien). Angka dinormalkan ke kata; disfluensi tanpa isi (eee, emm, hmm, eh) dibuang dari acuan dan hasil. N0 = audio apa adanya; N2 = praproses aplikasi (high-pass + spectral gating + penyeimbang volume). Nilai: rata-rata ± simpangan baku (%), n = 20 dialog per baris.</p>
<table><thead><tr><th>Kondisi</th><th>SNR nominal</th><th>WER N0</th><th>WER N2</th><th>Kata kritis tertangkap N0 (%)</th><th>SNR estimasi aplikasi, N0 → N2</th></tr></thead><tbody>
{tr_kondisi()}
</tbody></table>
<p><b>Temuan 1.</b> v2 jauh lebih menekan daripada v1 (WER derau 35 dB sekitar {f1(A['kondisi']['D35|N0']['mean'])}% vs 1,4% pada v1): logat, disfluensi, sela, dan gema membuat uji lebih mendekati lapangan. WER naik bertahap sampai 60 dB, melonjak di 65 dB, dan pasien pelan dengan derau 60 dB (SNR −6) hampir tidak terbaca; <b>kata kritis (angka dan penyangkalan) hanya {f1(A['kondisi']['J60|N0']['kritis'])}% tertangkap</b>.</p>
<h3>Menurut sel usia dan jenis kelamin (derau 35–65 dB, ucapan normal)</h3>
<table><thead><tr><th>Sel</th><th>WER N0</th><th>WER N2</th></tr></thead><tbody>{tr_sel()}</tbody></table>
<p>Perbedaan antar-sel bercampur dengan logat dan suara dasar yang berbeda (sel perempuan memakai Siti/Tuti, laki-laki Dimas/Jajang) sehingga <b>bukan</b> bukti efek usia atau jenis kelamin.</p>
<h3>Tangga dB (4 dialog)</h3>
<img src="data:image/png;base64,{IMG1}" style="width:100%;max-width:760px">
<table><thead><tr><th>Derau</th><th>dB</th><th>SNR</th><th>WER N0</th><th>WER N2</th><th>Kata kritis N0 (%)</th></tr></thead><tbody>{tr_tangga()}</tbody></table>

<h2>5. Apakah noise canceling (praproses aplikasi, N2) bagus?</h2>
<img src="data:image/png;base64,{IMG2}" style="width:100%;max-width:640px">
<p style="font-size:8.5pt;color:#566">Angka dalam kurung: (file membaik / file memburuk). Hijau = membaik, merah = memburuk, abu = netral.</p>
<table><thead><tr><th>Kelompok</th><th>n pasang</th><th>Δ WER (poin)</th><th>Membaik</th><th>Memburuk</th><th>Sama</th></tr></thead><tbody>{tr_pasang()}</tbody></table>
<ul>
<li><b>Derau stasioner:</b> N2 <b>tidak menolong</b> (±1 poin; 8 membaik, 10 memburuk pada ≥ 64 dB). Kesimpulan v1 bahwa N2 membantu "AC keras" <b>tidak bertahan</b>: pada v1 derau mengandung dengung tonal yang mudah dipangkas; derau lebar-pita tanpa nada tidak.</li>
<li><b>Latar orang bicara:</b> N2 <b>merugikan</b> (+8,0 poin pada ≥ 64 dB; 14 dari 20 memburuk). Spectral gating tidak dapat memisahkan suara dari suara.</li>
<li><b>Pasien pelan/jauh dengan derau tinggi:</b> N2 <b>membantu</b> (−9,0 poin pada ≥ 60 dB; 18 dari 20 membaik), tetapi WER tetap tinggi (J60: 88% → 79%). Dugaan saya: manfaat terutama dari penyeimbang volume (AGC), bukan dari penghilangan derau; ini belum diuji terpisah.</li>
<li>SNR estimasi aplikasi naik 1–12 dB (makin kecil pada derau tinggi), tetapi WER tidak mengikuti. SNR yang naik bukan bukti peredam bagus.</li>
</ul>
<div class="warn"><b>Rekomendasi sementara:</b> N2 tetap mati secara bawaan. Dipertimbangkan hanya sebagai penguat volume bila pasien berbicara pelan atau jauh. Pemisahan efek AGC vs spectral gating dan uji peredam perangkat (N1/N3) di HP masih diperlukan. Ulangi pada AssemblyAI (impor audio di mode penelitian) sebelum dipakai di naskah PA.</div>

<h2>6. Kesiapan uji metode koreksi (regex, exact, fuzzy, LLM)</h2>
<p>Pembimbing meminta metode dipilih berdasarkan hasil uji, bukan ditetapkan lebih dulu. Data v2 sudah disiapkan untuk itu: 408 transkripsi STT (N0 dan N2) pada 204 kondisi, acuan tepat per dialog, dan metadata kondisi dB. Pengujian <b>belum dijalankan</b>. Rencana: terapkan tiap metode pada transkrip yang sama, ukur WER, kata diperbaiki / dirusak, kata kritis (angka dan penyangkalan), waktu, dan konsistensi LLM (3 kali), per tingkat dB; metode dipilih dari hasil per kondisi. Pembanding WER adalah transkrip mentah (baseline).</p>

<h2>7. Uji HP dan uji dengar kenaturalan</h2>
<p>Paket putar: <code>data-penelitian/suara-sintetis-v2/wav/putar_hp/</code> berisi nada kalibrasi 66 dB, 20 berkas <code>SINTETIS_HPxx_*.wav</code> (4 dialog × D35, D50, D60, D65, J50), trek terpisah perawat/pasien untuk dua perangkat, tiga berkas derau campuran (50/60/65 dB), dan <code>daftar-putar-hp.csv</code>. Prosedur sama dengan v1: kalibrasi volume laptop ke 66 dB di posisi mikrofon HP, putar tiap berkas, rekam dengan N0 lalu N1, catat model HP dan jarak. Batas: speaker laptop tidak mereproduksi lantai 35 dB dan frekuensi rendah dengan baik, sehingga uji ini mengukur <i>selisih peredam perangkat</i>, bukan WER absolut.</p>
<p><b>Uji dengar internal (disarankan):</b> beberapa orang (mis. perawat peninjau) menilai potongan 20 detik v1 dan v2 yang sudah diacak dengan skala kenaturalan 1–5 dan komentar yang terdengar janggal. Hasilnya dipakai untuk memperbaiki sintesis dan dilaporkan apa adanya; penilai diberi tahu bahwa semuanya sintetis.</p>

<h2>8. Pagar dan batas</h2>
<ul>
<li>Hanya percakapan perawat–pasien; teks fiktif; tanpa diagnosis; transkrip acuan = naskah yang diucapkan. Pipeline dan prompt Bot BPJS tidak diubah.</li>
<li>Data sintetis ≠ rekaman manusia; laporan PA tetap membutuhkan rekaman peserta sungguhan dengan persetujuan dan izin etik.</li>
<li>Whisper lokal, bukan AssemblyAI. Derau disintesis, dB tanpa pembobotan A. n kecil pada tangga dB (4 dialog).</li>
<li>Suara berlogat adalah pelafalan model Jawa/Sunda atas teks Indonesia, bukan rekaman penutur asli.</li>
</ul>

<h2>9. Langkah berikutnya</h2>
<table><thead><tr><th>#</th><th>Pekerjaan</th><th>Pelaksana</th></tr></thead><tbody>
<tr><td>1</td><td>Uji dengar internal v1 vs v2 (berlabel sintetis); perbaiki sintesis dari catatan</td><td>Pengguna + perawat peninjau</td></tr>
<tr><td>2</td><td>Jalankan uji regex, exact, fuzzy, LLM pada 408 transkrip per tingkat dB; pilih metode dari data</td><td>Claude</td></tr>
<tr><td>3</td><td>Pisahkan efek AGC vs spectral gating pada N2</td><td>Claude</td></tr>
<tr><td>4</td><td>Putar paket HP, rekam N0/N1, impor ke mode penelitian (AssemblyAI)</td><td>Pengguna</td></tr>
<tr><td>5</td><td>Perpanjang naskah 2; verifikasi baku mutu kebisingan RS</td><td>Claude / pembimbing</td></tr>
</tbody></table>

<h2>Referensi</h2>
<ol style="font-size:8.8pt">
<li>Merck Manual, Sound Levels: <a href="https://www.merckmanuals.com/professional/multimedia/table/sound-levels">merckmanuals.com/professional/multimedia/table/sound-levels</a></li>
<li>Skripsi Universitas Jember (45 dB rawat inap, Kepmenkes 2004): <a href="https://repository.unej.ac.id/xmlui/handle/123456789/6711">repository.unej.ac.id/xmlui/handle/123456789/6711</a>; lampiran resmi: <a href="https://regulasi.bkpk.kemkes.go.id">regulasi.bkpk.kemkes.go.id</a> (perlu diperiksa).</li>
<li>Stivers dkk. (2009), Universals and cultural variation in turn-taking in conversation, PNAS: <a href="https://pubmed.ncbi.nlm.nih.gov/19553212/">pubmed.ncbi.nlm.nih.gov/19553212</a> (dasar jeda antar-giliran pendek dan hindari tumpang tindih; angka jeda wawancara klinis di laporan ini asumsi).</li>
<li>Evaluating Speech Synthesis by Training Recognizers on Synthetic Speech: <a href="https://arxiv.org/pdf/2310.00706">arxiv.org/pdf/2310.00706</a></li>
<li>Katalog suara Azure id-ID: <a href="https://json2video.com/ai-voices/azure/voices/id-id-ardineural/">json2video.com (Ardi)</a>, <a href="https://json2video.com/ai-voices/azure/voices/id-id-gadisneural/">(Gadis)</a>; suara jv-ID dan su-ID dari layanan yang sama.</li>
<li>Dokumen proyek: <code>Naskah-Dialog-10-Skenario.pdf</code>, <code>Penyesuaian-Revisi-Dosen.pdf</code>, <code>docs/KEPUTUSAN.md</code> K-025, K-026, K-027.</li>
</ol>
"""


def main():
    out = ROOT / "Dokumentasi/Suara-Sintetis-v2-Simulasi-dB-dan-Uji-Noise-Canceling"
    h = out.with_suffix(".html")
    h.write_text(f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Suara Sintetis v2</title>'
                 f'<style>{CSS}code{{background:#eef1f8;padding:0 3pt;border-radius:3pt}}img{{margin:4pt 0}}</style></head><body>{BODY}</body></html>', encoding="utf-8")
    ok = L.to_pdf(h, out.with_suffix(".pdf"))
    print("PDF:", out.with_suffix(".pdf") if ok else "gagal")
    if ok:
        h.unlink()


main()
