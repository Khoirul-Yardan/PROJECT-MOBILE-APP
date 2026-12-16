import sys, pathlib, os
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
root=pathlib.Path(__file__).parent
p=sync_playwright().start()
b=p.chromium.launch(headless=True,channel='chrome')
ctx=b.new_context(viewport={'width':1440,'height':1000})
doc=ctx.new_page()
doc.goto('https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit',wait_until='domcontentloaded')
doc.wait_for_timeout(4000)
app=ctx.new_page(viewport={'width':430,'height':930}) if False else ctx.new_page()
app.set_viewport_size({'width':430,'height':930})
base='https://delays-neighbors-qualifications-download.trycloudflare.com/'
app.goto(base,wait_until='domcontentloaded')
app.wait_for_timeout(2500)
app.locator('#ob-login').click()
app.locator('#email').fill('oke@gmail.com')
app.locator('#password').fill(os.environ['NAWALA_CAPTURE_PASSWORD'])
app.locator('#submit').click()
app.wait_for_url('**/#/home',timeout=30000)
app.wait_for_timeout(2000)
print('READY',flush=True)
