from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9233')
    page = b.contexts[0].pages[0]
    print(page.evaluate('({url:location.origin+location.hash,width:innerWidth,theme:document.documentElement.dataset.theme})'))
    page.evaluate("location.hash='/settings'")
    page.locator('#theme-choice').wait_for(timeout=30000)
    original = page.locator('#theme-choice').input_value()
    for theme in ['default','ocean','lavender','warm']:
        page.locator('#theme-choice').select_option(theme)
        assert page.evaluate('document.documentElement.dataset.theme') == theme
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.locator('#theme-choice').select_option(original)
    page.locator('#theme-choice').scroll_into_view_if_needed()
    page.screenshot(path='.tmp-phone-review/settings.png')
    print('PASS: four themes, no horizontal overflow; original theme restored')
