"""Cold Chromium load on throttled localhost. Auth and remote DB use offline fixtures."""
from functools import partial
from io import BytesIO
import gzip
from http.server import ThreadingHTTPServer
from threading import Thread
from ui_smoke import ROOT, DB, QuietHandler, sync_playwright


class CompressedHandler(QuietHandler):
    def send_head(self):
        path = self.translate_path(self.path)
        if not path.endswith(('.css','.js','.json')):
            return super().send_head()
        with open(path,'rb') as source:
            data = gzip.compress(source.read(), compresslevel=1)
        self.send_response(200)
        self.send_header('Content-Type', self.guess_type(path))
        self.send_header('Content-Encoding', 'gzip')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        return BytesIO(data)


def measure(browser, directory, path, selector):
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(CompressedHandler, directory=str(directory)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    page = browser.new_page(viewport={'width':390, 'height':844})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    def intercept(route):
        url = route.request.url
        if not url.startswith(origin + '/'):
            return route.fulfill(content_type='text/javascript', body='')
        if url.endswith('/db.js'):
            return route.fulfill(content_type='text/javascript', body=DB)
        route.continue_()
    page.route('**/*', intercept)
    cdp = page.context.new_cdp_session(page)
    cdp.send('Network.enable')
    cdp.send('Network.emulateNetworkConditions', dict(offline=False, latency=400,
        downloadThroughput=500000/8, uploadThroughput=250000/8))
    try:
        page.goto(origin + path, wait_until='commit')
        page.locator(selector).first.wait_for()
        asset = 'perawat.webp' if path == '/' else 'maskot-sapa.webp'
        page.wait_for_function('file=>performance.getEntriesByType("resource").some(e=>e.name.split("?")[0].endsWith(file))', arg=asset)
        ready = page.evaluate('Math.round(performance.now())')
        if path == '/':
            page.locator('#guide-play').click()
            page.wait_for_function('document.querySelector("#guide").dataset.speaking==="true"')
            selector = '#guide .bird-wing'
        else:
            assert 'motif.webp' in page.evaluate('getComputedStyle(document.body).backgroundImage')
        fps = page.evaluate('''async selector => {
          const node = document.querySelector(selector);
          if (!['explain','pose-even'].includes(getComputedStyle(node).animationName)) throw Error('Missing animation');
          const start = performance.now();
          const transforms = new Set();
          while (performance.now()-start < 2000) {
            await new Promise(requestAnimationFrame);
            transforms.add(selector.includes('bird-wing') ? getComputedStyle(node).transform : getComputedStyle(node,'::after').opacity);
          }
          return Math.round(transforms.size * 1000 / (performance.now()-start));
        }''', selector)
        images = page.evaluate('''performance.getEntriesByType('resource').filter(e=>/\\.(png|webp|jpg)/.test(e.name)).map(e=>e.name.split('/').pop().split('?')[0])''')
        print(path, ready, 'ms', fps, 'distinct animation values/s', images)
        assert fps >= 30 and not errors, errors
        assert set(images) <= {'logo-nw.webp',asset,'motif.webp'}
    finally:
        page.close()
        server.shutdown()


if __name__ == '__main__':
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome')
        measure(browser, ROOT.parents[1]/'landingpage'/'public', '/', '#guide .guide-sprite')
        measure(browser, ROOT, '/#/login', '.nurse-greeting')
        measure(browser, ROOT, '/#/home', '.home-greeting .nawala-companion')
        browser.close()
