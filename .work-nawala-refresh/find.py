import re
doc.get_by_role('menuitem',name=re.compile('Cari dan ganti')).click()
print(doc.locator('[role=dialog]').inner_text())
print(doc.locator('[role=dialog] input').evaluate_all('(es)=>es.map(e=>({id:e.id,label:e.getAttribute("aria-label")}))'))
