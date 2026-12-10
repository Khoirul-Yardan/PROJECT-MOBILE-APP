"""Smoke checks for the free-moving mascot guide. Uses local MP3s, never Gemini."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ORIGIN = os.environ.get('LANDING_URL', 'http://localhost:8096')
OUTPUT = Path(__file__).resolve().parents[2] / '.work-landing-review'


def jump(page, section):
    page.evaluate('(id)=>document.getElementById(id).scrollIntoView({behavior:"instant",block:"start"})', section)


def main():
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / '.gitignore').write_text('*\n', encoding='utf-8')
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome')
        context = browser.new_context(viewport={'width':1440,'height':1000})
        page = context.new_page()
        page.add_init_script('''(() => {
          const Original = window.Audio;
          window.__audioInstances = [];
          window.Audio = function(...args) {
            const audio = new Original(...args);
            window.__audioInstances.push(audio);
            window.__guideAudio = audio;
            return audio;
          };
          window.Audio.prototype = Original.prototype;
        })();''')
        errors, requests = [], []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: requests.append(r.url))
        page.goto(ORIGIN)
        page.wait_for_function('!document.getElementById("guide-play").disabled')
        assert page.locator('#guide').is_visible()
        assert page.locator('#guide-panel').count() == 0
        assert page.locator('.emblem-object').count() == 1
        assert not any('.mp3' in url for url in requests)
        assert page.locator('#guide').evaluate('(e)=>getComputedStyle(e).backgroundColor') == 'rgba(0, 0, 0, 0)'
        page.wait_for_timeout(1300)
        start_x = page.locator('#guide').bounding_box()['x']
        page.locator('#guide-character').click()
        page.wait_for_function('window.__guideAudio.currentTime > .05 && !window.__guideAudio.paused')
        assert page.locator('#guide-play').get_attribute('aria-pressed') == 'true'
        jump(page, 'fitur')
        page.wait_for_function('document.getElementById("guide").dataset.walking === "true"')
        page.wait_for_timeout(1550)
        assert page.locator('#guide').bounding_box()['x'] < start_x - 100
        page.wait_for_function('window.__guideAudio.src.includes("fitur-") && !window.__guideAudio.paused')
        page.screenshot(path=str(OUTPUT / 'free-guide-desktop.png'))
        page.locator('#guide-next').click()
        page.wait_for_function('document.getElementById("guide").dataset.section === "cara-kerja"')
        for section in ['mode','fitur','unduh']:
            jump(page, section)
            page.wait_for_timeout(70)
        page.wait_for_timeout(1600)
        page.wait_for_function('window.__guideAudio.src.includes("unduh-") && !window.__guideAudio.paused')
        assert page.evaluate('window.__audioInstances.length') == 1
        assert not any('generativelanguage.googleapis.com' in url for url in requests)
        # Finishing a clip invites the next section; it must not hijack page scroll.
        current_y = page.evaluate('scrollY')
        page.evaluate('window.__guideAudio.currentTime = window.__guideAudio.duration - .1')
        page.wait_for_timeout(400)
        assert page.evaluate('scrollY') == current_y
        assert 'akhir' in page.locator('#guide-caption').inner_text()
        page.locator('#guide-play').click()
        assert page.evaluate('window.__guideAudio.paused')
        page.locator('#guide-script summary').click()
        assert page.locator('#guide-transcript').is_visible()
        page.locator('#guide-script summary').click()
        page.keyboard.press('Escape')
        assert page.locator('#guide').is_hidden()
        assert page.evaluate('window.__guideAudio.paused && !window.__guideAudio.getAttribute("src")')
        assert page.locator('#guide-launcher').evaluate('(e)=>e===document.activeElement')
        page.locator('#guide-launcher').click()
        assert page.locator('#guide-character').evaluate('(e)=>e===document.activeElement')
        for width in [320,390,768,1024,1440]:
            page.set_viewport_size({'width':width,'height':900})
            jump(page,'mode')
            page.wait_for_timeout(1300)
            box=page.locator('#guide').bounding_box()
            assert box['x']>=0 and box['x']+box['width']<=width+1, (width,box)
            assert box['y']>=76 and box['y']+box['height']<=900, (width,box)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
            if width==390: page.screenshot(path=str(OUTPUT / 'free-guide-mobile.png'))
        page.locator('#guide-motion').click()
        jump(page,'fitur')
        page.wait_for_timeout(100)
        assert page.locator('.guide-sprite').evaluate('(e)=>getComputedStyle(e).animationName')=='none'
        page.emulate_media(reduced_motion='reduce')
        page.wait_for_timeout(100)
        assert page.locator('#guide-motion').is_disabled()
        assert page.locator('#guide').evaluate('(e)=>getComputedStyle(e).transitionDuration')=='0s'
        page.reload()
        page.wait_for_function('!document.getElementById("guide-play").disabled')
        assert page.evaluate('window.__guideAudio.paused && !window.__guideAudio.getAttribute("src")')
        assert not errors,errors
        context.close()
        failure_context=browser.new_context()
        failure_context.route('**/guide/audio/**',lambda route:route.abort())
        failure=failure_context.new_page()
        failure.goto(ORIGIN)
        failure.wait_for_function('!document.getElementById("guide-play").disabled')
        failure.locator('#guide-character').click()
        failure.wait_for_function('/tidak tersedia|belum tersedia/.test(document.getElementById("guide-status").textContent)')
        assert failure.locator('#guide-play').get_attribute('aria-pressed')=='false'
        failure.locator('#guide-script summary').click()
        assert len(failure.locator('#guide-transcript').inner_text())>100
        failure_context.close()
        browser.close()
    print('PASS: free character, changing positions, walk frames, real audio, automatic section narration, next section, no forced scroll, mute/close, keyboard, mobile, reduced motion, failure fallback.')


if __name__=='__main__':
    main()
