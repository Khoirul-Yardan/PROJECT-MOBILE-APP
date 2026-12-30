"""New account setup: real browser layout with isolated auth fixtures."""
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
from home_tutorial_smoke import TUTORIAL_DB
from ui_smoke import ROOT, CREDENTIALS, QuietHandler


def main():
    output = ROOT.parents[1] / '.work-welcome-review'
    output.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome')
            page = browser.new_page()
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            def intercept(route):
                url = route.request.url
                if url.split('?')[0].endswith('/db.js'):
                    route.fulfill(content_type='text/javascript', body=TUTORIAL_DB)
                elif url.split('?')[0].endswith('/credentials.js'):
                    route.fulfill(content_type='text/javascript', body=CREDENTIALS)
                elif url.startswith(origin):
                    route.continue_()
                else:
                    route.fulfill(body='')
            page.route('**/*', intercept)
            page.goto(f'{origin}/#/login')
            page.locator('#ob-register').click()
            page.locator('#email').fill('layout.fixture@gmail.com')
            page.locator('#password').fill('fictional-test-password')
            page.locator('#submit').click()
            page.wait_for_url('**/#/welcome')
            for width, height in [(320,568),(390,844),(768,1024),(1280,844)]:
                page.set_viewport_size({'width':width,'height':height})
                page.locator('[data-exp="terbiasa"]').wait_for()
                assert not page.locator('[data-pick]').count()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.locator('[data-exp="terbiasa"]').click()
            page.locator('.home-page').wait_for()
            profile = page.evaluate('window.__workspaceUser.user_metadata')
            assert profile['preferred_workspace'] == 'medis' and profile['onboarded']
            assert profile['home_tutorial_done'] and 'workspace_request' not in profile
            assert not page.locator('#nw-home-tutorial').count()
            page.locator('.home-page [data-go="/bpjs"]').click()
            page.locator('.bpjs-review-page').wait_for()
            page.evaluate("window.__workspaceUser.app_metadata.workspace_mode = 'umum'")
            page.goto(origin + '/#/bots')
            page.locator('.settings-page').wait_for()
            assert not errors, errors
            browser.close()
        print('PASS: account setup, direct nurse access, 4 viewport widths, no overflow.')
    finally:
        server.shutdown()
        server.server_close()


if __name__ == '__main__':
    main()
