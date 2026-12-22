from playwright.sync_api import sync_playwright
import pathlib,json,sys
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).parent
with sync_playwright() as p:
 b=p.chromium.connect_over_cdp('http://127.0.0.1:9223',timeout=20000)
 page=next(pg for c in b.contexts for pg in c.pages if '/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/' in pg.url)
 if '--drive' in sys.argv:
  drive=b.contexts[0].new_page()
  folder=sys.argv[sys.argv.index('--drive')+1] if len(sys.argv)>sys.argv.index('--drive')+1 else '1ixe66yaAqCGxh3TUnGXnXTcFlqQuiuiw'
  drive.goto('https://drive.google.com/drive/u/0/folders/'+folder,wait_until='domcontentloaded',timeout=60000)
  drive.wait_for_timeout(5000)
  content=drive.locator('body').inner_text()
  (R/'drive-live-19dec.txt').write_text(content,encoding='utf-8')
  print(content[:18000])
  drive.close()
  sys.exit(0)
 if '--inputs' in sys.argv:
  print(page.locator('[role=dialog]:visible input').evaluate_all('es=>es.map(e=>({id:e.id,label:e.getAttribute("aria-label"),value:e.value,html:e.outerHTML}))'))
  sys.exit(0)
 if '--footer' in sys.argv:
  page.mouse.dblclick(890,990)
  page.wait_for_timeout(1000)
  import base64
  shot=page.context.new_cdp_session(page).send('Page.captureScreenshot',{'format':'png'})
  (R/'footer-open.png').write_bytes(base64.b64decode(shot['data']))
  print(page.locator('[role=button]:visible,[role=checkbox]:visible').all_text_contents())
  sys.exit(0)
 if '--reload' in sys.argv:
  page.reload(wait_until='domcontentloaded',timeout=60000)
  print('RELOADED',page.title())
  sys.exit(0)
 if '--wake' in sys.argv:
  cdp=page.context.new_cdp_session(page)
  wid=cdp.send('Browser.getWindowForTarget')['windowId']
  cdp.send('Browser.setWindowBounds',{'windowId':wid,'bounds':{'windowState':'normal'}})
  cdp.send('Browser.setWindowBounds',{'windowId':wid,'bounds':{'width':1680,'height':1050}})
  page.bring_to_front()
  page.set_viewport_size({'width':1280,'height':900})
  print('EDITOR_FOREGROUND')
  sys.exit(0)
 if '--screen' in sys.argv:
  import base64
  shot=page.context.new_cdp_session(page).send('Page.captureScreenshot',{'format':'png'})
  (R/'current.png').write_bytes(base64.b64decode(shot['data']))
  print('SCREENSHOT_SAVED')
  sys.exit(0)
 if '--status' in sys.argv:
  print('VIEWPORT',page.evaluate('() => ({width:innerWidth,height:innerHeight,outer:outerWidth,dpr:devicePixelRatio})'))
  print('TITLE',page.title())
  print('STATE',page.locator('[aria-label^="Status dokumen"]').get_attribute('aria-label'))
  print('DIALOGS',page.locator('[role=dialog]:visible').all_text_contents())
  print('DIALOG_HTML',page.locator('[role=dialog]:visible').evaluate_all('es=>es.map(e=>e.outerHTML.slice(0,2500))'))
  sys.exit(0)
 if '--capture' in sys.argv:
  pages=page.locator('.kix-page:visible');print('HISTORY_PAGES',pages.count())
  for i in [5,7,15,30]:
   if i<pages.count():
    pages.nth(i).scroll_into_view_if_needed();page.wait_for_timeout(700)
    pages.nth(i).screenshot(path=str(R/f'version9-page-{i+1}.png'))
  page.mouse.click(38,40);page.wait_for_timeout(1500)
  sys.exit(0)
 loc=page.locator('textarea[aria-label="Beri nama versi ini"]')
 if not loc.count():
  page.keyboard.press('Control+Alt+Shift+h');page.wait_for_timeout(1800)
 vals=loc.evaluate_all('es=>es.map((e,i)=>({i,value:e.value}))')
 print(json.dumps(vals[:12],ensure_ascii=False))
 chosen=next((x for x in vals if x['value'].startswith('9 Desember')),None)
 if chosen:
  loc.nth(chosen['i']).click();page.wait_for_timeout(3500)
  page.screenshot(path=str(R/'version-9-dec.png'))
  print('VERSION_SELECTED',chosen['value'])
  if '--sample' in sys.argv:
   page.mouse.move(900,500)
   for i in range(4):
    page.mouse.wheel(0,4200);page.wait_for_timeout(1200)
    page.screenshot(path=str(R/f'version9-sample-{i}.png'))
   page.mouse.click(38,40);page.wait_for_timeout(1000)
