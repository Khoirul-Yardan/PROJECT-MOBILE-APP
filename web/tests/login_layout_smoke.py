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
                page.goto(origin + '/#/login')
                page.locator('#ob-next').wait_for()
                assert page.locator('#landing-section').is_visible()
                assert not page.locator('#auth-form').is_visible()
                assert page.locator('#email').evaluate('(e)=>e!==document.activeElement'), 'do not open keyboard on arrival'
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
                assert page.locator('.nw-welcome').is_visible() == (width >= 900)
                page.wait_for_function('document.querySelector(".nw-mascot").complete && document.querySelector(".nw-mascot").naturalWidth > 0')
                if width < 900:
                    assert page.locator('.nw-ob-top').evaluate('(e)=>getComputedStyle(e).backgroundColor') == 'rgba(0, 0, 0, 0)'
                page.screenshot(path=str(output/f'welcome-{width}.png'), full_page=True)
                page.locator('#ob-next').click()
                assert page.locator('[aria-current="step"]').get_attribute('data-dot') == '1'
                page.wait_for_function('document.querySelector(".nw-mascot").complete && document.querySelector(".nw-mascot").naturalWidth > 0')
                assert 'medis-hero' in page.locator('.nw-mascot').get_attribute('src')
                assert 'medis-emblem' in page.locator('.nw-ob-brand img').get_attribute('src')
                page.screenshot(path=str(output/f'welcome-voice-{width}.png'), full_page=True)
                page.locator('#ob-next').click()
                assert page.locator('[aria-current="step"]').get_attribute('data-dot') == '2'
                page.screenshot(path=str(output/f'welcome-modes-{width}.png'), full_page=True)
                page.locator('#ob-next').click()
                assert page.locator('#tab-register').get_attribute('aria-pressed') == 'true'
                page.locator('#back-landing').click()
                page.locator('#ob-login').click()
                assert page.locator('#auth-form').is_visible()
                assert not page.locator('#landing-section').is_visible()
                page.locator('#tab-register').click()
                assert page.locator('#password').get_attribute('autocomplete') == 'new-password'
                page.locator('#submit').click()
                assert page.locator('#error').is_visible()
                assert page.locator('#email').get_attribute('aria-invalid') == 'true'
                page.locator('#tab-login').click()
                page.locator('#email').fill('fictional@example.test')
                page.locator('#email').press('Enter')
                assert page.locator('#password').evaluate('(e)=>e===document.activeElement')
                page.locator('#password').fill('fictional-password')
                page.locator('#pw-toggle').click()
                assert page.locator('#password').get_attribute('type') == 'text'
                assert page.locator('#pw-toggle').get_attribute('aria-label') == 'Sembunyikan kata sandi'
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
                page.screenshot(path=str(output/f'login-{width}.png'), full_page=True)
                page.locator('#back-landing').click()
                assert page.locator('#ob-next').is_visible()
                page.reload()
            page.set_viewport_size({'width':390,'height':400})
            page.locator('#ob-skip').click()
            page.locator('#auth-form').wait_for()
            page.evaluate('document.body.classList.add("keyboard-open")')
            page.locator('#password').fill('fictional-password')
            page.locator('#submit').scroll_into_view_if_needed()
            assert page.locator('#submit').bounding_box()['y'] >= 0
            assert page.locator('#submit').bounding_box()['y'] + page.locator('#submit').bounding_box()['height'] <= 400
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert not errors, errors
            browser.close()
        print('PASS: welcome/login at 5 widths; slides, login/register, validation, password visibility, back navigation; no live auth requests.')
    finally:
        server.shutdown()


if __name__ == '__main__':
    main()
