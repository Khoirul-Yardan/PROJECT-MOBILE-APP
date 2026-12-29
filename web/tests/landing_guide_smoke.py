"""Sinkronisasi suara, teks dan gestur maskot pada panggung tunggal."""
import os
from playwright.sync_api import sync_playwright

URL = os.getenv('LANDING_URL', 'http://localhost:8090/')


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', args=['--autoplay-policy=no-user-gesture-required'])
        page = browser.new_page()
        page.set_default_timeout(6000)
        errors, requests = [], []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('request', lambda request: requests.append(request.url))
        page.add_init_script("""const NativeAudio = Audio; window.Audio = function(){
          window.instances = (window.instances || 0) + 1;
          return window.track = new NativeAudio();
        }""")
        page.goto(URL)
        page.locator("#start").click()
        page.wait_for_function("!document.querySelector('#guide-play').disabled")
        page.wait_for_function("document.querySelector('#guide-caption').textContent.includes('Yuk, lihat')")
        assert any('sapa-' in url for url in requests)
        assert page.evaluate('!track.paused && track.currentTime > 0')
        page.locator('#guide-motion').click()
        before = page.locator('body').get_attribute('style')
        page.wait_for_timeout(240)
        assert before == page.locator('body').get_attribute('style')
        page.locator('#guide-replay').click()
        page.wait_for_function('track.currentTime > .1')
        stats = page.evaluate("""async () => {
          const wing = document.querySelector('.bird-wing'), jaw = document.querySelector('.jaw');
          const positions = new Set(), shapes = new Set();
          for(let i=0; i<45; i++) {
            await new Promise(requestAnimationFrame);
            positions.add(getComputedStyle(wing).transform);
            shapes.add(jaw.getAttribute('d'));
          }
          return [positions.size,shapes.size];
        }""")
        assert min(stats) > 10, stats
        page.evaluate('track.currentTime = 13')
        page.wait_for_selector('.preview-cue')
        assert 'kanan atas' in page.locator('#guide-caption').inner_text()
        page.locator('.gallery-link').click()
        assert page.evaluate('track.paused')
        page.keyboard.press('Escape')
        page.wait_for_function('!track.paused && track.currentTime > 10')
        for i,source in enumerate(['percakapan','diarisasi','draf','tinjau','kartu','unduh'],1):
            page.locator('nav a').nth(i).click()
            page.wait_for_function("""source => track.src.includes(source+'-')
              && !track.paused && track.currentTime > .1""",arg=source)
        assert page.evaluate('instances') == 1
        page.locator('#guide-motion').click()
        assert page.evaluate('track.paused')
        page.locator('#guide-replay').click()
        page.wait_for_function('!track.paused')
        page.locator('#guide-play').click()
        assert page.evaluate('track.paused')
        page.emulate_media(reduced_motion='reduce')
        page.keyboard.press('ArrowLeft')
        assert page.locator('.bird-wing').evaluate("e=>getComputedStyle(e).animationName") == 'none'
        page.route('**/guide/audio/**', lambda route: route.abort())
        page.locator('#guide-play').click()
        page.wait_for_function("document.querySelector('#guide-status').textContent.includes('tidak tersedia')")
        # Beberapa browser meminta interaksi pertama sebelum memutar suara.
        tab = browser.new_page(viewport={'width': 320, 'height': 568})
        tab.set_default_timeout(6000)
        tab.add_init_script("""const play = HTMLMediaElement.prototype.play;
          HTMLMediaElement.prototype.play = function() {
            window.track = this;
            if (!window.tried) {
              window.tried = true;
              return Promise.reject(new DOMException('Tap required', 'NotAllowedError'));
            }
            return play.call(this);
          };
        """)
        tab.goto(URL + '#fitur-rekam')
        tab.locator('#start').click()
        tab.locator('#guide-play.needs-tap').click()
        tab.locator('#guide-next').click()
        tab.wait_for_function('!track.paused && track.currentTime > .1')
        cues = tab.request.get(URL+'guide/dialogues.json').json()['fitur-rekam']['cues']
        for cue in cues[1:]:
            seconds, role = cue['at'] + .3, cue['role']
            tab.evaluate('s => track.currentTime=s', seconds)
            tab.wait_for_selector(f'[data-speaker="{role}"] .speaker-tag')
            assert tab.locator('.jaw').get_attribute('d').startswith('M354 139 C374 147 ')
        tab.locator('#guide-next').click()
        tab.wait_for_function('track.currentTime > .1')
        tab.evaluate('track.currentTime=track.duration-1')
        tab.wait_for_selector('[data-beat="labels"] .turn')
        assert tab.locator('.lane').count() == 2
        assert tab.locator('.soundline span').count() == 4
        assert tab.evaluate('document.documentElement.scrollHeight <= innerHeight + 2')
        assert not errors, errors
        browser.close()
        print('PASS: animasi, narasi tiap materi, jeda, ulang, gerak terbatas, dan kegagalan audio.')


if __name__ == '__main__':
    main()
