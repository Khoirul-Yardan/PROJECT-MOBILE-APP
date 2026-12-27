"""UI smoke check with isolated fixture data; never connects to Supabase.

Run: python web/tests/ui_smoke.py (requires Python Playwright and Chrome).
Screenshots are written to the OS temporary directory.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import tempfile
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / 'public'
OUT = Path(tempfile.gettempdir()) / 'ai-hub-ui-preview'
DB = """
export const isGmail = email => email.endsWith('@gmail.com');
export const recoveryClient = () => ({auth:{
  resetPasswordForEmail:async email=>({error:null}),
  verifyOtp:async ({token,type})=>({data:{session:type==='recovery' && token==='123456'}}),
  updateUser:async ({password})=>({error:password==='fixture123'?null:{}}),
  signOut:async ()=>({}),
}});
const __empty = { data: [], error: null, count: 0 };
const fixtureUser = () => window.__workspaceUser || {id:'test', email:'andi.fixture@gmail.com', app_metadata:{workspace_mode:localStorage.getItem('nawala.workspace_mode') || 'medis'}};
const __chain = () => { const h = {};
  for (const m of ['select','eq','order','limit','insert','delete','update','upsert','in','neq','gte','lte','range']) h[m] = () => h;
  h.maybeSingle = async () => ({ data: null, error: null });
  h.single = async () => ({ data: null, error: null });
  h.then = (ok, bad) => Promise.resolve(__empty).then(ok, bad);
  return h; };
