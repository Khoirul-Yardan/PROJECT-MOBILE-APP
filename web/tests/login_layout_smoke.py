"""Exercise the welcome/login layout with isolated authentication fixtures."""
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from playwright.sync_api import sync_playwright
from ui_smoke import ROOT, DB, CREDENTIALS, QuietHandler


def main():
    output = Path(__file__).resolve().parents[2] / '.work-landing-review'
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
                if url.startswith(origin) and url.endswith('/db.js'):
                    route.fulfill(content_type='text/javascript', body=DB)
                elif url.startswith(origin) and url.endswith('/credentials.js'):
                    route.fulfill(content_type='text/javascript', body=CREDENTIALS)
                elif url.startswith(origin):
                    route.continue_()
                else:
                    route.fulfill(content_type='text/javascript', body='')

            page.route('**/*', intercept)
            for width in [320,390,768,1024,1440]:
                page.set_viewport_size({'width': width, 'height': 900})
                page.goto(origin + '/#/login')
                page.locator('#ob-next').wait_for()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
                assert page.locator('.nw-welcome').is_visible() == (width >= 900)
                page.screenshot(path=str(output/f'welcome-{width}.png'), full_page=True)
                page.locator('#ob-next').click()
                assert page.locator('[aria-current="step"]').get_attribute('data-dot') == '1'
                page.locator('#ob-login').click()
                assert page.locator('#auth-form').is_visible()
                assert not page.locator('#landing-section').is_visible()
                page.locator('#tab-register').click()
                assert page.locator('#password').get_attribute('autocomplete') == 'new-password'
                page.locator('#submit').click()
                assert page.locator('#error').is_visible()
                page.locator('#tab-login').click()
                page.locator('#password').fill('fictional-password')
                page.locator('#pw-toggle').click()
                assert page.locator('#password').get_attribute('type') == 'text'
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
                page.screenshot(path=str(output/f'login-{width}.png'), full_page=True)
                page.locator('#back-landing').click()
                assert page.locator('#ob-next').is_visible()
                page.reload()
            assert not errors, errors
            browser.close()
        print('PASS: welcome/login at 5 widths; slides, login/register, validation, password visibility, back navigation; no live auth requests.')
    finally:
        server.shutdown()


if __name__ == '__main__':
    main()
