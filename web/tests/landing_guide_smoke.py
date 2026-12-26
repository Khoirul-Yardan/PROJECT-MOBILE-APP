"""Local tests for anchored mascot layout and Gemini narration assets."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread

ORIGIN=os.environ.get('LANDING_URL','http://localhost:8096')
OUTPUT=Path(__file__).resolve().parents[2]/'.work-landing-review'
POINTS=['fitur-rekam','fitur-ai','fitur-komunikasi']


def jump(page, target):
    page.evaluate('(id)=>document.getElementById(id).scrollIntoView({behavior:"instant",block:"start"})',target)


def no_overlap(page):
    return page.evaluate('''() => {
      const guide=document.getElementById('guide');
      const r=guide.getBoundingClientRect();
      return [...document.querySelectorAll('main h1, main h2, main h3, main p, main a, main button')]
        .filter(e=>!guide.contains(e) && e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden')
        .filter(e=>{ const b=e.getBoundingClientRect();return Math.min(r.right,b.right)-Math.max(r.left,b.left)>1 && Math.min(r.bottom,b.bottom)-Math.max(r.top,b.top)>1; })
        .map(e=>e.id || e.className || e.tagName);
    }''')


def main():
    global ORIGIN
    if 'LANDING_URL' not in os.environ:
        server = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(OUTPUT.parent / 'landingpage' / 'public')))
        Thread(target=server.serve_forever, daemon=True).start()
        ORIGIN = f'http://127.0.0.1:{server.server_port}'
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT/'.gitignore').write_text('*\n',encoding='utf-8')
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome')
        context=browser.new_context(viewport={'width':1440,'height':1000})
        page=context.new_page()
        page.add_init_script('''(() => {
          const Original=window.Audio;window.__audioInstances=[];
          window.Audio=function(...args){const a=new Original(...args);window.__audioInstances.push(a);window.__guideAudio=a;return a;};
          window.Audio.prototype=Original.prototype;
        })();''')
        errors,requests=[],[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:requests.append(r.url))
        page.goto(ORIGIN)
        page.wait_for_function('!document.getElementById("guide-play").disabled')
        assert not any('.mp3' in url for url in requests)
        assert page.locator('#guide-panel').count()==0
        assert page.locator('.brand-pair, #mode').count() == 0
        page.locator('#guide-play').click()
        page.wait_for_function("window.__guideAudio.currentTime > .25")
        stats=page.evaluate('''async () => {
          const wing=document.querySelector('#guide .bird-wing');
          const jaw=document.querySelector('#guide .jaw');
          const feet=document.querySelector('#guide .bird-body');
          const sets=[new Set(),new Set(),new Set()];
          const start=performance.now();
          while (performance.now()-start < 1800) {
            await new Promise(requestAnimationFrame);
            sets[0].add(getComputedStyle(wing).transform);
            sets[1].add(jaw.getAttribute('d'));
            sets[2].add(getComputedStyle(feet).transform);
          }
          return sets.map(s=>s.size);
        }''')
        print('Distinct wing, jaw and body positions over 1.8 s',stats)
        assert stats[0]>=54 and stats[1]>20 and stats[2]==1
        page.locator('#guide-motion').click()
        assert page.locator('#guide .bird-wing').evaluate('e=>getComputedStyle(e).animationName')=='none'
        page.locator('#guide-motion').click()
        page.locator('#guide-play').click()
        for target in POINTS:
            page.locator(f'[data-guide-target="{target}"]').click()
            page.wait_for_function('(id)=>document.getElementById("guide").dataset.section===id',arg=target)
            page.wait_for_function('(id)=>window.__guideAudio.src.includes(id+"-") && !window.__guideAudio.paused && window.__guideAudio.currentTime>.05',arg=target)
            page.wait_for_timeout(900)
            assert page.locator('#guide').evaluate('(e)=>e.parentElement.dataset.guideDock')==target, (target,page.locator('#guide').get_attribute('data-section'),page.evaluate('scrollY'))
            image = page.locator('#guide .bird-body').evaluate('(e)=>getComputedStyle(e).backgroundImage')
            assert 'perawat.webp' in image, (target, image)
            assert not no_overlap(page), (target,no_overlap(page))
        assert page.evaluate('window.__audioInstances.length')==1
        assert not any('generativelanguage.googleapis.com' in url for url in requests)
        page.locator('#guide-play').click()
        assert page.evaluate('window.__guideAudio.paused')
        for width,height in [(320,568),(390,844),(540,740),(768,1024),(844,390),(1024,768),(1440,1000)]:
            page.set_viewport_size({'width':width,'height':height})
            for target in POINTS:
                jump(page,target)
                if width <= 850:
                    before = page.evaluate('({y:scrollY, height:document.documentElement.scrollHeight})')
                page.wait_for_function('(id)=>document.getElementById("guide").dataset.section===id',arg=target)
                page.wait_for_timeout(850)
                if width <= 850:
                    after = page.evaluate('({y:scrollY, height:document.documentElement.scrollHeight})')
                    assert abs(before['y'] - after['y']) <= 1, (width, target, 'scroll jumped', before, after)
                    assert before['height'] == after['height'], (width, target, 'layout changed', before, after)
                dock=page.locator(f'[data-guide-dock="{target}"]').bounding_box()
                copy=page.locator(f'#{target} .feature-copy').bounding_box()
                g=page.locator('#guide').bounding_box()
                assert g['x']>=0 and g['x']+g['width']<=width+1,(width,target,g)
                assert g['height']<=dock['height']+1,(width,target,'dock height')
                if width <= 850:
                    assert dock['height'] - g['height'] < 64, (width, target, 'unused space below mascot', dock, g)
                    assert page.locator('.guide-preview').count() == 6
                    assert page.evaluate('''() => {
                      const ids = [...document.querySelectorAll('[id]')].map(e => e.id);
                      return new Set(ids).size === ids.length;
                    }'''), 'Mobile cards must not duplicate IDs'
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
                assert not no_overlap(page),(width,target,no_overlap(page))
                if width<=850:
                    assert dock['y']>=copy['y']+copy['height'],(width,target,'stacked layout')
                else:
                    assert dock['x']>=copy['x']+copy['width'], 'guide shares the feature card on the right'
                    for inactive in set(POINTS)-{target}:
                        assert not page.locator(f'[data-guide-dock="{inactive}"]').is_visible(), 'inactive guide must not reserve a column'
                if width in [390,1440] and target in ['fitur-rekam','fitur-ai']:
                    page.locator(f'#{target}').screenshot(path=str(OUTPUT/f'anchor-{width}-{target}.png'))
            # Full narration expansion must grow its own space, not cover content below.
            page.locator('#guide-script summary').click()
            page.wait_for_timeout(150)
            assert not no_overlap(page),(width,'expanded',no_overlap(page))
            page.locator('#guide-script summary').click()
        for width in [1024,1440]:
            page.set_viewport_size({'width':width,'height':1000})
            jump(page,'cara-kerja')
            page.wait_for_function('document.getElementById("guide").dataset.section==="cara-kerja"')
            page.wait_for_timeout(850)
            dock=page.locator('[data-guide-dock="cara-kerja"]').bounding_box()
            steps=page.locator('.step-list').bounding_box()
            preview=page.locator('.workflow-screen').bounding_box()
            assert abs(dock['x']-steps['x'])<1, 'guide aligns with step column'
            assert 0<=dock['y']-steps['y']-steps['height']<=21, 'guide sits directly below steps'
            assert dock['x']+dock['width']<=preview['x'], 'guide stays beside preview'
            assert abs(dock['y']+dock['height']-preview['y']-preview['height'])<2, 'columns end together'
            assert not no_overlap(page)
            page.locator('.workflow').screenshot(path=str(OUTPUT/f'workflow-{width}.png'))
            for target,container in [('unduh','.download-box')]:
                jump(page,target)
                page.wait_for_function('(id)=>document.getElementById("guide").dataset.section===id',arg=target)
                page.wait_for_timeout(850)
                dock=page.locator(f'[data-guide-dock="{target}"]')
                assert dock.evaluate('(e)=>e.parentElement.matches(".mode-layout,.download-box")'), 'guide belongs inside its section layout'
                d=dock.bounding_box()
                c=page.locator(container).bounding_box()
                assert d['x']>=c['x'] and d['x']+d['width']<=c['x']+c['width']+1
                assert d['y']+d['height']<=c['y']+c['height']+1
                assert not no_overlap(page),(width,target,no_overlap(page))
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.locator(container).screenshot(path=str(OUTPUT/f'{target}-{width}.png'))
        page.set_viewport_size({'width':390,'height':844})
        for target in ['top','cara-kerja','unduh']:
            jump(page,target)
            page.wait_for_function('(id)=>document.getElementById("guide").dataset.section===id',arg=target)
            page.wait_for_timeout(850)
            assert not no_overlap(page),(target,no_overlap(page))
        page.locator('#guide-next').click()
        page.wait_for_function('document.getElementById("guide").dataset.section==="top"')
        page.locator('#guide-character').click()
        page.wait_for_function('!window.__guideAudio.paused')
        for target in ['fitur-rekam','fitur-ai','fitur-komunikasi']:
            jump(page,target)
            page.wait_for_timeout(80)
        page.wait_for_timeout(1400)
        page.locator('[data-guide-dock="fitur-komunikasi"]').scroll_into_view_if_needed()
        page.wait_for_timeout(1400)
        page.wait_for_function('window.__guideAudio.src.includes("fitur-komunikasi-") && !window.__guideAudio.paused')
        page.keyboard.press('Escape')
        assert page.locator('#guide').is_hidden()
        assert page.evaluate('window.__guideAudio.paused && !window.__guideAudio.getAttribute("src")')
        page.locator('#guide-launcher').click()
        assert page.locator('#guide-character').evaluate('(e)=>e===document.activeElement')
        page.emulate_media(reduced_motion='reduce')
        page.wait_for_timeout(100)
        jump(page,'fitur-ai')
        page.wait_for_timeout(100)
        assert page.locator('#guide .bird-wing').evaluate('(e)=>getComputedStyle(e).animationName')=='none'
        assert page.locator('#guide-motion').is_disabled()
        assert not errors,errors
        context.close()
        failure=browser.new_context()
        failure.route('**/guide/audio/**',lambda route:route.abort())
        tab=failure.new_page();tab.goto(ORIGIN)
        tab.wait_for_function('!document.getElementById("guide-play").disabled')
        tab.locator('#guide-character').click()
        tab.wait_for_function('/tidak tersedia|belum tersedia/.test(document.getElementById("guide-status").textContent)')
        assert tab.locator('#guide-play').get_attribute('aria-pressed')=='false'
        failure.close();browser.close()
    print('PASS: integrated desktop cards without empty docks, mobile stacking, 7 viewport sizes including landscape, no text/button overlaps, expanded transcript, per-feature Gemini audio, next, scroll, mute, keyboard, reduced motion, failure fallback.')


if __name__=='__main__':main()
