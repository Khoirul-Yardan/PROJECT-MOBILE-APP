"""Check gallery controls, motion and scroll stability on the running landing page."""
import os
from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome')
        page = browser.new_page()
        page.set_default_timeout(5500)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(os.getenv('LANDING_URL', 'http://localhost:8096/'))
        page.wait_for_function("document.getElementById('guide').dataset.section")
        for width, height in [(320,568),(390,844),(844,390),(768,1024),(1280,900)]:
            page.set_viewport_size(dict(width=width, height=height))
            page.evaluate("document.querySelector('#tampilan').scrollIntoView({behavior:'instant'})")
            page.wait_for_timeout(350)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), width
            assert page.locator('.screen-card').count()==4
            page.wait_for_function("Array.from(document.querySelectorAll('.screen-card img')).every(i=>i.naturalWidth===585)")
            page.locator('.screen-card').first.scroll_into_view_if_needed()
            start = page.evaluate('scrollY')
            page.locator('.screen-card').first.click()
            page.wait_for_timeout(600)
            assert page.locator('#screen-name').inner_text()=='Beranda'
            for label in ['Bot Perawat','Papan Komunikasi','Dokumentasi','Beranda']:
                page.locator('[data-offset="1"]').click()
                assert page.locator('#screen-name').inner_text()==label
                assert page.locator('.screen-full').evaluate('el=>el.scrollTop===0')
            page.keyboard.press('ArrowLeft')
            assert page.locator('#screen-name').inner_text()=='Dokumentasi'
            page.keyboard.press('Escape')
            page.wait_for_timeout(300)
            assert not page.locator('#screen-viewer').is_visible()
            assert page.locator('#guide').is_visible()
            assert abs(start-page.evaluate('scrollY'))<2, (width,start,page.evaluate('scrollY'))
            if width<=850:
                page.evaluate("document.querySelector('[data-guide-target=fitur-ai]').scrollIntoView({behavior:'instant',block:'center'})")
                page.wait_for_timeout(400)
                start = page.evaluate('scrollY')
                page.locator('[data-guide-target=fitur-ai]').click()
                page.wait_for_timeout(650)
                assert abs(start-page.evaluate('scrollY'))<2, (width,'audio moved page')
                page.evaluate("document.querySelector('#guide-play').click()")
        assert not errors, errors
        browser.close()
        print('PASS: gallery, keyboard navigation, stable scroll after preview and narration, five viewport sizes.')


if __name__ == '__main__':
    main()
