"""Local landing guide checks; fictional copy, no Supabase or Google requests.

Run after docker compose -f web/docker-compose.yml up -d --build landing:
    python web/tests/landing_guide_smoke.py
"""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ORIGIN = os.environ.get('LANDING_URL', 'http://localhost:8096')
ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / '.work-landing-review'


def instrument(page):
    page.add_init_script("""(() => {
      const NativeAudio = window.Audio;
      window.__audioInstances = [];
      window.Audio = function(...args) {
        const audio = new NativeAudio(...args);
        window.__audioInstances.push(audio);
        window.__guideAudio = audio;
        return audio;
      };
      window.Audio.prototype = NativeAudio.prototype;
    })();""")


def jump(page, section):
    page.evaluate('(id) => document.getElementById(id).scrollIntoView({behavior:"instant",block:"start"})', section)


def main():
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / '.gitignore').write_text('*\n', encoding='utf-8')
    manifest = json.loads((ROOT / 'landingpage/public/guide/narration.json').read_text(encoding='utf-8'))
    assert len(manifest['sections']) == 5
    for section in manifest['sections']:
        assert section['audio'] and (ROOT / 'landingpage/public' / section['audio']).stat().st_size > 5000
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome')
        context = browser.new_context(viewport={'width': 1440, 'height': 1050})
        page = context.new_page()
        instrument(page)
        errors, requests = [], []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: requests.append(r.url))
        page.goto(ORIGIN)
        page.wait_for_timeout(500)
        assert page.locator('.emblem-object').count() == 1, 'Original emblem hero must remain'
        assert page.locator('#guide-panel').is_hidden()
        assert not any('/guide/' in url for url in requests), 'Narration and sprites must load on demand'
        page.locator('#guide-launcher').focus()
        page.keyboard.press('Enter')
        page.wait_for_function('document.getElementById("guide-play").disabled === false')
        assert page.locator('#guide-heading').evaluate('(e)=>e===document.activeElement')
        assert not page.locator('#guide-follow').is_checked()
        assert not any('.mp3' in url for url in requests), 'Opening text help must stay silent'
        contrast = page.evaluate('''() => {
          const luminance = (rgb) => rgb.slice(0,3).map(v => {
            const c = v / 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
          }).reduce((sum, v, i) => sum + v * [.2126,.7152,.0722][i], 0);
          const rgb = (s) => s.match(/[\\d.]+/g).map(Number);
          return ['#guide-transcript','#guide-status','.guide-position','.guide-hint','#guide-play','#guide-replay'].map(selector => {
            const element = document.querySelector(selector);
            let parent = element, background;
            while (parent) {
              const color = getComputedStyle(parent).backgroundColor;
              if (color !== 'rgba(0, 0, 0, 0)' && color !== 'transparent') { background = rgb(color); break; }
              parent = parent.parentElement;
            }
            const a = luminance(rgb(getComputedStyle(element).color));
            const b = luminance(background);
            return [selector, (Math.max(a,b) + .05) / (Math.min(a,b) + .05)];
          });
        }''')
        assert all(ratio >= 4.5 for _, ratio in contrast), contrast
        page.locator('#guide-play').click()
        page.wait_for_function('window.__guideAudio.currentTime > 0.05 && !window.__guideAudio.paused')
        assert page.locator('#guide-play').inner_text() == 'Jeda'
        page.locator('#guide-speed').select_option('1.15')
        assert page.evaluate('window.__guideAudio.playbackRate') == 1.15
        page.locator('#guide-play').click()
        assert page.evaluate('window.__guideAudio.paused')
        assert page.locator('#guide-play').inner_text() == 'Lanjutkan'
        page.locator('#guide-follow').check()
        page.wait_for_function('!window.__guideAudio.paused')
        for section in ['fitur', 'mode', 'unduh']:
            jump(page, section)
            page.wait_for_timeout(60)
        page.wait_for_timeout(1200)
        page.wait_for_function('window.__guideAudio.src.includes("unduh-") && !window.__guideAudio.paused')
        page.wait_for_function('document.querySelector(".demo-world").classList.contains("hero-idle")')
        assert page.locator('#guide-heading').inner_text() == 'Mulai memakai NAWALA'
        assert page.evaluate('window.__audioInstances.length') == 1
        assert not any('generativelanguage.googleapis.com' in url for url in requests), 'No client-side Gemini requests'
        page.keyboard.press('Escape')
        assert page.locator('#guide-panel').is_hidden()
        assert page.evaluate('window.__guideAudio.paused && !window.__guideAudio.getAttribute("src")')
        assert page.locator('#guide-launcher').evaluate('(e)=>e===document.activeElement')

        for width in [320, 390, 768, 1024, 1440]:
            page.set_viewport_size({'width': width, 'height': 900})
            jump(page, 'fitur')
            page.locator('#guide-launcher').click()
            page.wait_for_timeout(250)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
            bounds = page.locator('#guide-panel').bounding_box()
            assert bounds['x'] >= 0 and bounds['x'] + bounds['width'] <= width + 1, width
            assert bounds['y'] >= 76, width
            assert page.locator('#guide-close').bounding_box()['height'] >= 44
            if width == 390:
                page.locator('#guide-follow').check()
                assert 'guide-compact' in page.locator('#guide').get_attribute('class')
                assert page.locator('#guide-panel').bounding_box()['height'] < 400
                page.locator('#guide-compact').click()
                assert page.locator('#guide-transcript').is_visible()
                page.locator('#guide-follow').uncheck()
            if width in [390, 1440]:
                page.screenshot(path=str(OUTPUT / f'guide-{width}.png'))
            page.keyboard.press('Escape')

        page.set_viewport_size({'width': 1440, 'height': 1050})
        jump(page, 'top')
        page.wait_for_function('!document.querySelector(".demo-world").classList.contains("hero-idle")')
        page.locator('#guide-launcher').click()
        page.locator('#guide-motion').uncheck()
        jump(page, 'fitur')
        page.wait_for_timeout(100)
        assert page.locator('.guide-sprite').evaluate('(e)=>getComputedStyle(e).animationName') == 'none'
        page.emulate_media(reduced_motion='reduce')
        page.wait_for_timeout(100)
        assert page.locator('#guide-motion').is_disabled()
        assert page.locator('.guide-sprite').evaluate('(e)=>getComputedStyle(e).animationName') == 'none'
        page.keyboard.press('Escape')
        page.reload()
        assert page.locator('#guide-panel').is_hidden()
        assert page.evaluate('window.__guideAudio.paused && !window.__guideAudio.getAttribute("src")')
        assert not errors, errors
        context.close()

        # A missing audio asset must leave readable help and usable controls.
        failure_context = browser.new_context()
        failure_context.route('**/guide/audio/**', lambda route: route.abort())
        failure = failure_context.new_page()
        failure.goto(ORIGIN)
        failure.locator('#guide-launcher').click()
        failure.wait_for_function('document.getElementById("guide-play").disabled === false')
        failure.locator('#guide-play').click()
        failure.wait_for_function('/tidak tersedia|belum bisa diputar/.test(document.getElementById("guide-status").textContent)')
        assert len(failure.locator('#guide-transcript').inner_text()) > 100
        assert not failure.locator('#guide-follow').is_checked()
        failure.locator('#guide-close').click()
        failure_context.close()

        # JSON failure also has a clear fallback, with no broken audio button.
        offline = browser.new_context()
        offline.route('**/guide/narration.json', lambda route: route.abort())
        fallback = offline.new_page()
        fallback.goto(ORIGIN)
        fallback.locator('#guide-launcher').click()
        fallback.wait_for_function('document.getElementById("guide-status").textContent.includes("koneksi")')
        assert fallback.locator('#guide-play').is_disabled()
        fallback.locator('#guide-close').click()
        offline.close()
        browser.close()
    print('PASS: real Gemini MP3 playback, opt-in, follow/debounce, pause, close/Escape, speed, lazy loading, responsive layout, reduced motion, failure fallbacks.')


if __name__ == '__main__':
    main()
