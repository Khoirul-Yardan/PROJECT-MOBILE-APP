import os,sys,pathlib
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
root=pathlib.Path(__file__).parent
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,channel='chrome')
 page=browser.new_page(viewport={'width':430,'height':930},device_scale_factor=1.5)
 base='https://delays-neighbors-qualifications-download.trycloudflare.com/'
 page.goto(base,wait_until='networkidle')
 page.locator('#ob-login').click()
 page.wait_for_timeout(500)
 page.locator('#email').fill(os.environ['NAWALA_CAPTURE_EMAIL'])
 page.locator('#password').fill(os.environ['NAWALA_CAPTURE_PASSWORD'])
 assert page.locator('#password').input_value()==os.environ['NAWALA_CAPTURE_PASSWORD'], 'Form input mismatch'
 page.locator('#submit').click()
 try:page.wait_for_url('**/#/home',timeout=30000,wait_until='domcontentloaded')
 except Exception:
  print('Login belum masuk beranda:',page.url,flush=True)
  if page.locator('#error').count():print('Pesan login:',page.locator('#error').inner_text(),flush=True)
  browser.close();sys.exit(2)
 page.wait_for_timeout(2000)
 for name,route in [('home','home'),('bots','bots'),('documents','bpjs')]:
  page.goto(base+'#/'+route,wait_until='networkidle');page.wait_for_timeout(1200)
  print(name,'route',page.url,'headings',page.locator('h1').all_text_contents())
  masks=[page.locator('#home-recent'),page.locator('.home-greeting h2'),page.locator('.avatar'),page.locator('.bpjs-review-page .list')]
  page.screenshot(path=str(root/('app-'+name+'.png')),full_page=False,mask=masks,mask_color='#BFC5BF')
  if name=='documents' and page.locator('.lap-sample-open').count():
   page.locator('.lap-sample-open').click();page.wait_for_timeout(500)
   page.set_viewport_size({'width':1000,'height':1100})
   page.locator('.lap-report--sample .lap-sheet').first.screenshot(path=str(root/'app-sample.png'))
   (root/'app-sample-text.txt').write_text(page.locator('body').inner_text(),encoding='utf-8')
 browser.close()
