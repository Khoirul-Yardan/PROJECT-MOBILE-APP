"""Laporan dari arsip yang benar-benar diambil dari HP, tanpa mencampur hasil lama."""
import json
import html
from pathlib import Path
import laporan_hasil_uji as L
from laporan_dua_rekaman import wer

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'Dokumentasi/Uji-Flutter-HP-20261108'

def build():
    blocks=[('h1','Hasil Uji Aplikasi Flutter di HP'),
      ('p','8 November 2026 • Infinix X6851 • Android 15 • APK debug 1.0.0'),
      ('h2','Tujuan dan pelaksanaan'),
      ('p','Menjalankan ulang dua audio percakapan simulasi (rekaman 17 dan 18) melalui layar Pengujian PA di HP: impor WAV, STT, koreksi fuzzy v3, koreksi LLM, dan penyusunan dokumentasi. Ini uji pemrosesan berkas pada perangkat fisik, bukan perekaman mikrofon baru.'),
      ('p','APK dibangun dari kode kerja saat pengujian (220,5 detik), lalu dipasang dengan adb install -r. Web lokal dan relay dijalankan lewat Docker; HP mengaksesnya melalui adb reverse port 8090. Login dilakukan sendiri oleh pengguna. Identitas build dan hash APK ada di lingkungan.json.'),
      ('h2','Hasil yang tercatat di HP')]
    rows=[]; detail=[]; metrics=[]
    for f in sorted((OUT/'arsip').glob('*/data.json')):
        _,ev=L.load_archive(f)
        meta=L.last(ev,'session'); n=meta.get('scenario_number')
        old=next((ROOT/'data-penelitian/uji-langsung-20261105-fuzzy-v3/ekspor').glob(('*2f227416' if n==17 else '*11ce5178')+'/*-data.json'))
        _,old_ev=L.load_archive(old)
        ref=L.last(old_ev,'reference_provisional')['text']
        stt=L.last(ev,'t0_stt'); fuzzy=L.last(ev,'koreksi_fuzzy'); llms=L.all_of(ev,'koreksi_llm'); docs=L.all_of(ev,'dokumentasi_koreksi')
        success=[x for x in llms if x.get('status')=='success']
        rows.append([str(n),'Berhasil' if stt else 'Belum tersedia','Berhasil' if fuzzy else 'Belum tersedia',f'{len(success)}/{len(llms)} berhasil',f'{sum(x.get("status")=="success" for x in docs)}/{len(docs)} berhasil'])
        detail += [('h3',f'Rekaman {n}'),('p',f'Kode: {meta["recording_code"]}. STT: {(stt or {}).get("stt_processing_ms", "belum tersedia")} ms. Koreksi fuzzy: {(fuzzy or {}).get("elapsed_ms", "belum tersedia")} ms.')]
        for label,item,key in [('STT',stt,'plain_text'),('Fuzzy v3',fuzzy,'text')]+[(f'LLM #{i+1}',x,'text') for i,x in enumerate(success)]:
            if not item or not item.get(key):continue
            count,errs,value=wer(ref,item[key]); metrics.append([str(n),label,str(count),str(errs),f'{value:.2f}%'])
        if llms:
            detail.append(('table',['Ulangan','Model','Status arsip','Waktu (ms)'],[[str(x.get('run')),str(x.get('model')),str(x.get('status')),str(x.get('elapsed_ms'))] for x in llms]))
        if docs:
            detail.append(('table',['Masukan dokumentasi','Model','Status','Bagian format'],[[str(x.get('input_label')),str(x.get('model')),str(x.get('status')),f'{(x.get("konformitas") or {}).get("bagian_ada", "-")}/13'] for x in docs]))
        df=L.last(ev,'dokumentasi_koreksi',input_label='fuzzy',status='success')
        dl=L.last(ev,'dokumentasi_koreksi',input_label='llm_1',status='success')
        if df or dl:
            detail.append(('table',['Pengkajian','Jalur fuzzy','Jalur LLM'],[[lab,((df or {}).get('pengkajian') or {}).get(k,'Belum tersedia'),((dl or {}).get('pengkajian') or {}).get(k,'Belum tersedia')] for k,lab in L.PK_LABELS.items()]))
        elif docs:
            detail.append(('p','Dokumentasi belum berhasil dihasilkan. Kesesuaian isi dan format keperawatan belum dapat dinilai; tidak diberi skor nol dan tidak diganti dengan hasil percobaan lama.'))
    blocks += [('table',['Rekaman','STT','Fuzzy','Panggilan LLM','Dokumentasi'],rows),
      ('h2','Perbandingan kesalahan kata'),
      ('table',['Rekaman','Metode','Kata acuan','Kesalahan','WER'],metrics),
      ('p','WER dihitung ulang offline dari teks hasil HP: jumlah substitusi, penghapusan, dan penambahan dibagi jumlah kata acuan. Acuan masih naskah sementara dari percobaan sebelumnya, bukan transkrip manual terverifikasi. Dua audio ini juga dipakai menyetel fuzzy; hasilnya belum menunjukkan kemampuan pada rekaman baru.'),
      *detail,
      ('h2','Temuan aplikasi dan pemeriksaan tambahan'),
      ('bullets',['Awal pengujian: halaman tidak tersedia karena web lokal belum berjalan. Setelah Docker dan adb reverse aktif, HTTP 200 dan halaman login dapat dibuka.',
                  'Dropdown Unit rekaman meluber pada layar HP (indikator overflow Flutter terlihat). Pengujian tetap dapat diteruskan; perlu perbaikan layout oleh pemilik kode Flutter.',
                  'Saat operasi berjalan, kontrol dinonaktifkan. Pada penantian LLM, status yang terlihat masih dapat menyebut hasil fuzzy sebelumnya; kurang jelas menunjukkan tahap dan ulangan yang sedang berjalan.',
                  'Tes logika Flutter pada host: 32/32 lulus melalui flutter test --no-pub test/bpjs_pa_v4_test.dart. Ini pemeriksaan tambahan, bukan pengganti hasil perangkat fisik.']),
      ('h2','Batas hasil'),
      ('p','Status failed_or_rejected tidak membedakan semua penyebab kegagalan. Waktu sekitar 90.000 ms konsisten dengan batas timeout kode, tetapi tidak membuktikan penyebab jaringan atau kuota tertentu. Model dipakai sesuai konfigurasi akun yang terlihat di UI; setiap perubahan pilihan harus dibaca per baris arsip.'),
      ('p','Dokumentasi pada kedua jalur tetap membutuhkan LLM. Format 13 bagian adalah pengkajian aplikasi, bukan keseluruhan asuhan keperawatan atau pengesahan klinis. Penilaian oleh perawat, factual consistency, dan uji mikrofon belum dilakukan dalam sesi ini. Transkrip mentah tersimpan pada arsip privat pengujian.'),
      ('p','Bukti: screenshot bernomor di folder ini, arsip/*/data.json, lingkungan.json, dan tes-flutter.txt. Hasil lama hanya dipakai sebagai sumber naskah pembanding; hasil layanan pada laporan ini berasal dari HP.')]
    (OUT/'Laporan-Hasil-Uji-Flutter.md').write_text(L.to_markdown(blocks),encoding='utf-8')
    L.to_docx(blocks,OUT/'Laporan-Hasil-Uji-Flutter.docx')
    base=L.to_html(blocks)
    # Semua gambar asli tetap tersedia; galeri terpisah menjaga laporan inti ringkas.
    gallery=[]
    for p in sorted(OUT.glob('*.png')):
        if p.stem in ['15-pilih-berkas','14-pemilih-audio','17-audio-diimpor']:continue
        gallery.append(f'<figure><img src="{html.escape(p.name)}"><figcaption>{html.escape(p.stem)}</figcaption></figure>')
    (OUT/'Bukti-Screenshot.html').write_text('<!doctype html><meta charset="utf-8"><title>Bukti Uji HP</title><style>body{font-family:Arial}figure{display:inline-block;width:29%;vertical-align:top;margin:1%}img{width:100%}figcaption{font-size:12px}@media print{figure{width:44%;break-inside:avoid}}@page{size:A4;margin:12mm}</style><h1>Bukti progres pengujian HP</h1>'+''.join(gallery),encoding='utf-8')
    (OUT/'Laporan-Hasil-Uji-Flutter.html').write_text(base,encoding='utf-8')
    print('Laporan dan galeri dibuat dari arsip HP.')

if __name__=='__main__':build()
