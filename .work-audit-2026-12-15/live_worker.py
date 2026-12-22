from playwright.sync_api import sync_playwright
import sys,json,pathlib,time,traceback,urllib.request,re
sys.stdout.reconfigure(encoding='utf-8')
R=pathlib.Path(__file__).parent
URL='https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo'
def export(name):
 for fmt in ['txt','docx']:
  data=urllib.request.urlopen(URL+'/export?format='+fmt+'&cache='+str(time.time()),timeout=60).read()
  (R/(name+'.'+fmt)).write_bytes(data)
def clipboard(page,html):
 page.evaluate('''async html => { await navigator.clipboard.write([new ClipboardItem({'text/html':new Blob([html],{type:'text/html'})})]); }''',html)
 page.keyboard.press('Control+v');page.wait_for_timeout(3500)
with sync_playwright() as p:
 connected='--cdp' in sys.argv
 if connected:
  print('CONNECTING',flush=True)
  b=p.chromium.connect_over_cdp('http://127.0.0.1:9223',timeout=20000)
  print('CONNECTED',flush=True)
  ctx=b.contexts[0];ctx.grant_permissions(['clipboard-read','clipboard-write'])
  page=next((pg for pg in ctx.pages if pg.url.startswith(URL)),None)
  if page is None:page=ctx.new_page()
 else:
  b=p.chromium.launch(headless=True,channel='chrome')
  ctx=b.new_context(permissions=['clipboard-read','clipboard-write']);page=ctx.new_page()
 for attempt in range(3):
  try:
   if not connected:page.goto(URL+'/edit?tab=t.0',wait_until='commit',timeout=60000)
   print('EDITOR_CHECK',flush=True)
   page.locator('.kix-appview-editor').wait_for(state='visible',timeout=30000)
   break
  except Exception:
   print('LOAD_RETRY',attempt+1,flush=True)
 else:raise RuntimeError('Editor unavailable')
 print('READY',flush=True)
 page.bring_to_front()
 page.set_viewport_size({'width':1600,'height':1000})
 deadline=time.time()+2400
 while time.time()<deadline:
  queue=sorted(R.glob('job-*.json'))
  if not queue:time.sleep(.5);continue
  path=queue[0];job=json.loads(path.read_text(encoding='utf-8'));path.rename(path.with_suffix('.running'))
  try:
   action=job['action']
   if action=='quit':break
   elif action=='export':export(job['name'])
   elif action=='resize':page.set_viewport_size({'width':1280,'height':900})
   elif action=='screenshot':page.screenshot(path=str(R/(job['name']+'.png')))
   elif action=='export_pdf':
    data=urllib.request.urlopen(URL+'/export?format=pdf&cache='+str(time.time()),timeout=120).read();(R/(job['name']+'.pdf')).write_bytes(data)
   elif action=='click':page.locator(job['selector']).first.click(timeout=5000)
   elif action=='resolve_comment':
    thread=page.locator('.docos-streamdocoview:not(.docos-docoview-resolved)[aria-label^="Dialog komentar"]:visible').first
    print('RESOLVING',thread.inner_text()[:140],flush=True)
    thread.click();page.wait_for_timeout(500)
    thread.locator('.docos-replyview-resolve-button').click(timeout=5000)
   elif action=='click_at':page.mouse.click(job['x'],job['y'],button=job.get('button','left'))
   elif action=='query':
    print(page.locator(job['selector']).evaluate_all('els=>els.slice(0,30).map(e=>({tag:e.tagName,cls:e.className,label:e.getAttribute("aria-label"),text:e.innerText?.slice(0,200),box:e.getBoundingClientRect().toJSON()}))'),flush=True)
   elif action=='fill':page.locator(job['selector']).first.fill(job['text'])
   elif action=='font_size':
    box=page.locator('input[aria-label="Ukuran font"]:visible').first
    box.fill(str(job['size']));box.press('Enter');page.wait_for_timeout(400)
   elif action=='copy_selection':
    page.keyboard.press('Control+c');page.wait_for_timeout(500)
    selected=page.evaluate('async () => await navigator.clipboard.readText()')
    (R/(job['name']+'.txt')).write_text(selected,encoding='utf-8')
    print('SELECTION',len(selected),selected[:100],selected[-180:],flush=True)
   elif action=='delete_blank_selection':
    page.keyboard.press('Control+c');page.wait_for_timeout(300)
    selected=page.evaluate('async () => await navigator.clipboard.readText()')
    if not selected or selected.strip():raise RuntimeError('Refusing deletion: selection is not blank')
    print('DELETE_BLANK',len(selected),flush=True);page.keyboard.press('Backspace')
   elif action=='text':page.keyboard.insert_text(job['text'])
   elif action=='menu':
    page.keyboard.press('Alt+/');page.wait_for_timeout(500)
    menu_input=page.locator('input.docs-omnibox-input:visible').last
    menu_input.fill(job['text'],timeout=5000);page.wait_for_timeout(1200)
    if job.get('execute'):page.keyboard.press('Enter');page.wait_for_timeout(1500)
   elif action=='labels':
    print(page.locator('[role=button],[role=menuitem]').evaluate_all('els=>els.filter(e=>e.getBoundingClientRect().width>0).map(e=>({text:e.innerText,label:e.getAttribute("aria-label"),cls:e.className}))'),flush=True)
   elif action=='keys':
    for key in job['keys']:page.keyboard.press(key);page.wait_for_timeout(250)
   elif action=='clipboard':clipboard(page,(R/job['file']).read_text(encoding='utf-8'))
   elif action=='find':
    page.keyboard.press('Control+h');page.wait_for_timeout(700)
    page.get_by_role('checkbox',name=re.compile('Gunakan ekspresi reguler')).set_checked(job.get('exact',False))
    query=('^'+re.escape(job['text'])+'$') if job.get('exact') else job['text']
    page.get_by_role('textbox',name='Cari',exact=True).fill(query)
    page.wait_for_timeout(1200)
    found=page.locator('[role=dialog]').first.inner_text()
    if job.get('match'):
     for _ in range(30):
      if re.search(r'\b'+str(job['match'])+r' dari \d+',found):break
      page.get_by_role('button',name='Berikutnya',exact=True).click();page.wait_for_timeout(500)
      found=page.locator('[role=dialog]').first.inner_text()
     else:raise RuntimeError('Requested match not found')
    print('FIND',found,flush=True)
    if '0 dari 0' in found:raise RuntimeError('Search anchor not found')
    page.keyboard.press('Escape');page.keyboard.press('Escape')
   elif action=='replace':
    page.keyboard.press('Control+h');page.wait_for_timeout(700)
    changes=json.loads((R/job['file']).read_text(encoding='utf-8'))
    for i,(old,new) in enumerate(changes):
     page.get_by_role('textbox',name='Cari',exact=True).fill(old)
     page.get_by_role('textbox',name='Ganti dengan',exact=True).fill(new)
     page.wait_for_timeout(650)
     bt=page.get_by_role('button',name='Ganti semua',exact=True)
     if not bt.is_enabled():print('SKIP',i,old[:65],flush=True);continue
     bt.click(timeout=5000);page.wait_for_timeout(650)
     print('REPLACED',i,old[:65],flush=True)
    page.keyboard.press('Escape');page.keyboard.press('Escape')
   elif action=='inspect':
    print(page.locator('body').inner_text()[-6000:],flush=True)
    print(page.locator('textarea,[contenteditable=true],iframe').evaluate_all('els=>els.map(e=>({tag:e.tagName,cls:e.className,label:e.getAttribute("aria-label")}))'),flush=True)
   elif action=='comment':
    page.keyboard.press('Control+Alt+m');page.wait_for_timeout(800)
    box=page.locator('.docos-input-textarea:visible').last;box.fill(job['text']);box.press('Control+Enter');page.wait_for_timeout(1800)
    print('COMMENT',job['text'] in page.locator('body').inner_text(),flush=True)
   page.wait_for_timeout(500)
   path.with_suffix('.running').rename(path.with_suffix('.done'))
   print('DONE',path.name,flush=True)
  except Exception as e:
   print('ERROR',path.name,str(e),flush=True);page.screenshot(path=str(R/'worker-error.png'))
   path.with_suffix('.running').rename(path.with_suffix('.failed'))
   raise
 if not connected:b.close()
