import sys
sys.dont_write_bytecode = True
sys.path.insert(0, 'web/tests')
from ui_smoke import DB, CREDENTIALS
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome')
 page=b.new_page(viewport={'width':390,'height':844})
 def route(r):
  url=r.request.url
  if url.startswith('http://localhost:8090'):
   if url.endswith('/db.js'): return r.fulfill(content_type='text/javascript',body=DB)
   if url.endswith('/credentials.js'): return r.fulfill(content_type='text/javascript',body=CREDENTIALS)
   return r.continue_()
  r.fulfill(content_type='text/javascript',body='')
 page.route('**/*',route)
 page.goto('http://localhost:8090/#/home')
 page.locator('.home-greeting').wait_for()
 page.locator('.greeting-stamp img').evaluate('(el) => el.decode()')
 page.locator('.home-greeting').screenshot(path='.tmp-phone-review/greeting-light.png')
 print(page.locator('.greeting-stamp').evaluate('(el) => getComputedStyle(el).backgroundColor'))
 b.close()
