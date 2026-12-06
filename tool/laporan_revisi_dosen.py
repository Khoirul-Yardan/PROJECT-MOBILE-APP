"""Laporan penyesuaian revisi dosen (K-025) -> HTML + PDF, gaya sama dengan laporan inti.

    python tool/laporan_revisi_dosen.py -o Dokumentasi/Penyesuaian-Revisi-Dosen
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import laporan_hasil_uji as L  # noqa: E402
from laporan_inti import CSS  # noqa: E402

BODY = """
<h1>Penyesuaian Revisi Dosen</h1>
<div class="sub">NAWALA &middot; Proyek Akhir D3 PENS &middot; 20 November 2026 &middot; keputusan K-025</div>

<div class="cards">
 <div class="card"><b>5</b><span>revisi dosen ditanggapi</span></div>
 <div class="card"><b>20</b><span>peserta (usia &times; jenis kelamin, 5 per sel)</span></div>
 <div class="card"><b>4</b><span>kondisi noise canceling (N0&ndash;N3)</span></div>
 <div class="card"><b>3</b><span>lengan eksperimen (baseline, proposed, +RAG)</span></div>
</div>
<div class="warn"><b>Status jujur:</b> kode sudah ada dan lulus analisis statis serta 3 tes unit RAG. Belum ada yang diuji di HP dan belum ada rekaman peserta. dB SPL hanya estimasi sampai dikalibrasi.</div>

<h2>1. Ringkasan revisi dan tanggapan</h2>
<table><thead><tr><th>#</th><th>Revisi</th><th>Tanggapan pada sistem</th><th>Status</th></tr></thead><tbody>
<tr><td>1</td><td class="k">Penambahan RAG</td><td>RAG BM25 di perangkat (Chat web sudah ada). Baru: kondisi RAG pada penyusunan dokumentasi mode penelitian, bawaan mati.</td><td>Kode selesai</td></tr>
<tr><td>2</td><td class="k">Perbaikan noise canceling pada rekaman</td><td>Sakelar peredam noise dan gema bawaan Android saat merekam, dibandingkan dengan praproses spectral gating.</td><td>Kode selesai</td></tr>
<tr><td>3</td><td class="k">10 remaja + 10 dewasa / 10 laki-laki + 10 perempuan</td><td>Metadata usia dan jenis kelamin per rekaman; rancangan 20 peserta, 5 per sel.</td><td>Perlu konfirmasi dosen</td></tr>
<tr><td>4</td><td class="k">Lingkungan dihitung dengan dB</td><td>Tombol ukur 8 detik: dBFS (Leq, P10, P90) dan estimasi dB SPL dengan offset kalibrasi.</td><td>Kode selesai</td></tr>
<tr><td>5</td><td class="k">Pengujian di HP</td><td>Semua rekaman lewat mikrofon HP; model HP, Android, jarak, dan kondisi dicatat.</td><td>Belum dijalankan</td></tr>
</tbody></table>

<h2>2. RAG sebagai lengan eksperimen</h2>
<p>RAG memakai BM25 leksikal yang berjalan di perangkat, tanpa server AI perantara dan tanpa mengirim dokumen ke pihak ketiga. Port Dart: <code>bpjs_rag.dart</code>; korpus dibangkitkan dari seed web.</p>
<table><thead><tr><th>Lengan</th><th>Proses</th><th>Tujuan</th></tr></thead><tbody>
<tr><td class="k">Baseline</td><td>STT saja</td><td>Acuan WER</td></tr>
<tr><td class="k">Proposed</td><td>STT + LLM (prompt lama)</td><td>Pembanding utama PA</td></tr>
<tr><td class="k">Proposed + RAG</td><td>STT + LLM + kutipan panduan umum</td><td>Efek RAG pada kelengkapan dan kesesuaian</td></tr>
</tbody></table>
<ul>
<li>Bila RAG mati, prompt identik dengan sebelumnya, sehingga hasil lama tetap sebanding.</li>
<li>Kutipan hanya panduan struktur (PQRST, SOAP, anamnesis, istilah). Isi kolom tetap hanya dari transkrip.</li>
<li>Metrik: WER, kelengkapan, kesesuaian isi, factual consistency, waktu proses; ditambah hitungan <b>kebocoran</b> (fakta dari panduan yang masuk dokumentasi tanpa disebut pasien) sebagai ketidaksesuaian isi.</li>
<li>Pagar: RAG tidak membuat diagnosis; transkrip asli tetap terlihat dan dapat diedit perawat.</li>
</ul>

<h2>3. Noise canceling pada rekaman</h2>
<table><thead><tr><th>Kode</th><th>Saat merekam</th><th>Pasca-proses</th></tr></thead><tbody>
<tr><td class="k">N0</td><td>tanpa peredam</td><td>tidak</td></tr>
<tr><td class="k">N1</td><td>peredam perangkat (noiseSuppress + echoCancel)</td><td>tidak</td></tr>
<tr><td class="k">N2</td><td>tanpa peredam</td><td>spectral gating</td></tr>
<tr><td class="k">N3</td><td>peredam perangkat</td><td>spectral gating</td></tr>
</tbody></table>
<p>Efek bergantung merek HP, sehingga model HP wajib dicatat. Peredam tidak dapat menghilangkan suara orang lain atau musik di latar, dan yang agresif dapat merusak konsonan lemah sehingga WER naik. Karena itu efeknya <b>diukur</b>, bukan diasumsikan membaik. Alur produksi Bot BPJS belum diubah agar metrik tidak bergeser.</p>

