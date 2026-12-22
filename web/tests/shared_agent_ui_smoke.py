"""Shared agent discovery and actual chat adapter, isolated from real services."""
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright, expect
from ui_smoke import ROOT, DB, CREDENTIALS, QuietHandler


def main():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    calls, errors = [], []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome')
            page = browser.new_page(viewport={'width': 390, 'height': 844})
            page.on('pageerror', lambda error: errors.append(str(error)))

            def intercept(route):
                url = route.request.url
                if url == origin + '/db.js':
                    route.fulfill(content_type='text/javascript', body=DB.replace("{user: fixtureUser()}", "{user: fixtureUser(),access_token:'fixture-user-session'}"))
                elif url == origin + '/credentials.js':
                    route.fulfill(content_type='text/javascript', body=CREDENTIALS)
                elif url == origin + '/relay/shared':
                    assert route.request.headers['authorization'] == 'Bearer fixture-user-session'
                    route.fulfill(json={'keys': [{'id': 'fixture-agent', 'label': 'Mastra Klaim BPJS', 'face': 4, 'format': 'agentic', 'model': ''}]})
                elif url == origin + '/relay/shared/fixture-agent/chat':
                    calls.append(route.request.post_data_json)
                    route.fulfill(json={'protocol': 'ai-hub-mastra-agent-v1', 'text': 'Koneksi fixture berhasil.'})
                elif url.startswith(origin):
                    route.continue_()
                else:
                    route.fulfill(content_type='text/javascript', body='')

            page.route('**/*', intercept)
            page.goto(origin + '/wajah-bot.html')
            page.locator('input').first.fill('Mastra Klaim BPJS')
            page.locator('.face-options button').last.click()
            expect(page.locator('input').last).to_have_value('Mastra Klaim BPJS [wajah:5]')
            page.goto(origin + '/#/home')
            entries = page.evaluate("async () => (await import('/shared-ai.js')).listShared()")
            assert entries[0]['type'] == 'agent' and entries[0]['shared'] is True
            page.evaluate('(entries) => {window.__fixtureProviders = entries}', entries)
            page.goto(origin + '/#/settings/apikeys')
            expect(page.get_by_text('Dikelola admin', exact=False)).to_be_visible()
            assert page.locator('.provider-entry [data-remove]').count() == 0
            assert page.locator('.provider-entry [data-model]').count() == 0
            assert page.locator('.face-editor').count() == 0
            expect(page.locator('.provider-entry img.bot-portrait')).to_have_attribute('src','assets/bot-face-4.webp')
            page.get_by_role('button', name='Buka Chat', exact=False).click()
            page.locator('#input').fill('Halo, uji fiktif.')
            page.locator('#send').click()
            expect(page.locator('#messages')).to_contain_text('Koneksi fixture berhasil.')
            assert calls and calls[0]['messages'][-1]['content'] == 'Halo, uji fiktif.'
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert not errors, errors
            browser.close()
        print('PASS: agent discovery, admin-managed controls and shared agent chat in mobile browser.')
    finally:
        server.shutdown()
        server.server_close()


if __name__ == '__main__':
    main()
