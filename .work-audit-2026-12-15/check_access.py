from playwright.sync_api import sync_playwright
import sys
sys.stdout.reconfigure(encoding='utf-8')
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,channel='chrome')
    page=b.new_page()
    page.goto('https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/edit?tab=t.0',wait_until='domcontentloaded',timeout=60000)
    page.wait_for_timeout(10000)
    print(page.locator('body').inner_text()[:2000])
    print(page.locator('[aria-label]').evaluate_all('els => els.map(e => ({role:e.getAttribute("role"),label:e.getAttribute("aria-label"),disabled:e.getAttribute("aria-disabled")})).filter(x => /edit|view|comment|sunting|komentar|lihat|mode|akses/i.test(x.label))')[:50])
    page.keyboard.press('Control+h')
    page.wait_for_timeout(1500)
    print('DIALOG',page.locator('[role=dialog]').inner_text() if page.locator('[role=dialog]').count() else 'none')
    print('INPUTS',page.locator('input').evaluate_all('els => els.map(e => ({label:e.getAttribute("aria-label"),placeholder:e.placeholder,type:e.type,disabled:e.disabled}))'))
    page.screenshot(path='.work-audit-2026-12-15/access.png')
    print('iframes',[(f.name,f.url[:100]) for f in page.frames])
    b.close()
