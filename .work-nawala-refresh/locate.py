dlg.get_by_role('textbox',name='Cari',exact=True).fill('Gambar 3.5 sampai Gambar 3.11 mempertahankan')
dlg.get_by_role('button',name='Berikutnya',exact=True).click()
dlg.get_by_role('button',name='Tutup',exact=True).click()
doc.wait_for_timeout(400)
import base64
cdp=ctx.new_cdp_session(doc)
(root/'docs-location.png').write_bytes(base64.b64decode(cdp.send('Page.captureScreenshot',{'format':'png'})['data']))
print('LOCATED')
