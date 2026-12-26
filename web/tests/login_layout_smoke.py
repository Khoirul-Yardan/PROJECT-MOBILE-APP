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
                page.set_viewport_size({'width': width, 'height': 844})
                page.goto(f'{origin}/?width={width}#/login')
                page.locator('#ob-login').wait_for()
                assert page.locator('#auth-form').is_hidden()
                assert page.locator('.nurse-intro li').count() == 3
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
                if width == 390:
                    page.wait_for_timeout(300)
                    page.screenshot(path=str(output / 'login-intro.png'), full_page=True)
                page.locator('#ob-login').click()
                page.locator('#email').wait_for()
                assert 'maskot-baca.webp' in page.locator('.nurse-mascot').evaluate('e=>getComputedStyle(e).backgroundImage')
                assert page.locator('#email').evaluate('(e)=>e!==document.activeElement')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
                page.locator('#back-intro').click()
                page.locator('#ob-register').click()
                assert page.locator('#submit').inner_text() == 'Buat akun'
                page.locator('#email').fill('fictional@example.test')
                page.locator('#password').fill('fictional-password')
                page.locator('#pw-toggle').click()
                assert page.locator('#password').get_attribute('type')=='text'
                page.locator('#submit').click()
                assert '@gmail.com' in page.locator('#error').inner_text()
                page.locator('#alternate').click()
                assert page.locator('#password').get_attribute('type')=='password'
                page.locator('#forgot').click()
                assert page.locator('#password').is_hidden()
                page.locator('#alternate').click()
            page.set_viewport_size({'width':390,'height':400})
            page.locator('#auth-form').wait_for()
            page.evaluate('document.body.classList.add("keyboard-open")')
            page.locator('#password').fill('fictional-password')
            page.locator('#submit').scroll_into_view_if_needed()
            assert page.locator('#submit').bounding_box()['y'] >= 0
            assert page.locator('#submit').bounding_box()['y'] + page.locator('#submit').bounding_box()['height'] <= 400
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert not errors, errors
            browser.close()
        print('PASS: welcome/login at 5 widths; recovery, login/register, validation, password visibility, back navigation; no live auth requests.')
    finally:
        server.shutdown()


if __name__ == '__main__':
    main()
