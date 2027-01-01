"""Satu klik Mulai memutar tujuh materi dan membuka pilihan aplikasi."""
import os
from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome')
        page = browser.new_page(viewport={'width': 390, 'height': 844})
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.add_init_script("""const OriginalAudio = Audio;
          window.Audio = function() { return window.track = new OriginalAudio(); };
          window.visits = [];
          new MutationObserver(records => {
            for (const {target} of records) if (target.id === 'guide') visits.push(target.dataset.section);
          }).observe(document, {subtree:true,attributes:true,attributeFilter:['data-section']});
        """)
        page.goto(os.getenv('LANDING_URL', 'http://localhost:8090/'))
        expected = ['top','fitur-rekam','diarisasi','fitur-ai','cara-kerja','fitur-komunikasi','unduh']
        assert page.evaluate('track.paused && !track.src')
        page.locator('#start').click()
        for section in expected:
            page.wait_for_selector(f'#guide[data-section="{section}"]', timeout=5000)
            page.wait_for_function('!track.paused && track.duration > 0 && track.currentTime > 0')
            assert not page.locator('#resources').is_visible()
            page.evaluate('track.currentTime=track.duration-.25')
        page.wait_for_selector('#resources[open] #install', timeout=5000)
        assert page.evaluate('visits') == expected
        assert page.evaluate('track.ended && track.paused')
        assert page.locator('#install a[download="NAWALA-1.0.4.apk"]').is_visible()
        assert page.locator('#install a[href="/buka"]').is_visible()
        page.locator('.watch-again').click()
        page.wait_for_function("!track.paused && track.src.includes('sapa-')")
        assert not page.locator('#resources').is_visible()
        page.reload()
        assert page.locator('#welcome').is_visible()
        page.locator('#start').click()
        assert page.locator('#guide').get_attribute('data-section')=='top'
        print('PASS narasi beruntun, popup unduh dan web, putar ulang')
        assert not errors, errors
        browser.close()


if __name__ == '__main__':
    main()
