import sys, json, urllib.request, pathlib, concurrent.futures
from bs4 import BeautifulSoup
sys.stdout.reconfigure(encoding='utf-8')
root=pathlib.Path(__file__).parent
folders={'references':'1t16ZAy7beyKIsJ7CP0zIB8jGiqEHkL7L','core':'11bBFV41DFe06-AumDXWUJjyD3FDfvqnw','audio':'1SuSa9XQVg1YGdAoq4VczJtI5uuDAPwQ0','concept':'11eOig3MssZ_jlcaE1pYANDgBQu56Ddg4'}
def folder(item):
 name,fid=item
 try:
  data=urllib.request.urlopen('https://drive.google.com/drive/folders/'+fid,timeout=30).read()
  (root/(name+'.html')).write_bytes(data)
  soup=BeautifulSoup(data,'html.parser'); found={}
  for n in soup.select('[data-id]'):
   key=n.get('data-id');text=n.get_text(' ',strip=True)
   if key!='_gd' and key not in found and text:found[key]=text
  return name,found
 except Exception as e:return name,str(e)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 out=dict(pool.map(folder,folders.items()))
(root/'folder-index.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,channel='chrome')
 page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
 for name,url in [('landing','https://washington-grams-premier-largest.trycloudflare.com/'),('app','https://delays-neighbors-qualifications-download.trycloudflare.com/')]:
  try:
   page.goto(url,wait_until='networkidle',timeout=60000)
   if name=='landing':
    close=page.get_by_role('button',name='Tutup',exact=False)
    if close.count():close.first.click()
   page.screenshot(path=str(root/(name+'.png')),full_page=True)
   (root/(name+'-rendered.txt')).write_text(page.locator('body').inner_text(),encoding='utf-8')
   print(name,page.url,page.locator('body').inner_text()[:6000])
   if name=='landing':
    for idx,el in enumerate(page.locator('main > section, main > header, .hero').all()):
     if el.is_visible():el.screenshot(path=str(root/('landing-section-'+str(idx)+'.png')))
   else:
    page.set_viewport_size({'width':430,'height':900})
    page.screenshot(path=str(root/'app-onboarding.png'),full_page=True)
    for idx in [2,3]:
     btn=page.get_by_role('button',name='Lanjut',exact=False)
     if btn.count():
      btn.first.click();page.wait_for_timeout(400)
      page.screenshot(path=str(root/('app-onboarding-'+str(idx)+'.png')),full_page=True)
    page.locator('#ob-login').click();page.wait_for_timeout(300)
    page.screenshot(path=str(root/'app-login.png'),full_page=True)
  except Exception as e: print(name,str(e))
 browser.close()
