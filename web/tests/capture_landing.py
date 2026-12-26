"""Export real web views with fictional data only. No external requests or account."""
import json
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
from ui_smoke import ROOT, DB, CREDENTIALS, QuietHandler

OUTPUT = ROOT.parents[1] / 'landingpage/public/screens'
VIEWS = [('home', '.home-page'), ('bots', '.bots-page'),
         ('papan-komunikasi', '.pk-page'), ('bpjs', '.bpjs-open')]


def fixtures():
    people = ['Contoh A', 'Contoh B', 'Contoh C']
    sessions = [dict(id=f'example-{i}', pasien_nama=name, dokter_nama='Dokter Contoh',
                     status='siap_dikirim' if i == 0 else 'terkirim',
                     created_at=f'2026-12-1{3-i}T08:00:00Z') for i, name in enumerate(people)]
    return DB.replace('Andi Setiawan', 'Perawat Nisa').replace(
        'fetchNurseBpjsSessions = async () => []', 'fetchNurseBpjsSessions = async () => '+json.dumps(sessions))


def main():
    OUTPUT.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome')
            page = browser.new_page(viewport={'width': 390, 'height': 944}, device_scale_factor=1.5,
                                    timezone_id='Asia/Jakarta', reduced_motion='reduce')
            page.set_default_timeout(6500)
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))

            def local(route):
                url = route.request.url.split('?')[0]
                if not url.startswith(origin+'/'):
                    return route.fulfill(content_type='text/javascript', body='')
                if url == origin+'/db.js':
                    return route.fulfill(content_type='text/javascript', body=fixtures())
                if url == origin+'/credentials.js':
                    return route.fulfill(content_type='text/javascript', body=CREDENTIALS)
                route.continue_()

            page.route('**/*', local)
            for path, selector in VIEWS:
                page.goto(f'{origin}/#/{path}')
                page.locator(selector).first.wait_for()
                page.wait_for_load_state('networkidle')
                page.evaluate('Promise.all(Array.from(document.images, i=>i.decode()))')
                assert not errors, errors
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                if path == 'bots':
                    last = page.locator('.agent-card').last.bounding_box()
                    assert last['y']+last['height'] < page.locator('.web-nav').bounding_box()['y']
                file = OUTPUT / (path+'.jpg')
                page.screenshot(path=str(file), type='jpeg', quality=86, animations='disabled')
                print(file.name, file.stat().st_size)
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == '__main__':
    main()
