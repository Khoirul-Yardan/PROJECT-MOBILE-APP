"""Halaman Dokumentasi dengan data fiktif: lembar dokumen, baris ganda, salin, lebar HP.

Run: python web/tests/dokumen_smoke.py
"""
import json
import os
import re
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread

from playwright.sync_api import sync_playwright

from ui_smoke import CREDENTIALS, DB, OUT, ROOT, QuietHandler

SESSION = {'id': 's1', 'pasien_nama': 'Pasien Uji', 'dokter_nama': 'dr. Contoh', 'dokter_instansi': 'RS Fiktif',
           'status': 'siap_dikirim', 'created_at': '2026-11-29T03:00:00Z'}
LINES = [('perawat', 'Keluhannya apa?', 0), ('pasien', 'Batuk tiga minggu.', 1500)]
DOC = {'session_id': 's1', 'perbandingan': {'stt_upload_ms':1200, 'stt_create_ms':340, 'stt_wait_ms':2000,
          'pengkajian_berhasil':True, 'pengkajian_provider':'AI fiktif'},
       'dokumentasi_terstruktur': {'ringkasan': 'Selamat sore. Apa keluhannya? Batuk. Sudah berapa lama? Tiga minggu. <b>', 'pk_keluhan_utama': 'Batuk',
                                   'pk_data_subjektif': '- Batuk'},
       'alur_percakapan': [{'speaker': s, 'text': t, 'offset': str(o)} for s, t, o in LINES]}
ROWS = [{'session_id': 's1', 'speaker': s, 'text_segment': t, 'timestamp_offset_ms': o, 'created_at': c}
        for s, t, o in LINES for c in ('1', '2')]


