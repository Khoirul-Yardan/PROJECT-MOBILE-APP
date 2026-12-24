"""Playwright smoke tests for the first-time Home tutorial and frame-by-frame mascot guide."""
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from ui_smoke import ROOT, DB, CREDENTIALS, QuietHandler

TUTORIAL_DB = DB.replace(
    "export const signUpWithEmail = signInWithEmail;",
    """export const signUpWithEmail = async (email, password, metadata) => {
  const user = { id: 'new-user-1', email, app_metadata: { workspace_mode: 'umum' }, user_metadata: metadata };
  window.__workspaceUser = user;
  return { data: { session: { user }, user }, error: null };
};""",
)


def assert_card_in_viewport(page, width, height, label):
    box = page.locator('#nw-tut-card').bounding_box()
    assert box is not None, f'{label}: missing card'
    assert box['x'] >= 0 and box['x'] + box['width'] <= width + 1, (label, width, box)
    assert box['y'] >= 0 and box['y'] + box['height'] <= height + 1, (label, height, box)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (label, width, 'overflow')


def main():
    out = ROOT.parents[1] / '.work-tutorial-review'
    out.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    errors = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome')
            page = browser.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
            page.on('pageerror', lambda e: errors.append(str(e)))

            def intercept(route):
                url = route.request.url
                if url.startswith(origin) and url.split('?')[0].endswith('/db.js'):
                    route.fulfill(content_type='text/javascript', body=TUTORIAL_DB)
                elif url.startswith(origin) and url.split('?')[0].endswith('/credentials.js'):
                    route.fulfill(content_type='text/javascript', body=CREDENTIALS)
                elif url.startswith(origin):
                    route.continue_()
                else:
                    route.fulfill(content_type='text/javascript', body='')

            page.route('**/*', intercept)

            # 1. Simulate brand-new account registration -> /welcome -> /home auto-starts tutorial
            page.goto(f'{origin}/#/login')
            page.locator('#ob-login').click()
            page.locator('#tab-register').click()
            page.locator('#email').fill('perawat.baru@example.test')
            page.locator('#password').fill('rahasia123')
            page.locator('#submit').click()
            page.wait_for_url('**/#/welcome')
            assert page.evaluate('window.__workspaceUser.user_metadata.onboarded === false')
            page.evaluate("location.hash = '/home'")
            page.wait_for_url('**/#/welcome')
            page.locator('[data-pick="medis"]').click()
            page.locator('[data-exp="pemula"]').click()
            page.wait_for_url('**/#/home', timeout=10000)

            page.locator('#nw-home-tutorial').wait_for()
            account = page.evaluate('window.__workspaceUser')
            assert account['user_metadata']['preferred_workspace'] == 'medis'
            assert account['user_metadata']['workspace_request']['mode'] == 'medis'
            assert account['app_metadata']['workspace_mode'] == 'umum'
            assert 'Akses Medis menunggu' in page.locator('.home-page').inner_text()
            assert 'LANGKAH 1 DARI 6' in page.locator('#nw-tut-step').inner_text()
            assert page.locator('#nw-tut-sprite').get_attribute('data-anim') == 'menyapa'
            assert 'nw-guide-frames' in page.locator('#nw-tut-sprite').evaluate('e => getComputedStyle(e).animationName')
            assert 'steps(1' in page.locator('#nw-tut-sprite').evaluate('e => getComputedStyle(e).animationTimingFunction')
            assert not page.locator('#nw-tut-note').is_hidden(), 'Pending medis notice should show in step 1'

            # Verify spritesheet image actually loads cleanly
            sheet_ok = page.evaluate('''() => new Promise((res) => {
              const img = new Image();
              img.onload = () => res(img.naturalWidth === 2688 && img.naturalHeight === 1512);
              img.onerror = () => res(false);
              img.src = 'assets/nawala-mascot-source.jpg';
            })''')
            assert sheet_ok, 'Original mascot sheet failed to load or wrong dimensions'

            page.screenshot(path=str(out / 'tut-mobile-step1-menyapa.png'))

            # Step through all 6 steps and check each animation row
            seen_anims = [page.locator('#nw-tut-sprite').get_attribute('data-anim')]
            for expected_step in range(2, 7):
                page.locator('#nw-tut-next').click()
                page.wait_for_function('(n) => document.getElementById("nw-tut-step").textContent.includes(`LANGKAH ${n} DARI`)', arg=expected_step)
                page.wait_for_timeout(260)
                seen_anims.append(page.locator('#nw-tut-sprite').get_attribute('data-anim'))
                expected_path = ['/home', '/chat', '/history', '/settings', '/vpn', '/home'][expected_step - 1]
                assert page.evaluate('location.hash') == '#' + expected_path
                assert_card_in_viewport(page, 390, 844, f'umum-step-{expected_step}')
                card_box = page.locator('#nw-tut-card').bounding_box()
                spot_box = page.locator('#nw-tut-spot').bounding_box()
                overlap_x = min(card_box['x'] + card_box['width'], spot_box['x'] + spot_box['width']) - max(card_box['x'], spot_box['x'])
                overlap_y = min(card_box['y'] + card_box['height'], spot_box['y'] + spot_box['height']) - max(card_box['y'], spot_box['y'])
                assert not (overlap_x > 2 and overlap_y > 2), (f'umum-step-{expected_step} card overlaps spotlight', card_box, spot_box)
                if expected_step in (2, 4, 6):
                    page.screenshot(path=str(out / f'tut-mobile-step{expected_step}.png'))
            assert seen_anims == ['menyapa', 'menunjuk', 'berpikir', 'menunjuk', 'berpikir', 'berhasil'], seen_anims

            # Test motion pause button
            page.locator('#nw-tut-motion').click()
            assert page.locator('#nw-home-tutorial.is-motion-paused').count() == 1
            assert page.locator('#nw-tut-sprite').evaluate('e => getComputedStyle(e).animationName') == 'none'
            page.locator('#nw-tut-motion').click()
            assert 'nw-guide-frames' in page.locator('#nw-tut-sprite').evaluate('e => getComputedStyle(e).animationName')

            # Finish tutorial -> reloading /home must NOT re-open tutorial
            page.locator('#nw-tut-next').click()
            page.locator('#nw-home-tutorial').wait_for(state='detached')
            page.reload()
            page.locator('.home-page').wait_for()
            page.wait_for_timeout(150)
            assert page.locator('#nw-home-tutorial').count() == 0, 'Completed tutorial must not auto-open on reload'

            # Replay via Settings -> Panduan Beranda
            page.goto(f'{origin}/#/settings')
            page.locator('.settings-page').wait_for()
            page.get_by_role('button', name='Panduan Beranda', exact=False).click()
            page.locator('#nw-home-tutorial').wait_for()
            page.keyboard.press('ArrowRight')
            page.wait_for_function('document.getElementById("nw-tut-step").textContent.includes("LANGKAH 2 DARI")')
            assert 'LANGKAH 2 DARI 6' in page.locator('#nw-tut-step').inner_text()
            page.keyboard.press('Escape')
            page.locator('#nw-home-tutorial').wait_for(state='detached')

            # Test Medis mode across 4 viewport sizes
            page.evaluate('localStorage.setItem("nawala.workspace_mode", "medis"); if (window.__workspaceUser) window.__workspaceUser.app_metadata.workspace_mode = "medis";')
            page.goto(f'{origin}/#/home')
            page.reload()
            page.locator('.home-page').wait_for()
            page.locator('#home-tutorial-btn').click()
            page.locator('#nw-home-tutorial').wait_for()
            assert 'Ruang Medis' in page.locator('#nw-tut-title').inner_text()

            for w, h in [(320, 568), (390, 844), (768, 1024), (1280, 844)]:
                page.set_viewport_size({'width': w, 'height': h})
                page.wait_for_timeout(100)
                label = page.locator('.web-nav [data-path="/bpjs"] span:last-child')
                assert label.evaluate('e => e.scrollWidth <= e.clientWidth + 1'), (w, 'Dokumentasi overflow')
                assert label.evaluate('e => e.getBoundingClientRect().height < 24'), (w, 'Dokumentasi wraps')
                for step_idx in range(1, 7):
                    if step_idx > 1:
                        page.locator('#nw-tut-next').click()
                    page.wait_for_timeout(260)
                    assert_card_in_viewport(page, w, h, f'medis-{w}x{h}-s{step_idx}')
                    if w == 1280 and step_idx in (2, 4):
                        page.screenshot(path=str(out / f'tut-desktop-s{step_idx}.png'))
                    if w == 320 and step_idx == 1:
                        page.screenshot(path=str(out / 'tut-320-s1.png'))
                # Reset back to step 1 for next viewport
                for _ in range(5):
                    page.locator('#nw-tut-prev').click()
                    page.wait_for_timeout(260)

            # Reduced motion media emulation
            page.emulate_media(reduced_motion='reduce')
            page.wait_for_timeout(50)
            assert page.locator('#nw-tut-sprite').evaluate('e => getComputedStyle(e).animationName') == 'none'
            assert page.locator('#nw-tut-motion').is_disabled()

            # A rejected native connection must restore the button and allow retry.
            page.keyboard.press('Escape')
            page.evaluate('''async () => {
              const { Native } = await import('/bridge.js');
              Native.getVpnConfig = async () => ({ protocol:'WireGuard', endpoint:'vpn.example.invalid:51820' });
              Native.vpnConnect = async () => { throw new Error('fixture connection failure'); };
            }''')
            page.goto(f'{origin}/#/vpn')
            page.locator('#connect-btn').click()
            page.wait_for_function('!document.getElementById("connect-btn").disabled')
            assert page.locator('#connect-btn').inner_text() == 'Hubungkan VPN'
            assert page.locator('#status-text').inner_text() == 'Belum terhubung'

            assert not errors, errors
            browser.close()
        print('PASS: new-account auto tutorial, 48-frame mascot animations, replay via button & settings, 4 viewport sizes, keyboard nav, reduced motion.')
    finally:
        server.shutdown()
        server.server_close()


if __name__ == '__main__':
    main()
