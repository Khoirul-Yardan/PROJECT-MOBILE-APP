"""Navigasi satu panggung, gestur sentuh, dan properti tiap materi."""
import os
from playwright.sync_api import sync_playwright

URL = os.getenv('LANDING_URL', 'http://localhost:8096/')


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome')
        page = browser.new_page(has_touch=True, viewport=dict(width=390, height=844))
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(URL)
        page.set_default_timeout(6000)
        stage = page.locator('#guide')
        for width, height in [(390,844), (320,568), (844,390), (768,1024), (1366,768)]:
            page.set_viewport_size(dict(width=width,height=height))
            for i, item in enumerate(['hello','mic','water','phone','notes','check','phone']):
                page.locator('nav a').nth(i).click()
                assert stage.get_attribute('data-item') == item
                assert page.locator('.guide-sprite').bounding_box()['width'] > 75, (width,item)
                if i:
                    assert page.locator(f'.props [data-item="{item}"]').is_visible()
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth && document.documentElement.scrollHeight<=innerHeight+2'), (width,item)
        page.locator('#guide-next').click()
        page.mouse.move(400,300)
        for _ in range(4):
            page.mouse.wheel(0,110)
        page.wait_for_timeout(350)
        assert stage.get_attribute('data-item') == 'mic'
        page.keyboard.press('ArrowLeft')
        page.set_viewport_size(dict(width=390,height=844))
        cdp = page.context.new_cdp_session(page)
        for x,y,expected in [(180,220,'mic'),(50,440,'water'),(340,440,'mic')]:
            for kind, points in [('touchStart',[dict(x=180,y=440)]), ('touchMove',[dict(x=x,y=y)]), ('touchEnd',[])]:
                cdp.send('Input.dispatchTouchEvent',dict(type=kind,touchPoints=points))
            page.wait_for_timeout(300)
            assert stage.get_attribute('data-item') == expected
        page.locator('nav a').nth(2).click()
        page.locator('[data-help]').click()
        assert 'panggil suster' in page.locator('.balloon').inner_text()
        page.locator('[data-water]').click()
        assert stage.get_attribute('data-item') == 'water'
        page.locator('nav a').nth(5).click()
        page.locator('.example button').last.click()
        assert page.locator('#step-count').inner_text() == '3 dari 3'
        page.keyboard.press('Escape')
        page.locator('#guide-next').click()
        assert '.apk?v=' in page.locator('.apk').get_attribute('href')
        page.locator('[data-panel=install]').click()
        assert page.locator('.install-help').is_visible()
        page.keyboard.press('Escape')
        for i, label in enumerate(['Bot BPJS','Papan Komunikasi','Anamnesis Terpandu'],1):
            page.locator('nav a').nth(i).click()
            page.locator('.try-demo').click()
            page.locator('#guide-motion').click()
            assert page.locator('.device .target').inner_text() == label
            assert page.locator('.finger').is_visible()
            assert page.locator('.actor').is_visible()
            assert page.locator('#guide-character').bounding_box()['x'] >= 0
            page.locator('#guide-motion').click()
            page.wait_for_function("document.querySelector('#guide-status').textContent.startsWith('Contoh 2')")
            assert page.locator('.finger').is_visible()
        page.locator('nav a').last.click()
        page.locator('.try-demo').click()
        page.locator('.try-demo').click()
        assert page.locator('#resources[open] #install').is_visible()
        page.locator('.watch-again').click()
        assert stage.get_attribute('data-section') == 'top'
        assert not errors, errors
        browser.close()
        print('PASS: 7 adegan, 5 ukuran, swipe, wheel, keyboard, contoh, dan instalasi.')


if __name__ == '__main__':
    main()
