"""Navigasi satu panggung, gestur sentuh, dan properti tiap materi."""
import os
from playwright.sync_api import sync_playwright

URL = os.getenv('LANDING_URL', 'http://localhost:8090/')


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome')
        page = browser.new_page(has_touch=True, viewport=dict(width=390, height=844))
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(URL+'#unduh')
        assert page.locator('#welcome').is_visible()
        page.emulate_media(reduced_motion='reduce')
        for width, height in [(320,568), (640,320), (1366,768), (390,844)]:
            page.set_viewport_size(dict(width=width, height=height))
            assert page.locator('#welcome').evaluate("""dialog =>
                dialog.scrollWidth <= dialog.clientWidth &&
                dialog.scrollHeight <= dialog.clientHeight &&
                !dialog.getAnimations({subtree:true}).length""")
            assert page.locator('#start').bounding_box()['y'] > 0
        page.emulate_media(reduced_motion='no-preference')
        assert not page.locator('#guide').get_attribute('data-section')
        page.locator('#start').click()
        assert page.locator('#previous').is_disabled()
        assert page.locator('#guide').get_attribute('data-section')=='top'
        def choose(i):
            if page.locator('#chapters').is_visible():
                page.select_option('#chapters',str(i))
            else:
                page.locator('nav a').nth(i).click()
        page.set_default_timeout(15000)
        stage = page.locator('#guide')
        for width, height in [(390,844), (320,568), (844,390), (768,1024), (1366,768)]:
            page.set_viewport_size(dict(width=width,height=height))
            for i, item in enumerate(['hello','mic','notes','notes','check','water','phone']):
                choose(i)
                assert stage.get_attribute('data-item') == item
                if i != 2:  # Di layar pendek transkrip memenuhi panggung.
                    page.wait_for_function("document.querySelector('.guide-sprite').getBoundingClientRect().width > 75")
                if i == 2:
                    assert page.locator('.diarization').is_visible()
                    assert page.locator('.turn').count() == 4
                elif i and i != 5:
                    assert page.locator(f'.props [data-item="{item}"]').is_visible()
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth && document.documentElement.scrollHeight<=innerHeight+2'), (width,item)
        page.locator('#guide-next').click()
        page.mouse.move(400,300)
        for _ in range(4):
            page.mouse.wheel(0,110)
        page.wait_for_timeout(350)
        assert stage.get_attribute('data-item') == 'hello'
        page.locator('#guide-next').click()
        assert stage.get_attribute('data-item') == 'mic'
        page.locator('#previous').click()
        page.set_viewport_size(dict(width=390,height=844))
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(os.getenv('TEMP','.'),'nawala-landing-mobile.png'))
        cdp = page.context.new_cdp_session(page)
        for x,y in [(180,220),(50,440),(340,440)]:
            for kind, points in [('touchStart',[dict(x=180,y=440)]), ('touchMove',[dict(x=x,y=y)]), ('touchEnd',[])]:
                cdp.send('Input.dispatchTouchEvent',dict(type=kind,touchPoints=points))
            page.wait_for_timeout(300)
            assert stage.get_attribute('data-item') == 'hello'
        choose(5)
        assert page.locator('.patient-board').is_visible()
        assert not page.locator('.nurse-arm').is_visible()
        assert not page.locator('.demo,.finger,.try-demo').count()
        choose(4)
        page.locator('.example button').last.click()
        assert page.locator('#step-count').inner_text() == '3 dari 3'
        page.keyboard.press('Escape')
        choose(6)
        assert '.apk?v=' in page.locator('.apk').get_attribute('href')
        page.locator('[data-panel=install]').click()
        assert page.locator('.install-help').is_visible()
        page.keyboard.press('Escape')
        for i, label in enumerate(['Bot Dokumentasi Anamnesis','Transkrip dan diarisasi','Draf dokumen','Dari perawat ke dokter','Papan Komunikasi'],1):
            choose(i)
            assert label.lower() in page.locator('h1').inner_text().lower()
        page.locator('.gallery-link').click()
        assert page.locator('#resources[open] .screen-gallery').is_visible()
        assert not errors, errors
        browser.close()
        print('PASS: 7 adegan, 5 ukuran, swipe, wheel, keyboard, contoh, dan instalasi.')


if __name__ == '__main__':
    main()