export const sb = { from: () => __chain(), auth: {
  getSession: async () => ({ data: {session: location.hash === '#/login' ? null : {user: fixtureUser()}} }),
  getUser: async () => ({data:{user:fixtureUser()},error:null}),
  updateUser: async ({data}) => { const user=fixtureUser(); user.user_metadata={...user.user_metadata,...data}; window.__workspaceUser=user; return {data:{user},error:null}; },
  onAuthStateChange: () => ({data:{subscription:{unsubscribe(){}}}})
}};
export const currentUser = async () => fixtureUser();
export const myProfile = async () => ({display_name:'Andi Setiawan',role:'perawat'});
export const fetchActivity = async () => [
  {title:'Profil diperbarui',category:'System',created_at:'2026-09-25T10:00:00Z'},
  {title:'Chat dengan asisten AI',category:'AI',created_at:'2026-09-25T09:30:00Z'},
  {title:'Pengaturan provider disimpan',category:'AI',created_at:'2026-09-25T09:00:00Z'}
];
export const fetchFriendships = async () => [];
export const fetchMessages = async () => [];
export const searchProfiles = async () => [];
export const watchActivity = () => () => {};
export const watchFriendships = () => () => {};
export const watchMessages = () => () => {};
export const upsertProfile = async () => {};
export const sendMessage = async () => {};
export const sendFriendRequest = async () => {};
export const respondFriendRequest = async () => {};
export const logActivity = async () => {};
export const signOut = async () => {};
export const signInWithEmail = async () => ({data:{},error:null});
export const signUpWithEmail = signInWithEmail;
export const fetchNurseBpjsSessions = async () => [];
export const fetchBpjsDocument = async () => null;
export const fetchBpjsTranscript = async () => [];
export const markBpjsSessionSent = async () => {};
export const watchBpjsSessions = () => () => {};
export const fetchKomunikasiEvents = async () => [];
export const watchKomunikasi = () => () => {};
export const deleteKomunikasiEvents = async () => {};
export const fetchAllBpjsDocuments = async () => [];
export const fetchAllBpjsTranscripts = async () => [];
export const deleteBpjsSession = async () => {};
"""
CREDENTIALS = """
export const listCredentials = async () => JSON.parse(sessionStorage.getItem('__fixtureProviders') || 'null') || window.__fixtureProviders || [];
export const hasCredential = async () => false;
export const getCredentialKey = async () => 'fixture-key';
export const saveCredential = async () => {};
export const removeCredential = async () => {};
export const countCredentialSlots = async () => 0;
export const getCredentialKeySlots = async () => [{ id: 's1', label: 'Kunci 1', apiKey: 'fixture-key' }];
export const listCredentialSlots = async () => [];
export const removeCredentialSlot = async () => {};
export const updateCredentialModel = async (id, model) => {
  if (window.__failModelSave) throw new Error('Penyimpanan sedang offline.');
  const providers = await listCredentials();
  const entry = providers.find(p => p.id === id);
  if (!entry) throw new Error('Provider tidak ditemukan.');
  entry.model = model;
  sessionStorage.setItem('__fixtureProviders', JSON.stringify(providers));
};
"""


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def main():
    OUT.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = os.environ.get('UI_SMOKE_ORIGIN', f'http://127.0.0.1:{server.server_port}').rstrip('/')
    errors = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome')
            page = browser.new_page(viewport={'width':390, 'height':844}, device_scale_factor=1)
            page.on('pageerror', lambda error: errors.append(str(error)))

            def intercept(route):
                url = route.request.url
                if url.startswith(origin) and url.split('?')[0].endswith('/db.js'):
                    route.fulfill(content_type='text/javascript', body=DB)
                elif url.startswith(origin) and url.split('?')[0].endswith('/credentials.js'):
                    route.fulfill(content_type='text/javascript', body=CREDENTIALS)
                elif url.startswith(origin):
                    route.continue_()
                else:
                    route.fulfill(content_type='text/javascript', body='')

            page.route('**/*', intercept)
            pages = {
                '/login':'.nurse-auth', '/home':'.home-page', '/bots':'.bots-page',
                '/chat':'.chat-page', '/vpn':'.vpn-page',
                '/vpn-config':'.page', '/settings':'.settings-page',
                '/settings/profile':'.profile-page', '/settings/apikeys':'.apikeys-page',
                '/settings/activity':'.activity-page',
                '/settings/add-api-key':'.add-api-page', '/bpjs':'.bpjs-review-page',
                '/papan-komunikasi':'.pk-page',
            }
            page.goto(f'{origin}/#/settings')
            page.locator('.theme-gallery').wait_for()
            assert page.locator('.theme-option').count() == 2
            assert page.locator('.theme-option[aria-pressed="true"]').get_attribute('data-choice') == 'medis'
            designs = set()
            for theme, light in [('nawala','light'), ('nawala','dark'), ('medis','dark'), ('medis','light')]:
                page.locator(f'[data-choice="{theme}"]').click()
                page.locator(f'[data-light="{light}"]').click()
                background = page.evaluate('getComputedStyle(document.body).backgroundColor')
                designs.add(background)
                page.reload()
                page.locator('.theme-gallery').wait_for()
                assert page.locator('.theme-option[aria-pressed="true"]').get_attribute('data-choice') == theme
                assert page.evaluate('getComputedStyle(document.body).backgroundColor') == background
                page.goto(f'{origin}/#/home')
                page.locator('.home-page').wait_for()
                assert page.evaluate('getComputedStyle(document.body).backgroundColor') == background
                assert page.title() == 'NAWALA'
                assert page.locator('img[src*="nawala-crest"]').count() == 0
                assert page.locator('link[rel="icon"]').get_attribute('href').split('?')[0] == 'assets/logo-nw.webp'
                if light == 'dark':
                    for width in [320, 390, 1280]:
                        page.set_viewport_size({'width':width, 'height':844})
                        for path, selector in pages.items():
                            page.goto(f'{origin}/#{path}')
                            page.locator(selector).wait_for()
                            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (theme, width, path)
                            if path in ['/home', '/login', '/settings', '/bots'] and width == 390:
                                page.screenshot(path=str(OUT / f'{theme}-{light}-{path[1:]}.png'), full_page=True)
                    page.goto(f'{origin}/#/home')
                    page.locator('.home-page').wait_for()
                    assert page.locator('.brand-emblem').first.evaluate('(el) => el.complete && el.naturalWidth > 0')
                page.goto(f'{origin}/#/settings')
                page.locator('.theme-gallery').wait_for()
                for width in [320, 390, 768]:
                    page.set_viewport_size({'width':width, 'height':844})
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (theme, width)
            assert len(designs) == 4
            page.evaluate("localStorage.setItem('nawala.theme.medis', 'unknown')")
            page.reload()
            page.locator('.theme-gallery').wait_for()
            assert page.locator('.theme-option[aria-pressed="true"]').get_attribute('data-choice') == 'medis'
            for width in [320, 390, 768, 1280]:
                page.set_viewport_size({'width':width, 'height':844})
                for path, selector in pages.items():
                    page.goto(f'{origin}/#{path}')
                    page.locator(selector).wait_for()
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (width, path, 'overflow')
                    assert page.locator('.web-nav').is_visible() == (path != '/login')
                    assert page.locator('.nawala-companion,.nurse-greeting,.nurse-mascot').evaluate_all(
                        'els => els.every(e => Math.abs(e.offsetWidth - e.offsetHeight) <= 1)'
                    ), (width, path, 'mascot ratio')
                    if path in ['/home','/chat']:
                        targets = '.web-nav button, #home-tutorial-btn, button.avatar, #rag-manage'
                        assert page.locator(targets).evaluate_all('''els => els.every(e => {
                          const box = e.getBoundingClientRect();
                          return box.width >= 44 && box.height >= 44;
                        })'''), (width, path, 'tap target')
                    if path == '/bots' and width < 600:
                        for title in page.locator('.agent-card h3').all():
                            assert title.bounding_box()['width'] >= 120, (width, 'bot title squeezed')
                    if path == '/chat':
                        send_box = page.locator('#send').bounding_box()
                        nav_box = page.locator('.web-nav').bounding_box()
                        assert send_box['y'] + send_box['height'] <= 844
                        if width < 1024:
                            assert send_box['y'] + send_box['height'] <= nav_box['y']
                        else:
                            assert nav_box['x'] + nav_box['width'] < send_box['x']
                    if width in [390, 1280]:
                        suffix = '-desktop' if width == 1280 else ''
                        page.screenshot(path=str(OUT / (path.strip('/').replace('/', '-') + suffix + '.png')))
            page.goto(f'{origin}/#/home')
            page.locator('#home-tutorial-btn').click()
            sprite = page.locator('#nw-tut-sprite')
            assert sprite.evaluate('e => Math.abs(e.offsetWidth - e.offsetHeight) <= 1')
            assert sprite.locator('.nw-body').get_attribute('href') == 'assets/perawat.webp'
            assert sprite.locator('.nw-wing').evaluate('(e)=>getComputedStyle(e).animationName') == 'nw-wave'
            page.locator('#nw-tut-motion').click()
            assert sprite.locator('.nw-wing').evaluate('(e)=>getComputedStyle(e).animationPlayState') == 'paused'
            page.locator('#nw-tut-skip').click()
            page.get_by_role('button', name='Bot', exact=True).click()
            page.locator('.bots-page').wait_for()
            assert page.locator('.agent-card').count() == 3
            assert page.locator('.bot-art').evaluate_all('els => els.map(el => el.dataset.bot)') == ['papan','bpjs','anamnesis']
            page.wait_for_function('Array.from(document.querySelectorAll(".bot-art img")).every(i => i.naturalWidth === 1260)')
            offsets = page.locator('.bot-art').evaluate_all('''els => els.map(el => {
                const image = el.querySelector('img').getBoundingClientRect();
                const frame = el.getBoundingClientRect();
                return Math.round((frame.x - image.x) / frame.width);
            })''')
            assert offsets == [1,0,2], offsets
            assert page.locator('.agent-card .pill--ok').count() == 1
            assert page.locator('.agent-card:disabled').count() == 2
            page.locator('.agent-card:enabled').click()
            page.locator('.pk-page').wait_for()
            page.goto(f'{origin}/#/home')
            assert page.locator('#home-actions button:disabled').count() == 2
            assert page.locator('#quick-papan').is_enabled()
            page.goto(f'{origin}/#/bots')
            page.locator('#bpjs-review-link').click()
            page.locator('.bpjs-review-page').wait_for()
            for target in ['/settings', '/bpjs', '/bots', '/chat']:
                page.goto(f'{origin}/#/home')
                page.locator(f'.web-nav [data-path="{target}"]').click()
                page.wait_for_url(f'**/#{target}')
            page.goto(f'{origin}/#/chat')
            page.get_by_role('button', name='Cari ide').click()
            assert page.locator('#input').input_value() == 'Bantu saya mencari ide untuk '
            page.locator('#manage-provider').click()
            page.locator('.apikeys-page').wait_for()
            page.goto(f'{origin}/#/settings/activity')
            page.get_by_role('button', name='VPN', exact=True).first.click()
            assert page.locator('.activity-timeline .empty-state').count() == 1
            page.get_by_role('button', name='Semua', exact=True).click()
            assert page.locator('.activity-timeline > .card').count() == 3
            # Realistic populated states: long provider labels and local chat commands.
            page.add_init_script('''window.__fixtureProviders = [{
                id: 'fixture', label: 'Asisten Dokumentasi dan Produktivitas',
                type: 'chat', model: 'model-contoh', format: 'openai'
            }];''')
            page.reload()
            for width in [320, 390, 1280]:
                page.set_viewport_size({'width': width, 'height': 844})
                page.goto(f'{origin}/#/settings/apikeys')
                page.locator('.provider-entry').wait_for()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.goto(f'{origin}/#/chat')
                page.locator('#input').fill('/help')
                page.locator('#send').click()
                assert 'Perintah tersedia' in page.locator('#messages').inner_text()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            # Layar Chrome dengan bilah alamat terbuka, lalu berputar ke lanskap.
            for width, height in [(355,614), (320,568), (844,390), (768,1024), (1280,720)]:
                page.set_viewport_size({'width':width, 'height':height})
                page.evaluate("""() => {
                    const log = document.querySelector('#messages');
                    log.replaceChildren(...Array.from({length:30}, () => {
                        const item = document.createElement('div');
                        item.className = 'bubble me';
                        item.textContent = 'Pesan simulasi';
                        return item;
                    }));
                    log.scrollTop = log.scrollHeight;
                    window.scrollTo(100, 300);
                }""")
                assert page.evaluate("""() => {
                    const rect = s => document.querySelector(s).getBoundingClientRect();
                    const end = innerWidth < 1024 ? rect('.web-nav').top : innerHeight;
                    const log = document.querySelector('#messages');
                    return !scrollX && !scrollY && log.scrollTop > 0 && rect('#chat-title').top >= 0 &&
                      rect('#messages').height > 55 && rect('#send').right <= innerWidth &&
                      end - rect('.chat-input-row').bottom >= 0 && end - rect('.chat-input-row').bottom < 20;
                }"""), (width, height)
                page.screenshot(path=str(OUT / f'chat-frame-{width}.png'))
            page.goto(f'{origin}/#/login')
            page.locator('#ob-login').wait_for()
            assert page.locator('#email').is_hidden()
            page.locator('#ob-login').click()
            page.locator('#email').fill('test@example.org')
            page.locator('#submit').click()
            assert '@gmail.com' in page.locator('#error').inner_text()
            page.locator('#email').fill('andi.fixture@gmail.com')
            page.locator('#forgot').click()
            page.locator('#submit').click()
            page.locator('#otp').fill('999999')
            page.locator('#submit').click()
            assert 'Kode salah' in page.locator('#error').inner_text()
            page.locator('#otp').fill('123456')
            page.locator('#submit').click()
            page.locator('#password').fill('fixture123')
            page.locator('#submit').click()
            assert 'diperbarui' in page.locator('#error').inner_text()
            page.locator('#alternate').click()
            assert page.locator('#password').get_attribute('autocomplete') == 'new-password'
            page.locator('#submit').click()
            assert page.locator('#error').is_visible()
            page.evaluate("window.__workspaceUser={id:'limited', email:'limited.fixture@gmail.com',app_metadata:{workspace_mode:'medis', hidden_tools:['/chat','/vpn']}}")
            page.goto(f'{origin}/#/settings')
            page.locator('.settings-page').wait_for()
            assert not page.locator('#requested-mode').count()
            assert not page.locator('.web-nav [data-path="/chat"]').count()
            assert not page.get_by_role('button',name='Chat AI',exact=False).count()
            page.goto(f'{origin}/#/chat')
            page.wait_for_url('**/#/settings')
            page.goto(f'{origin}/#/terminal')
            page.wait_for_url('**/#/settings')
            # Navigation is web-owned in both browser and Flutter WebView.
            page.add_init_script('''window.NativeBridge = {postMessage(raw) {
                const message = JSON.parse(raw);
                window.__bridgeCalls = [...(window.__bridgeCalls || []), message.type];
                if (message.id) queueMicrotask(() => window.__nativeReply(message.id, '{}'));
            }};''')
            page.goto(f'{origin}/#/login')
            page.reload()
            page.locator('.nurse-auth').wait_for()
            assert not page.locator('.web-nav').is_visible()
            page.goto(f'{origin}/#/bots')
            assert page.locator('.web-nav').count() == 1
            assert page.locator('.web-nav').is_visible()
            page.get_by_role('button', name='Aktif Bot Dokumentasi Anamnesis', exact=False).click()
            assert page.evaluate("window.__bridgeCalls.includes('open_bot_bpjs')")
            page.get_by_role('button', name='Aktif Bot Voice Transkrip', exact=False).click()
            assert page.evaluate("window.__bridgeCalls.includes('open_anamnesis_terpandu')")
            page.get_by_role('button', name='Aktif Papan Komunikasi', exact=False).click()
            page.locator('.pk-page').wait_for()
            page.get_by_role('button', name='Nyeri', exact=False).click()
            page.locator('.pk-num').filter(has_text='4').click()
            page.get_by_role('button', name='Perut', exact=True).click()
            page.locator('.pk-sent').wait_for()
            assert 'skala 4/10' in page.locator('.pk-sent').inner_text()
            assert 'perut' in page.locator('.pk-sent').inner_text()
            assert not errors, errors
            browser.close()
            print('PASS: 13 routes x 4 widths, navigation, chat, BPJS + Anamnesis bridge, Papan pain/location recording (fixtures), login validation.')
            print(f'Fixture screenshots: {OUT}')
    finally:
        server.shutdown()
        server.server_close()


if __name__ == '__main__':
    main()
