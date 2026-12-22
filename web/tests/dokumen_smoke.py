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
DOC = {'session_id': 's1', 'perbandingan': {},
       'dokumentasi_terstruktur': {'ringkasan': 'Batuk tiga minggu <b>', 'pk_keluhan_utama': 'Batuk',
                                   'pk_data_subjektif': '- Batuk'},
       'alur_percakapan': [{'speaker': s, 'text': t, 'offset': str(o)} for s, t, o in LINES]}
ROWS = [{'session_id': 's1', 'speaker': s, 'text_segment': t, 'timestamp_offset_ms': o, 'created_at': c}
        for s, t, o in LINES for c in ('1', '2')]


def main():
    db = DB
    for name, value in (('fetchNurseBpjsSessions', [SESSION]), ('fetchAllBpjsDocuments', [DOC]),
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
            page.on('pageerror', lambda e: errors.append(str(e)))

            def intercept(route):
                url = route.request.url.split('?')[0]
                if url.startswith(origin) and url.endswith('/db.js'):
                    route.fulfill(content_type='text/javascript', body=db)
                elif url.startswith(origin) and url.endswith('/credentials.js'):
                    route.fulfill(content_type='text/javascript', body=CREDENTIALS)
                elif url.startswith(origin):
                    route.continue_()
                else:
                    route.fulfill(content_type='text/javascript', body='')

            page.route('**/*', intercept)
            for width in (320, 390, 1024):
                page.set_viewport_size({'width': width, 'height': 844})
                page.goto(f'{origin}/#/bpjs')
                page.reload()
                page.locator('.bpjs-open').click()
                paper = page.locator('.dok-paper')
                paper.wait_for()
                assert page.get_by_text('2 baris transkrip yang tersimpan ganda').count() == 1
                assert paper.get_by_text('Pasien: Batuk tiga minggu.', exact=True).count() == 1
                assert paper.locator('.dok-table').count() == 6
                assert '[Baris 2] Batuk tiga minggu.' in paper.inner_text()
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
            page.locator('.bpjs-open').click()
            page.get_by_role('button', name='Salin Dokumen').click()
            copied = page.evaluate('navigator.clipboard.readText()').replace('\r\n', '\n')
            assert 'BAGIAN B. FORMAT ASUHAN KEPERAWATAN' in copied
            assert copied.count('Perawat: Keluhannya apa?') == 1
            assert 'a. Keluhan utama (dari percakapan): Batuk' in copied
            assert 'b. Tekanan darah: ________' in copied
            page.emulate_media(media='print')
            assert page.locator('.dok-paper').is_visible()
            assert not page.get_by_text('Asal data').is_visible()
            browser.close()
    finally:
        server.shutdown()
    assert not errors, errors
    print(f'PASS dokumen: 320/390/1024, baris ganda, salin, cetak. Gambar: {OUT}')


if __name__ == '__main__':
    main()
