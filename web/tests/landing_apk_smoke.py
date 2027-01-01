"""Periksa unduhan APK lengkap dan terpotong tanpa mengakses server produksi."""
import hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[2]
public = root / 'landingpage/public'
apk = root / 'NAWALA.apk'
checksum = (public / 'NAWALA.sha256').read_text().split()[0]


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel='chrome')
        page = browser.new_page(viewport={'width': 390, 'height': 844})
        page.route('https://localhost/**', lambda route: route.fulfill(
            path=public / (route.request.url.split('?')[0].split('localhost/')[1] or 'index.html')))
        page.route('**/NAWALA.apk?*', lambda route: route.fulfill(body=b'PK'))
        page.goto('https://localhost/')
        page.locator('#start').click()
        page.select_option('#chapters', '6')
        page.locator('[data-panel=install]').click()
        page.locator('.install-help summary').click()
        downloads = []
        page.on('download', lambda item: downloads.append(item))
        page.locator('#verify-apk').click()
        expect(page.locator('#apk-status')).to_contain_text('tidak utuh')
        assert not downloads
        page.route('**/NAWALA.apk?*', lambda route: route.fulfill(path=apk))
        with page.expect_download() as saved:
            page.locator('#verify-apk').click()
        assert saved.value.suggested_filename == 'NAWALA-1.0.4.apk'
        assert hashlib.sha256(saved.value.path().read_bytes()).hexdigest() == checksum
        browser.close()


if __name__ == '__main__':
    main()
