for old,new in json.loads((root/'index-updates.json').read_text()):
    if old!=new:replace_all(old,new)
find_unique('1.1 LATAR BELAKANG')
doc.keyboard.press('ArrowRight')
doc.keyboard.press('Shift+F10')
doc.get_by_role('menuitem',name='Perbarui daftar isi',exact=True).click()
doc.wait_for_timeout(1500)
exec((root/'export_check.py').read_text())
