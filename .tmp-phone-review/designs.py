from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9233')
    page = b.contexts[0].pages[0]
    page.reload()
    page.evaluate("location.hash='/settings'")
    page.locator('.theme-gallery').wait_for(timeout=30000)
    original = page.evaluate('window.aiHubTheme.current()')
    assert page.locator('.theme-panel select').count() == 0
    themes = page.evaluate('window.aiHubTheme.catalog.map(t => t.id)')
    shapes = set()
    try:
        for theme in themes:
            page.locator(f'[data-choice="{theme}"]').click()
            assert page.evaluate('document.documentElement.dataset.theme') == theme
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.locator(f'[data-choice="{theme}"]').get_attribute('aria-pressed') == 'true'
            shapes.add(page.locator('.theme-panel').evaluate('(el) => { const s=getComputedStyle(el); return s.borderRadius+s.boxShadow; }'))
            page.locator('.theme-gallery').scroll_into_view_if_needed()
            page.screenshot(path=f'.tmp-phone-review/theme-{theme}.png')
        assert len(shapes) == 8
        page.reload()
        page.locator('.theme-gallery').wait_for()
        assert page.evaluate('window.aiHubTheme.current()') == themes[-1]
        print('PASS on phone: 8 distinct designs, gallery selection, persistence, no overflow at', page.evaluate('innerWidth'))
    finally:
        page.locator(f'[data-choice="{original}"]').click()
        page.locator(f'[data-choice="{original}"]').scroll_into_view_if_needed()
