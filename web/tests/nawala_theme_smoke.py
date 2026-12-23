"""NAWALA theme layout and live theme switching using isolated fixtures."""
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
            page.goto(origin + '/#/home')
            # Jalankan skrip yang benar-benar disuntikkan oleh shell Android.
            shell = (output.parent / 'app/lib/screens/web_shell_screen.dart').read_text('utf8')
            observer = shell.split("_watchBackground = r'''", 1)[1].split("'''", 1)[0]
            page.evaluate("""() => {
                window.NativeBridge = {postMessage(raw) {
                    const msg = JSON.parse(raw)
                    if (msg.type === 'web_background') window.shellBackground = msg.payload.hex
                }}
            }""")
            page.evaluate(observer)
            for theme in ['medis', 'nawala']:
                for appearance in ['dark', 'light']:
                    page.evaluate('([t,a]) => { aiHubTheme.set(t); aiHubTheme.setAppearance(a) }', [theme, appearance])
                    assert page.evaluate("""() => {
                        const probe = document.createElement('div')
                        probe.style.backgroundColor = window.shellBackground
                        return probe.style.backgroundColor === getComputedStyle(document.body).backgroundColor
                    }"""), (theme, appearance)
            page.evaluate("() => localStorage.removeItem('nawala.theme.' + document.documentElement.dataset.workspace)")
            for mode in ['umum', 'medis']:
                page.evaluate('(mode)=>localStorage.setItem("nawala.workspace_mode",mode)', mode)
                for width in [320,360,390,768,1280]:
                    page.set_viewport_size({'width': width, 'height': 844})
                    for route,selector in [('home','.home-greeting'),('settings','.page-intro'),('chat','.chat-welcome'),('bots','.page-intro')]:
                        if mode == 'umum' and route == 'bots': continue
                        page.goto(origin + f'/?case={mode}-{width}-{route}#/' + route)
                        page.locator(selector).wait_for()
                        mascot=page.locator(selector+' > .nawala-companion').first
                        assert mascot.is_visible(), (mode,width,route)
                        nav_icon=page.locator('.web-nav [data-nawala-icon]').first
                        assert nav_icon.evaluate('(e)=>getComputedStyle(e).backgroundImage') == 'none'
                        assert nav_icon.locator(':scope > *').first.evaluate('(e)=>getComputedStyle(e).visibility') == 'visible'
                        for button in page.locator('.web-nav button').all():
                            assert button.bounding_box()['height'] >= 44
                            assert button.locator('span').last.evaluate('(e)=>e.scrollWidth<=e.clientWidth+1'), (mode,width,route,'menu label clipped')
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (mode,width,route)
                        if route=='home':
                            assert page.locator('.home-brand .wordmark').evaluate('''e=>{
                                const r=e.getBoundingClientRect()
                                const tools=document.querySelector('.home-page .topbar > .row').getBoundingClientRect()
                                return r.height < parseFloat(getComputedStyle(e).fontSize)*1.5 &&
                                    r.right <= tools.left && e.scrollWidth <= e.clientWidth+1
                            }'''), (mode,width,'NAWALA harus utuh di samping tombol')
                            text=page.locator('.home-greeting > div').bounding_box()
                            art=mascot.bounding_box()
                            assert text['x']+text['width']<=art['x'], 'mascot never overlaps user name'
                            action=page.locator('#home-actions > button.card').first
                            assert action.locator(':scope > div').bounding_box()['width'] >= action.bounding_box()['width']-90, 'primary action uses available width'
                        expected = 'medis' if mode == 'medis' else 'nawala'
                        assert expected in mascot.evaluate('(e)=>getComputedStyle(e).backgroundImage')
                        for theme in ['nawala','medis']:
                            page.evaluate('(t)=>window.aiHubTheme.set(t)',theme)
                            assert expected in mascot.evaluate('(e)=>getComputedStyle(e).backgroundImage')
                        page.evaluate('(t)=>window.aiHubTheme.set(t)',expected)
                        page.wait_for_load_state('networkidle')
                        if width in [390,1280]:
                            page.screenshot(path=str(output/f'theme-nawala-{mode}-{route}-{width}.png'), full_page=True, animations='disabled')
            page.set_viewport_size({'width': 360, 'height': 800})
            page.goto(origin+'/?rotation#/home')
            page.locator('#quick-papan').wait_for()
            for width,height in [(360,800),(800,360),(640,320),(320,640)]:
                page.set_viewport_size({'width':width,'height':height})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                assert page.locator('.home-brand').bounding_box()['y'] < 24
                assert page.locator('.web-nav button').evaluate_all(
                    'items => items.every(b => b.scrollWidth <= b.clientWidth+1 && b.clientHeight >= 44)')
                page.screenshot(path=str(output/f'rotation-{width}.png'), animations='disabled')
            page.set_viewport_size({'width':1280, 'height':844})
            page.goto(origin+'/#/settings')
            page.locator('[data-choice="medis"]').click()
            assert page.locator('.page-intro .nawala-companion').is_visible()
            page.locator('[data-choice="nawala"]').click()
            page.reload()
            assert page.locator('[data-choice="nawala"]').get_attribute('aria-pressed')=='true'
            for destination in ['home','bots','bpjs','chat','settings']:
                page.locator(f'.web-nav [data-path="/{destination}"]').click()
                page.wait_for_url(f'**/#/{destination}')
                assert page.locator(f'.web-nav [data-path="/{destination}"]').get_attribute('aria-current')=='page'
            assert not errors,errors
            browser.close()
        print('PASS: NAWALA companions follow workspace across themes at 5 widths, theme preference persists.')
    finally:
        server.shutdown()


if __name__ == '__main__':
    main()
