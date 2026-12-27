"""Putar cerita lengkap dengan navigasi manual, senyap dan dengan narasi."""
import os
from playwright.sync_api import sync_playwright


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', args=['--autoplay-policy=no-user-gesture-required'])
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
        page.goto(os.getenv('LANDING_URL', 'http://localhost:8096/'))
        expected = ['top','fitur-rekam','diarisasi','fitur-ai','cara-kerja','fitur-komunikasi','unduh']
        assert page.evaluate('track.paused && !track.src')
        page.locator('#start').click()
        for i, section in enumerate(expected):
            assert page.locator('#guide').get_attribute('data-section') == section
            page.wait_for_function('!track.paused && track.duration > 0 && track.currentTime > 0')
            page.evaluate('track.currentTime=track.duration-.15')
            page.wait_for_function("document.querySelector('#guide').dataset.speaking==='false'")
            assert page.locator('#guide').get_attribute('data-section') == section
            assert not page.locator('#resources').is_visible()
            if i < len(expected)-1:
                page.locator('#guide-next').click()
        assert page.evaluate('visits') == expected
        page.locator('[data-panel=install]').click()
        assert page.locator('#resources[open] #install').is_visible()
        page.reload()
        assert page.locator('#welcome').is_visible()
        page.locator('#start').click()
        assert page.locator('#guide').get_attribute('data-section')=='top'
        print('PASS jeda tiap materi dan mulai ulang')
        assert not errors, errors
        browser.close()


if __name__ == '__main__':
    main()
