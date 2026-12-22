"""Pending chat integration with controlled replies; no real provider or patient data."""
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright, expect
from ui_smoke import ROOT, QuietHandler, DB, CREDENTIALS, OUT

AI = """
export const listRegisteredProviders = async () => [{id:'fixture',label:'Provider Uji',type:'chat',format:'openai',model:'test-model'}];
export const sendChat = () => new Promise((resolve, reject) => { window.finishReply = resolve; window.failReply = () => reject(new Error('Koneksi uji terputus')); });
export const getAgentSkills = async () => [];
export const availableModels = async () => [];
export const setProviderModel = async () => {};
export const saveProvider = async () => {};
export const removeProvider = async () => {};
export const connectMastraAgent = async () => {};
"""
HISTORY = """
export const saveMessage = async () => {};
export const loadMessages = async () => [];
export const getLatestSessionId = async () => null;
export const listConversations = async () => [];
export const clearConversation = async () => {};
"""

def main():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome')
            page = browser.new_page(viewport={'width':390,'height':844}, reduced_motion='reduce')
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            def intercept(route):
                url = route.request.url
                mocks = {'/ai.js':AI, '/db.js':DB, '/credentials.js':CREDENTIALS, '/chat-history.js':HISTORY}
                if url.startswith(origin):
                    for suffix, body in mocks.items():
                        if url.endswith(suffix):
                            return route.fulfill(content_type='text/javascript', body=body)
                    return route.continue_()
                route.fulfill(content_type='text/javascript', body='')
            page.route('**/*', intercept)
            page.goto(origin + '/#/chat')
            page.locator('#input').fill('Pesan pengujian sintetis')
            page.locator('#send').click()
            expect(page.locator('.chat-progress')).to_be_visible()
            expect(page.locator('#send')).to_have_attribute('aria-label','Hentikan jawaban')
            expect(page.locator('#chat-add')).to_be_disabled()
            expect(page.locator('.chat-progress')).to_contain_text('Provider Uji')
            assert page.locator('.chat-progress-mark i').first.evaluate('(el) => getComputedStyle(el).animationName') == 'none'
            portrait = page.locator('.chat-progress .bot-portrait')
            expect(portrait).to_be_visible()
            expect(portrait).to_have_css('animation-name','none')
            page.emulate_media(reduced_motion='no-preference')
            expect(page.locator('.waiting-eyes')).to_have_css('animation-name','waiting-blink')
            expect(portrait).to_have_css('animation-name','none')
            OUT.mkdir(exist_ok=True)
            page.locator('.waiting-eyes').evaluate('el=>{ const a=el.getAnimations()[0]; a.pause(); a.currentTime=3700; }')
            expect(page.locator('.waiting-eyes')).to_have_css('opacity','1')
            page.screenshot(path=str(OUT/'chat-waiting.png'))
            page.evaluate('window.realNow = Date.now; Date.now = () => window.realNow() + 20000')
            expect(page.locator('.chat-progress strong')).to_have_text('Masih menunggu jawaban…')
            page.evaluate("location.hash='/settings'")
            page.locator('.settings-page').wait_for()
            assert page.locator('.chat-progress').count() == 0
            page.evaluate("location.hash='/chat'")
            expect(page.locator('.chat-progress strong')).to_have_text('Masih menunggu jawaban…')
            assert page.locator('.chat-progress').count() == 1
            page.evaluate('Date.now = () => window.realNow() + 65000')
            expect(page.locator('.chat-progress strong')).to_have_text('Jawaban belum diterima')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            send = page.locator('#send').bounding_box()
            nav = page.locator('.web-nav').bounding_box()
            assert send['y'] + send['height'] <= nav['y']
            page.evaluate("window.finishReply('Jawaban uji selesai')")
            expect(page.locator('.chat-progress')).to_have_count(0)
            expect(page.locator('#send')).to_be_enabled()
            expect(page.locator('.bubble').last.locator('span').first).to_have_text('Jawaban uji selesai')
            page.evaluate('Date.now = window.realNow')
            page.locator('#input').fill('Uji kegagalan')
            page.locator('#send').click()
            expect(page.locator('.chat-progress')).to_be_visible()
            page.evaluate('window.failReply()')
            expect(page.locator('.chat-progress')).to_have_count(0)
            expect(page.locator('.bubble.error')).to_contain_text('Koneksi uji terputus')
            expect(page.locator('#send')).to_be_enabled()
            assert not errors, errors
            browser.close()
            print('PASS: pending, elapsed status, navigation/rejoin, success, error, reduced motion, composer visibility')
    finally:
        server.shutdown()
        server.server_close()

if __name__ == '__main__':
    main()