def main():
    db = DB
    guided = {**SESSION, 'id':'guided','pasien_nama':'Simulasi Terpandu','perawat_id':'test'}
    questions = ['Keluhan utama?', 'Sejak kapan?', 'Di bagian tubuh mana?', 'Riwayat penyakit sebelumnya?', 'Alergi?', 'Obat rutin?', 'Keluhan lain?']
    answers = ['Batuk', 'Tiga hari', 'Tenggorokan 4/10','Tidak pernah','Tidak tahu','Tidak ada','Sulit tidur']
    guided_doc = {'id':'guidedDoc','session_id':'guided','updated_at':'v1','dokumentasi_terstruktur':{},
                  'perbandingan':{'sumber':'anamnesis_terpandu','audit_jawaban':[
                      dict(pertanyaan=q,final=a,via='suara',stt_mentah='Mentah') for q,a in zip(questions,answers)]}}
    db = db.replace("from: () => __chain()", '''from: table => {
      const chain = __chain();
      if (table==='bpjs_documents') {
        chain.update = payload=>{window.saved=payload;return chain};
        chain.maybeSingle = async()=>window.offlineTest ? {error:true} : {data:{updated_at:'v2'}};
      }
      return chain;
    }''')
    for name, value in (('fetchNurseBpjsSessions', [SESSION,guided]), ('fetchAllBpjsDocuments', [DOC,guided_doc,{'session_id':'guided','dokumentasi_terstruktur':{'pk_tinjauan_web':{'ruangan':'Ruang lama'}}}]),
                        ('fetchAllBpjsTranscripts', ROWS)):
        db, n = re.subn(rf'export const {name} = .*;', lambda _: f'export const {name} = async () => {json.dumps(value)};', db)
        assert n == 1, name
    OUT.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = os.environ.get('E2E_ORIGIN',f'http://127.0.0.1:{server.server_port}')
    errors = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome')
            context = browser.new_context(permissions=['clipboard-read', 'clipboard-write'])
            page = context.new_page()
            page.set_default_timeout(6500)
            page.add_init_script('''window.__fixtureProviders=[{id:'uji',label:'AI simulasi',type:'chat',format:'openai',model:'uji',endpoint:'https://fixture.test/chat'}]''')
            calls = []
            page.on('pageerror', lambda e: errors.append(str(e)))

            def intercept(route):
                url = route.request.url.split('?')[0]
                if url.startswith(origin) and url.endswith('/db.js'):
                    route.fulfill(content_type='text/javascript', body=db)
                elif url.startswith(origin) and url.endswith('/credentials.js'):
                    route.fulfill(content_type='text/javascript', body=CREDENTIALS)
                elif url == 'https://fixture.test/chat':
                    calls.append(route.request.post_data_json)
                    result = {'ringkasan':{'teks':'Pasien melaporkan batuk selama tiga hari.', 'baris':[2,4]},
                              'keluhan_utama':{'teks':'Batuk', 'baris':['2']},
                              'riwayat_kesehatan':{'teks':'Perawat: Batuk?', 'baris':[2]},
                              'pk_pola_nutrisi':{'teks':'Jangan ganti koreksi', 'baris':[2]},
                              'pk_pola_eliminasi':{'teks':'Tidak bersumber', 'baris':[1]},
                              'tekanan_darah':{'teks':'122/70', 'baris':[2]}}
                    return route.fulfill(json={'choices':[{'message':{'content':json.dumps(result)}}]})
                elif url.startswith(origin):
                    route.continue_()
                else:
                    route.fulfill(content_type='text/javascript', body='')

            page.route('**/*', intercept)
            for width in (320, 390, 1024):
                page.set_viewport_size({'width': width, 'height': 844})
                page.goto(f'{origin}/#/bpjs')
                page.reload()
                page.locator('.bpjs-open').filter(has_text='Pasien Uji').click()
                paper = page.locator('.dok-paper')
                paper.wait_for()
                assert page.get_by_text('Pengkajian AI · AI fiktif', exact=False).count()==1
                page.get_by_text('Waktu transkripsi',exact=True).click()
                assert page.get_by_text('Tunggu hasil 2 detik',exact=False).is_visible()
                assert page.get_by_text('2 baris transkrip yang tersimpan ganda').count() == 1
                assert paper.get_by_text('Pasien: Batuk tiga minggu.', exact=True).count() == 1
                assert paper.locator('.dok-table').count() == 6
                assert 'Selamat sore' not in paper.inner_text()
                assert 'Keluhan · Batuk' in paper.inner_text()
                assert '[Baris 2] Batuk tiga minggu.' not in paper.inner_text()
                assert paper.locator('b').count() == 0, 'isi harus di-escape'
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), width
                page.screenshot(path=str(OUT / f'dokumen-{width}.png'), full_page=True)
            for width in (320, 390, 1024):
                page.set_viewport_size({'width': width, 'height': 844})
                page.get_by_role('tab', name='Pratinjau laporan perawat').click()
                report = page.locator('.lap-report')
                assert report.is_visible() and not page.locator('.dok-paper').is_visible()
                assert report.locator('.lap-sheet').count() == 9
                field = report.locator('[data-draft-key="pk_keluhan_utama"]')
                field.fill('Batuk diperiksa')
                assert field.inner_text() == 'Batuk diperiksa'
                assert report.locator('.lap-line').last.inner_text() == 'Pasien: Batuk tiga minggu.'
                assert page.locator('[data-export="docx"]').is_hidden()
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), width
                page.screenshot(path=str(OUT / f'laporan-{width}.png'), full_page=True)
                page.get_by_role('tab', name='Dokumen', exact=True).click()
            page.get_by_role('tab', name='Pratinjau laporan perawat').click()
            page.emulate_media(media='print')
            assert page.locator('.lap-report').is_visible() and not page.locator('.dok-paper').is_visible()
            page.emulate_media(media='screen')
            page.get_by_role('tab', name='Dokumen', exact=True).click()
            page.goto(f'{origin}/#/bpjs')
            page.reload()
            page.get_by_role('button', name='Lihat contoh laporan perawat').click()
            assert page.get_by_text('CONTOH dengan data fiktif.').is_visible()
            assert page.locator('.lap-sheet').count() == 9
            assert page.locator('[data-delete-detail]').count() == 0
            assert 'SIM-001' in page.locator('.lap-report').inner_text()
            assert 'Tidak disebutkan dalam percakapan.' not in page.locator('.lap-report').inner_text()
            page.set_viewport_size({'width': 390, 'height': 844})
            page.screenshot(path=str(OUT / 'laporan-contoh.png'), full_page=True)
            page.goto(f'{origin}/#/bpjs')
            page.reload()
            page.locator('.bpjs-open').filter(has_text='Pasien Uji').click()
            page.get_by_role('button', name='Salin Dokumen').click()
            copied = page.evaluate('navigator.clipboard.readText()').replace('\r\n', '\n')
            assert 'BAGIAN B. FORMAT ASUHAN KEPERAWATAN' in copied
            assert copied.count('Perawat: Keluhannya apa?') == 1
            assert 'a. Keluhan utama (dari percakapan): Batuk' in copied
            assert 'b. Tekanan darah: ________' in copied
            page.emulate_media(media='print')
            assert page.locator('.dok-paper').is_visible()
            assert not page.get_by_text('Asal data').is_visible()
            page.emulate_media(media='screen')
            page.reload()
            page.locator('.bpjs-open').filter(has_text='Simulasi Terpandu').click()
            page.get_by_role('tab',name='Pratinjau laporan perawat').click()
            assert page.locator('.lap-sheet').count() == 9
            text = page.locator('.lap-report').inner_text()
            assert 'Pertanyaan TTS' in text and 'Tenggorokan 4/10' in text and 'Mentah' not in text
            assert '118/76' not in text
            assert page.locator('[data-manual="ruangan"]').first.inner_text()=='Ruang lama'
            gap = page.locator('.review-gaps button').filter(has_text='pola nutrisi')
            gap.click()
            assert page.evaluate("document.activeElement.dataset.draftKey") == 'pk_pola_nutrisi'
            page.locator('[data-draft-key="pk_pola_nutrisi"]').fill('Makan dua kali sehari')
            assert gap.count()==0
            page.locator('[data-manual="tekanan_darah"]').fill('Nilai simulasi')
            page.locator('[data-table="evaluasi"] tbody tr td').nth(3).fill('Data contoh')
            page.locator('[data-manual="nama_pasien"]').first.fill('Nama koreksi')
            assert page.locator('[data-manual="nama_pasien"]').last.inner_text()=='Nama koreksi'
            page.locator('[data-draft-key="lokasi_dan_berat"]').fill('Lokasi diperiksa')
            page.locator('[data-draft-key="hasil_anamnesis"]').fill('Catatan simulasi')
            table = page.locator('[data-table="evaluasi"]')
            add = page.locator('.add-report-row').last
            add.click()
            table.get_by_role('button',name='Hapus baris 2').click()
            assert table.locator('tbody tr').count()==1
            add.click()
            table.locator('tbody tr').last.locator('td').nth(3).fill('Dihapus')
            add.click()
            table.locator('tbody tr').last.locator('td').nth(3).fill('Dipertahankan')
            page.once('dialog',lambda d:d.dismiss())
            table.get_by_role('button',name='Hapus baris 2').click()
            assert table.locator('tbody tr').count()==3
            page.once('dialog',lambda d:d.accept())
            table.get_by_role('button',name='Hapus baris 2').click()
            assert table.locator('tbody tr').count()==2 and 'Dipertahankan' in table.inner_text()
            page.locator('#draft-ai').click()
            assert not calls
            page.get_by_text('Kirim dan susun draf',exact=True).click()
            page.get_by_text('Terapkan pilihan ke draf',exact=True).click()
            assert page.locator('[data-draft-key="pk_keluhan_utama"]').inner_text()=='Batuk'
            assert 'Perawat: Batuk?' not in page.locator('.lap-report').inner_text()
            assert len(calls)==1 and 'Nilai simulasi' not in str(calls) and 'Nama koreksi' not in str(calls)
            assert 'Tidak bersumber' not in page.locator('.lap-report').inner_text()
            assert page.locator('[data-draft-key="ringkasan"]').inner_text()=='Pasien melaporkan batuk selama tiga hari.'
            assert 'SDKI' in str(calls) and 'ICD-10' in str(calls)
            page.get_by_text('Isian laporan tersimpan.',exact=True).wait_for()
            saved = page.evaluate('window.saved')
            review = saved['dokumentasi_terstruktur']['pk_tinjauan_web']
            assert review['rag']['sources']
            assert review['tekanan_darah']=='Nilai simulasi' and review['evaluasi'][0][3]=='Data contoh'
            assert len(review['evaluasi'])==2 and review['evaluasi'][1][3]=='Dipertahankan'
            assert review['corrections']['lokasi_dan_berat']=='Lokasi diperiksa'
            assert 'perbandingan' not in saved and 'alur_percakapan' not in saved
            page.locator('[data-manual="ruangan"]').first.fill('Pindah menu')
            page.get_by_role('button',name='Kembali',exact=True).first.click()
            page.locator('.bpjs-open').filter(has_text='Simulasi Terpandu').click()
            page.get_by_role('tab',name='Pratinjau laporan perawat').click()
            assert page.locator('[data-manual="tekanan_darah"]').inner_text()=='Nilai simulasi'
            assert 'Makan dua kali sehari' in page.locator('.lap-report').inner_text()
            assert gap.count()==0
            assert page.locator('[data-manual="ruangan"]').first.inner_text()=='Pindah menu'
            page.wait_for_function("window.saved.dokumentasi_terstruktur.pk_tinjauan_web.ruangan==='Pindah menu'")
            # Simulasi server setelah memori halaman dan cache lokal hilang.
            persisted = {**guided_doc, **page.evaluate('window.saved')}
            db = db.replace(json.dumps(guided_doc),json.dumps(persisted))
            page.evaluate('localStorage.clear(); sessionStorage.clear()')
            page.reload()
            page.locator('.bpjs-open').filter(has_text='Simulasi Terpandu').click()
            page.get_by_role('tab',name='Pratinjau laporan perawat').click()
            assert page.locator('[data-manual="ruangan"]').first.inner_text()=='Pindah menu'
            assert page.locator('[data-manual="tekanan_darah"]').inner_text()=='Nilai simulasi'
            page.evaluate('window.offlineTest=true')
            page.locator('[data-manual="ruangan"]').first.fill('Uji koneksi')
            page.locator('.review-status').filter(has_text='Belum tersimpan').wait_for()
            page.evaluate("window.offlineTest=false; window.dispatchEvent(new Event('online'))")
            page.get_by_text('Isian laporan tersimpan.',exact=True).wait_for()
            assert page.evaluate('window.saved.dokumentasi_terstruktur.pk_tinjauan_web.ruangan')=='Uji koneksi'
            page.set_viewport_size({'width':390,'height':844})
            page.screenshot(path=str(OUT / 'laporan-anamnesis.png'),full_page=True)
            browser.close()
    finally:
        server.shutdown()
    assert not errors, errors
    print(f'PASS dokumen: 320/390/1024, baris ganda, salin, cetak. Gambar: {OUT}')


if __name__ == '__main__':
    main()
