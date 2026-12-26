import sys
sys.path.insert(0,'web/tests')
from capture_landing import fixtures,CREDENTIALS,sync_playwright
from pathlib import Path
d=Path('.work-kp26')
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome')
 page=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2,reduced_motion='reduce', timezone_id='Asia/Jakarta')
 page.set_default_timeout(8500)
 def route(r):
  url=r.request.url.split('?')[0]
  if not url.startswith(('http://localhost:8090/','http://localhost:8096/')):return r.fulfill(body='',content_type='text/javascript')
  if url.endswith('/db.js'):return r.fulfill(body=fixtures(),content_type='text/javascript')
  if url.endswith('/credentials.js'):return r.fulfill(body=CREDENTIALS,content_type='text/javascript')
  r.continue_()
 page.route('**/*',route)
 for i,path in enumerate(['login','home','bots','bpjs','sample','landing'],5):
  if i==10:
   page.set_viewport_size({'width':1100,'height':730})
   page.goto('http://localhost:8096/',wait_until='networkidle')
  elif i==9:
   page.locator('.lap-sample-open').click()
   page.locator('.lap-report').wait_for()
  else:
   page.goto('http://localhost:8090/#/'+path,wait_until='networkidle')
   page.locator(['#ob-login','.home-page','.bots-page','.bpjs-open'][i-5]).first.wait_for()
   if i==5:page.locator('#ob-login').click()
  page.wait_for_timeout(450)
  page.screenshot(path=str(d/f'{i}.png'),animations='disabled')
  print(i,page.title())
 b.close()
src=Path('web/tests/admin_smoke.py').read_text(encoding='utf8').replace("ROOT = Path(__file__).resolve().parents[2]","ROOT = Path.cwd()").replace("'width': 1440, 'height': 1000","'width': 1080, 'height': 715").replace("            expect(page.locator('#menu')).to_be_hidden()", """            page.wait_for_timeout(650)
            page.screenshot(path='.work-kp26/11.png')
            browser.close()
            return""")
exec(src)
