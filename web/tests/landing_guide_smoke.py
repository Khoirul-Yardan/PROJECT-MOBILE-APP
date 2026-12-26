"""Sinkronisasi suara, teks dan gestur maskot pada panggung tunggal."""
import os
from playwright.sync_api import sync_playwright

URL = os.getenv('LANDING_URL', 'http://localhost:8096/')


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome')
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
        page.wait_for_function("!document.querySelector('#guide-play').disabled")
        page.wait_for_function("document.querySelector('#guide-caption').textContent.includes('Aplikasi')")
        assert not any('.mp3' in url for url in requests)
        page.locator('#guide-motion').click()
        before = page.locator('body').get_attribute('style')
        page.wait_for_timeout(240)
        assert before == page.locator('body').get_attribute('style')
        page.locator('#guide-character').click()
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
        for i,source in enumerate(['fitur-rekam','fitur-komunikasi','fitur-komunikasi','fitur-rekam','fitur-rekam','unduh'],1):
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
        assert not errors, errors
        browser.close()
        print('PASS: animasi, narasi tiap materi, jeda, ulang, gerak terbatas, dan kegagalan audio.')


if __name__ == '__main__':
    main()
