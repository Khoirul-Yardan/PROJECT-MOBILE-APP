import pathlib,sys,time,json,traceback,re,base64
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).parent
sys.stdout.reconfigure(encoding='utf-8')
from content import INTRO,FIGURES
p=sync_playwright().start()
b=p.chromium.launch(headless=True,channel='chrome',args=['--disable-background-timer-throttling','--disable-renderer-backgrounding'])
ctx=b.new_context(viewport={'width':1440,'height':1000})
doc=ctx.new_page()
doc.goto('https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit',wait_until='domcontentloaded')
doc.wait_for_timeout(3000)
def find_dialog():
    doc.locator('#docs-edit-menu').click()
    doc.get_by_role('menuitem',name=re.compile('Cari dan ganti')).click()
    return doc.get_by_role('dialog',name='Cari dan ganti',exact=True)
def find_text(text):
    dlg=find_dialog()
    dlg.get_by_role('textbox',name='Cari',exact=True).fill(text)
    dlg.get_by_role('button',name='Berikutnya',exact=True).click()
    dlg.get_by_role('button',name='Tutup',exact=True).click()
def shot(name):
    doc.screenshot(path=str(root/name),timeout=10000)
last=None
(root/'worker-ready').write_text('ready')
print('READY',flush=True)
while True:
    f=root/'job.py'
    if f.exists() and f.stat().st_mtime_ns!=last:
        last=f.stat().st_mtime_ns
        try:
            exec(f.read_text(encoding='utf-8'))
            result={'ok':True,'job':last}
        except Exception:
            result={'ok':False,'error':traceback.format_exc(),'job':last}
        (root/'job-result.json').write_text(json.dumps(result),encoding='utf-8')
        print(json.dumps(result),flush=True)
    doc.wait_for_timeout(300)