<h2>4. Rancangan peserta</h2>
<table><thead><tr><th></th><th>Perempuan</th><th>Laki-laki</th><th>Jumlah</th></tr></thead><tbody>
<tr><td class="k">Remaja</td><td>5</td><td>5</td><td>10</td></tr>
<tr><td class="k">Dewasa</td><td>5</td><td>5</td><td>10</td></tr>
<tr><td class="k">Jumlah</td><td>10</td><td>10</td><td><b>20</b></td></tr>
</tbody></table>
<ul>
<li>Peserta berperan sebagai pasien pada skenario fiktif; perawat tetap satu atau dua orang yang konsisten.</li>
<li>Kode anonim P01&ndash;P20; tanpa nama; persetujuan dicatat; usulan rentang remaja 12&ndash;17 dan dewasa &ge; 18 (izin wali untuk di bawah 18).</li>
<li>Minimal dua rekaman per peserta: tenang dan bising, urutan diacak.</li>
<li>Hasil dilaporkan per sel dan per kondisi dengan sebarannya. n = 5 per sel bersifat deskriptif, bukan klaim generalisasi.</li>
</ul>
<div class="warn"><b>Perlu konfirmasi dosen:</b> tafsir 20 peserta (bukan 40), rentang usia, dan izin etik.</div>

<h2>5. Lingkungan dalam dB</h2>
<p>Tombol ukur sebelum merekam memakai amplitudo mikrofon HP (peredam dan AGC dimatikan). Hasil disimpan di metadata <code>ambient</code>.</p>
<table><thead><tr><th>Ukuran</th><th>Arti</th></tr></thead><tbody>
<tr><td class="k">dBFS Leq</td><td>rata-rata energi selama 8 detik (skala digital HP)</td></tr>
<tr><td class="k">P10 / P90</td><td>sebaran level</td></tr>
<tr><td class="k">dB SPL estimasi</td><td>dBFS + offset kalibrasi dari alat ukur dB acuan</td></tr>
<tr><td class="k">SNR</td><td>estimasi RMS aktif dikurangi lantai noise (laporan praproses)</td></tr>
</tbody></table>
<table><thead><tr><th>Kelas</th><th>dB SPL (estimasi)</th><th>Contoh</th></tr></thead><tbody>
<tr><td class="k">Tenang</td><td>&lt; 40</td><td>ruang tertutup sepi</td></tr>
<tr><td class="k">Sedang</td><td>40&ndash;55</td><td>kipas/AC, ruang ber-AC</td></tr>
<tr><td class="k">Bising</td><td>&gt; 55</td><td>ramai, TV, lalu lintas</td></tr>
</tbody></table>
<p><small>Rentang kelas usulan; disesuaikan setelah kalibrasi. Tanpa kalibrasi, laporkan hanya dBFS.</small></p>

<h2>6. Pengujian di HP</h2>
<ul>
<li>Mikrofon HP, bukan mikrofon eksternal atau laptop; jalur STT/LLM sama dengan penggunaan nyata; waktu proses diukur di HP.</li>
<li>Catat per rekaman: model HP, versi Android, jarak mikrofon, posisi, kondisi N0&ndash;N3, level dB.</li>
<li>Minimal dua model HP bila tersedia; saat ini ada Infinix X6851.</li>
</ul>

<h2>7. Langkah berikutnya</h2>
<table><thead><tr><th>#</th><th>Pekerjaan</th><th>Pelaksana</th></tr></thead><tbody>
<tr><td>1</td><td>Pasang APK di HP; uji tombol dB, sakelar noise canceling, dan RAG</td><td>Pengguna</td></tr>
<tr><td>2</td><td>Kalibrasi offset dB dengan alat acuan</td><td>Pengguna</td></tr>
<tr><td>3</td><td>Konfirmasi 20 vs 40 peserta, rentang usia, izin etik</td><td>Dosen / pembimbing</td></tr>
<tr><td>4</td><td>Kumpulkan rekaman dan analisis per sel dan kondisi</td><td>Pengguna + Claude</td></tr>
<tr><td>5</td><td>Tinjau isi RAG bawaan</td><td>Pembimbing</td></tr>
</tbody></table>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('-o', default='Dokumentasi/Penyesuaian-Revisi-Dosen')
    a = ap.parse_args()
    out = Path(a.o)
    out.parent.mkdir(parents=True, exist_ok=True)
    html_path = out.with_suffix('.html')
    html_path.write_text(
        f'<!doctype html><html lang="id"><head><meta charset="utf-8"><title>Penyesuaian Revisi Dosen</title>'
        f'<style>{CSS}code{{background:#eef1f8;padding:0 3pt;border-radius:3pt}}</style></head><body>{BODY}</body></html>',
        encoding='utf-8')
    pdf = out.with_suffix('.pdf')
    ok = L.to_pdf(html_path, pdf)
    print('PDF:', pdf if ok else 'gagal')
    if ok:
        html_path.unlink()


main()
