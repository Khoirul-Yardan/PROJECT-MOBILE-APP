"""Putar cerita lengkap tanpa navigasi manual, senyap dan dengan narasi."""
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
        page.wait_for_function("document.querySelector('.walking .foot') !== null")
        start = page.locator('#guide-character').bounding_box()['x']
        page.wait_for_timeout(1800)
        assert page.locator('#guide-character').bounding_box()['x'] > start
        for voice in (True, False):
            if not voice:
                page.evaluate('visits.length = 0')
                page.locator('.watch-again').click()
                page.locator('#guide-play').click()
            page.wait_for_selector('.preview-cue', timeout=12000)
            assert page.locator('.gallery-link').is_visible()
            page.wait_for_selector('[data-section="diarisasi"][data-beat="split"]', timeout=55000)
            assert page.locator('.turn').count() == 4
            assert page.locator('.turn b').first.inner_text() == 'Pembicara 1'
            page.wait_for_selector('[data-beat="labels"]', timeout=10000)
            assert page.locator('.turn b').all_inner_texts() == ['Perawat','Pasien'] * 2
            page.wait_for_selector('[data-beat="onset"] .chart', timeout=45000)
            assert 'Sejak pagi' in page.locator('.chart').inner_text()
            page.wait_for_selector('[data-beat="handoff"] .handoff')
            page.wait_for_selector('[data-beat="doctor"] .handoff p')
            assert 'BPJS' in page.locator('.handoff p').inner_text()
            page.wait_for_selector('[data-section="fitur-komunikasi"][data-beat="tts"]', timeout=55000)
            assert 'Suara aplikasi' in page.locator('.speaker-tag').inner_text()
            if voice:
                assert page.evaluate('!track.paused && track.currentTime > 0')
            page.wait_for_function("document.querySelector('#guide-status').textContent==='Cerita selesai'", timeout=58000)
            assert page.locator('#resources[open] #install').is_visible()
            assert page.locator('.install-steps').get_attribute('open') is not None
            assert page.locator('#install a[href="/buka"]').is_visible()
            assert page.evaluate('visits') == expected, page.evaluate('visits')
            assert page.evaluate('track.paused')
            print('PASS autoplay', 'Gemini' if voice else 'senyap', flush=True)
        assert not errors, errors
        browser.close()


if __name__ == '__main__':
    main()
