"""Uji pembuka tanpa suara dan pilihan gerak pada landing Docker."""
import os
from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel='chrome')
        page = browser.new_page(viewport={'width': 390, 'height': 844})
        errors, audio = [], []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('request', lambda request: audio.append(request.url) if '.mp3' in request.url else None)
        page.goto(os.getenv('LANDING_URL', 'http://localhost:8096'))
        captions = []
        for scene in range(4):
            page.wait_for_selector(f'.hero[data-scene="{scene}"]', timeout=6500)
            captions.append(page.locator('#guide-caption').inner_text())
            if scene == 1:
                page.locator('#guide-motion').click()
                progress = page.locator('.hero').get_attribute('style')
                page.wait_for_timeout(300)
                assert page.locator('.hero').get_attribute('style') == progress
                page.locator('#guide-motion').click()
        assert len(set(captions)) == 4
        assert not audio
        page.locator('#guide-play').click()
        page.wait_for_selector('.hero[data-scene="0"] #guide[data-speaking="true"]', timeout=4000)
        assert audio
        page.emulate_media(reduced_motion='reduce')
        page.reload()
        page.wait_for_selector('#guide[data-section="top"]')
        assert not page.locator('.hero').get_attribute('data-scene')
        assert not errors, errors
        browser.close()
        print('PASS: cerita otomatis, jeda, suara dari awal, dan pengurangan gerak.')


if __name__ == '__main__':
    main()
